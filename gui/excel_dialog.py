from pathlib import Path

from PySide6 import QtCore, QtGui, QtWidgets as W

from core.excel_export import Grid, Plan, write_excel


def excel_style(theme):
    if theme == "Light":
        base, alternate, text, grid = "#ffffff", "#edf3f8", "#202830", "#cbd5df"
        edge, accent, muted, disabled = "#627488", "#00746e", "#e4eaf0", "#485b6d"
    else:
        base, alternate, text, grid = "#10161d", "#1b2733", "#e3ebf3", "#354554"
        edge, accent, muted, disabled = "#a9bdce", "#45ddd0", "#263341", "#bacbd9"
    return f"""
        QTableWidget {{
            background-color: {base}; alternate-background-color: {alternate};
            color: {text}; gridline-color: {grid};
            selection-background-color: #106970; selection-color: white;
        }}
        QTableWidget::item:selected {{ background-color: #106970; color: white; }}
        QLineEdit:disabled {{ background-color: {muted}; color: {disabled}; }}
        QCheckBox:disabled, QPushButton:disabled {{ color: {disabled}; }}
        QCheckBox, QRadioButton {{ spacing: 7px; }}
        QCheckBox::indicator, QRadioButton::indicator {{
            width: 14px; height: 14px; border: 1px solid {edge};
            background-color: {base}; border-radius: 3px;
        }}
        QRadioButton::indicator {{ border-radius: 8px; }}
        QCheckBox::indicator:checked {{ background-color: #00746e; border-color: {accent}; }}
        QCheckBox::indicator:checked:disabled {{ background-color: #566c7c; border-color: {edge}; }}
        QRadioButton::indicator:checked {{
            border-color: {accent};
            background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5,
                stop:0 {accent}, stop:0.58 {accent}, stop:0.72 {base}, stop:1 {base});
        }}
    """


class ExportCheckBox(W.QCheckBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.isChecked():
            return
        # Styling the indicator replaces Qt's native check mark.
        option = W.QStyleOptionButton()
        self.initStyleOption(option)
        rect = self.style().subElementRect(W.QStyle.SE_CheckBoxIndicator, option, self)
        with QtGui.QPainter(self) as painter:
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            painter.translate(rect.topLeft())
            painter.scale(rect.width() / 16, rect.height() / 16)
            painter.setPen(QtGui.QPen(QtCore.Qt.white, 2, QtCore.Qt.SolidLine, QtCore.Qt.RoundCap))
            painter.drawPolyline([QtCore.QPoint(3, 8), QtCore.QPoint(7, 12), QtCore.QPoint(13, 4)])


def table(headers):
    widget = W.QTableWidget(0, len(headers))
    widget.setHorizontalHeaderLabels(headers)
    widget.setEditTriggers(W.QAbstractItemView.NoEditTriggers)
    widget.verticalHeader().hide()
    widget.horizontalHeader().setSectionResizeMode(W.QHeaderView.ResizeToContents)
    widget.horizontalHeader().setSectionResizeMode(0, W.QHeaderView.Stretch)
    widget.setAlternatingRowColors(True)
    widget.setMinimumHeight(105)
    return widget


def populate(widget, rows):
    widget.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            text = f"{value:.12g}" if isinstance(value, float) else str(value)
            item = W.QTableWidgetItem(text)
            item.setToolTip(text)
            widget.setItem(r, c, item)


class ExcelDialog(W.QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.setStyleSheet(excel_style(getattr(window, "theme", "Dark")))
        self.setWindowTitle("Export Excel")
        self.resize(790, 590)
        self.settings = window.settings
        self.sources = (window.plots, window.datasets,
                        {k: w.legend_hidden_trace_ids for k, w in window.plot_widgets.items()})
        layout = W.QVBoxLayout(self)
        self.overview = W.QLabel()
        layout.addWidget(self.overview)
        self.hidden = ExportCheckBox("Include hidden traces")
        layout.addWidget(self.hidden)
        self.ranges = W.QLabel()
        self.ranges.setWordWrap(True)
        layout.addWidget(self.ranges)
        row = W.QHBoxLayout()
        layout.addLayout(row)
        self.common = W.QPushButton("Use Common Range")
        self.full = W.QPushButton("Use Full Range")
        self.expand = W.QPushButton("▶ Dataset Details")
        self.expand.setCheckable(True)
        for button in (self.common, self.full, self.expand):
            row.addWidget(button)
        self.details = table(["Dataset", "Type", "Start (MHz)", "Stop (MHz)", "Step (MHz)", "Points"])
        self.details.hide()
        layout.addWidget(self.details)
        self.expand.toggled.connect(self.details.setVisible)
        self.expand.toggled.connect(lambda on: self.expand.setText(("▼" if on else "▶")+" Dataset Details"))
        self.common.clicked.connect(lambda: self.use_range(self.common_range))
        self.full.clicked.connect(lambda: self.use_range(self.full_range))

        box = W.QGroupBox("Frequency Settings  ·  Complex Linear")
        layout.addWidget(box)
        fields = W.QGridLayout(box)
        self.step_mode = W.QRadioButton("Step (MHz)")
        self.point_mode = W.QRadioButton("Points")
        self.step_mode.setChecked(True)
        self.inputs = {}
        for i, (key, label) in enumerate([
            ("start", W.QLabel("Start (MHz)")), ("stop", W.QLabel("Stop (MHz)")),
            ("step", self.step_mode), ("points", self.point_mode)
        ]):
            edit = W.QLineEdit()
            edit.setMaxLength(24)
            pattern = r"\d+" if key == "points" else r"\d*\.?\d*"
            edit.setValidator(QtGui.QRegularExpressionValidator(QtCore.QRegularExpression(pattern), edit))
            self.inputs[key] = edit
            fields.addWidget(label, i//2, 2*(i%2))
            fields.addWidget(edit, i//2, 2*(i%2)+1)
        self.include = ExportCheckBox("Include Stop Frequency")
        self.include.setChecked(True)
        fields.addWidget(self.include, 2, 0, 1, 2)
        self.total = W.QLabel()
        fields.addWidget(self.total, 2, 2, 1, 2)
        layout.addWidget(W.QLabel("Sheet Preview"))
        self.preview = table(["Sheet Name", "Datasets", "Points"])
        layout.addWidget(self.preview)
        self.note = W.QLabel()
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        buttons = W.QDialogButtonBox(W.QDialogButtonBox.Cancel)
        self.export = buttons.addButton("Export", W.QDialogButtonBox.AcceptRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.rebuild()
        for key, edit in self.inputs.items():
            edit.setText(self.settings.value("excel/"+key, edit.text(), str))
        self.point_mode.setChecked(self.settings.value("excel/by_points", False, bool))
        for edit in self.inputs.values():
            edit.textEdited.connect(self.refresh)
        self.hidden.toggled.connect(self.rebuild)
        self.point_mode.toggled.connect(self.refresh)
        self.include.clicked.connect(self.refresh)
        self.refresh()
        self.export.setDefault(True)

    def rebuild(self):
        self.plan = p = Plan(*self.sources, self.hidden.isChecked())
        self.overview.setText(f"<b>Export Overview</b>　 {len(p.plot_names)} plots　 {len(p.info)} datasets　 "
                              f"{p.count} unique traces　 {len(p.groups)} sheets + Summary")
        populate(self.details, [r[:6] for r in p.info])
        populate(self.preview, [(title, len(group), "") for title, _, _, group in p.sheets()])
        self.full.setEnabled(bool(p.info))
        self.common.setEnabled(False)
        self.ranges.setText("No visible curves.")
        if p.info:
            starts, stops = [r[2] for r in p.info], [r[3] for r in p.info]
            self.full_range = min(starts), max(stops)
            self.common_range = max(starts), min(stops)
            common = max(starts) < min(stops)
            self.common.setEnabled(common)
            a, b = self.common_range
            low, high = self.full_range
            steps = [x for r in p.info for x in r[6:] if x is not None]
            limits = f"{min(steps):.10g} – {max(steps):.10g}" if steps else "N/A"
            shared = f"{a:.10g} – {b:.10g}" if common else "No shared interval"
            self.ranges.setText(f"Original frequencies (MHz)\nStart   {low:.10g} – {a:.10g}     "
                                f"Stop   {b:.10g} – {high:.10g}     Step   {limits}\n"
                                f"Common Range   {shared}     Full Range   {low:.10g} – {high:.10g}")
            if not self.inputs["start"].text():
                self.inputs["start"].setText(str(a if common else low))
                self.inputs["stop"].setText(str(b if common else high))
                # Match the preview precision so a nominal 29.75 MHz step does
                # not become 29.749999999998 and add a spurious final point.
                self.inputs["step"].setText(f"{min(steps):.12g}" if steps else "1")
        self.refresh()

    def use_range(self, pair):
        for key, value in zip(("start", "stop"), pair):
            self.inputs[key].setText(str(value))
        self.refresh()

    def refresh(self):
        points = self.point_mode.isChecked()
        self.include.setEnabled(not points)
        if points:
            self.include.setChecked(True)
        fields = self.inputs
        fields["step"].setEnabled(not points)
        fields["points"].setEnabled(points)
        derived = fields["step" if points else "points"]
        self.export.setEnabled(False)
        self.grid = None
        self.total.clear()
        derived.clear()
        for i in range(self.preview.rowCount()):
            self.preview.item(i, 2).setText("")
        try:
            self.plan.validate()
            args = [fields[key].text() for key in ("start", "stop", "points" if points else "step")]
            if any(x in ("", ".") for x in args):
                raise ValueError("Enter a start, stop and step or point count.")
            grid = Grid.build(*args, points, self.include.isChecked())
        except (ValueError, ArithmeticError) as error:
            self.note.setText(str(error))
            return
        self.grid = grid
        derived.setText(f"{grid.step:.12g}" if points else str(grid.count))
        self.total.setText(f"Total Points   {grid.count:,}")
        for i in range(self.preview.rowCount()):
            self.preview.item(i, 2).setText(f"{grid.count:,}")
        outside = sum(grid.start < r[2] or grid.end > r[3] for r in self.plan.info)
        lines = [f"⚠ {outside} dataset(s) outside coverage. Unmeasured cells will be blank."
                 if outside else "✓ All datasets cover the output range."]
        if grid.remainder:
            lines.append(f"⚠ Last interval is {grid.remainder:.12g} MHz.")
        if float(args[0]) > float(args[1]):
            lines.append("Start and Stop will be swapped for ascending output.")
        if grid.end < grid.stop:
            lines.append(f"Actual stop is {grid.end:.12g} MHz.")
        if any("Group Delay" in fmt.value for _, fmt in self.plan.groups):
            lines.append("Group delay requires at least three in-range output points per dataset.")
        self.note.setText("\n".join(lines))
        self.export.setEnabled(True)

    def remember(self):
        for key, edit in self.inputs.items():
            self.settings.setValue("excel/"+key, edit.text())
        self.settings.setValue("excel/by_points", self.point_mode.isChecked())


class Writer(QtCore.QThread):
    def __init__(self, path, dialog, version):
        super().__init__(dialog)
        self.args = path, dialog.plan, dialog.grid, version
        self.error = None

    def run(self):
        try:
            write_excel(*self.args)
        except Exception as exc:
            self.error = str(exc) or type(exc).__name__


def export_excel(window):
    dialog = ExcelDialog(window)
    try:
        if not dialog.exec() or not dialog.grid:
            return
        path, _ = W.QFileDialog.getSaveFileName(window, "Export Excel", "Export.xlsx", "Excel (*.xlsx)")
        if not path:
            return
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"
        dialog.remember()
        progress = W.QProgressDialog("Writing Excel workbook…", "", 0, 0, window)
        progress.setCancelButton(None)
        progress.setWindowTitle("Export Excel")
        progress.setWindowModality(QtCore.Qt.ApplicationModal)
        progress.setWindowFlag(QtCore.Qt.WindowCloseButtonHint, False)
        worker = Writer(path, dialog, window.windowTitle().split()[-1])
        worker.finished.connect(progress.accept)
        worker.start()
        progress.exec()
        worker.wait()
        progress.deleteLater()
        if worker.error:
            W.QMessageBox.critical(window, "Excel export failed", worker.error)
        else:
            window.status.showMessage(f"Exported {Path(path).name}", 5000)
    finally:
        dialog.deleteLater()
