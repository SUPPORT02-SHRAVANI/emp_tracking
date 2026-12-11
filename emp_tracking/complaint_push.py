# ---------------------------------------------------------------------------------------------
# Complaint Information: phone notification to the assigned Rider / Splicer
#
# Created 2026-11-30 (user's request: when the NOC executive or Area Manager assigns a complaint
# to a Splicer and Rider, their phone gets a notification with the complaint's information, and
# the app opens the complaint with its route).
#
# How it works
#   1. hooks.py runs on_update() after every save of a Complaint Information.
#   2. When the complaint is "Assigned to Maintenance Team" (waiting for the field team to
#      accept) and a person was newly put on it (Rider, Splicer, 2nd Rider, 2nd Splicer), or the
#      complaint just reached that step, those people are notified. Vendor complaints are skipped:
#      a vendor sends its own people (clear_people_for_vendor in complaint_information.py).
#   3. The push is queued and sent after the save commits, so a slow or failed push never slows
#      down or fails the save.
#   4. Each phone's Expo push token is on its Employee (custom_expo_push_token, saved by the
#      EmployeeTracker app). The push goes through Expo's push service (exp.host), which hands it
#      to Firebase Cloud Messaging for Android.
#   5. A comment on the complaint records who was notified and who has no app token yet.
#
# The app also checks for new complaints itself and shows the same notification while it runs,
# so riders are told even before Firebase is set up for the APK.
#
# Change log
#   2026-11-30  File created.
#   2026-12-10  send_expo(label=...) so app_push.py's errors are not titled "Complaint push".
# ---------------------------------------------------------------------------------------------

import frappe
import requests
from frappe import _

EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"

# Same step as AWAITING_ACCEPTANCE in complaint_information.py: the field team must accept it.
NOTIFY_STATE = "Assigned to Maintenance Team"

# The person fields of a complaint and the role each one names.
PEOPLE_FIELDS = {
	"rider": "Rider",
	"splicer": "Splicer",
	"second_rider": "2nd Rider",
	"second_splicer": "2nd Splicer",
}

TOKEN_FIELD = "custom_expo_push_token"


# Date: 2026-11-30
def on_update(doc, method=None):
	"""Complaint saved: queue a phone notification for each newly assigned Rider / Splicer."""
	if doc.workflow_state != NOTIFY_STATE or doc.mapped_vendor:
		return
	before = doc.get_doc_before_save()
	reached_step = not before or before.workflow_state != doc.workflow_state
	recipients = {}
	for field, role in PEOPLE_FIELDS.items():
		employee = doc.get(field)
		if not employee or employee in recipients:
			continue
		# Everyone when the complaint has just been assigned; otherwise only a newly added person,
		# so editing remarks on an assigned complaint doesn't notify the team again.
		if reached_step or before.get(field) != employee:
			recipients[employee] = role
	if not recipients:
		return
	frappe.enqueue(
		"emp_tracking.complaint_push.send_assignment_push",
		queue="short",
		enqueue_after_commit=True,
		complaint=doc.name,
		recipients=recipients,
	)


# Date: 2026-11-30
def send_assignment_push(complaint, recipients):
	"""Background job: send the "new complaint assigned" push to each recipient's phone.

	recipients: {employee: role}. Records the outcome as a comment on the complaint.
	"""
	doc = frappe.get_doc("Complaint Information", complaint)
	if doc.workflow_state != NOTIFY_STATE:
		return  # accepted, rejected or moved on before the job ran: nothing to announce

	tokens = employee_tokens(list(recipients))
	messages, sent_to, no_app = [], [], []
	for employee, role in recipients.items():
		token = tokens.get(employee)
		if not token:
			no_app.append(employee)
			continue
		messages.append(build_message(doc, token, role))
		sent_to.append(f"{employee} ({role})")

	failed = send_expo(messages) if messages else []

	parts = []
	if sent_to:
		parts.append(_("Phone notification sent to {0}").format(", ".join(sent_to)))
	if no_app:
		parts.append(_("no phone app registered for {0}").format(", ".join(no_app)))
	if failed:
		parts.append(_("{0} notification(s) failed, see Error Log").format(len(failed)))
	if parts:
		doc.add_comment("Info", "; ".join(parts))


# Date: 2026-11-30
def build_message(doc, token, role):
	"""One Expo push message: what, where, and the complaint ID for the app to open it."""
	place = doc.society_name if doc.complaint_type == "FTTH" else doc.section
	place = place or doc.location or doc.area
	title = _("New complaint: {0}").format(" · ".join(filter(None, [doc.operatorcustomer, doc.complaint_type])) or doc.name)
	lines = [
		place,
		_("INC {0}").format(doc.incident_number) if doc.incident_number else None,
		_("You: {0}").format(_(role)),
		doc.assignment_remarks,
	]
	return {
		"to": token,
		"title": title,
		"body": "\n".join(str(line) for line in lines if line),
		"sound": "default",
		"priority": "high",
		# The app creates this Android channel (utils/pushNotifications.js).
		"channelId": "default",
		# The app opens this complaint when the notification is tapped.
		"data": {"type": "field_job", "complaint": doc.name},
	}


# Date: 2026-11-30
def employee_tokens(employees):
	"""{employee: Expo push token} for the given employees that have one."""
	if not employees or not frappe.db.has_column("Employee", TOKEN_FIELD):
		return {}
	rows = frappe.get_all(
		"Employee", filters={"name": ["in", employees]}, fields=["name", TOKEN_FIELD], ignore_permissions=True
	)
	return {r.name: r.get(TOKEN_FIELD) for r in rows if (r.get(TOKEN_FIELD) or "").startswith("ExponentPushToken")}


# Date: 2026-11-30
def send_expo(messages, label="Complaint push"):
	"""POST the messages to Expo's push service. Returns the ones that failed (logged in Error Log).

	label: start of the Error Log title (2026-12-10: app_push.py passes "App push")."""
	try:
		response = requests.post(
			EXPO_PUSH_URL,
			json=messages,
			headers={"Accept": "application/json", "Content-Type": "application/json"},
			timeout=20,
		)
		response.raise_for_status()
		tickets = response.json().get("data") or []
	except Exception:
		frappe.log_error(title=f"{label}: Expo request failed", message=frappe.get_traceback())
		return messages
	# Expo answers one ticket per message, in order: {"status": "ok"} or {"status": "error", ...}
	failed = [(m, t) for m, t in zip(messages, tickets) if t.get("status") != "ok"]
	if failed:
		frappe.log_error(
			title=f"{label}: Expo rejected a notification",
			message=frappe.as_json([{"to": m["to"], "ticket": t} for m, t in failed], indent=1),
		)
	return [m for m, _t in failed]


# Date: 2026-11-30
@frappe.whitelist()
def send_test_push(employee):
	"""System Manager: send a test notification to one employee's phone, to check the setup.

	Returns Expo's answer so a missing Firebase setup (e.g. "InvalidCredentials") is visible.
	"""
	frappe.only_for("System Manager")
	token = employee_tokens([employee]).get(employee)
	if not token:
		frappe.throw(_("{0} has no phone app registered yet (open the app once and allow notifications)").format(employee))
	response = requests.post(
		EXPO_PUSH_URL,
		json=[{"to": token, "title": _("Test notification"), "body": _("Complaint notifications are working."),
			"sound": "default", "priority": "high", "channelId": "default"}],
		timeout=20,
	)
	return response.json()
