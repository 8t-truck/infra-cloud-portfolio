import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
F = "Arial"; HEAD = PatternFill("solid", fgColor="1F2937"); EDIT = PatternFill("solid", fgColor="FFF9DB"); B = Border(bottom=Side("thin", color="E5E7EB"))
def table(ws, row, heads, rows, widths=None, fmt={}, wrap=()):
    for j, h in enumerate(heads, 1):
        c = ws.cell(row, j, h); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = HEAD; c.alignment = Alignment(vertical="center", wrap_text=True)
    for i, r in enumerate(rows, row + 1):
        for j, v in enumerate(r, 1):
            if isinstance(v, str) and v[:1] in "=+-@": v = "'" + v
            c = ws.cell(i, j, v); c.font = Font(name=F); c.border = B; c.alignment = Alignment(vertical="top", wrap_text=j in wrap)
            if j in fmt: c.number_format = fmt[j]
    for j, w in enumerate(widths or [], 1): ws.column_dimensions[L(j)].width = w
    ws.freeze_panes = ws.cell(row + 1, 1); ws.sheet_view.showGridLines = False
    if rows: ws.auto_filter.ref = f"A{row}:{L(len(heads))}{row+len(rows)}"
def title(ws, t, *notes):
    ws["A1"] = t; ws["A1"].font = Font(name=F, bold=True, size=14)
    for i, n in enumerate(notes, 2): ws.cell(i, 1, n).font = Font(name=F, color="555555")
