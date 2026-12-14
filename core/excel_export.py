"""Plan a shared MHz grid and stream the plot data into an Excel workbook."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryFile

import numpy as np

from .network_transform import extract_dataset
from .sparameter_math import DisplayFormat as F, format_trace

UNITS = {
    F.LOG_MAG: "dB", F.LINEAR_MAG: "linear", F.PHASE: "degree",
    F.UNWRAPPED_PHASE: "unwrapped degree", F.GROUP_DELAY_PS: "ps",
    F.GROUP_DELAY_NS: "ns", F.REAL: "real", F.IMAGINARY: "imag",
}
MAX_POINTS = 1_048_575


@dataclass(frozen=True)
class Grid:
    start: float
    stop: float
    step: float
    count: int
    include_stop: bool
    mode: str
    remainder: float = 0

    @classmethod
    def build(cls, start, stop, value, by_points=False, include_stop=True):
        a, b = sorted((Decimal(str(start)), Decimal(str(stop))))
        v = Decimal(str(value))
        if not all(x.is_finite() for x in (a, b, v)) or a < 0 or b <= a:
            raise ValueError("Enter two different non-negative frequencies.")
        if by_points:
            if v != int(v) or not 2 <= v <= MAX_POINTS:
                raise ValueError("Points must be an integer from 2 to 1,048,575.")
            return cls(float(a), float(b), float((b-a)/(v-1)), int(v), True, "Points")
        if v <= 0:
            raise ValueError("Step must be positive.")
        if (b-a) / v >= MAX_POINTS:
            raise ValueError("Excel allows at most 1,048,575 data rows.")
        intervals, last = divmod(b-a, v)
        extra = float(last) if include_stop else 0
        count = int(intervals) + 1 + int(extra > 0)
        if count > MAX_POINTS:
            raise ValueError("Excel allows at most 1,048,575 data rows.")
        return cls(float(a), float(b), float(v), count, include_stop, "Step", extra)

    @property
    def end(self):
        if self.include_stop:
            return self.stop
        return float(Decimal(str(self.start)) + (self.count-1)*Decimal(str(self.step)))

    def axis(self):
        if self.mode == "Points":
            x = np.linspace(self.start, self.stop, self.count)
        else:
            x = self.start + np.arange(self.count) * self.step
            x[-1] = self.end
        if np.any(np.diff(x) <= 0):
            raise ValueError("Step is too small for this frequency range.")
        return x


def original(d):
    f = d.frequency_hz
    delta = np.diff(f) / 1e6
    low, high = (float(delta.min()), float(delta.max())) if delta.size else (None, None)
    step = "N/A" if not delta.size else (low if np.isclose(low, high, rtol=1e-8, atol=1e-12) else "Non-uniform")
    return (d.name, d.file_type, float(f[0])/1e6, float(f[-1])/1e6, step, d.points, low, high)


class Plan:
    def __init__(self, plots, datasets, hidden, include_hidden=False):
        self.include_hidden = include_hidden
        self.groups = {}
        self.datasets = {}
        self.plot_names = []
        for plot in plots:
            used = False
            for t in plot.traces:
                if not include_hidden and (not t.visible or t.id in hidden.get(plot.id, ())):
                    continue
                d = datasets[t.dataset_id]
                self.datasets[d.id] = d
                key = (t.parameter, F(plot.display_format))
                self.groups.setdefault(key, {})[d.id] = d
                used = True
            if used:
                self.plot_names.append(plot.name)
        self.info = [original(d) for d in self.datasets.values()]
        self.count = sum(map(len, self.groups.values()))

    def sheets(self):
        for (param, fmt), group in self.groups.items():
            yield f"{param}({UNITS[fmt]})", param, fmt, group.values()

    def validate(self):
        if not self.count:
            raise ValueError("No curves to export. Add traces or include hidden curves.")
        if any(len(g) > 16383 for g in self.groups.values()):
            raise ValueError("Excel allows at most 16,383 datasets per sheet.")
        if len(self.info) + len(self.groups) + 30 > 1048576:
            raise ValueError("Summary exceeds the Excel row limit.")
        if any(row[6] is not None and row[6] <= 0 for row in self.info):
            raise ValueError("Source frequencies must be strictly increasing.")


def resample(d, parameter, fmt, hz):
    source = d.frequency_hz
    # Snap only floating-point rounding errors at measured samples.
    idx = np.searchsorted(source, hz).clip(0, len(source)-1)
    left = np.maximum(0, idx-1)
    nearest = np.where(abs(hz-source[left]) < abs(hz-source[idx]), source[left], source[idx])
    x = np.where(abs(hz-nearest) <= 4*np.spacing(nearest), nearest, hz)
    mask = (x >= source[0]) & (x <= source[-1])
    result = np.full(hz.shape, np.nan)
    if not mask.any() or (fmt in (F.GROUP_DELAY_PS, F.GROUP_DELAY_NS) and mask.sum() < 3):
        return result
    # np.interp on complex data interpolates real and imaginary components independently.
    values = np.interp(x[mask], source, extract_dataset(d, parameter))
    result[mask] = format_trace(values, hz[mask], fmt)
    return result


def write_excel(path, plan, grid, version):
    from openpyxl import Workbook
    from openpyxl.cell import WriteOnlyCell
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.hyperlink import Hyperlink

    plan.validate()
    mhz = grid.axis()
    hz = mhz * 1e6
    book = Workbook(write_only=True)
    summary = book.create_sheet("Summary")
    summary.freeze_panes = "B2"
    for i, width in enumerate([42, 28, 21, 21, 21, 14, 19, 19, 24, 25, 20, 18, 16, 16, 33], 1):
        summary.column_dimensions[get_column_letter(i)].width = width
    summary.column_dimensions["P"].width = 55

    def heading(ws, labels):
        cells = []
        for label in labels:
            c = WriteOnlyCell(ws, value=label)
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="175664")
            cells.append(c)
        ws.append(cells)

    def literal(value):
        cell = WriteOnlyCell(summary, value=value)
        cell.data_type = "s"
        return cell

    heading(summary, ["Export Information", "Value"])
    for pair in [
        ("Software Version", version), ("Export Date", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Frequency Unit", "MHz"), ("Mode", grid.mode), ("Start (MHz)", grid.start),
        ("Requested Stop (MHz)", grid.stop), ("Actual Stop (MHz)", float(mhz[-1])),
        ("Step (MHz)", grid.step), ("Last interval (MHz)", grid.remainder or (grid.step if grid.count > 1 else None)),
        ("Points", grid.count), ("Include Stop", grid.include_stop), ("Interpolation", "Complex Linear"),
        ("Plots", len(plan.plot_names)), ("Datasets", len(plan.info)), ("Data Sheets", len(plan.groups)),
        ("Exported Traces", plan.count), ("Include Hidden Traces", plan.include_hidden),
        ("Blank cells", "Outside source range or undefined value"),
    ]:
        summary.append(pair)
    summary.append([])
    heading(summary, ["Sheet Name", "Parameter", "Format", "Datasets", "Points"])
    for title, param, fmt, group in plan.sheets():
        link = literal(title)
        link.hyperlink = Hyperlink(ref="A1", location=f"'{title}'!A1", display=title)
        link.style = "Hyperlink"
        summary.append([link, param, fmt.value, len(group), grid.count])
    summary.append([])
    heading(summary, ["Original Dataset", "File Type", "Start (MHz)", "Stop (MHz)", "Step (MHz)", "Points",
                      "Min step (MHz)", "Max step (MHz)", "Source Z0", "Port Mapping", "SE Z0 (Ω)",
                      "X / DM Z0 (Ω)", "Y Z0 (Ω)", "CM Z0 (Ω)", "Coverage", "Source File"])
    for d, row in zip(plan.datasets.values(), plan.info):
        modal = d.modal_reference_z0
        coverage = literal("Full")
        if grid.start < row[2] or grid.end > row[3]:
            coverage = literal("Outside range left blank")
            coverage.fill = PatternFill("solid", fgColor="FFE392")
        summary.append([literal(d.name), *row[1:], d.source_z0_summary, ", ".join(map(str, d.port_mapping)),
                        d.se_reference_z0, modal[0] if modal else None, modal[1] if len(modal)==3 else None,
                        modal[-1] if modal else None, coverage, literal(d.filename)])

    for title, param, fmt, group in plan.sheets():
        ws = book.create_sheet(title)
        ws.freeze_panes = "B2"
        ws.column_dimensions["A"].width = 22
        labels = [f"{title}-{d.name}" for d in group]
        for i, name in enumerate(labels, 2):
            ws.column_dimensions[get_column_letter(i)].width = min(80, max(24, len(name)+4))
        heading(ws, ["Frequency (MHz)", *labels])
        # Limit RAM for large exports by staging one sheet at a time on disk.
        with TemporaryFile() as tmp:
            matrix = np.memmap(tmp, mode="w+", shape=(len(group), len(hz)), dtype=float)
            try:
                for i, d in enumerate(group):
                    matrix[i] = resample(d, param, fmt, hz)
                for j, freq in enumerate(mhz):
                    values = matrix[:, j].tolist()
                    ws.append([float(freq), *(v if np.isfinite(v) else None for v in values)])
            finally:
                del matrix
    path = Path(path)
    with NamedTemporaryFile(dir=path.parent, suffix=".xlsx", delete=False) as stream:
        temp = Path(stream.name)
    try:
        book.save(temp)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
