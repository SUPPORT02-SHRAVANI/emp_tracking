# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# NOC SLA TAT Summary (Script Report)
#
# How this file works
#   The NOC workbook's ALL TEAM SUMMARY pivots: SRs received in the range, grouped by the chosen
#   rows (month / team / splicer / date, the workbook's pivot layouts), counted against TAT
#   bucket x SLA (In / Out), plus still open, totals, unique cuts, In-SLA % and average MTTR in
#   hours. Built by emp_tracking/noc_reports.py (sla_tat_summary).
#   The chart adds the rows up by the first row key (e.g. per month), In vs Out of SLA.
#
# Change log
#   2026-11-26  Created.
#   2026-11-26  Readable look: plain bucket names that fit the header ("Same day In" instead of
#               "Within 1 Day · IN"), summary columns first, chart per first key with whole numbers.
#   2026-11-28  Dashboard tiles on top: SRs, In / Out of SLA, In SLA %, average MTTR, still open.
#   2026-12-16  Avg MTTR as HH:MM:SS in the table (column avg_mttr_hms; avg_mttr stays the hours the
#               tile is worked out from) and in the tile (user: "also convert NOC Performance and SLA
#               TAT reports to HH:MM:SS"); "(h)" dropped from the column name.
# ---------------------------------------------------------------------------------------------

from collections import OrderedDict

from frappe import _

from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import sla_pct

from emp_tracking.noc_reports import (
	IN,
	KEY_LABELS,
	OUT,
	TAT_BUCKETS,
	column_key,
	empty_message,
	hours_hms,
	sla_tat_summary,
)

BUCKET_NAMES = {"Within 1 Day": "Same day", "1 Day": "Next day", "2 Days": "2 days", "3+ Days": "3+ days"}


# Date: 2026-11-26
def execute(filters=None):
	filters = filters or {}
	keys, rows = sla_tat_summary(filters, filters.get("group_by") or "Month, Team")
	for r in rows:
		if "month" in r:
			r.month = r.month.strftime("%b %Y")
		if "team" in r:
			r.team = r.team.title()
		if "splicer" in r:
			r.splicer = r.splicer.title()
		r.avg_mttr_hms = hours_hms(r.avg_mttr)  # 2026-12-16: shown as HH:MM:SS

	columns = []
	for k in keys:
		columns.append({"fieldname": k, "label": _(KEY_LABELS[k]), "fieldtype": "Date" if k == "date" else "Data",
			"width": 170 if k == "splicer" else 100})
	# the totals a manager reads first, then the TAT x SLA breakdown of the workbook's pivots
	columns += [
		{"fieldname": "total", "label": _("SRs"), "fieldtype": "Int", "width": 70},
		{"fieldname": "cuts", "label": _("Cuts"), "fieldtype": "Int", "width": 70},
		{"fieldname": "in_sla", "label": _("In SLA"), "fieldtype": "Int", "width": 80},
		{"fieldname": "out_sla", "label": _("Out of SLA"), "fieldtype": "Int", "width": 110},
		{"fieldname": "sla_pct", "label": _("In SLA %"), "fieldtype": "Percent", "width": 90},
		# 2026-12-16: HH:MM:SS text (zero-padded, so it still sorts right up to 99 hours)
		{"fieldname": "avg_mttr_hms", "label": _("Avg MTTR"), "fieldtype": "Data", "width": 130},
	]
	for bucket in TAT_BUCKETS:
		for sla in (IN, OUT):
			columns.append({"fieldname": column_key(bucket, sla), "label": f"{_(BUCKET_NAMES[bucket])} {_(sla.title())}",
				"fieldtype": "Int", "width": 130})
	columns.append({"fieldname": "open", "label": _("Still open"), "fieldtype": "Int", "width": 90})
	# 2026-11-26: empty period -> message instead of an empty table
	if not rows:
		return columns, rows, empty_message(filters), None
	return columns, rows, None, chart(keys, rows), summary(rows)


# Date: 2026-11-28
def summary(rows):
	"""Dashboard tiles (user: "for all summary reports make dashboard"). MTTR is the average over
	all closed SRs (each row's average weighted by its closed SRs)."""
	inside = sum(r.in_sla for r in rows)
	outside = sum(r.out_sla for r in rows)
	closed = inside + outside
	mttr = sum((r.avg_mttr or 0) * (r.in_sla + r.out_sla) for r in rows) / closed if closed else None
	return [
		{"label": _("SRs received"), "value": sum(r.total for r in rows), "datatype": "Int", "indicator": "Blue"},
		{"label": _("In SLA"), "value": inside, "datatype": "Int", "indicator": "Green"},
		{"label": _("Out of SLA"), "value": outside, "datatype": "Int", "indicator": "Red"},
		{"label": _("In SLA %"), "value": f"{sla_pct(inside, outside, 0):g} %" if closed else "–", "datatype": "Data",
			"indicator": "Green" if closed and inside / closed >= 0.8 else "Orange"},
		# 2026-12-16: HH:MM:SS (was "7.5 h")
		{"label": _("Avg MTTR"), "value": hours_hms(mttr) if mttr is not None else "–", "datatype": "Data", "indicator": "Blue"},
		{"label": _("Still open"), "value": sum(r.open or 0 for r in rows), "datatype": "Int", "indicator": "Orange"},
	]


# Date: 2026-11-26
def chart(keys, rows):
	"""In vs Out of SLA added up per value of the first row key (month, team, splicer or date) that
	has more than one value, so one month shows its teams instead of a single block."""
	if not rows:
		return None
	first = next((k for k in keys if len({r[k] for r in rows}) > 1), keys[0])
	sums = OrderedDict()
	for r in rows:
		label = r[first].strftime("%d %b") if first == "date" else str(r[first])
		s = sums.setdefault(label, [0, 0])
		s[0] += r.in_sla
		s[1] += r.out_sla
	if first == "splicer":
		# splicers: the 20 with the most closed SRs, most first
		sums = OrderedDict(sorted(sums.items(), key=lambda kv: -(kv[1][0] + kv[1][1]))[:20])
	return {
		"data": {
			"labels": list(sums),
			"datasets": [
				{"name": _("In SLA"), "values": [v[0] for v in sums.values()]},
				{"name": _("Out of SLA"), "values": [v[1] for v in sums.values()]},
			],
		},
		"type": "bar",
		"height": 240,
		"fieldtype": "Int",
		# 2026-11-28: whole numbers on the axis; few bars (e.g. 2 months) are kept narrow
		"ev_axis": {"integer": 1},
		"barOptions": {"stacked": 1, "spaceRatio": 0.45 if len(sums) > 4 else 0.8},
		"colors": ["#22c55e", "#ef4444"],
	}
