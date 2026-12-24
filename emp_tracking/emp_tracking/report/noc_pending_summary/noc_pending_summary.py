# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# NOC Pending Summary (Script Report)
#
# How this file works
#   The NOC workbook's PENDING SUMMARY tab, and with "Team wise" ticked its TEAM WISE PENDING
#   SUMMARY tab: per day (per team) new SRs, opening carry forward, available, team SRs closed,
#   closing pending, closed In / Out of SLA. The numbers come from emp_tracking/noc_reports.py
#   (pending_summary), shared with the NOC Dashboard. The chart shows the daily totals.
#   Team wise is a tree: one bold row per day with the day's totals, its teams under it
#   (collapsed at first, see the .js), instead of 6 flat rows per day.
#
# Change log
#   2026-11-26  Created.
#   2026-11-26  Readable look (user: "doesn't look good"): short column names, team-wise tree,
#               chart shows every few days instead of truncated labels; colours in the .js
#               (evision.noc_formatter).
#   2026-11-26  Chart: day numbers as labels plus the ISO dates ("dates"), so the .js can shade
#               every other month (user's request).
#   2026-11-26  A period with no complaints shows a message (empty_message) instead of an empty
#               chart and rows of dashes; "Closed within 4 h" shows "–" when nothing was closed.
#   2026-11-30  "Show per" Day / Week / Month / Year / Whole range and a "Range" quick pick (user:
#               "filters month, year, day, week and all; better view").
# ---------------------------------------------------------------------------------------------

from frappe import _

from emp_tracking.noc_reports import (
	REPORT_PERIODS,
	empty_message,
	group_by_period,
	normalise,
	nothing_happened,
	pending_summary,
	period_label,
)

FIGURES = ("new", "opening", "available", "closed", "closing", "in_sla", "out_sla")
# first column's name per "Show per" (2026-11-30)
PERIOD_COLUMN = {"Day": _("Day"), "Week": _("Week"), "Month": _("Month"), "Year": _("Year"), "Whole range": _("Period")}


# Date: 2026-11-26
# 2026-11-30: "Show per" (period): rows added up per Week / Month / Year / Whole range (group_by_period)
def execute(filters=None):
	filters = filters or {}
	by_team = bool(int(filters.get("team_wise") or 0))
	period = filters.get("period") if filters.get("period") in REPORT_PERIODS else "Day"
	rows = pending_summary(filters, by_team=by_team)
	if nothing_happened(rows):
		return columns(by_team, _("SRs"), period=period), [], empty_message(filters)
	if period != "Day":
		rows = group_by_period(rows, period, normalise(filters))
	else:
		for r in rows:
			r.label = period_label(r.date, r.date, "Day")
	data = as_tree(rows) if by_team else rows
	return columns(by_team, _("SRs"), period=period), data, None, chart(rows, period), summary(rows)


# Date: 2026-11-26
# Also used by NOC Unique Cut Summary with unit "Cuts". Team wise: the first column holds the
# day on group rows and the team on the rows under it.
# 2026-11-26: who_closed adds "Closed by" (splicer with count), used by the cut team summaries.
# 2026-11-30: period (Pending Summary "Show per"): the first column is the period's label
def columns(by_team, unit, who_closed=False, period=None):
	name = PERIOD_COLUMN.get(period or "Day")
	if by_team:
		cols = [{"fieldname": "label", "label": _("{0} / team").format(name), "fieldtype": "Data", "width": 220}]
	elif period:
		cols = [{"fieldname": "label", "label": name, "fieldtype": "Data", "width": 220}]
	else:
		cols = [{"fieldname": "date", "label": _("Day"), "fieldtype": "Date", "width": 200}]
	for fieldname, label, width in (
		("new", _("{0} received").format(unit), 140),
		("opening", _("Opening"), 130),
		("available", _("Available"), 130),
		("closed", _("{0} closed").format(unit), 140),
		("closing", _("Pending"), 130),
		("in_sla", _("In SLA"), 130),
		("out_sla", _("Out of SLA"), 130),
	):
		cols.append({"fieldname": fieldname, "label": label, "fieldtype": "Int", "width": width})
	if who_closed:
		cols.append({"fieldname": "who_closed", "label": _("Closed by"), "fieldtype": "Data", "width": 320})
	return cols


# Date: 2026-11-26
def as_tree(rows):
	"""Per-team rows -> a bold day row with the totals (indent 0), then its teams (indent 1)."""
	out, day = [], None
	for r in rows:
		if r.date != day:
			day = r.date
			# 2026-11-30: the period's label (day, week, month, year) when the rows have one
			group = {"label": r.get("label") or day.strftime("%a %d %b %Y"), "date": day, "indent": 0, "is_group": 1}
			group.update({k: 0 for k in FIGURES})
			out.append(group)
		for k in FIGURES:
			group[k] += r[k]
		out.append({"label": r.team, "date": r.date, "team": r.team, "indent": 1, **{k: r[k] for k in FIGURES},
			"who_closed": (r.get("who_closed") or "").title()})
	return out


# Date: 2026-11-26
def daily_totals(rows):
	"""Team-wise rows added up per day (rows already per day pass through)."""
	days = {}
	for r in rows:
		d = days.setdefault(r.date, {"new": 0, "closed": 0, "closing": 0, "in_sla": 0, "out_sla": 0})
		for k in d:
			d[k] += r[k]
	return days


# Date: 2026-11-26
def chart(rows, period="Day"):
	days = daily_totals(rows)
	# 2026-11-30: per Week / Month / Year: one bar group per period, labelled with it
	labels = {}
	for r in rows:
		labels.setdefault(r.date, r.get("label"))
	short = {"Week": lambda d: d.strftime("%d %b"), "Month": lambda d: d.strftime("%b %Y"), "Year": lambda d: str(d.year),
		"Whole range": lambda d: labels.get(d) or ""}
	return {
		# ISO dates of the labels: the .js shades every other month behind them (evision.month_bands)
		"dates": [str(d) for d in days] if period == "Day" else [],
		"data": {
			# day numbers (the chart shows every n-th one, see axisOptions); the month is named on
			# its background band
			"labels": [d.strftime("%d") for d in days] if period == "Day" else [short[period](d) for d in days],
			"datasets": [
				{"name": _("Received"), "values": [v["new"] for v in days.values()], "chartType": "bar"},
				{"name": _("Closed"), "values": [v["closed"] for v in days.values()], "chartType": "bar"},
				{"name": _("Pending"), "values": [v["closing"] for v in days.values()], "chartType": "line"},
			],
		},
		"type": "axis-mixed",
		"height": 260,
		"fieldtype": "Int",
		# blue = received, green = closed, amber = pending (the dashboard's colours)
		"colors": ["#3b82f6", "#22c55e", "#f59e0b"],
		# xIsSeries: Frappe Charts shows every n-th date instead of squeezing all into "...".
		# Sent as "ev_axis" (merged in by evision.noc_report_after_render): the report page
		# overwrites "axisOptions" with its own.
		"ev_axis": {"xIsSeries": 1, "xAxisMode": "tick"},
		"barOptions": {"spaceRatio": 0.35},
		"lineOptions": {"dotSize": 3},
	}


# Date: 2026-11-26
# Totals over the range (opening / closing are per day, so the summary shows the last day's pending).
def summary(rows):
	days = daily_totals(rows)
	if not days:
		return []
	received = sum(v["new"] for v in days.values())
	closed = sum(v["closed"] for v in days.values())
	in_sla = sum(v["in_sla"] for v in days.values())
	out_sla = sum(v["out_sla"] for v in days.values())
	pending = list(days.values())[-1]["closing"]
	# nothing closed: "–" in grey, not a red 0% that reads as "all late"
	# 2026-11-28: the hours come from EVision Settings (was a fixed "4 h")
	from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting, sla_pct

	label = _("Closed within {0} h").format(f"{setting('sla_hours'):g}")
	if in_sla + out_sla:
		pct = sla_pct(in_sla, out_sla)  # 2026-11-28: editable formula
		sla = {"label": label, "value": pct, "datatype": "Percent", "indicator": "Green" if pct >= 80 else "Red"}
	else:
		sla = {"label": label, "value": "–", "datatype": "Data", "indicator": "Gray"}
	return [
		{"label": _("Received"), "value": received, "datatype": "Int", "indicator": "Blue"},
		{"label": _("Closed"), "value": closed, "datatype": "Int", "indicator": "Green"},
		{"label": _("Pending at the end"), "value": pending, "datatype": "Int", "indicator": "Orange" if pending else "Green"},
		sla,
	]
