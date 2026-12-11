# ---------------------------------------------------------------------------------------------
# OH Field mobile app: push notifications for leave and approval requests
#
# Created 2026-12-10 (user's request: "add notifications too").
#
# What is sent
#   - Leave decided: when a Leave Application is submitted as Approved or Rejected (from the app's
#     Approvals screen or from Frappe desk), the employee's phone is told.
#   - Manager, new request: when an employee applies for leave, asks for a home location, or asks
#     for an attendance regularization, their manager's phone is told.
#
# Who counts as "their manager"
#   1. The employee's Reports To (that Employee's phone, and the phone of its User, if linked).
#   2. The request's own approver: Leave Approver on a Leave Application, Approver on a home location.
#   3. Managers who use the app's manager login without being linked to an Employee: they see every
#      employee in the app, so they hear about every request. Those are the Users that have a push
#      token (custom_expo_push_token on User, saved by save_user_push_token) and no Employee.
#
# Tokens: employees' phones are on Employee.custom_expo_push_token (saved by the app at sign-in);
# manager logins' phones on User.custom_expo_push_token (custom field made in setup.after_migrate).
# Sending reuses complaint_push.send_expo (Expo's push service, which uses Firebase for Android).
# Every push is queued after the save commits, so a slow or failed push never affects the save.
#
# Change log
#   2026-12-10  File created.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.utils import flt, formatdate

from emp_tracking.complaint_push import TOKEN_FIELD, employee_tokens, send_expo


def _valid(token):
	return (token or "").startswith("ExponentPushToken")


# Date: 2026-12-10
def user_tokens(users):
	"""{user: token} for the given Users that have a phone token."""
	users = [u for u in set(users or []) if u]
	if not users or not frappe.db.has_column("User", TOKEN_FIELD):
		return {}
	rows = frappe.get_all("User", filters={"name": ["in", users]}, fields=["name", TOKEN_FIELD], ignore_permissions=True)
	return {r.name: r.get(TOKEN_FIELD) for r in rows if _valid(r.get(TOKEN_FIELD))}


# Date: 2026-12-10
def unlinked_manager_tokens():
	"""Tokens of manager logins not linked to an Employee (they see every employee in the app)."""
	if not frappe.db.has_column("User", TOKEN_FIELD):
		return []
	rows = frappe.get_all(
		"User", filters={TOKEN_FIELD: ["like", "ExponentPushToken%"], "enabled": 1},
		fields=["name", TOKEN_FIELD], ignore_permissions=True,
	)
	linked = set(frappe.get_all("Employee", filters={"user_id": ["in", [r.name for r in rows] or [""]]}, pluck="user_id",
		ignore_permissions=True))
	return [r.get(TOKEN_FIELD) for r in rows if r.name not in linked]


# Date: 2026-12-10
def manager_tokens(employee, approver_users=()):
	"""Phone tokens of everyone who should hear about this employee's request (see header)."""
	tokens = set()
	reports_to = frappe.db.get_value("Employee", employee, "reports_to")
	if reports_to:
		tokens.update(employee_tokens([reports_to]).values())
		manager_user = frappe.db.get_value("Employee", reports_to, "user_id")
		if manager_user:
			approver_users = [*approver_users, manager_user]
	tokens.update(user_tokens(approver_users).values())
	tokens.update(unlinked_manager_tokens())
	# The employee never gets their own request as a "new request" alert.
	tokens.discard(employee_tokens([employee]).get(employee))
	return [t for t in tokens if _valid(t)]


def _message(token, title, body, data):
	return {"to": token, "title": title, "body": body, "sound": "default", "priority": "high",
		"channelId": "default", "data": data}


# Date: 2026-12-10
def send_push(tokens, title, body, data):
	"""Background job: one notification to each token (failures go to the Error Log)."""
	messages = [_message(t, title, body, data) for t in dict.fromkeys(tokens) if _valid(t)]
	if messages:
		send_expo(messages, label="App push")


def _queue(tokens, title, body, data):
	if tokens:
		frappe.enqueue("emp_tracking.app_push.send_push", queue="short", enqueue_after_commit=True,
			tokens=list(tokens), title=title, body=body, data=data)


def _name(employee, employee_name=None):
	return employee_name or frappe.db.get_value("Employee", employee, "employee_name") or employee


def _days(doc):
	days = doc.get("total_leave_days")
	span = formatdate(doc.from_date)
	if doc.to_date and doc.to_date != doc.from_date:
		span += " – " + formatdate(doc.to_date)
	return f"{span} ({flt(days, 1):g} {_('day') if days == 1 else _('days')})" if days else span


# ---- Leave Application ----------------------------------------------------------------------

# Date: 2026-12-10
def leave_after_insert(doc, method=None):
	"""New leave application (status Open): tell the manager(s)."""
	if doc.status != "Open":
		return
	_queue(
		manager_tokens(doc.employee, [doc.leave_approver] if doc.get("leave_approver") else []),
		_("Leave request: {0}").format(_name(doc.employee, doc.employee_name)),
		f"{doc.leave_type} · {_days(doc)}" + (f"\n{doc.description}" if doc.get("description") else ""),
		{"type": "approval", "kind": "leave", "name": doc.name},
	)


# Date: 2026-12-10
def leave_on_submit(doc, method=None):
	"""Leave approved or rejected (submitted): tell the employee."""
	if doc.status not in ("Approved", "Rejected"):
		return
	token = employee_tokens([doc.employee]).get(doc.employee)
	title = _("Leave approved") if doc.status == "Approved" else _("Leave rejected")
	_queue([token] if token else [], title, f"{doc.leave_type} · {_days(doc)}",
		{"type": "leave_decided", "name": doc.name, "status": doc.status})


# ---- Employee Home Location / Employee Regularization Request -------------------------------

# Date: 2026-12-10
def home_location_after_insert(doc, method=None):
	"""Home location sent for approval: tell the manager(s). (The app re-creates the record on each request.)"""
	if doc.get("approval_status") != "Pending":
		return
	_queue(
		manager_tokens(doc.employee, [doc.approver] if doc.get("approver") else []),
		_("Home location request: {0}").format(_name(doc.employee, doc.get("employee_name"))),
		doc.get("address") or _("New home location waiting for approval"),
		{"type": "approval", "kind": "home", "name": doc.name},
	)


# Date: 2026-12-10
def regularization_after_insert(doc, method=None):
	"""Attendance regularization requested: tell the manager(s)."""
	if doc.get("status") != "Pending":
		return
	times = " – ".join(str(t)[:5] for t in (doc.get("checkin_time"), doc.get("checkout_time")) if t)
	_queue(
		manager_tokens(doc.employee),
		_("Regularization request: {0}").format(_name(doc.employee, doc.get("employee_name"))),
		" · ".join(filter(None, [formatdate(doc.date) if doc.get("date") else None, _(doc.reason or ""), times])),
		{"type": "approval", "kind": "regularization", "name": doc.name},
	)


# ---- token from the manager login -----------------------------------------------------------

# Date: 2026-12-10
@frappe.whitelist(methods=["POST"])
def save_user_push_token(token=None):
	"""The app's manager login saves its phone token on the signed-in User (only their own record).

	An empty token clears it (e.g. on log out), so a phone that signed out stops getting alerts.
	"""
	user = frappe.session.user
	if user in ("Guest", "Administrator") or not frappe.db.has_column("User", TOKEN_FIELD):
		return False
	if token and not _valid(token):
		frappe.throw(_("Not an Expo push token"))
	frappe.db.set_value("User", user, TOKEN_FIELD, token or None, update_modified=False)
	return True
