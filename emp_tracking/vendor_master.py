# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# "Use this vendor in master data too?" Created 2026-12-30.
#
# User (screenshot of FTTH Master Data, many rows with an empty Vendor): "if someone enters the vendor name while
# filling the work order or NOC anything, then it should ask, should we use the same vendor in master data or not";
# chose both masters.
#
#   - FTTH Work Order "Vendor" (ibd_team, an OH Vendor) -> the site's FTTH Master Data row (Vendor + Vendor No),
#     the row close_sync.find_master_row finds (WO number, else RKBG Link ID, else End Location under the GIS).
#   - Complaint Information "Mapped Vendor" (a Maintenance Vendor) -> its LINKID's Network Link (Mapped Vendor).
#
# The form asks after it is saved with a changed vendor (vendor_master_check); "Yes" calls vendor_master_apply.
# Both read the vendor from the SAVED document, never from the browser, and need write access to it; the master is
# written with ignore_permissions (an Area Manager may not edit the master itself), only that one field, with a
# comment on the master saying who and from where.
#
# Change log
#   2026-12-30  Team (Vendor) too (user, screenshot of Team (Vendor) "A S Enterprises": "this is not asking if want to
#               change in master also?"): work order vendor_team -> FTTH Master Data "Team" (the sheet's Team column,
#               where the vendor names stand), next to ibd_team -> "Vendor". `field` says which one changed. When the
#               site has no Master Data row, the check says so (no_master) and the form shows a short note.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _

WORK_ORDER = "FTTH Work Order"
COMPLAINT = "Complaint Information"
# work order field -> FTTH Master Data field it is offered for (+ its label for the question)
WO_FIELDS = {"ibd_team": ("ibd_team", "Vendor"), "vendor_team": ("team", "Team")}


# Date: 2026-12-30
def _target(doc, field=None):
	"""(master doctype, master name, {field: new value}, current vendor, source vendor, master column label) or None.
	For a work order, `field` is ibd_team (default) or vendor_team."""
	if doc.doctype == WORK_ORDER:
		from emp_tracking.ftth.close_sync import find_master_row

		field = field if field in WO_FIELDS else "ibd_team"
		master_field, label = WO_FIELDS[field]
		vendor = doc.get(field)
		name = find_master_row(doc) if vendor else None
		if not name:
			return None
		current = frappe.db.get_value("FTTH Master Data", name, master_field)
		values = {master_field: vendor}
		if field == "ibd_team":
			values["ibd_team_no"] = frappe.db.get_value("OH Vendor", vendor, "contact_no")
		return "FTTH Master Data", name, values, current, vendor, label
	if doc.doctype == COMPLAINT:
		vendor = doc.get("mapped_vendor")
		if not vendor or not doc.get("linkid") or not frappe.db.exists("Network Link", doc.linkid):
			return None
		current = frappe.db.get_value("Network Link", doc.linkid, "mapped_vendor")
		return "Network Link", doc.linkid, {"mapped_vendor": vendor}, current, vendor, "Mapped Vendor"
	return None


def _source(doctype, name):
	if doctype not in (WORK_ORDER, COMPLAINT):
		frappe.throw(_("Unknown form {0}").format(frappe.utils.cstr(doctype)[:60]))
	doc = frappe.get_doc(doctype, name)
	doc.check_permission("write")
	return doc


# Date: 2026-12-30
@frappe.whitelist()
def vendor_master_check(doctype=None, name=None, field=None):
	"""After a save with a changed vendor: what to ask, {} when the master already has it, or {"no_master": 1}
	when the vendor is set but there is no master row / link to put it in. {master, master_name, label, current,
	vendor}. `field`: for a work order, ibd_team or vendor_team."""
	doc = _source(doctype, name)
	target = _target(doc, field)
	if not target:
		vendor = doc.get(field if doc.doctype == WORK_ORDER and field in WO_FIELDS else
			("ibd_team" if doc.doctype == WORK_ORDER else "mapped_vendor"))
		return {"no_master": 1} if vendor else {}
	master, master_name, _values, current, vendor, label = target
	if (current or "").strip() == (vendor or "").strip():
		return {}
	return {"master": master, "master_name": master_name, "label": label, "current": current or "", "vendor": vendor}


# Date: 2026-12-30
@frappe.whitelist(methods=["POST"])
def vendor_master_apply(doctype=None, name=None, field=None):
	"""The user said Yes: write the saved document's vendor into the master (only the vendor field(s))."""
	doc = _source(doctype, name)
	target = _target(doc, field)
	if not target:
		frappe.throw(_("No master data found for {0}").format(doc.name))
	master, master_name, values, current, vendor, label = target
	frappe.db.set_value(master, master_name, values)  # straight write: no master validation / hooks needed for one field
	frappe.get_doc(master, master_name).add_comment("Info", _("{0}: {1} → {2}, from {3} {4} by {5}").format(
		_(label), current or "—", vendor, _(doc.doctype), doc.name, frappe.session.user))
	return {"master": master, "master_name": master_name, "vendor": vendor}
