# Pending work first in the Complaint Information and FTTH Work Order lists
# Created: 2026-12-26
#
# User: "whichever complain or wo is pending keep it up in list". Each record carries a hidden, indexed
# Check "is_pending" (1 = still open). The list scripts (complaint_information_list.js,
# public/js/ftth_work_order_list.js) put "is_pending desc" in front of the sort the user picked, so open
# records come first and the chosen sort still orders each group.
#
# Done = complaint Resolved / Closed (DONE_STATES of the NOC import); work order stage Closed or
# Cancelled, or status Cancelled. Everything else is pending.
#
# Change history:
#   2026-12-26  Created.
#   2026-12-30  Fiber Restored counts as done: it now comes after the operator's confirmation, where Resolved was.

import frappe

COMPLAINT_DONE = ("Fiber Restored", "Resolved", "Closed")
WO_DONE_STAGES = ("Closed", "Cancelled")


def is_pending(doc):
	"""1 if the record still needs work, else 0."""
	if doc.doctype == "Complaint Information":
		return 0 if doc.get("workflow_state") in COMPLAINT_DONE else 1
	return 0 if (doc.get("stage") in WO_DONE_STAGES or doc.get("status") == "Cancelled") else 1


def before_save(doc, method=None):
	"""doc_events before_save (after validate, where the work order's stage is moved on)."""
	doc.is_pending = is_pending(doc)


def after_migrate():
	"""Bring every row in line in one query per table: the first fill after the field is added, and a
	repair for rows changed without a save (frappe.db.set_value, imports with ignore_validate)."""
	for doctype, sql in (
		("Complaint Information",
		 "update `tabComplaint Information` set is_pending = if(ifnull(workflow_state, '') in %(done)s, 0, 1)"),
		("FTTH Work Order",
		 "update `tabFTTH Work Order` set is_pending = if(ifnull(stage, '') in %(stages)s or ifnull(status, '') = 'Cancelled', 0, 1)"),
	):
		if not frappe.db.has_column(doctype, "is_pending"):
			continue
		frappe.db.sql(sql, {"done": COMPLAINT_DONE, "stages": WO_DONE_STAGES})
	frappe.db.commit()
