import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import pytest
from PySide6 import QtCore, QtWidgets as W, QtTest
from core.touchstone_loader import load_touchstone
from gui.main_window import MainWindow
from widgets.trace_selector import DatasetGroupDialog
from ui_text import ZH


@pytest.fixture
def viewer(tmp_path):
    app = W.QApplication.instance() or W.QApplication([])
    w = MainWindow(settings=QtCore.QSettings(str(tmp_path / "ui.ini"), QtCore.QSettings.IniFormat))
    for number in [10, 2, 1]:
        path = tmp_path / f"Test{number}.s6p"
        path.write_bytes((Path(__file__).parents[1] / "examples/cphy_demo_6port.s6p").read_bytes())
        w._dataset_loaded(load_touchstone(path))
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()


def test_group_selection_and_workspace(viewer, monkeypatch, tmp_path):
    s = viewer.trace_selector
    ten, two, one = viewer.datasets
    viewer.ui_language = ZH
    monkeypatch.setattr(W.QInputDialog, "getText", lambda *a, **kw: ("焊接", True))

    def choose(d):
        d.show()
        W.QApplication.processEvents()
        assert [i.data(QtCore.Qt.UserRole) for i in d.items()] == [one, two, ten]
        d.select([one])
        rect = d.choices.visualItemRect(d.choices.item(1))
        QtTest.QTest.mouseClick(d.choices.viewport(), QtCore.Qt.LeftButton,
                                pos=QtCore.QPoint(rect.left()+9, rect.center().y()))
        assert d.ids() == [one, two]
        d.search.setText("*10*")
        d.sort_button.click()
        assert d.ids() == [two, one]
        assert sum(not i.isHidden() for i in d.items()) == 1
        d.search.clear()
        d.save_as.click()
        return W.QDialog.Accepted

    monkeypatch.setattr(DatasetGroupDialog, "exec", choose)
    s._choose_datasets()
    assert s.dataset_combo.currentText() == "[群組] 焊接 (2)"
    assert s._selected_dataset_ids() == [two, one]
    assert s.trace_type.currentData() == "cphy"
    path = str(tmp_path / "workspace.json")
    monkeypatch.setattr(W.QFileDialog, "getSaveFileName", lambda *a: (path, ""))
    monkeypatch.setattr(W.QFileDialog, "getOpenFileName", lambda *a: (path, ""))
    viewer.save_workspace_dialog()
    s.dataset_groups.clear()
    viewer.load_workspace_dialog()
    assert s.dataset_groups == {"焊接": [two, one]}
    s.set_datasets({one: viewer.datasets[one]})
    assert s.dataset_groups == {"焊接": [one]}
    s.set_datasets({})
    assert not s.dataset_groups


def test_group_changes_are_transactional(viewer, monkeypatch):
    s = viewer.trace_selector
    a, b, c = viewer.datasets
    s.dataset_groups = {"A": [a, b]}
    s.set_datasets(viewer.datasets)
    s.dataset_combo.setCurrentIndex(s.dataset_combo.findData("GROUP:A"))
    monkeypatch.setattr(W.QInputDialog, "getText", lambda *a, **kw: ("B", True))
    answers = iter([W.QMessageBox.No, W.QMessageBox.Yes, W.QMessageBox.Yes])
    monkeypatch.setattr(W.QMessageBox, "question", lambda *a: next(answers))

    def choose(d):
        d.rename.click()
        d.select([c])
        d.update_group.click()
        assert d.groups == {"B": [a, b]}
        d.update_group.click()
        assert d.groups == {"B": [c]}
        d.delete.click()
        assert d.groups == {}
        return W.QDialog.Rejected

    monkeypatch.setattr(DatasetGroupDialog, "exec", choose)
    s._choose_datasets()
    assert s.dataset_groups == {"A": [a, b]}
    assert s._selected_dataset_ids() == [a, b]
    assert len(viewer.datasets) == 3
