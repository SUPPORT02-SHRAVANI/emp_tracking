# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# OverHead work order History tab (FTTH Work Order). Created: 2026-12-19.
#
# User: "make history tab for overhead work order too" (after asking whether there was a history of
# who it was assigned to, when, which splicer worked, who it was reassigned to). Same idea as the
# NOC complaint's History tab (complaint_edit_request.get_complaint_history): every save is already
# in Frappe's Version log (track_changes = 1); this turns it into a readable list, oldest first, of
# who did what and when: created, each stage move (Stage old -> new) and every field changed, e.g.
# Vendor, Fiber Team, Splicer 1-4 / Assistant Splicer 1-4 (assigned / reassigned), dates, statuses.
#
#   - Fields the work order fills by itself on every save or import (logic.derive: route map,
#     warnings, agings, effective distances, RFS year / month ...) are left out (HISTORY_SKIP), or
#     they would bury the real changes.
#   - A field the user may not read (its permission level, e.g. Billing for Project Head) is left
#     out of the history too, so the tab never shows what the form hides.
#   - Login (User) values are shown as the person's full name.
#
# Change log
#   2026-12-23  Payments Received rows (table "payments") in the history: each payment added, changed or
#               removed, with amount, date, mode and reference (user: "we should get history of this too like how
#               much paid how much remaining"). Billing level, so only who may read the Billing tab sees them.
# ---------------------------------------------------------------------------------------------

import json
import re

import frappe
from frappe import _
from frappe.utils import cint, cstr, get_datetime_str

DOCTYPE = "FTTH Work Order"

# Worked out by the server on every save / import / daily job (logic.derive, update_site_aging, the
# importer), not by a person.
HISTORY_SKIP = {
	"modified", "days_to_rfs", "rfs_year", "rfs_month", "aging_final", "aging_financial",
	"eff_final_distance", "eff_shared_distance", "eff_survey_distance", "has_warnings", "warnings",
	"route_map", "road_route", "road_route_for", "ftth_import", "imported_from", "next_stage",
	# copies of "Lat, Long" / "B End Lat, Long", which are shown themselves
	"latitude", "longitude", "b_end_latitude", "b_end_longitude",
}
# Long texts: shown as "text changed" when either side is longer than this
LONG_TEXT = ("Small Text", "Text", "Long Text", "Text Editor", "Code", "JSON")


# Date: 2026-12-23
PAYMENT_FIELDS = {"received_on": "Received On", "amount": "Amount", "mode": "Mode", "reference_no": "Reference No",
	"remark": "Remark"}
PAYMENT_FIELDTYPES = {"amount": "Currency", "received_on": "Date"}


def _payment_text(row):
	"""One payment row as a line: "₹ 10,000.00 on 01-12-2026 · NEFT / RTGS · Ref UTR123"."""
	row = row or {}
	text = frappe.format_value(row.get("amount"), {"fieldtype": "Currency"})
	if row.get("received_on"):
		text += " " + _("on {0}").format(frappe.format_value(row.get("received_on"), {"fieldtype": "Date"}))
	parts = [text]
	if row.get("mode"):
		parts.append(row["mode"])
	if row.get("reference_no"):
		parts.append(_("Ref {0}").format(row["reference_no"]))
	return " · ".join(parts)


def _payment_value(field, value):
	# the Version log already keeps a changed row's values formatted ("₹ 20,000.00"); only raw numbers / dates
	# (e.g. a 0 Frappe keeps unformatted) are formatted here
	if value in (None, ""):
		return ""
	if isinstance(value, int | float):
		return frappe.format_value(value, {"fieldtype": PAYMENT_FIELDTYPES.get(field, "Data")})
	return cstr(value)


def payment_changes(data):
	"""[[label, old, new]] for the Payments Received rows of one Version entry."""
	out = []
	for table, row in data.get("added") or []:
		if table == "payments":
			out.append([_("Payment received"), "", _payment_text(row)])
	for entry in data.get("row_changed") or []:
		# [table, row index from 0, row name, [[field, old, new]]] (frappe.core.doctype.version.version.get_diff)
		table, idx, changes = entry[0], cint(entry[1]) + 1, entry[-1]
		if table != "payments":
			continue
		for field, old, new in changes or []:
			if field in PAYMENT_FIELDS:
				label = _("Payment {0}: {1}").format(idx, _(PAYMENT_FIELDS[field]))
				out.append([label, _payment_value(field, old), _payment_value(field, new)])
	for table, row in data.get("removed") or []:
		if table == "payments":
			out.append([_("Payment removed"), _payment_text(row), ""])
	return out


# Date: 2026-12-19
def _show(df, value, names):
	"""A value as the history shows it: dates formatted, a login as its person's name, long text cut."""
	if value in (None, ""):
		return "—"
	if df and df.fieldtype in ("Datetime", "Date"):
		return frappe.format(value, df)
	if df and df.fieldtype == "Link" and df.options == "User":
		return names(value)
	# 2026-12-23: an amount Frappe kept unformatted (0 is stored as "0.0") shown like the others ("₹ 0.00")
	if df and df.fieldtype == "Currency" and re.fullmatch(r"-?\d+(\.\d+)?", cstr(value)):
		return frappe.format_value(float(value), {"fieldtype": "Currency"})
	text = cstr(value)
	return text if len(text) <= 80 else text[:77] + "..."


# Date: 2026-12-19
@frappe.whitelist()
def get_work_order_history(work_order):
	"""Everything that happened to a work order, oldest first: created, each stage move and field edit
	(from the Version log) with who and when.

	Each event: {on, user, user_name, kind ('created' | 'stage' | 'edit'), stage_from, stage_to,
	changes: [[label, old, new]]}."""
	doc = frappe.get_doc(DOCTYPE, work_order)
	doc.check_permission("read")
	meta = doc.meta
	cache = {}

	def name_of(user):
		if user not in cache:
			cache[user] = frappe.utils.get_fullname(user) if user else ""
		return cache[user]

	def can_read(fieldname, df):
		# permission levels: Billing (5 / 6) is closed to Project Head, see ftth_stages.FIELD_LEVELS
		return df is None or doc.has_permlevel_access_to(fieldname, df=df, permission_type="read")

	events = [{"on": get_datetime_str(doc.creation), "user": doc.owner, "user_name": name_of(doc.owner),
		"kind": "created", "changes": []}]

	# Database: every saved change of this work order, oldest first (Version, written by track_changes)
	for v in frappe.get_all("Version", filters={"ref_doctype": DOCTYPE, "docname": work_order},
			fields=["owner", "creation", "data"], order_by="creation asc"):
		try:
			data = json.loads(v.data or "{}")
		except ValueError:
			continue  # an unreadable entry is skipped, the rest of the history still shows
		ev = {"on": get_datetime_str(v.creation), "user": v.owner, "user_name": name_of(v.owner),
			"kind": "edit", "changes": []}
		for field, old, new in data.get("changed") or []:
			if field in HISTORY_SKIP:
				continue
			df = meta.get_field(field)
			if not can_read(field, df):
				continue
			if field == "stage":
				ev.update(kind="stage", stage_from=old, stage_to=new)
				continue
			label = _(df.label) if df and df.label else field
			if df and df.fieldtype in LONG_TEXT and max(len(cstr(old)), len(cstr(new))) > 80:
				ev["changes"].append([label, "", _("text changed")])
			else:
				ev["changes"].append([label, _show(df, old, name_of), _show(df, new, name_of)])
		# 2026-12-23: Payments Received rows (child rows are in added / removed / row_changed, not "changed")
		if can_read("payments", meta.get_field("payments")):
			ev["changes"] += payment_changes(data)
		if ev["kind"] == "stage" or ev["changes"]:
			events.append(ev)

	events.sort(key=lambda e: e["on"])
	return events
