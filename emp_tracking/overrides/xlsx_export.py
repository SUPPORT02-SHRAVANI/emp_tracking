# ---------------------------------------------------------------------------------------------
# Formatted Excel exports. Created 2026-12-14.
# User: "can you format the export excel properly it is just text".
#
# Frappe's Export (list / Report view menu > Export, and the Export of query / script reports)
# writes the values with almost no formatting, so the file opens as a plain grid of text.
# These two wrappers (hooks.py override_whitelisted_methods) run Frappe's own export unchanged
# (same permissions, filters, columns, access log), then, only when the result is an .xlsx sent
# to the browser, reformat that file with openpyxl:
#   - header row: bold white text on dark blue, centred, wrapped, taller row;
#   - thin borders on every cell, light banded rows (as conditional formats, for speed);
#   - header frozen (and the first column, e.g. "Sr" / ID), filter arrows on the header;
#   - column widths from the longest value (capped), long text wrapped;
#   - dates / datetimes / numbers keep or get a real Excel number format;
#   - the filters block a report may put on top is kept, in bold labels.
# CSV exports, background (emailed) exports and anything that fails to format go out exactly as
# Frappe made them: the formatting never blocks a download.
#
# Change log
#   2026-12-14  Created (Frappe's Export of lists / reports).
#   2026-12-14  Same formatting for the app's own dashboard downloads (user sent an OverHead
#               sites_dashboard .xlsx with "see no change in excel format"): format_xlsx_safe(),
#               called by ftth/dashboards.export_board and workforce_dashboard.export_excel; bold
#               Total row, larger title line.
# ---------------------------------------------------------------------------------------------

import datetime
from io import BytesIO

import frappe
from frappe.desk import query_report as core_query_report
from frappe.desk import reportview as core_reportview

# Above this many cells the file is sent as Frappe made it: formatting 315,000 cells (28,667
# complaints x 11 columns) took ~18 s on the bench server (2026-12-14), and the download must not
# run into the web request timeout.
MAX_CELLS = 600_000
MAX_WIDTH = 50  # Excel units; longer values wrap instead
MIN_WIDTH = 8

HEADER_FILL = "1F4E78"  # dark blue
HEADER_FONT = "FFFFFF"
BAND_FILL = "F2F6FA"  # every other data row
BORDER_COLOUR = "BFBFBF"


# Date: 2026-12-14
@frappe.whitelist()
def export_query():
	"""List / Report view export: Frappe's own export, then the .xlsx is formatted."""
	out = core_reportview.export_query()
	format_response_xlsx()
	return out


# Date: 2026-12-14
@frappe.whitelist()
def export_query_report():
	"""Query / script report export: Frappe's own export, then the .xlsx is formatted."""
	out = core_query_report.export_query()
	format_response_xlsx()
	return out


def format_response_xlsx():
	"""Reformat frappe.response's file in place if it is an .xlsx download; else do nothing."""
	resp = frappe.response
	if resp.get("type") != "binary" or not str(resp.get("filename") or "").lower().endswith(".xlsx"):
		return
	try:
		resp["filecontent"] = format_xlsx(resp["filecontent"])
	except Exception:
		# Frappe's plain file is still a correct export: send it and note why it was not formatted
		frappe.log_error(title="Excel export formatting failed", message=frappe.get_traceback())


# Date: 2026-12-14
def format_xlsx_safe(content: bytes, total_sheets=()) -> bytes:
	"""For the app's own Excel downloads (OverHead Sites / Billing dashboards, Workforce dashboard)
	that do not go through Frappe's Export: the formatted file, or the file unchanged if it fails."""
	try:
		return format_xlsx(content, total_sheets)
	except Exception:
		frappe.log_error(title="Excel export formatting failed", message=frappe.get_traceback())
		return content


def format_xlsx(content: bytes, total_sheets=()) -> bytes:
	"""total_sheets: names of sheets whose last row is a Total row (made bold)."""
	from openpyxl import load_workbook
	from openpyxl.formatting.rule import FormulaRule
	from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
	from openpyxl.utils import get_column_letter

	wb = load_workbook(BytesIO(content))
	thin = Side(style="thin", color=BORDER_COLOUR)
	border = Border(left=thin, right=thin, top=thin, bottom=thin)
	header_fill = PatternFill("solid", fgColor=HEADER_FILL)
	# conditional formats take a solid fill colour from bgColor, not fgColor
	band_fill = PatternFill("solid", fgColor=BAND_FILL, bgColor=BAND_FILL)

	for ws in wb.worksheets:
		max_row, max_col = ws.max_row, ws.max_column
		if max_row < 1 or max_col < 1 or max_row * max_col > MAX_CELLS:
			continue

		header = find_header_row(ws)

		# filters block above the header (report export with "Include filters", or a dashboard's
		# title / Filters / Generated lines): bold labels; a lone title on row 1 a bit larger
		for r in range(1, header):
			label = ws.cell(r, 1)
			if label.value not in (None, ""):
				lone = r == 1 and ws.cell(1, 2).value in (None, "")
				label.font = Font(bold=True, size=13 if lone else 11)

		widths = [0] * (max_col + 1)
		for c in range(1, max_col + 1):
			cell = ws.cell(header, c)
			cell.font = Font(bold=True, color=HEADER_FONT)
			cell.fill = header_fill
			cell.border = border
			cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
			# a header wraps onto two lines, so it only needs half its length (min one word)
			text = str(cell.value or "")
			widths[c] = max(len(text) / 2, max((len(w) for w in text.split()), default=0)) + 2
		ws.row_dimensions[header].height = 32

		# Per-cell styling of a 28,000-row export took over a minute (tested 2026-12-14), so the
		# borders and banded rows are two conditional-format rules on the data range instead, and
		# only cells that need it (dates on 'General', long or multi-line text) are touched.
		if max_row > header:
			data_ref = f"A{header + 1}:{get_column_letter(max_col)}{max_row}"
			ws.conditional_formatting.add(data_ref, FormulaRule(formula=["TRUE"], border=border))
			ws.conditional_formatting.add(
				data_ref, FormulaRule(formula=[f"MOD(ROW()-{header},2)=0"], fill=band_fill)
			)

		for row in ws.iter_rows(min_row=header + 1, max_row=max_row, max_col=max_col):
			for cell in row:
				value = cell.value
				if value is None:
					continue
				if not isinstance(value, (str, int)):
					set_number_format(cell)
				length = value_length(value)
				c = cell.column
				if length + 2 > widths[c]:
					widths[c] = min(length, MAX_WIDTH) + 2
				if isinstance(value, str) and (length > MAX_WIDTH or "\n" in value):
					cell.alignment = Alignment(vertical="top", wrap_text=True)

		if ws.title in total_sheets and max_row > header + 1:
			for c in range(1, max_col + 1):
				ws.cell(max_row, c).font = Font(bold=True)

		for c in range(1, max_col + 1):
			ws.column_dimensions[get_column_letter(c)].width = max(MIN_WIDTH, min(widths[c], MAX_WIDTH + 2))

		# freeze the header (and the first column when there is more than one), filter arrows
		ws.freeze_panes = ws.cell(header + 1, 2 if max_col > 1 else 1)
		if max_row > header:
			ws.auto_filter.ref = f"A{header}:{get_column_letter(max_col)}{max_row}"
		ws.sheet_view.zoomScale = 100

	buf = BytesIO()
	wb.save(buf)
	return buf.getvalue()


def find_header_row(ws) -> int:
	"""Row 1, unless the sheet starts with a filters block followed by an empty row
	(Frappe's report export with "Include filters": [filter name, value] rows, then a blank row):
	then the row after that empty row. A blank row inside the data itself is not mistaken for it,
	because every row above it must use only the first two columns."""
	cols = ws.max_column

	def blank(r, start=1):
		return all(ws.cell(r, c).value in (None, "") for c in range(start, cols + 1))

	for r in range(1, min(ws.max_row, 50) + 1):
		if blank(r):
			if 1 < r < ws.max_row and cols > 2 and all(blank(x, 3) for x in range(1, r)):
				return r + 1
			return 1
	return 1


def set_number_format(cell):
	"""Give dates / numbers a readable Excel format if Frappe left them on 'General'."""
	if cell.number_format not in ("General", None):
		return
	value = cell.value
	if isinstance(value, datetime.datetime):
		cell.number_format = "dd-mm-yyyy hh:mm" if (value.hour or value.minute or value.second) else "dd-mm-yyyy"
	elif isinstance(value, datetime.date):
		cell.number_format = "dd-mm-yyyy"
	elif isinstance(value, datetime.time):
		cell.number_format = "hh:mm"
	elif isinstance(value, float) and not value.is_integer():
		cell.number_format = "#,##0.00"


def value_length(value) -> int:
	if isinstance(value, (datetime.datetime,)):
		return 16
	if isinstance(value, (datetime.date, datetime.time)):
		return 10
	text = str(value)
	return max((len(line) for line in text.split("\n")), default=0)
