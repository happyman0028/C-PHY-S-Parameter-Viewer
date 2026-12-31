import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest
from PySide6 import QtCore, QtWidgets as W

from core.touchstone_loader import load_touchstone
from gui.excel_dialog import ExcelDialog
from gui.main_window import DatasetSettingsDialog, MainWindow
from gui.settings_dialogs import GuideDialog, PlotSettingsDialog, load_ui_scale
from ui_text import EN, LANGUAGE_KEY, ZH


@pytest.fixture
def viewer(tmp_path):
    app = W.QApplication.instance() or W.QApplication([])
    settings = QtCore.QSettings(str(tmp_path / "ui.ini"), QtCore.QSettings.IniFormat)
    w = MainWindow(settings=settings)
    d = load_touchstone(Path(__file__).parents[1] / "examples/cphy_demo_6port.s6p")
    w._dataset_loaded(d)
    w.add_trace(d.id, "Sxx21_1R")
    w.show()
    app.processEvents()
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()


def test_language_and_live_scale_round_trip(viewer, monkeypatch):
    w = viewer
    p = w.plot_widgets[w.active_plot_id]
    p.add_marker()
    p.toggle_trace_selection(0)
    p.plot.setXRange(2, 5, padding=0)
    p.config.report_legend_labels[p.config.traces[0].id] = "Legend"
    w.rename_plot(p.config.id, "Guide")
    w.trace_selector.response_filter.setCurrentIndex(1)
    w.trace_selector.parameter_list.setCurrentRow(1)
    before = p.config.to_dict()
    width = p.name_edit.width()
    initial_font = w.toolbar.font().pointSizeF()
    for lang, scale in [(ZH, 70), (EN, 100)]:
        def choose(dialog):
            dialog.language.setCurrentIndex(dialog.language.findData(lang))
            dialog.ui_scale.setCurrentIndex(dialog.ui_scale.findData(scale))
            W.QApplication.processEvents()
            assert p.name_edit.width() == round(width * scale / 100)
            assert w.toolbar.font().pointSizeF() == pytest.approx(initial_font*scale/100, abs=0.1)
            return W.QDialog.Accepted
        monkeypatch.setattr(PlotSettingsDialog, "exec", choose)
        w.show_plot_settings()
        W.QApplication.processEvents()
        assert w.settings.value(LANGUAGE_KEY) == lang
        copy = p.plot_action_buttons[-1]
        assert copy.text() == ("複製到剪貼簿" if lang == ZH else "Copy")
        assert copy.width() >= copy.sizeHint().width()
        assert load_ui_scale(w.settings) == scale
        assert w.toolbar.actions()[0].text() == ("匯入 SNP" if lang == ZH else "Import SNP")
        assert w.control_tabs.tabText(1) == ("新增曲線" if lang == ZH else "Add Trace")
        assert p.clear_trace_action.text() == ("清除高亮" if lang == ZH else "Clear Selected Traces")
        assert w.trace_selector.response_filter.currentText() == "x"
        assert w.trace_selector.parameter_list.currentRow() == 1
        assert p.config.to_dict() == before
        assert p.selected_trace_indices == {0}
        np.testing.assert_allclose(p.plot.viewRange()[0], [2, 5])
        assert "Export Excel" in [a.text() for a in w.toolbar.actions()]
        excel = ExcelDialog(w)
        assert excel.hidden.text() == "Include hidden traces"
        assert excel.preview.horizontalHeaderItem(0).text() == "Sheet Name"
        excel.deleteLater()


def test_cancel_scale_preview(viewer, monkeypatch):
    w = viewer
    p = w.plot_widgets[w.active_plot_id]
    width = p.freq_min.width()
    def cancel(dialog):
        dialog.language.setCurrentIndex(1)
        for percent in (70, 90, 80):
            dialog.ui_scale.setCurrentIndex(dialog.ui_scale.findData(percent))
            assert p.freq_min.width() == round(width * percent / 100)
        return W.QDialog.Rejected
    monkeypatch.setattr(PlotSettingsDialog, "exec", cancel)
    w.show_plot_settings()
    assert w.ui_language == EN and p.freq_min.width() == width
    assert load_ui_scale(w.settings) == 100


def test_saved_chinese_settings_keep_values(viewer):
    settings = viewer.settings
    settings.setValue(LANGUAGE_KEY, ZH)
    settings.setValue("ui/scale_percent", 80)
    w = MainWindow(settings=settings)
    assert w.ui_factor == 0.8 and w.control_tabs.tabText(0) == "資料集"
    d = next(iter(viewer.datasets.values()))
    w._dataset_loaded(d)
    w.add_plot()
    w.add_trace(d.id, "Sxx21_1R")
    p = w.plot_widgets[w.active_plot_id]
    assert p.legend_button.text() == "圖例"
    assert p.format_combo.currentText() == "Log Magnitude (dB)"
    p.add_marker()
    assert next(iter(p.marker_cards.values())).visibility_button.text() == "隱藏"
    combo = w.trace_table.table.cellWidget(0, 4)
    combo.setCurrentIndex(combo.findText("虛線"))
    assert p.config.traces[0].line_style == "Dash"
    dialog = PlotSettingsDialog(w.png_settings, parent=w)
    dialog.size_mode.setCurrentText("自訂尺寸")
    assert dialog.values()["size_mode"] == "Custom size" and dialog.width.isEnabled()
    assert dialog.values()["theme"] == "Current GUI"
    assert dialog.plot_font_values()["legend_below_alignment"] == "Center"
    ports = DatasetSettingsDialog(d, w)
    ports.preset.setCurrentText("自訂")
    assert ports.impedance_settings[-1] == "Custom" and ports.modal_spins[0].isEnabled()
    guide = GuideDialog(w)
    assert guide.start_tour_button.text() == "開始互動教學"
    w.close()
    w.deleteLater()
