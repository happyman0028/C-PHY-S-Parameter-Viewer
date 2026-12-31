from __future__ import annotations

from PySide6 import QtCore, QtWidgets
from ui_text import EN, ZH, chinese, options, translate_controls


DEFAULT_PNG_SETTINGS = {
    "theme": "Current GUI",
    "include_markers": True,
    "include_marker_info": True,
    "size_mode": "Current GUI ratio",
    "preset_size": "1600 × 900",
    "width": 1600,
    "height": 900,
    "curve_render_quality": "Auto (Recommended)",
}

CURVE_RENDER_QUALITIES = ("Auto (Recommended)", "High quality", "Performance")
LEGEND_BELOW_ALIGNMENTS = ("Center", "Left", "Right", "Distribute evenly")
UI_SCALE_OPTIONS = (70, 80, 90, 100)
UI_SCALE_KEY = "ui/scale_percent"


def load_ui_scale(settings: QtCore.QSettings) -> int:
    scale = settings.value(UI_SCALE_KEY, 100, int)
    return scale if scale in UI_SCALE_OPTIONS else 100


def load_png_settings(settings: QtCore.QSettings) -> dict:
    result = dict(DEFAULT_PNG_SETTINGS)
    result["theme"] = settings.value("png/theme", result["theme"], str)
    result["include_markers"] = settings.value("png/include_markers", True, bool)
    result["include_marker_info"] = settings.value("png/include_marker_info", True, bool)
    result["size_mode"] = settings.value("png/size_mode", result["size_mode"], str)
    result["preset_size"] = settings.value("png/preset_size", result["preset_size"], str)
    result["width"] = settings.value("png/width", 1600, int)
    result["height"] = settings.value("png/height", 900, int)
    quality = settings.value("png/curve_render_quality", result["curve_render_quality"], str)
    result["curve_render_quality"] = quality if quality in CURVE_RENDER_QUALITIES else "Auto (Recommended)"
    return result


def save_png_settings(settings: QtCore.QSettings, values: dict) -> None:
    for key, value in values.items():
        settings.setValue(f"png/{key}", value)


class PlotSettingsDialog(QtWidgets.QDialog):
    def __init__(
        self, values: dict, font_values: dict | None = None, parent=None, *, ui_scale: int = 100
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Plot Settings — Fonts / Rendering / PNG / Clipboard")
        self.setMinimumWidth(470)
        font_values = font_values or {"legend": 9, "title": 11, "axis": 9, "legend_below_alignment": "Center"}
        self.legend_font = QtWidgets.QSpinBox()
        self.title_font = QtWidgets.QSpinBox()
        self.axis_font = QtWidgets.QSpinBox()
        for spin in (self.legend_font, self.title_font, self.axis_font):
            spin.setRange(6, 48)
            spin.setSuffix(" pt")
        self.legend_font.setValue(int(font_values["legend"]))
        self.title_font.setValue(int(font_values["title"]))
        self.axis_font.setValue(int(font_values["axis"]))
        self.legend_below_alignment = QtWidgets.QComboBox()
        options(self.legend_below_alignment, LEGEND_BELOW_ALIGNMENTS)
        self.legend_below_alignment.setCurrentText(
            font_values.get("legend_below_alignment", "Center")
        )
        self.apply_fonts_to_all = QtWidgets.QCheckBox("Apply fonts and below-Legend alignment to all plots")
        font_form = QtWidgets.QFormLayout()
        font_form.addRow("Legend", self.legend_font)
        font_form.addRow("Title", self.title_font)
        font_form.addRow("Axis", self.axis_font)
        font_form.addRow("Below-Legend alignment", self.legend_below_alignment)
        font_form.addRow(self.apply_fonts_to_all)
        font_group = QtWidgets.QGroupBox("Active Plot Font Size")
        font_group.setLayout(font_form)
        self.curve_render_quality = QtWidgets.QComboBox()
        options(self.curve_render_quality, CURVE_RENDER_QUALITIES)
        self.curve_render_quality.setCurrentText(
            values.get("curve_render_quality", "Auto (Recommended)")
        )
        rendering_form = QtWidgets.QFormLayout()
        self.ui_scale = QtWidgets.QComboBox()
        for scale in UI_SCALE_OPTIONS:
            self.ui_scale.addItem(f"{scale}%", scale)
        self.ui_scale.setCurrentIndex(self.ui_scale.findData(ui_scale))
        general = QtWidgets.QGroupBox("General")
        general_form = QtWidgets.QFormLayout(general)
        self.language = QtWidgets.QComboBox()
        self.language.addItem("English", EN)
        self.language.addItem("繁體中文", ZH)
        self.language.setCurrentIndex(int(chinese(self)))
        general_form.addRow("Language / 語言", self.language)
        general_form.addRow("UI scale", self.ui_scale)
        rendering_form.addRow("Curve rendering quality", self.curve_render_quality)
        rendering_note = QtWidgets.QLabel(
            "Auto smooths idle curves and temporarily favors performance while navigating large plots. "
            "High quality always smooths curves; Performance disables smoothing."
        )
        rendering_note.setWordWrap(True)
        rendering_form.addRow(rendering_note)
        rendering_group = QtWidgets.QGroupBox("On-screen Rendering")
        rendering_group.setLayout(rendering_form)
        self.theme = QtWidgets.QComboBox()
        options(self.theme, ("Current GUI", "Light", "Dark"))
        self.theme.setCurrentText(values["theme"])
        self.include_markers = QtWidgets.QCheckBox("Include marker lines and labels")
        self.include_markers.setChecked(values["include_markers"])
        self.include_marker_info = QtWidgets.QCheckBox("Include marker information panel")
        self.include_marker_info.setChecked(values["include_marker_info"])
        self.size_mode = QtWidgets.QComboBox()
        options(self.size_mode, ("Current GUI ratio", "Preset size", "Custom size"))
        self.size_mode.setCurrentText(values["size_mode"])
        self.preset = QtWidgets.QComboBox()
        self.preset.addItems(("1200 × 675", "1600 × 900", "1920 × 1080", "2560 × 1440"))
        self.preset.setCurrentText(values["preset_size"])
        self.width, self.height = QtWidgets.QSpinBox(), QtWidgets.QSpinBox()
        for spin in (self.width, self.height):
            spin.setRange(320, 7680)
        self.width.setValue(values["width"])
        self.height.setValue(values["height"])
        dimensions = QtWidgets.QHBoxLayout()
        dimensions.addWidget(self.width)
        dimensions.addWidget(QtWidgets.QLabel("×"))
        dimensions.addWidget(self.height)
        form = QtWidgets.QFormLayout()
        form.addRow("Export theme", self.theme)
        form.addRow(self.include_markers)
        form.addRow(self.include_marker_info)
        form.addRow("Output sizing", self.size_mode)
        form.addRow("Preset", self.preset)
        form.addRow("Custom pixels", dimensions)
        note = QtWidgets.QLabel(
            "Export Plot PNG and each plot's Copy button use these shared settings. "
            "Preset/Custom sizes are re-laid out at the target pixels, so text is not stretched."
        )
        note.setWordWrap(True)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(general)
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        panel = QtWidgets.QWidget()
        content = QtWidgets.QVBoxLayout(panel)
        content.setContentsMargins(0, 0, 0, 0)
        content.addWidget(font_group)
        content.addWidget(rendering_group)
        content.addLayout(form)
        content.addWidget(note)
        scroll.setWidget(panel)
        layout.addWidget(scroll)
        layout.addWidget(buttons)
        translate_controls(self)
        self.resize(550, min(820, self.screen().availableGeometry().height()-80))
        self.size_mode.currentTextChanged.connect(self._update_enabled)
        self._update_enabled()

    def _update_enabled(self) -> None:
        self.preset.setEnabled(self.size_mode.currentData() == "Preset size")
        custom = self.size_mode.currentData() == "Custom size"
        self.width.setEnabled(custom)
        self.height.setEnabled(custom)

    def values(self) -> dict:
        return {
            "theme": self.theme.currentData(),
            "include_markers": self.include_markers.isChecked(),
            "include_marker_info": self.include_marker_info.isChecked(),
            "size_mode": self.size_mode.currentData(),
            "preset_size": self.preset.currentText(),
            "width": self.width.value(),
            "height": self.height.value(),
            "curve_render_quality": self.curve_render_quality.currentData(),
        }

    def plot_font_values(self) -> dict:
        return {
            "legend": self.legend_font.value(),
            "title": self.title_font.value(),
            "axis": self.axis_font.value(),
            "legend_below_alignment": self.legend_below_alignment.currentData(),
            "apply_to_all": self.apply_fonts_to_all.isChecked(),
        }


class GuideDialog(QtWidgets.QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("C-PHY / DIFF Viewer Guide")
        self.resize(760, 560)
        tabs = QtWidgets.QTabWidget()
        pages = (
            ("1. C-PHY Rotations", """<h2>C-PHY 1R / 2R / 3R</h2>
            <p><b>1R</b>: X ∝ [1,0,-1], Y ∝ [-1,2,-1]</p>
            <p><b>2R</b>: X ∝ [-1,1,0], Y ∝ [-1,-1,2]</p>
            <p><b>3R</b>: X ∝ [0,-1,1], Y ∝ [2,-1,-1]</p>
            <p>CM ∝ [1,1,1] for every rotation. X/Y/CM bases are power-normalized before reference-impedance renormalization.</p>"""),
            ("2. How to Use", """<h2>Workflow</h2><ol>
            <li>Use <b>Import SNP</b> to select one or more .sNp Touchstone files, including mixed port counts. Import progress appears in the status bar.</li>
            <li>In <b>Datasets</b>, verify or batch-edit port mapping and reference impedance. <b>Highlight duplicate imports</b> marks every repeated full-path + processing-settings group in yellow without selecting or deleting anything; run it again to recalculate, then remove entries manually if desired. S1P/S2P/S3P/S5P and other port counts provide SE; S4P additionally provides DIFF (dm/cm), and S6P additionally provides C-PHY.</li>
            <li>In <b>Add Trace</b>, choose a capability-labeled dataset and trace type, then filter parameters with ordinary text, <code>*</code> wildcards, <code>/</code> OR, or whitespace AND. ALL-DIFF / ALL-C-PHY and same-port-count ALL-SnP · SE groups appear when multiple matching datasets are loaded.</li>
            <li>Click <b>multiple</b> to check datasets or select rows with Ctrl and Shift. Click Filename to reverse natural sorting. Select Visible replaces the selection with the search results. Save As names a group. Update replaces its members and Delete removes only the group. Click OK to apply changes or Cancel to discard them. Pick saved groups directly in Dataset and save your workspace to keep them across sessions.</li>
            <li>Select one or more parameters and add them to the active plot. Use <b>Add Plot</b> for another independent graph. Every Plot keeps a readable minimum card height; multiple plots extend the page vertically and use the main scrollbar instead of compressing their graphs. In <b>Plot / Traces</b>, each plot row provides <b>Go</b>, <b>Clone</b>, and <b>×</b>: Go activates and scrolls to it, Clone copies the complete plot after one confirmation, and × deletes it after two confirmations.</li>
            <li>Set display format, X/Y limits and steps. Apply accepts either endpoint order; Autoscale preserves the typed fields and ignores manual steps.</li>
            <li>Add markers, move or enter their GHz position, and hide/show/delete marker lines or the Marker Info panel. Legend can be shown, hidden and dragged within the graph.</li>
            <li>Use <b>Plot / Traces</b> to search, sort, select visible rows, and batch-edit visibility, color, line style or deletion. Delete All Traces requires two confirmations.</li>
            <li>Use <b>Save Workspace</b> / <b>Load Workspace</b> to preserve datasets, mapping, impedance, plots, traces and markers.</li>
            <li>Use <b>Plot Settings</b> for font sizes, rendering quality and persistent PNG/Clipboard options. Export the active plot as PNG, export traces as CSV, or use its <b>Copy</b> button to copy the configured image.</li>
            </ol>
            <h2>Export Excel</h2><p>Combine all plots into one workbook. Visible traces are included by default. Select Include hidden traces to include curves hidden in the legend or trace table. Each parameter and display format gets its own sheet, with one column per dataset. Summary lists original sweeps, mapping, impedances and links.</p>
            <p>Choose a shared frequency range in MHz or use Common Range (intersection) or Full Range (union limits). Points uses equal intervals including both ends. Step adds a shorter final interval if needed unless Include Stop is unchecked. Complex Linear interpolates real and imaginary components before formatting. Outside coverage cells are blank. Group delay needs three covered output points.</p>
            <h2>Main Toolbar</h2><p>The right-side order is <b>✓ UnLock / closed-lock Lock → Plot Settings → Export Plot PNG → Export Excel → Export Trace CSV → Light/Dark Mode → Guide</b>. The state icons are custom theme-aware drawings rather than system emoji.</p>
            <h2>Plot Mouse Controls</h2><ul>
            <li><b>Hold Ctrl + move:</b> preview an unselected curve in blue/cyan; an already-selected curve changes to red as a removal preview.</li>
            <li><b>Ctrl + left-click:</b> add an unselected curve or remove an already-selected curve. Repeat to select multiple curves.</li>
            <li><b>Shift + left-drag:</b> pan the plot.</li>
            <li><b>Mouse wheel:</b> zoom only the selected plot (the card with the teal border). Over an unselected plot or outside the graph, the wheel scrolls the main plot list instead.</li>
            <li><b>Lock / UnLock:</b> the theme-aware check/lock control in the main toolbar keeps each graph and its plot-action toolbar at the current width while the main window is resized. Expanding Marker Info does not move Apply, Autoscale, + Marker, Legend, or Copy. Horizontal scrolling appears when needed.</li>
            <li><b>Marker information:</b> adding a Marker leaves its information panel collapsed by default. Use ▼ Marker Info beside the plot toolbar controls to open it and ▲ in the panel header to hide it. The panel expands outward to the right without squeezing the graph, and the main horizontal scrollbar exposes the added area. The boundary remains draggable while expanded.</li>
            <li><b>Legend R/A mode:</b> click <b>R</b> inside the Legend to enter Report mode and edit concise labels for currently visible traces. Hidden traces are omitted. The editor shows a read-only sample of each trace's current color and Solid/Dash/Dot style; change styles only in Plot / Traces. The button changes to <b>A</b>; click it to return to the full Analysis Legend. Ctrl selections and Highlight state are retained, while Report text stays in the normal theme color.</li>
            <li><b>Legend position:</b> moving the Legend below Frequency is temporarily disabled while that interaction is redesigned; the floating ↓ control and bottom controls are hidden. Existing saved below-Legend layouts can still be displayed.</li>
            <li><b>Report visibility:</b> a curve hidden through either Legend remains hidden when switching modes and is omitted from both the Report Legend and the Report Legend editor. Report Legend entries are presentation-only and cannot hide curves. Return to Analysis mode to restore or hide a curve.</li>
            <li><b>Below-Legend layout:</b> Plot Settings controls its shared Legend font and Center (default), Left, Right, or Distribute evenly alignment. These settings can be applied to the active plot or every plot.</li>
            <li><b>Right-click:</b> open Plot Options, Find Selected Trace(s), and Clear Selected Traces.</li>
            <li><b>Find Selected Trace(s):</b> open Plot / Traces, persistently highlight every selected row, and pin highlighted rows above the normal sort order.</li>
            <li><b>Clear Selected Traces:</b> clear curve, Legend, Marker, and table highlights.</li>
            <li><b>FIT:</b> restore the latest Apply/Autoscale view after zooming or panning.</li>
            </ul><p>Adding a marker does not open the information panel automatically. Use ▼ Marker Info above the capture area to open it; this control is not included in copied/exported plot pixels. Curves hidden through the Analysis Legend are omitted from Marker readings. Marker names use full Dataset/Parameter text in Analysis and the edited Report Legend text in Report mode. Ordinary left/right clicks do not select or clear curves. Ctrl selections and Find highlights survive display-property changes, newly imported files, mapping/impedance edits, and newly added traces until explicitly cleared or deleted.</p>
            <p>In Plot / Traces, <b>Select Visible</b> selects the currently filtered rows. <b>Delete All Traces</b> requires two confirmations before removing every trace from the active plot.</p>
            <p>Click a plot to select it before wheel-zooming. Marker controls continue to work independently.</p>
            <h2>Curve Rendering Quality</h2><ul>
            <li><b>Auto (Recommended):</b> smooth idle curves; large plots temporarily favor performance during navigation.</li>
            <li><b>High quality:</b> always use smooth antialiased curves.</li>
            <li><b>Performance:</b> disable smoothing and favor navigation speed.</li>
            </ul><p>PNG and Copy output always use high-quality curve rendering. R/A and ↓/↑ controls are omitted from output, and a small theme-colored margin is reserved at the right edge.</p>"""),
            ("3. Details", """<h2>Conventions</h2><p>S<sub>ij</sub> is response/output i due to stimulus/input j.</p><p>S4P DIFF nominal: Zdiff=2×SE, Zcommon=SE÷2. S6P C-PHY nominal: X=2×SE, Y=1.5×SE, CM=SE÷3.</p><p>The normalized DIFF/C-PHY transforms already imply these nominal modal references, so nominal results use the direct expanded equations without a second renormalization. Custom values apply an explicit post-transform target Z0.</p><p>SE traces are taken after port mapping and Common SE Z0 normalization. DIFF and C-PHY matrices are calculated lazily only when a corresponding trace is first used.</p>"""),
            ("4. Revision History", """<h2>v1.1</h2><ul><li>Unified Import SNP workflow for arbitrary Touchstone port counts; SE is always available, S4P adds DIFF (dm/cm), and S6P adds C-PHY</li><li>Duplicate-import finder highlights repeated full-path + processing-settings groups without selecting or deleting data</li><li>Readable fixed minimum plot-card height with vertical scrolling instead of compressing multiple plots</li><li>Report/Analysis Legend editing, visibility synchronization, theme-aware Highlight retention, and cleaner capture/export controls</li><li>Marker Information expands outward, starts collapsed, follows Legend visibility/report names, and keeps frozen plot controls fixed</li><li>Clear Lock/UnLock state icons, streamlined toolbar and per-plot controls, Clone-prefixed plot names, and safer confirmations</li><li>Large-dataset responsiveness, lazy modal transforms, rendering-quality choices, and active-plot-only wheel zoom</li></ul><h2>v1.0</h2><ul><li>Initial C-PHY/DIFF/SE viewer and analyzer release</li><li>Configurable port mapping and power-wave reference impedance</li><li>Multiple plots, ranges/steps, Autoscale, FIT, Legend, Markers, Copy, PNG/CSV export, workspace save/load, and Light/Dark themes</li><li>Ctrl curve selection with synchronized Legend, Marker, and Trace-table highlighting</li></ul>"""),
        )
        if chinese(self):
            pages = (
                ("1. C-PHY 旋轉模式", """<h2>C-PHY 1R / 2R / 3R</h2>
                <p>向量依 A、B、C 排列。預設第 1 端為埠 1/2/3，第 2 端為埠 4/5/6。</p>
                <p>1R　X ∝ [1,0,-1]　Y ∝ [-1,2,-1]</p>
                <p>2R　X ∝ [-1,1,0]　Y ∝ [-1,-1,2]</p>
                <p>3R　X ∝ [0,-1,1]　Y ∝ [2,-1,-1]</p>
                <p>CM ∝ [1,1,1]。X、Y、CM 功率波向量分別除以 √2、√6、√3，兩端使用相同基底。Sxy21_1R 表示第 1 端輸入 Y，第 2 端輸出 X。比對相位前請確認極性。</p>"""),
                ("2. 使用方式", """<h2>開始分析</h2>
                <ol><li>按「匯入 SNP」選取檔案。所有埠數皆可用 SE，S4P 可選 DIFF，S6P 可選 C-PHY。</li>
                <li>在「資料集」編輯連接埠與阻抗。重複匯入可標示，不會自動刪除。</li>
                <li>「新增曲線」按「多選」後可勾選資料集，或用 Ctrl 切換、Shift 選取範圍。按「檔名」切換自然排序。搜尋支援 * 萬用字元、/ 聯集及空格交集。「選取可見項目」會以搜尋結果取代目前選取。</li>
                <li>按「另存群組」命名，按「確定」後即可在資料集下拉選單使用。可更新成員、重新命名或刪除群組。刪除群組會保留原始資料集。取消會放棄本次群組變更。儲存工作區可保留群組供下次使用。</li>
                <li>在「圖表／曲線」批次調整顯示、顏色或線型。按「前往」跳到圖表，複製圖表會保留標記與設定。</li>
                <li>「圖表設定」可切換語言、介面比例、繪製品質、字體和 PNG 選項。按確定立即套用。</li>
                <li>「複製到剪貼簿」及匯出 PNG 共用設定。Export Excel 整合所有圖表，預設略過隱藏曲線，範圍外留白。CSV 保留目前圖表的原始頻率。工作區記錄檔案位置，請保留原始檔。</li></ol>"""),
                ("3. 操作細節", """<h2>圖表與滑鼠</h2>
                <p>在目前圖表內滾輪縮放，Shift＋左鍵拖曳平移，FIT 回到互動前的範圍。自動縮放會保留手動輸入，暫時忽略間距。「鎖定」固定圖表寬度。</p>
                <p>按住 Ctrl 移動可預覽曲線，Ctrl＋左鍵選取或取消多條曲線。右鍵可定位所選曲線或清除高亮。</p>
                <p>拖曳圖例可移動。分析模式點線段可隱藏或還原曲線。R 編輯報告圖例，A 回分析模式。報告模式只列可見曲線。</p>
                <p>新增標記後展開「標記資訊」，可拖曳標記或輸入 GHz，讀值取最近的原始頻率點。隱藏曲線不列讀值。</p>
                <h2>阻抗</h2><p>每個實體埠只可用一次。C-PHY 的 X、Y、CM 標稱阻抗分別為 SE 的 2 倍、1.5 倍及 1/3。DIFF 的 DM、CM 分別為 2 倍和 1/2。P+、P− 順序決定差模極性。</p>"""),
                ("4. 版本紀錄", """<h2>目前版本</h2><p>繁體中文與英文切換，介面縮放即時套用。</p>
                <h3>v1.6</h3><p>新增繁體中文介面、即時縮放及可隨工作區儲存的資料集群組。多選支援檔名自然排序與搜尋。</p><h3>v1.5</h3><p>Excel 支援跨圖匯出、Summary、頻率預覽及複數線性插值。</p>
                <h3>v1.4</h3><p>改善虛線與點線辨識度，保留圖表清單捲動位置。</p>
                <h3>v1.3</h3><p>互動教學、多選資料集、圖例捲動與複製功能。</p>
                <h3>v1.2</h3><p>介面縮放、報告圖例尺寸及應用程式圖示。</p>
                <h3>v1.1</h3><p>匯入多種 SNP、重複資料標示、報告圖例、標記與效能改善。</p>
                <h3>v1.0</h3><p>支援 C-PHY、DIFF、SE、多圖比較、工作區與深淺色模式。</p>"""),
            )
        for title, html in pages:
            if title == "4. Revision History":
                html = (
                    "<p>Choose English or 繁體中文 and adjust UI scale in Plot Settings. Click OK to apply immediately.</p>"
                    "<h2>v1.6</h2><ul>"
                    "<li>English and Traditional Chinese interface, live scaling, saved dataset groups, natural filename sorting and wildcard search.</li></ul><h2>v1.5</h2><ul>"
                    "<li>Export Excel combines all plots in one workbook, with a linked Summary and one sheet per parameter and display format.</li>"
                    "<li>Preview dataset coverage and set a common MHz grid by Step or Points. Complex linear interpolation runs before display conversion.</li>"
                    "<li>Improved contrast for tables and controls in both themes.</li></ul>"
                    "<p>新增 Excel 匯出，將所有圖表依參數與顯示格式分頁。Summary 可查閱原始掃頻、埠位對應與參考阻抗。"
                    "可預覽頻率涵蓋範圍，依間距或點數設定 MHz 頻率軸，先進行複數線性插值再換算顯示值。改善深淺色表格與控制項的對比。</p>"
                    "<h2>v1.4</h2><ul>"
                    "<li>Longer Dash segments and wider Dot spacing in plots, Legends, and image exports</li>"
                    "<li>Plot selection preserves the left Plots list scroll position</li></ul>"
                    "<h2>v1.3</h2><ul>"
                    "<li>Interactive guided tour with bundled S2P, S4P, and S6P examples</li>"
                    "<li>Ctrl/Shift dataset multi-select and compact dataset frequency column</li>"
                    "<li>Trace table keeps its scroll position after edits</li>"
                    "<li>Scrollable plot Legend with hidden scrollbar in exports</li>"
                    "<li>Copy label on plot toolbars</li></ul>"
                    "<h2>v1.2</h2><ul>"
                    "<li>Application-wide UI scale and a restart prompt after saving a new scale</li>"
                    "<li>Report Legend fits shorter labels after switching modes</li>"
                    "<li>Custom Windows application icon</li></ul>"
                    + html
                )
            browser = QtWidgets.QTextBrowser()
            browser.setHtml(html)
            tabs.addTab(browser, title)
        close = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Close)
        self.start_tour_button = close.addButton("Start guided tour", QtWidgets.QDialogButtonBox.ActionRole)
        self.start_tour_button.clicked.connect(self.accept)
        close.rejected.connect(self.reject)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(tabs)
        layout.addWidget(close)
        translate_controls(self)
