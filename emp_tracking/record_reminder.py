# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# Reminders on a complaint or work order. Created 2026-12-28.
# User: "also something like this for creating a reminder"; chosen: a reminder on a record ("remind me / remind
# someone on <date> about this").
#
# How it works
#   - "Set Reminder" on the Complaint / Work Order form (public/js/record_reminder.js) calls set_reminder():
#     when, whom (default: yourself; any enabled desk user) and a note. A Record Reminder is saved.
#   - send_due_reminders() runs every 5 minutes (hooks.py scheduler_events): each pending reminder whose time
#     has come gives that person a desk bell on the record and a phone push (their login's app token, else
#     their Employee's), then is marked Sent.
#   - Frappe's own Reminder doctype is not used: it reminds only the person who sets it, and has no phone push.
#   - Anyone who can open the record may set a reminder on it; the reminder's owner, the person reminded and
#     a System Manager may cancel it. The person reminded still needs permission to open the record.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.utils import add_to_date, get_datetime, now_datetime

REMINDER = "Record Reminder"
# the forms that have "Set Reminder" (public/js/record_reminder.js)
REMINDER_DOCTYPES = ("Complaint Information", "FTTH Work Order")


def _check_record(reference_doctype, reference_name):
	if reference_doctype not in REMINDER_DOCTYPES:
		frappe.throw(_("Reminders can be set on complaints and work orders only."))
	frappe.get_doc(reference_doctype, reference_name).check_permission("read")


# Date: 2026-12-28
@frappe.whitelist(methods=["POST"])
def set_reminder(reference_doctype, reference_name, remind_at, for_user=None, note=None):
	"""Saves a reminder on a record the user can open; returns its name."""
	_check_record(reference_doctype, reference_name)
	when = get_datetime(remind_at)
	if when < add_to_date(now_datetime(), minutes=-1):
		frappe.throw(_("Pick a time in the future."))
	for_user = for_user or frappe.session.user
	if for_user in ("Guest", "Administrator") and for_user != frappe.session.user:
		frappe.throw(_("Pick a person to remind."))
	if not frappe.db.get_value("User", {"name": for_user, "enabled": 1, "user_type": "System User"}):
		frappe.throw(_("{0} is not an active desk user.").format(for_user))
	doc = frappe.get_doc({
		"doctype": REMINDER, "reference_doctype": reference_doctype, "reference_name": reference_name,
		"remind_at": when, "for_user": for_user, "note": (note or "").strip()[:500], "status": "Pending",
	}).insert(ignore_permissions=True)
	return doc.name


# Date: 2026-12-28
@frappe.whitelist()
def get_reminders(reference_doctype, reference_name):
	"""Pending reminders on a record that concern the user (set by them or for them; all for a System Manager)."""
	_check_record(reference_doctype, reference_name)
	filters = {"reference_doctype": reference_doctype, "reference_name": reference_name, "status": "Pending"}
	rows = frappe.get_all(REMINDER, filters=filters, fields=["name", "remind_at", "for_user", "note", "owner"],
		order_by="remind_at asc", ignore_permissions=True)
	user = frappe.session.user
	if "System Manager" not in frappe.get_roles(user):
		rows = [r for r in rows if user in (r.owner, r.for_user)]
	for r in rows:
		r.for_name = frappe.utils.get_fullname(r.for_user)
	return rows


# Date: 2026-12-28
@frappe.whitelist(methods=["POST"])
def cancel_reminder(name):
	row = frappe.db.get_value(REMINDER, name, ["owner", "for_user", "status"], as_dict=True)
	if not row:
		frappe.throw(_("Reminder {0} not found.").format(name))
	user = frappe.session.user
	if user not in (row.owner, row.for_user) and "System Manager" not in frappe.get_roles(user):
		frappe.throw(_("Only the person who set the reminder, or the person reminded, may cancel it."), frappe.PermissionError)
	if row.status == "Pending":
		frappe.db.set_value(REMINDER, name, "status", "Cancelled")


# Date: 2026-12-28
def send_due_reminders():
	"""Scheduler, every 5 minutes: bell + phone push for each pending reminder whose time has come."""
	due = frappe.get_all(REMINDER, filters={"status": "Pending", "remind_at": ["<=", now_datetime()]},
		fields=["name", "reference_doctype", "reference_name", "for_user", "note", "owner"], limit=500)
	for r in due:
		try:
			_send(r)
			frappe.db.set_value(REMINDER, r.name, {"status": "Sent", "sent_on": now_datetime()})
			frappe.db.commit()  # one reminder at a time: a later failure does not send the earlier ones again
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"Record Reminder {r.name} not sent")


def _send(r):
	from emp_tracking.app_push import send_push, user_tokens
	from emp_tracking.complaint_push import employee_tokens

	who = "" if r.owner == r.for_user else _(" (from {0})").format(frappe.utils.get_fullname(r.owner))
	subject = _("Reminder: {0}{1}").format(r.reference_name, who)
	if r.note:
		subject += f": {r.note}"
	frappe.get_doc({
		"doctype": "Notification Log", "for_user": r.for_user, "type": "Alert", "from_user": r.owner,
		"document_type": r.reference_doctype, "document_name": r.reference_name, "subject": subject[:140],
	}).insert(ignore_permissions=True)
	tokens = list(user_tokens([r.for_user]).values())
	if not tokens:
		employees = frappe.get_all("Employee", filters={"user_id": r.for_user}, pluck="name")
		tokens = list(employee_tokens(employees).values())
	if tokens:
		kind = "complaint" if r.reference_doctype == "Complaint Information" else "work_order"
		send_push(tokens, _("Reminder: {0}").format(r.reference_name), r.note or _(r.reference_doctype),
			{"type": kind, "complaint" if kind == "complaint" else "work_order": r.reference_name})
