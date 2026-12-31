"""Window-local UI translations. Never translate dataset values, plot labels or export fields."""
from PySide6 import QtCore, QtGui, QtWidgets as W

LANGUAGE_KEY = "ui/language"
EN, ZH = "en_US", "zh_TW"

TEXT = {
    "Transforms": "轉換", "Downsample": "降採樣", "Alpha": "透明度", "Grid": "網格",
    "Clip to View": "僅繪製可視範圍", "Max Traces:": "曲線上限", "Peak": "峰值", "Mean": "平均值",
    "Subsample": "間隔取樣", "Auto": "自動", "Forget hidden traces": "清除隱藏曲線",
    "Power Spectrum (FFT)": "功率頻譜 (FFT)", "Subtract Mean": "扣除平均值",
    "Show X Grid": "顯示 X 軸網格", "Show Y Grid": "顯示 Y 軸網格", "Opacity": "不透明度",
    "Unsupported workspace version.": "不支援此工作區版本。", "Invalid workspace structure.": "工作區檔案格式無效。",
    "Expected a Touchstone .sNp file.": "請選擇 Touchstone .sNp 檔案。",
    "Reference impedances must be positive finite real values.": "參考阻抗必須是有限的正實數。",
    "Frequency points must be strictly increasing and contain at least two points.": "頻率必須嚴格遞增，且至少包含兩個頻率點。",
    "Click to sort by visibility; drag the divider to resize": "點擊依顯示狀態排序，拖曳分隔線調整欄寬",
    "Click to sort by dataset; drag the divider to resize": "點擊依資料集排序，拖曳分隔線調整欄寬",
    "Click to sort naturally by parameter; drag the divider to resize": "點擊依參數排序，拖曳分隔線調整欄寬",
    "Click to group traces by color; drag the divider to resize": "點擊依顏色分組，拖曳分隔線調整欄寬",
    "Click to group traces by line style; drag the divider to resize": "點擊依線型分組，拖曳分隔線調整欄寬",
    "Main": "主工具列", "Import SNP": "匯入 SNP", "Save Workspace": "儲存工作區",
    "Load Workspace": "載入工作區", "Add Plot": "新增圖表", "Lock": "鎖定", "UnLock": "解鎖",
    "Lock all plot widths at their current sizes": "鎖定所有圖表目前的寬度",
    "Restore responsive plot sizing": "恢復圖表自動調整寬度",
    "Plot Settings": "圖表設定", "Export Plot PNG": "匯出 PNG", "Export Trace CSV": "匯出 CSV",
    "☀ Light Mode": "☀ 淺色模式", "🌙 Dark Mode": "🌙 深色模式", "Guide": "使用指南",
    "Analyzer Control": "分析控制面板", "Datasets": "資料集", "Add Trace": "新增曲線",
    "Plot / Traces": "圖表／曲線", "Dataset": "資料集", "Freq. (GHz)": "頻率 (GHz)",
    "Edit selected port / impedance": "編輯連接埠／阻抗",
    "Edit selected port / reference impedance": "編輯連接埠／參考阻抗",
    "Highlight duplicate imports": "標示重複匯入的資料集", "Remove selected datasets": "移除所選資料集",
    "File": "檔案", "Points": "點數", "Port map": "連接埠對應", "Source Z0": "原始 Z0",
    "Common SE Z0": "共用單端 Z0", "Modal target Z0": "模態目標 Z0",
    "multiple": "多選", "Select multiple datasets": "選取多個資料集", "Select datasets": "選取資料集",
    "Ctrl + click to toggle. Shift + click to select a range.": "按住 Ctrl 點選可切換選取，按住 Shift 點選可選取範圍。",
    "Trace type": "曲線類型", "C-PHY modal (X / Y / CM)": "C-PHY 模態（X / Y / CM）",
    "DIFF mixed-mode (dm/cm)": "DIFF 混合模態（DM / CM）",
    "Search parameters; * wildcard, / OR, space AND": "搜尋參數，* 萬用字元，/ 或，空格且",
    "Search dataset / file / path / parameter; * wildcard, / OR": "搜尋資料集、檔案、路徑或參數，* 萬用字元，/ 或",
    "Output Mode: Any": "輸出模態：不限", "Input Mode: Any": "輸入模態：不限",
    "Direction: Any": "傳輸方向：不限", "Rotate: ALL (1R / 2R / 3R)": "旋轉模式：全部 (1R / 2R / 3R)",
    "Add selected trace(s)": "新增所選曲線", "Plots": "圖表清單", "Go": "前往", "Clone": "複製圖表",
    "Active plot traces": "目前圖表的曲線", "BATCH OPERATIONS — SELECTED TRACES": "批次操作 — 所選曲線",
    "Select one or more rows below, then apply an action to all selected traces.": "先在下方選取一列或多列，再批次套用操作。",
    "Select Visible": "選取可見項目", "Clear Selection": "清除選取", "Show Selected": "顯示所選",
    "Hide Selected": "隱藏所選", "Set Color": "設定顏色", "Delete Selected": "刪除所選",
    "Delete All Traces": "刪除全部曲線", "Batch line style": "批次線條樣式", "Apply Style": "套用樣式",
    "On": "顯示", "Parameter": "參數", "Color": "顏色", "Style": "線型", "Solid": "實線",
    "Dash": "虛線", "Dot": "點線", "Dash Dot": "點畫線", "Remove trace": "移除曲線",
    "Apply": "套用", "Autoscale": "自動縮放", "+ Marker": "＋標記", "Legend": "圖例",
    "Copy": "複製到剪貼簿", "Step": "間距", "to": "至", "▼ Marker Info": "▼ 標記資訊",
    "Group": "群組", "Current selection": "目前選取", "Save As": "另存群組",
    "Update": "更新", "Rename": "重新命名", "Delete": "刪除", "Group name": "群組名稱",
    "Select All": "全部選取", "Filename": "檔名", "Type": "類型",
    "Search filenames (* wildcard, / OR, space AND)": "搜尋檔名（* 萬用字元、/ 或、空格且）",
    "Enter a unique, non-empty group name.": "請輸入未重複且非空白的群組名稱。",
    "Click a checkbox to toggle, Ctrl or Shift to select rows. OK applies group changes.":
        "點選勾選框可切換，Ctrl 或 Shift 可多選。按確定後套用群組變更。",
    "Show marker information": "展開標記資訊", "Hide marker information": "收合標記資訊",
    "MARKERS": "標記", "Hide All": "全部隱藏", "Show All": "全部顯示", "Delete All": "全部刪除",
    "Show": "顯示", "Hide": "隱藏", "Delete this marker": "刪除此標記",
    "Hide marker line": "隱藏標記線", "Show marker line": "顯示標記線",
    "Find Selected Trace": "定位所選曲線", "Find Selected Traces": "定位所選曲線",
    "Clear Selected Traces": "清除高亮", "Plot Options": "圖表選項", "Average": "平均",
    "Edit Report Legend Text…": "編輯報告圖例…", "Edit Report Legend": "編輯報告圖例",
    "Curve": "曲線", "Analysis legend": "分析圖例", "Report legend text": "報告圖例文字",
    "Use Full Names": "使用完整名稱", "A: return to Analysis Legend": "A：返回分析圖例",
    "R: switch to Report mode and edit Legend text": "R：切換至報告模式並編輯圖例",
    "Only visible traces are listed. Report text changes only the Legend; Curve samples show the current color and line style but are read-only here; edit them in Plot / Traces. Ctrl selections and Highlight state remain unchanged.":
        "只列出可見曲線。報告名稱會同步顯示在圖例與標記資訊。線型和顏色僅供預覽，請到「圖表／曲線」修改。Ctrl 選取及高亮狀態會保留。",
    "Plot Settings — Fonts / Rendering / PNG / Clipboard": "圖表設定 — 字體／繪製／PNG／剪貼簿",
    "General": "一般設定", "UI scale": "介面縮放比例", "Active Plot Font Size": "目前圖表字體大小",
    "Title": "標題", "Axis": "座標軸", "Below-Legend alignment": "下方圖例對齊",
    "Center": "置中", "Left": "靠左", "Right": "靠右", "Distribute evenly": "平均分配",
    "Apply fonts and below-Legend alignment to all plots": "將字體與下方圖例對齊套用到所有圖表",
    "On-screen Rendering": "畫面繪製", "Curve rendering quality": "曲線繪製品質",
    "Auto (Recommended)": "自動（建議）", "High quality": "高品質", "Performance": "效能優先",
    "Auto smooths idle curves and temporarily favors performance while navigating large plots. High quality always smooths curves; Performance disables smoothing.":
        "自動模式會在操作大型圖表時暫時優先提升效能。高品質模式持續啟用反鋸齒，效能優先模式則停用反鋸齒。",
    "Export theme": "匯出主題", "Current GUI": "跟隨目前介面", "Dark": "深色", "Light": "淺色",
    "Include marker lines and labels": "包含標記線與標籤", "Include marker information panel": "包含標記資訊面板",
    "Output sizing": "輸出尺寸", "Preset": "預設值", "Custom pixels": "自訂像素",
    "Current GUI ratio": "目前介面比例", "Preset size": "預設尺寸", "Custom size": "自訂尺寸",
    "Export Plot PNG and each plot's Copy button use these shared settings. Preset/Custom sizes are re-laid out at the target pixels, so text is not stretched.":
        "匯出 PNG 與圖表上的「複製到剪貼簿」共用這些設定。使用預設或自訂尺寸時，會依目標尺寸重新排列，避免文字變形。",
    "Reference impedance (power-wave)": "參考阻抗（功率波）", "Source port Z0": "原始連接埠 Z0",
    "C-PHY nominal": "C-PHY 標稱阻抗", "DIFF nominal": "DIFF 標稱阻抗", "Custom": "自訂",
    "SE only": "僅單端 SE", "X-mode Z0": "X 模態 Z0", "Y-mode Z0": "Y 模態 Z0",
    "CM-mode Z0": "共模 Z0（CM）", "Differential Z0": "差模 Z0（DM）", "Common-mode Z0": "共模 Z0（CM）",
    "C-PHY / DIFF Viewer Guide": "C-PHY / DIFF 使用指南", "Start guided tour": "開始互動教學",
    "Guided Tour": "互動教學", "Back": "上一步", "Next": "下一步", "Finish": "完成",
    "OK": "確定", "Cancel": "取消", "Close": "關閉", "Yes": "是", "No": "否",
    "Plot widths frozen": "已鎖定圖表寬度", "Responsive plot sizing restored": "已恢復自動調整圖表寬度",
    "Plot rendering, font, and PNG settings saved": "已儲存圖表設定", "Invalid mapping": "連接埠對應無效",
    "Guided tour": "互動教學", "Could not create the demo workspace.": "無法建立示範工作區。",
    "Example load failed": "範例載入失敗", "Dataset load failed": "資料集載入失敗",
    "No duplicate imports found": "沒有重複匯入的資料集", "Mixed dataset types": "資料集類型不同",
    "Batch editing requires datasets with the same capability and port count.": "批次編輯需要相同的分析類型與連接埠數。",
    "Remove datasets": "移除資料集", "Cannot delete plot": "無法刪除圖表",
    "At least one plot must remain in the workspace.": "工作區至少要保留一張圖表。",
    "Delete plot": "刪除圖表", "Confirm delete plot": "再次確認刪除圖表", "Duplicate plot name": "圖表名稱重複",
    "Clone plot": "複製圖表", "Adding traces… %p%": "正在新增曲線… %p%", "Rendering plot… %p%": "正在繪製圖表… %p%",
    "Add Trace complete": "已新增曲線", "Rendering plot": "正在繪製圖表",
    "Selected trace(s) already exist in active plot": "所選曲線已在目前圖表中", "Delete selected traces": "刪除所選曲線",
    "Delete all traces": "刪除全部曲線", "Confirm delete all traces": "再次確認刪除全部曲線",
    "This will remove every trace from the active plot. Confirm again?": "即將移除目前圖表的全部曲線，確定要繼續嗎？",
    "Missing dataset": "找不到資料集", "Export": "匯出", "The active plot has no traces.": "目前圖表沒有曲線。",
    "Export trace data": "匯出曲線資料", "Save workspace": "儲存工作區", "Load workspace": "載入工作區",
    "Locate dataset": "指定資料集位置", "Workspace error": "工作區錯誤", "Export plot": "匯出圖表",
    "Invalid range": "範圍無效", "Frequency range must contain two different values.": "頻率上下限不可相同。",
    "Y range must contain two different values.": "Y 軸上下限不可相同。",
    "Frequency step must be a positive number.": "頻率間距必須大於零。", "Y step must be a positive number.": "Y 軸間距必須大於零。",
    "Delete all markers": "刪除全部標記", "Deleted all markers": "已刪除全部標記",
    "All markers shown": "已顯示全部標記", "All markers hidden": "已隱藏全部標記",
    "Out of range": "超出範圍",
}


def message(widget, kind, title, body, *args):
    """Keep standard button roles and localize only this dialog, never global Qt strings."""
    box = W.QMessageBox
    if not chinese(widget):
        return getattr(box, kind)(widget, title, body, *args)
    buttons = args[0] if args else (box.Yes | box.No if kind == "question" else box.Ok)
    dialog = box(getattr(box, kind.capitalize()), tr(widget, title), tr(widget, body), buttons, widget)
    dialog.setTextFormat(QtCore.Qt.PlainText)
    if len(args) > 1:
        dialog.setDefaultButton(args[1])
    for role, label in ((box.Ok, "確定"), (box.Cancel, "取消"), (box.Yes, "是"), (box.No, "否")):
        if dialog.button(role):
            dialog.button(role).setText(label)
    result = dialog.exec()
    dialog.deleteLater()
    return result


def chinese(widget):
    while widget is not None:
        if hasattr(widget, "ui_language"):
            return widget.ui_language == ZH
        widget = widget.parentWidget()
    return False


def tr(widget, source):
    return TEXT.get(source, source) if chinese(widget) else source


def options(combo, values):
    """Keep saved English values independent of the displayed language."""
    combo.setProperty("localOptions", True)
    for value in values:
        combo.addItem(value, value)


def translate_controls(root, owner=None):
    """Translate controls only, excluding editable fields, table data and plot graphics."""
    zh = chinese(owner or root)

    def update(obj, key, value, setter):
        original = obj.property(key)
        if original is None:
            if value not in TEXT:
                return
            original = value
            obj.setProperty(key, value)
        setter(TEXT[original] if zh else original)

    for obj in [root, *root.findChildren(W.QWidget)]:
        if obj.window() != root.window() and not isinstance(obj, W.QMenu):
            continue
        if isinstance(obj, (W.QDialog, W.QDockWidget, W.QToolBar)):
            update(obj, "uiTitle", obj.windowTitle(), obj.setWindowTitle)
        if isinstance(obj, W.QGroupBox):
            update(obj, "uiTitle", obj.title(), obj.setTitle)
        if isinstance(obj, W.QTabWidget):
            for i in range(obj.count()):
                update(obj, f"uiTab{i}", obj.tabText(i), lambda t: obj.setTabText(i, t))
        if isinstance(obj, W.QLineEdit):
            update(obj, "uiPlaceholder", obj.placeholderText(), obj.setPlaceholderText)
        if isinstance(obj, W.QLabel) and not obj.property("userLabel"):
            update(obj, "uiText", obj.text(), obj.setText)
        if isinstance(obj, W.QAbstractButton) and not obj.actions() and not obj.property("dynamicLabel"):
            update(obj, "uiText", obj.text(), obj.setText)
            update(obj, "uiTip", obj.toolTip(), obj.setToolTip)
        if isinstance(obj, W.QComboBox) and obj.property("localOptions"):
            with QtCore.QSignalBlocker(obj):
                for i in range(obj.count()):
                    source = obj.itemData(i)
                    obj.setItemText(i, TEXT.get(source, source) if zh else source)
        if isinstance(obj, W.QTableWidget):
            for i in range(obj.columnCount()):
                item = obj.horizontalHeaderItem(i)
                if item:
                    update(obj, f"uiHeader{i}", item.text(), item.setText)
                    update(obj, f"uiHint{i}", item.toolTip(), item.setToolTip)
    for action in root.findChildren(QtGui.QAction):
        parent = action.parent()
        if isinstance(parent, W.QWidget) and parent.window() not in (root.window(), root):
            continue
        if action.property("dynamicLabel"):
            continue
        update(action, "uiAction", action.text(), action.setText)
