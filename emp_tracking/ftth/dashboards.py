# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

"""OverHead Project dashboards: Sites and Billing. Created 2026-12-10.

User's request (2026-12-10): "in the OverHead project make a dashboard for sites (new, pending
etc.), and a separate dashboard for billing", with Export in Excel on top.

How it works
	Two Desk pages call this module:
		- Sites Dashboard   (/app/oh-sites-dashboard,   ftth/page/oh_sites_dashboard)   -> sites_board()
		- Billing Dashboard (/app/oh-billing-dashboard, ftth/page/oh_billing_dashboard) -> billing_board()
	Both draw with the shared renderer oh.board() in public/js/oh_tools.js.

	One call returns everything a page shows: tiles, charts and a grouped table. Each tile and table
	cell carries the FTTH Work Order list filters that give the same sites, so a click opens exactly
	those sites in the list.

	A "site" is one FTTH Work Order. The work orders are read through frappe.get_list, so the
	viewer's permissions (e.g. an Area Manager's own area) apply as everywhere else.

	"Pending" uses the same rule as the FTTH Site Pending Summary report: every work order whose
	stage is not Closed or Cancelled, split into buckets by logic.pending_bucket().

	Billing covers the sites past RFS: status "RFS Done" (logic.compute_status sets it from an RFS
	Date, a Work Completed Date or issue "Completed"). Cancelled sites are left out of both
	dashboards' totals.

	export_board() writes the same figures to an Excel file: Summary, the grouped table and one row
	per site.

Change log
	2026-12-10  Created: sites_board(), billing_board(), export_board().
	2026-12-14  export_board(): the Excel file is formatted (overrides/xlsx_export.format_xlsx_safe).
	2026-12-10  Cleaner look (user: "too much, make it look beautiful"): tiles split into 4 "hero"
	            cards plus small "mini" figures; per-status tiles dropped (they sit in the status
	            bar); new "Work in progress" (not RFS yet) figure; charts typed "stack" / "hbar" so the
	            page draws them as labelled HTML bars instead of charts with cut-off labels.
"""

import json
from io import BytesIO

import frappe
from frappe import _
from frappe.utils import add_months, flt, get_first_day, getdate, now_datetime, nowdate, today
from frappe.utils.xlsxutils import make_xlsx

from emp_tracking.ftth.logic import (
	BUCKETS,
	PAYMENT_DONE,
	STAGE_CANCELLED,
	STAGE_CLOSED,
	STATUSES,
	aging_days,
	pending_bucket,
)

DOCTYPE = "FTTH Work Order"

# Fields read for both dashboards. The pending-bucket fields are the ones logic.pending_bucket() uses.
FIELDS = [
	"name", "wo_id", "unique_id", "end_location", "status", "stage", "gis", "area", "segment",
	"ibd_team", "area_manager_user", "wo_received_date", "rfs_date", "work_completed_date",
	"issue_type", "kmz_done", "fiber_team", "survey_distance", "creation", "a_end_permission",
	"b_end_permission",
	# billing tab
	"at_status", "at_paper_status", "hoto_date", "hoto_signature_status", "billing_year",
	"billing_status", "po_date", "invoice_no", "invoice_date", "invoice_sent", "base_amount",
	"gst_amount", "final_amount", "payment_due_date", "payment_status",
]

# Filters a page may send, and the date fields a page may filter on (whitelisted: they go into SQL).
DATE_FIELDS = {"wo_received_date", "rfs_date", "invoice_date", "hoto_date", "po_date"}
LINK_FILTERS = ("gis", "ibd_team", "area_manager_user", "billing_year", "segment")
# Group-by choices of the table: fieldname -> label
GROUPS = {
	"gis": _("GIS"),
	"area": _("Area"),
	"ibd_team": _("IBD Team / Vendor"),
	"area_manager_user": _("Area Manager"),
	"billing_year": _("Billing Year"),
}
NONE_LABEL = _("(not set)")
CLOSED_STAGES = (STAGE_CLOSED, STAGE_CANCELLED)


# ---------------------------------------------------------------------------------------------
# Reading the sites
# ---------------------------------------------------------------------------------------------

def parse_filters(filters):
	"""The page's filters as a dict (they arrive as a JSON string from the browser)."""
	if isinstance(filters, str):
		filters = json.loads(filters or "{}")
	return frappe._dict(filters or {})


def list_filters(f):
	"""FTTH Work Order list filters for the page's filters, used both to read the sites and to open
	the list from a tile with the same sites."""
	conds = {}
	date_field = f.date_field if f.date_field in DATE_FIELDS else "wo_received_date"
	if f.from_date and f.to_date:
		conds[date_field] = ["between", [f.from_date, f.to_date]]
	elif f.from_date:
		conds[date_field] = [">=", f.from_date]
	elif f.to_date:
		conds[date_field] = ["<=", f.to_date]
	for key in LINK_FILTERS:
		if f.get(key):
			conds[key] = f.get(key)
	if f.area:
		conds["area"] = ["like", f"%{f.area}%"]
	return conds


def get_sites(f):
	"""Work orders matching the filters, each with its pending bucket and live aging (days since the
	WO Received Date). get_list applies the viewer's permissions."""
	sites = frappe.get_list(DOCTYPE, filters=list_filters(f), fields=FIELDS, limit_page_length=0,
							order_by="wo_received_date desc")
	now = getdate(today())
	for s in sites:
		s.cancelled = s.stage == STAGE_CANCELLED or s.status == "Cancelled"
		s.bucket = None if s.cancelled else pending_bucket(s, s.stage)
		s.pending = bool(s.bucket)
		s.aging = aging_days(getdate(s.wo_received_date) if s.wo_received_date else None, now)
	return sites


def group_key(site, group):
	value = site.get(group)
	return value or NONE_LABEL


def group_label(value, group):
	"""Shown name of a group value (a user's full name for Area Manager)."""
	if group == "area_manager_user" and value != NONE_LABEL:
		return frappe.utils.get_fullname(value) or value
	return value


def group_filter(value, group):
	"""List filter for one table row."""
	if value == NONE_LABEL:
		return {group: ["is", "not set"]}
	if group == "area":
		return {"area": value}
	return {group: value}


def month_keys(f, count=12):
	"""The last `count` month starts up to the To Date (or today), oldest first."""
	end = get_first_day(getdate(f.to_date or today()))
	return [add_months(end, -i) for i in range(count - 1, -1, -1)]


def month_of(value):
	return get_first_day(getdate(value)) if value else None


def tile(key, label, value, color=None, sub=None, filters=None, route=None, money=False, tier="mini", pct=None):
	"""One dashboard figure. `filters` open the FTTH Work Order list; `route` opens another screen.
	tier "hero" = one of the big cards on top, "mini" = a small figure; `pct` draws a progress bar."""
	return {"key": key, "label": label, "value": value, "color": color, "sub": sub,
			"filters": filters, "route": route, "money": money, "tier": tier, "pct": pct}


def share(part, whole):
	"""Whole-number percentage of part in whole (0 when whole is empty)."""
	return round(100 * part / whole) if whole else 0


# Bar colours of the site statuses (readable in light and dark theme)
STATUS_COLORS = {
	"New": "#60a5fa", "Survey": "#a78bfa", "On Hold": "#f87171", "Fiber Laid": "#fbbf24",
	"Splicing Done": "#fb923c", "RFS Done": "#34d399", "Cancelled": "#9ca3af",
}


# ---------------------------------------------------------------------------------------------
# Sites dashboard
# ---------------------------------------------------------------------------------------------

@frappe.whitelist()
def sites_board(filters=None):
	"""Tiles, charts and table of the Sites Dashboard."""
	f = parse_filters(filters)
	sites = get_sites(f)
	return build_sites_board(f, sites)


def build_sites_board(f, sites):
	base = list_filters(f)
	live = [s for s in sites if not s.cancelled]
	pending = [s for s in live if s.pending]
	month_start = get_first_day(getdate(today()))
	pending_aging = [s.aging for s in pending if s.aging is not None]

	def with_base(extra):
		return {**base, **extra}

	by_status = {st: sum(1 for s in sites if s.status == st) for st in STATUSES}
	# Work still to do before RFS: every live site whose status is not RFS Done
	in_progress = [s for s in live if s.status != "RFS Done"]
	rfs_done = by_status.get("RFS Done", 0)
	on_hold = by_status.get("On Hold", 0)
	tiles = [
		# The four big cards
		tile("total", _("Total sites"), len(live), "blue", _("Cancelled left out"),
			 with_base({"stage": ["!=", STAGE_CANCELLED], "status": ["!=", "Cancelled"]}), tier="hero"),
		tile("in_progress", _("Work in progress"), len(in_progress), "orange",
			 _("{0}% of sites, not RFS yet").format(share(len(in_progress), len(live))),
			 with_base({"stage": ["!=", STAGE_CANCELLED], "status": ["not in", ["RFS Done", "Cancelled"]]}),
			 tier="hero", pct=share(len(in_progress), len(live))),
		tile("rfs_done", _("RFS Done"), rfs_done, "green", _("{0}% of sites").format(share(rfs_done, len(live))),
			 with_base({"status": "RFS Done"}), tier="hero", pct=share(rfs_done, len(live))),
		tile("on_hold", _("On Hold"), on_hold, "red", _("{0}% of sites").format(share(on_hold, len(live))),
			 with_base({"status": "On Hold"}), tier="hero", pct=share(on_hold, len(live))),
		# Small figures (the count per status is in the status bar)
		tile("received_month", _("Received this month"),
			 sum(1 for s in live if s.wo_received_date and getdate(s.wo_received_date) >= month_start), "blue", None,
			 {**{k: v for k, v in base.items() if k != "wo_received_date"}, "wo_received_date": [">=", str(month_start)]}),
		tile("rfs_month", _("RFS this month"),
			 sum(1 for s in live if s.rfs_date and getdate(s.rfs_date) >= month_start), "green", None,
			 {**base, "rfs_date": [">=", str(month_start)]}),
		tile("pending", _("Not closed yet"), len(pending), "orange", _("Stage not Closed / Cancelled"),
			 with_base({"stage": ["not in", list(CLOSED_STAGES)]})),
		tile("avg_aging", _("Avg pending age"),
			 round(sum(pending_aging) / len(pending_aging)) if pending_aging else 0, "orange",
			 _("days, oldest {0}").format(max(pending_aging)) if pending_aging else _("days")),
		tile("cancelled", _("Cancelled"), sum(1 for s in sites if s.cancelled), None, None,
			 with_base({"stage": STAGE_CANCELLED})),
	]

	# Pending buckets open the FTTH Site Pending Summary report's site list for that bucket.
	bucket_counts = [(b, sum(1 for s in pending if s.bucket == b)) for b in BUCKETS]
	report_filters = {k: f.get(k) for k in ("from_date", "to_date", "gis", "ibd_team", "area") if f.get(k)}

	months = month_keys(f)
	received = {m: 0 for m in months}
	rfs = {m: 0 for m in months}
	for s in live:
		m = month_of(s.wo_received_date)
		if m in received:
			received[m] += 1
		m = month_of(s.rfs_date)
		if m in rfs:
			rfs[m] += 1

	stage_counts = {}
	for s in pending:
		stage_counts[s.stage or NONE_LABEL] = stage_counts.get(s.stage or NONE_LABEL, 0) + 1

	charts = [
		{"key": "status", "title": _("Sites by status"), "type": "stack",
		 "labels": [_(st) for st in STATUSES], "datasets": [{"name": _("Sites"), "values": [by_status[st] for st in STATUSES]}],
		 "colors": [STATUS_COLORS.get(st, "#9ca3af") for st in STATUSES],
		 "filters": [with_base({"status": st}) for st in STATUSES]},
		{"key": "buckets", "title": _("Where pending work is stuck"), "type": "hbar", "color": "#f59e0b",
		 "labels": [_(b) for b, _n in bucket_counts], "datasets": [{"name": _("Sites"), "values": [n for _b, n in bucket_counts]}],
		 "routes": [["query-report", "FTTH Site Pending Summary", {**report_filters, "show_sites": 1, "bucket": b}]
					for b, _n in bucket_counts]},
		{"key": "months", "title": _("Received vs RFS done, per month"), "type": "bar",
		 "labels": [m.strftime("%b %y") for m in months],
		 "datasets": [{"name": _("Received"), "values": [received[m] for m in months]},
					  {"name": _("RFS done"), "values": [rfs[m] for m in months]}]},
		{"key": "stages", "title": _("Who has to act"), "type": "hbar", "color": "#6366f1",
		 "labels": list(stage_counts), "datasets": [{"name": _("Sites"), "values": list(stage_counts.values())}],
		 "filters": [with_base({"stage": st if st != NONE_LABEL else ["is", "not set"]}) for st in stage_counts]},
	]

	group = f.group_by if f.group_by in GROUPS else "gis"
	columns = [
		{"key": "group", "label": GROUPS[group], "text": 1},
		{"key": "total", "label": _("Total")},
		{"key": "new", "label": _("New")},
		{"key": "pending", "label": _("Pending")},
		*[{"key": "s_" + frappe.scrub(st), "label": _(st)} for st in STATUSES if st not in ("New", "Cancelled")],
		{"key": "closed", "label": _("Closed")},
		{"key": "cancelled", "label": _("Cancelled")},
		{"key": "oldest", "label": _("Oldest pending (days)"), "nolink": 1},
	]
	rows = {}
	for s in sites:
		key = group_key(s, group)
		r = rows.setdefault(key, {"group": group_label(key, group), "_value": key, "total": 0, "new": 0, "pending": 0,
								  "closed": 0, "cancelled": 0, "oldest": None,
								  **{"s_" + frappe.scrub(st): 0 for st in STATUSES}})
		if s.cancelled:
			r["cancelled"] += 1
			continue
		r["total"] += 1
		r["new"] += s.status == "New"
		r["s_" + frappe.scrub(s.status or "")] = r.get("s_" + frappe.scrub(s.status or ""), 0) + 1
		r["closed"] += s.stage == STAGE_CLOSED
		if s.pending:
			r["pending"] += 1
			if s.aging is not None:
				r["oldest"] = max(r["oldest"] or 0, s.aging)
	cell_filters = {
		"total": {"stage": ["!=", STAGE_CANCELLED]}, "new": {"status": "New"},
		"pending": {"stage": ["not in", list(CLOSED_STAGES)]}, "closed": {"stage": STAGE_CLOSED},
		"cancelled": {"stage": STAGE_CANCELLED},
		**{"s_" + frappe.scrub(st): {"status": st} for st in STATUSES},
	}
	table_rows = sorted(rows.values(), key=lambda r: (-r["pending"], -r["total"], str(r["group"])))
	for r in table_rows:
		r["_filters"] = {k: with_base({**group_filter(r["_value"], group), **v}) for k, v in cell_filters.items()}
	return {"tiles": tiles, "charts": charts, "table": {"title": _("Sites per {0}").format(GROUPS[group]),
			"columns": columns, "rows": table_rows, "total": totals_row(columns, table_rows)},
			"count": len(sites)}


# ---------------------------------------------------------------------------------------------
# Billing dashboard
# ---------------------------------------------------------------------------------------------

def is_billable(s):
	"""Past RFS: billing can start. Status "RFS Done" is set by logic.compute_status() from an RFS
	Date, a Work Completed Date or issue "Completed", so one list filter (status = RFS Done) gives
	the same sites (an RFS Date alone missed the ones with only a Work Completed Date)."""
	return not s.cancelled and s.status == "RFS Done"


def is_done(value):
	return value == "Done"


def is_paid(s):
	return s.payment_status in PAYMENT_DONE


def is_overdue(s, now):
	return bool(s.invoice_no and not is_paid(s) and s.payment_due_date and getdate(s.payment_due_date) < now)


@frappe.whitelist()
def billing_board(filters=None):
	"""Tiles, charts and table of the Billing Dashboard."""
	f = parse_filters(filters)
	if not f.date_field:
		f.date_field = "rfs_date"
	sites = get_sites(f)
	return build_billing_board(f, sites)


def build_billing_board(f, sites):
	base = list_filters(f)
	now = getdate(today())
	bill = [s for s in sites if is_billable(s)]
	invoiced = [s for s in bill if s.invoice_no]

	def amount(rows):
		return flt(sum(flt(s.final_amount) for s in rows), 2)

	# List filter of "past RFS" (see is_billable)
	past_rfs = {**base, "status": "RFS Done", "stage": ["!=", STAGE_CANCELLED]}
	at_pending = [s for s in bill if not is_done(s.at_status)]
	hoto_pending = [s for s in bill if not is_done(s.hoto_signature_status)]
	billing_pending = [s for s in bill if not is_done(s.billing_status)]
	billed = [s for s in bill if is_done(s.billing_status)]
	not_sent = [s for s in billed if s.invoice_sent != "Yes"]
	paid = [s for s in invoiced if is_paid(s)]
	outstanding = [s for s in invoiced if not is_paid(s)]
	overdue = [s for s in invoiced if is_overdue(s, now)]

	tiles = [
		# The four big cards
		tile("billable", _("Sites past RFS"), len(bill), "blue", _("Ready for AT / HOTO / billing"), past_rfs, tier="hero"),
		tile("billing_pending", _("Billing pending"), len(billing_pending), "red",
			 _("{0}% of sites past RFS").format(share(len(billing_pending), len(bill))),
			 {**past_rfs, "billing_status": ["!=", "Done"]}, tier="hero", pct=share(len(billing_pending), len(bill))),
		tile("billed", _("Billed"), len(billed), "green", _("{0}% of sites past RFS").format(share(len(billed), len(bill))),
			 {**base, "billing_status": "Done"}, tier="hero", pct=share(len(billed), len(bill))),
		tile("outstanding_amt", _("Outstanding"), amount(outstanding), "orange",
			 _("{0} invoices awaiting payment").format(len(outstanding)),
			 {**base, "invoice_no": ["is", "set"], "payment_status": ["not in", list(PAYMENT_DONE)]}, money=True, tier="hero"),
		# Small figures
		tile("at_pending", _("AT pending"), len(at_pending), "orange", None, {**past_rfs, "at_status": ["!=", "Done"]}),
		tile("hoto_pending", _("HOTO signature pending"), len(hoto_pending), "orange", None,
			 {**past_rfs, "hoto_signature_status": ["!=", "Done"]}),
		tile("not_sent", _("Invoice not sent"), len(not_sent), "orange", _("Billed, invoice not sent"),
			 {**base, "billing_status": "Done", "invoice_sent": ["!=", "Yes"]}),
		tile("invoiced_amt", _("Invoiced amount"), amount(invoiced), "blue",
			 _("{0} invoices").format(len(invoiced)), {**base, "invoice_no": ["is", "set"]}, money=True),
		tile("received_amt", _("Received"), amount(paid), "green", _("{0} sites fully received").format(len(paid)),
			 {**base, "payment_status": ["in", list(PAYMENT_DONE)]}, money=True),
		tile("overdue_amt", _("Overdue"), amount(overdue), "red", _("{0} past the due date").format(len(overdue)),
			 {**base, "invoice_no": ["is", "set"], "payment_status": ["not in", list(PAYMENT_DONE)],
			  "payment_due_date": ["<", str(now)]}, money=True),
	]

	steps = [
		(_("Past RFS"), len(bill)),
		(_("AT done"), sum(1 for s in bill if is_done(s.at_status))),
		(_("HOTO signed"), sum(1 for s in bill if is_done(s.hoto_signature_status))),
		(_("Billed"), len(billed)),
		(_("Invoice sent"), sum(1 for s in billed if s.invoice_sent == "Yes")),
		(_("Paid"), len(paid)),
	]
	pay = {}
	for s in invoiced:
		key = s.payment_status or NONE_LABEL
		pay[key] = pay.get(key, 0) + 1

	months = month_keys(f)
	inv_m = {m: 0.0 for m in months}
	paid_m = {m: 0.0 for m in months}
	for s in invoiced:
		m = month_of(s.invoice_date)
		if m in inv_m:
			inv_m[m] += flt(s.final_amount)
			if is_paid(s):
				paid_m[m] += flt(s.final_amount)

	charts = [
		{"key": "pipeline", "title": _("Billing pipeline (sites)"), "type": "hbar", "color": "#10b981",
		 "labels": [l for l, _n in steps], "datasets": [{"name": _("Sites"), "values": [n for _l, n in steps]}]},
		{"key": "payment", "title": _("Invoices by payment status"), "type": "hbar", "color": "#6366f1",
		 "labels": list(pay), "datasets": [{"name": _("Invoices"), "values": list(pay.values())}],
		 "filters": [{**base, "invoice_no": ["is", "set"], "payment_status": k if k != NONE_LABEL else ["is", "not set"]}
					 for k in pay]},
		{"key": "months", "title": _("Invoiced vs received, per invoice month (₹)"), "type": "bar",
		 "labels": [m.strftime("%b %y") for m in months],
		 "datasets": [{"name": _("Invoiced"), "values": [round(inv_m[m]) for m in months]},
					  {"name": _("Received"), "values": [round(paid_m[m]) for m in months]}]},
	]

	group = f.group_by if f.group_by in GROUPS else "gis"
	columns = [
		{"key": "group", "label": GROUPS[group], "text": 1},
		{"key": "billable", "label": _("Past RFS")},
		{"key": "at_pending", "label": _("AT pending")},
		{"key": "hoto_pending", "label": _("HOTO pending")},
		{"key": "billing_pending", "label": _("Billing pending")},
		{"key": "billed", "label": _("Billed")},
		{"key": "not_sent", "label": _("Invoice not sent")},
		{"key": "invoiced_amt", "label": _("Invoiced ₹"), "money": 1},
		{"key": "received_amt", "label": _("Received ₹"), "money": 1},
		{"key": "outstanding_amt", "label": _("Outstanding ₹"), "money": 1},
		{"key": "overdue", "label": _("Overdue")},
	]
	rows = {}
	for s in bill:
		key = group_key(s, group)
		r = rows.setdefault(key, {"group": group_label(key, group), "_value": key, **{c["key"]: 0 for c in columns[1:]}})
		r["billable"] += 1
		r["at_pending"] += not is_done(s.at_status)
		r["hoto_pending"] += not is_done(s.hoto_signature_status)
		r["billing_pending"] += not is_done(s.billing_status)
		r["billed"] += is_done(s.billing_status)
		r["not_sent"] += is_done(s.billing_status) and s.invoice_sent != "Yes"
		if s.invoice_no:
			r["invoiced_amt"] += flt(s.final_amount)
			if is_paid(s):
				r["received_amt"] += flt(s.final_amount)
			else:
				r["outstanding_amt"] += flt(s.final_amount)
			r["overdue"] += is_overdue(s, now)
	cell_filters = {
		"billable": {"status": "RFS Done", "stage": ["!=", STAGE_CANCELLED]},
		"at_pending": {"status": "RFS Done", "stage": ["!=", STAGE_CANCELLED], "at_status": ["!=", "Done"]},
		"hoto_pending": {"status": "RFS Done", "stage": ["!=", STAGE_CANCELLED], "hoto_signature_status": ["!=", "Done"]},
		"billing_pending": {"status": "RFS Done", "stage": ["!=", STAGE_CANCELLED], "billing_status": ["!=", "Done"]},
		"billed": {"billing_status": "Done"},
		"not_sent": {"billing_status": "Done", "invoice_sent": ["!=", "Yes"]},
		"invoiced_amt": {"invoice_no": ["is", "set"]},
		"received_amt": {"payment_status": ["in", list(PAYMENT_DONE)]},
		"outstanding_amt": {"invoice_no": ["is", "set"], "payment_status": ["not in", list(PAYMENT_DONE)]},
		"overdue": {"invoice_no": ["is", "set"], "payment_status": ["not in", list(PAYMENT_DONE)],
					"payment_due_date": ["<", str(now)]},
	}
	table_rows = sorted(rows.values(), key=lambda r: (-r["outstanding_amt"], -r["billing_pending"], str(r["group"])))
	for r in table_rows:
		for k in ("invoiced_amt", "received_amt", "outstanding_amt"):
			r[k] = flt(r[k], 2)
		r["_filters"] = {k: {**base, **group_filter(r["_value"], group), **v} for k, v in cell_filters.items()}
	return {"tiles": tiles, "charts": charts, "table": {"title": _("Billing per {0}").format(GROUPS[group]),
			"columns": columns, "rows": table_rows, "total": totals_row(columns, table_rows)},
			"count": len(bill)}


def totals_row(columns, rows):
	"""Sum of every number column (the "Oldest" column takes the highest value)."""
	total = {"group": _("Total")}
	for c in columns[1:]:
		values = [r.get(c["key"]) or 0 for r in rows]
		total[c["key"]] = max(values, default=0) if c["key"] == "oldest" else flt(sum(values), 2)
	return total


# ---------------------------------------------------------------------------------------------
# Excel export
# ---------------------------------------------------------------------------------------------

# Columns of the "Sites" sheet: (fieldname, label)
SITE_SHEET = {
	"sites": [
		("name", "Work Order"), ("wo_id", "WO ID"), ("unique_id", "Airtel Unique ID"), ("end_location", "End Location"),
		("status", "Status"), ("stage", "Stage"), ("bucket", "Pending At"), ("aging", "Aging (days)"),
		("gis", "GIS"), ("area", "Area"), ("ibd_team", "IBD Team / Vendor"), ("area_manager_user", "Area Manager"),
		("wo_received_date", "WO Received Date"), ("rfs_date", "RFS Date"), ("issue_type", "Issue Type"),
	],
	"billing": [
		("name", "Work Order"), ("wo_id", "WO ID"), ("unique_id", "Airtel Unique ID"), ("end_location", "End Location"),
		("stage", "Stage"), ("gis", "GIS"), ("ibd_team", "IBD Team / Vendor"), ("rfs_date", "RFS Date"),
		("at_status", "AT Status"), ("at_paper_status", "AT Paper Status"), ("hoto_date", "HOTO Date"),
		("hoto_signature_status", "HOTO Signature"), ("billing_year", "Billing Year"), ("billing_status", "Billing Status"),
		("po_date", "PO Date"), ("invoice_no", "Invoice No"), ("invoice_date", "Invoice Date"),
		("invoice_sent", "Invoice Sent"), ("base_amount", "Base Amount"), ("gst_amount", "GST Amount"),
		("final_amount", "Final Amount"), ("payment_due_date", "Payment Due Date"), ("payment_status", "Payment Status"),
	],
}


@frappe.whitelist()
def export_board(board, filters=None):
	"""The dashboard as an Excel file: Summary (tiles), the grouped table and one row per site.
	Same data and permissions as the page itself."""
	if board not in SITE_SHEET:
		frappe.throw(_("Unknown dashboard"))
	f = parse_filters(filters)
	if board == "billing" and not f.date_field:
		f.date_field = "rfs_date"
	sites = get_sites(f)
	if board == "sites":
		data, title, rows = build_sites_board(f, sites), _("Sites Dashboard"), sites
	else:
		data, title, rows = build_billing_board(f, sites), _("Billing Dashboard"), [s for s in sites if is_billable(s)]

	import xlsxwriter

	buf = BytesIO()
	wb = xlsxwriter.Workbook(buf, {"default_date_format": "dd-mm-yyyy"})
	header = [[title], [_("Filters"), describe_filters(f)],
			  [_("Generated"), f"{frappe.format(now_datetime(), 'Datetime')} by {frappe.utils.get_fullname()}"], []]
	summary = [[_("Figure"), _("Value"), _("Detail")]] + [[t["label"], t["value"], t.get("sub") or ""] for t in data["tiles"]]
	make_xlsx(header + summary, _("Summary"), wb=wb)

	table = data["table"]
	cols = table["columns"]
	grid = [[c["label"] for c in cols]]
	grid += [[r.get(c["key"]) for c in cols] for r in table["rows"]]
	grid.append([table["total"].get(c["key"]) for c in cols])
	make_xlsx(grid, sheet_name(table["title"]), wb=wb)

	site_cols = SITE_SHEET[board]
	site_grid = [[_(label) for _f, label in site_cols]]
	site_grid += [[cell(s.get(fn)) for fn, _l in site_cols] for s in rows]
	make_xlsx(site_grid, _("Sites"), wb=wb)
	wb.close()

	# 2026-12-14: coloured header, borders, widths, frozen header, bold Total row (the plain sheets
	# looked like text; user: "see no change in excel format")
	from emp_tracking.overrides.xlsx_export import format_xlsx_safe

	frappe.response["filename"] = f"{frappe.scrub(title)}_{nowdate()}.xlsx"
	frappe.response["filecontent"] = format_xlsx_safe(buf.getvalue(), total_sheets=(sheet_name(table["title"]),))
	frappe.response["type"] = "binary"


def cell(value):
	"""Excel-safe value: dates as dates, everything else as it is."""
	return value if value is not None else ""


def sheet_name(title):
	return "".join(ch for ch in str(title) if ch not in "[]:*?/\\")[:31] or "Table"


def describe_filters(f):
	parts = []
	labels = {"from_date": _("From"), "to_date": _("To"), "gis": _("GIS"), "area": _("Area"),
			  "ibd_team": _("Vendor"), "area_manager_user": _("Area Manager"), "billing_year": _("Billing Year"),
			  "date_field": _("Date on"), "group_by": _("Per")}
	for key, label in labels.items():
		if f.get(key):
			parts.append(f"{label}: {f.get(key)}")
	return ", ".join(parts) or _("None")
