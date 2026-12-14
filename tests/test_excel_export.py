import numpy as np
import pytest
from openpyxl import load_workbook
from PySide6 import QtCore, QtWidgets

from core.excel_export import Grid, Plan, write_excel
from core.models import Dataset, PlotConfig, TraceConfig
from core.sparameter_math import DisplayFormat as F
from gui.excel_dialog import ExcelDialog


def data():
    a = Dataset("A", "", np.array([10., 30., 60.])*1e6,
                np.array([1, 1j, -1], complex)[:, None, None], 50, network_type="se")
    b = Dataset("B", "", np.array([20., 40.])*1e6,
                np.array([1, -1j], complex)[:, None, None], 50, network_type="se")
    t = TraceConfig(a.id, "S11")
    u = TraceConfig(b.id, "S11")
    plots = [PlotConfig("First", traces=[t,u]), PlotConfig("Clone", traces=[t]),
             PlotConfig("Phase", F.PHASE.value, traces=[t])]
    return plots, {a.id: a, b.id: b}, {}


def test_frequency_grid():
    assert Grid.build(100, 10, 20).axis().tolist() == [10,30,50,70,90,100]
    assert Grid.build(10, 100, 20, include_stop=False).end == 90
    assert Grid.build(0, 1, 3, True).axis().tolist() == [0,0.5,1]
    assert Grid.build("0.1", "0.3", "0.1").count == 3
    for args in [(1,1,1), (1,2,0), (1,2,1,True), (0,1048575,1), (1,2,3.5,True)]:
        with pytest.raises(ValueError):
            Grid.build(*args)


def test_workbook(tmp_path):
    plan = Plan(*data())
    file = tmp_path / "測試.xlsx"
    write_excel(file, plan, Grid.build(10, 60, 10), "v1.5")
    book = load_workbook(file)
    assert book.sheetnames == ["Summary", "S11(dB)", "S11(degree)"]
    rows = list(book["S11(dB)"].values)
    assert rows[0] == ("Frequency (MHz)", "S11(dB)-A", "S11(dB)-B")
    assert rows[1] == (10, 0, None)
    assert rows[2][1] == pytest.approx(-3.01029995664)
    assert rows[-1][-1] is None
    assert book["S11(degree)"]["B3"].value == pytest.approx(45)
    summary = book["Summary"]
    assert "Non-uniform" in [c.value for c in summary["E"]]
    assert [c.hyperlink.location for c in summary["A"] if c.hyperlink] == [
        "'S11(dB)'!A1", "'S11(degree)'!A1"]
    book.close()


@pytest.mark.parametrize("theme", ["Dark", "Light"])
def test_preview(tmp_path, theme):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    w = QtWidgets.QWidget()
    w.theme = theme
    w.settings = QtCore.QSettings(str(tmp_path / "test.ini"), QtCore.QSettings.IniFormat)
    w.plots, w.datasets, w.plot_widgets = data()
    d = ExcelDialog(w)
    d.expand.click()
    d.grab()
    for widget in (d.details, d.preview):
        palette = widget.palette()
        assert palette.base() != palette.alternateBase()
        assert abs(palette.alternateBase().color().lightness() - palette.text().color().lightness()) > 120
        assert palette.highlightedText().color().name() == "#ffffff"
        assert palette.highlight().color().lightness() < 110
    assert d.grid.count == 2
    d.full.click()
    assert d.grid.count == 4 and d.grid.remainder == 10
    d.include.click()
    assert d.grid.count == 3
    d.point_mode.click()
    assert d.grid.count == 3 and d.grid.step == 25 and d.include.isChecked()
    d.remember()
    d.close()
    w.plots[0].traces[1].visible = False
    d = ExcelDialog(w)
    assert d.grid.step == 25 and d.point_mode.isChecked()
    assert d.plan.count == 2
    d.hidden.click()
    assert d.plan.count == 3
    d.close()
    w.close()
    assert app


def test_toolbar_export(tmp_path, monkeypatch):
    from pathlib import Path
    from core.touchstone_loader import load_touchstone
    from gui.main_window import MainWindow
    from PySide6 import QtGui

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    settings = QtCore.QSettings(str(tmp_path / "test.ini"), QtCore.QSettings.IniFormat)
    w = MainWindow(settings=settings)
    examples = Path(__file__).resolve().parents[1] / "examples"
    a = load_touchstone(examples / "cphy_demo_6port.s6p")
    b = load_touchstone(examples / "diff_demo_4port.s4p")
    w.datasets.update({a.id: a, b.id: b})
    w.plots[0].traces = [TraceConfig(a.id, "Sxx21_1R"), TraceConfig(b.id, "Sdd21")]
    w.plots.append(PlotConfig("Phase", F.PHASE.value, traces=[w.plots[0].traces[0]]))
    path = tmp_path / "export.xlsx"
    errors = []
    monkeypatch.setattr(QtWidgets.QFileDialog, "getSaveFileName", lambda *a: (str(path), ""))
    monkeypatch.setattr(QtWidgets.QMessageBox, "critical", lambda *a: errors.append(a[-1]))
    def confirm():
        dialog = app.activeModalWidget()
        dialog.point_mode.click()
        dialog.inputs["points"].setText("101")
        dialog.refresh()
        dialog.export.click()
    QtCore.QTimer.singleShot(0, confirm)
    next(a for a in w.findChildren(QtGui.QAction) if a.text() == "Export Excel").trigger()
    assert not errors
    book = load_workbook(path)
    assert book.sheetnames == ["Summary", "Sxx21_1R(dB)", "Sdd21(dB)", "Sxx21_1R(degree)"]
    for sheet in book.worksheets[1:]:
        assert sheet.max_row == 102 and isinstance(sheet["B50"].value, float)
    book.close()
    w.close()
