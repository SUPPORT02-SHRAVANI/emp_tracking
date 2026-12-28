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
#   2026-12-12  Role names: Splicer, Assistant Splicer (was Rider), 2nd Splicer, 2nd Assistant Splicer.
#   2026-12-12  Area Managers: at "Assigned to Area Manager" the manager of the team area and of the
#               2nd Team Area (complaint between two areas) get a phone push and a desk bell
#               (notify_area_managers / send_area_manager_alert). on_update calls both notifications.
#   2026-12-15  The field team's push plays the app's complaint alert tone: Android channel
#               "complaints" + sound "complaint_alert.wav" (user's request: notification with sound).
#   2026-12-26  "Send to Area Manager" notifies the Area Manager picked on the complaint (its Area Manager
#               and login), not the team area's usual manager, and also when the complaint has no team
#               area (user: "when selected area manager and clicked send to area manager it should go
#               to area manager"; Amar got no bell). The 2nd Team Area's manager is told as before.
#   2026-12-28  The assigned field team (Splicer, Assistant Splicer, 2nd ones) also gets a desk bell on
#               their own login, not only the phone push (user: "anyone who has assigned a task should
#               be notified").
#   2026-12-28  Every other stage change (Accepted, Rejected, In Progress, Fiber Restored, Awaiting Operator
#               Confirmation, Resolved, Closed, NOC Verification): bell + phone push to the people on the
#               complaint, the NOC user who logged it, its Area Manager and its field team, but not the person
#               who made the change (notify_stage_change / send_stage_alert). User: "notification after every
#               stage to that particular concerned people".
# ---------------------------------------------------------------------------------------------

import frappe
import requests
from frappe import _

EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"

# Date: 2026-12-15
# Created by the app (utils/pushNotifications.js, from app version 1.1.0). On Android the channel
# decides the sound; "sound" names the same bundled file for iOS. An older app without this channel
# still shows the push on its fallback channel with the phone's normal sound.
COMPLAINT_CHANNEL_ID = "complaints"
COMPLAINT_SOUND = "complaint_alert.wav"

# Same step as AWAITING_ACCEPTANCE in complaint_information.py: the field team must accept it.
NOTIFY_STATE = "Assigned to Maintenance Team"

# The person fields of a complaint and the role each one names.
# 2026-12-12: Splicer first; "Rider" is called Assistant Splicer now (user)
PEOPLE_FIELDS = {
	"splicer": "Splicer",
	"rider": "Assistant Splicer",
	"second_splicer": "2nd Splicer",
	"second_rider": "2nd Assistant Splicer",
}

TOKEN_FIELD = "custom_expo_push_token"


# Date: 2026-11-30 (2026-12-12: also the Area Managers, notify_area_managers)
def on_update(doc, method=None):
	"""Complaint saved: tell the Area Manager(s) and the newly assigned field team.
	2026-12-28: every other stage change is told to the people on the complaint (notify_stage_change)."""
	notify_area_managers(doc)
	notify_field_team(doc)
	notify_stage_change(doc)


# Date: 2026-12-28
# The two steps above have their own, more detailed alerts (needs a team / assigned to you).
OWN_ALERT_STATES = ("Assigned to Area Manager", NOTIFY_STATE)


def notify_stage_change(doc):
	"""The complaint moved to another stage (Accepted, Rejected, In Progress, Fiber Restored, Awaiting
	Operator Confirmation, Resolved, Closed, NOC Verification): queue a bell + phone push to the people
	on it. User: "notification after every stage to that particular concerned people"."""
	before = doc.get_doc_before_save()
	if not before or before.workflow_state == doc.workflow_state or not doc.workflow_state:
		return
	if doc.workflow_state in OWN_ALERT_STATES:
		return
	frappe.enqueue(
		"emp_tracking.complaint_push.send_stage_alert",
		queue="short",
		enqueue_after_commit=True,
		complaint=doc.name,
		state=doc.workflow_state,
		previous=before.workflow_state,
		actor=frappe.session.user,
	)


# Date: 2026-12-28
def stage_people(doc):
	"""{login: label} of the people concerned with a complaint: the NOC user who logged it, its Area
	Manager (login) and its field team (Splicer, Assistant Splicer and the 2nd ones, by their Employee's
	User ID). Only enabled logins; Administrator / Guest left out."""
	people = {}
	if doc.owner:
		people[doc.owner] = _("NOC")
	if doc.area_manager:
		people[doc.area_manager] = _("Area Manager")
	team = {doc.get(f): role for f, role in PEOPLE_FIELDS.items() if doc.get(f)}
	if team:
		for employee, user in frappe.get_all("Employee", filters={"name": ["in", list(team)]},
				fields=["name", "user_id"], as_list=True):
			if user:
				people[user] = _(team[employee])
	enabled = set(frappe.get_all("User", filters={"name": ["in", list(people)], "enabled": 1}, pluck="name"))
	return {u: label for u, label in people.items() if u in enabled and u not in ("Administrator", "Guest")}


# Date: 2026-12-28
def send_stage_alert(complaint, state, previous=None, actor=None):
	"""Background job: bell on each concerned person's login and a push to their phone app (login's token,
	or their Employee's for the field team); the person who made the change is not told. A comment records
	who was told. Skipped when the complaint has moved on again before the job ran."""
	from emp_tracking.app_push import user_tokens

	doc = frappe.get_doc("Complaint Information", complaint)
	if doc.workflow_state != state:
		return
	people = stage_people(doc)
	people.pop(actor, None)
	if not people:
		return

	from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification

	subject = _("Complaint {0}: {1}").format(doc.name, _(state))
	enqueue_create_notification(list(people), {
		"type": "Alert", "document_type": doc.doctype, "document_name": doc.name,
		"subject": subject, "from_user": actor if actor and actor != "Guest" else "Administrator",
	})

	# phone push: a login's own token, else (field team) their Employee's token
	tokens = user_tokens(list(people))
	missing = [u for u in people if u not in tokens]
	if missing:
		rows = frappe.get_all("Employee", filters={"user_id": ["in", missing]}, fields=["name", "user_id"])
		by_employee = employee_tokens([r.name for r in rows])
		for r in rows:
			if by_employee.get(r.name):
				tokens[r.user_id] = by_employee[r.name]
	place = (doc.society_name if doc.complaint_type == "FTTH" else doc.section) or doc.location or doc.area
	messages = [{
		"to": token,
		"title": subject,
		"body": "\n".join(str(x) for x in [_("{0} → {1}").format(_(previous), _(state)) if previous else None,
			place, doc.incident_number] if x),
		"sound": "default",
		"priority": "high",
		"channelId": "default",
		"data": {"type": "complaint", "complaint": doc.name},
	} for token in dict.fromkeys(tokens.values())]
	failed = send_expo(messages) if messages else []

	note = _("{0}: notified {1}").format(_(state), ", ".join(f"{u} ({label})" for u, label in people.items()))
	if failed:
		note += "; " + _("{0} notification(s) failed, see Error Log").format(len(failed))
	doc.add_comment("Info", note)


# Date: 2026-12-12
# The complaint waits for its Area Manager to assign a team (OHP Maintenance Workflow).
AREA_MANAGER_STATE = "Assigned to Area Manager"


def notify_area_managers(doc):
	"""Complaint reached "Assigned to Area Manager": the manager of its team area and, when it lies
	between two areas, the manager of its 2nd Team Area are told (user: "if complaint lies between
	two areas then both area managers should be notified"). A 2nd Team Area added later at this step
	tells only that new manager. Each gets a phone push (their Employee's app, and their login's)
	and a desk bell notification on their login, if they have one."""
	if doc.workflow_state != AREA_MANAGER_STATE:
		return
	before = doc.get_doc_before_save()
	reached_step = not before or before.workflow_state != doc.workflow_state
	# 2026-12-26: on reaching the step, the Area Manager picked on the complaint (primary); the 2nd
	# Team Area's manager as before
	primary = reached_step
	areas = []
	if reached_step:
		areas = [doc.second_team_area] if doc.second_team_area else []
	elif doc.second_team_area and before.second_team_area != doc.second_team_area:
		areas = [doc.second_team_area]
	if not primary and not areas:
		return
	frappe.enqueue(
		"emp_tracking.complaint_push.send_area_manager_alert",
		queue="short",
		enqueue_after_commit=True,
		complaint=doc.name,
		areas=areas,
		primary=primary,
	)


# Date: 2026-12-12
def send_area_manager_alert(complaint, areas=None, primary=False):
	"""Background job: push + bell to the Area Managers; the outcome goes in a comment.
	2026-12-26: primary = the Area Manager picked on the complaint (area_manager_staff / area_manager),
	falling back to its team area's manager; `areas` = other team areas (the 2nd Team Area). Jobs
	queued before this change (areas = [team area, 2nd team area], no primary) still run."""
	from emp_tracking.app_push import user_tokens
	from emp_tracking.emp_tracking.doctype.area.area import area_managers, login_of_manager

	doc = frappe.get_doc("Complaint Information", complaint)
	if doc.workflow_state != AREA_MANAGER_STATE:
		return  # a team was assigned before the job ran: nothing to ask for any more
	both = bool(doc.second_team_area)
	targets = []  # (label, Field Staff, login)
	if primary:
		staff = doc.area_manager_staff
		user = doc.area_manager or login_of_manager(staff)
		if not staff and not user and doc.team_area:
			staff, user = area_managers(doc.team_area)
		# the label goes into the push text and the comment: the team area, else the locality
		targets.append((doc.team_area or doc.area or doc.name, staff, user))
	for area in areas or []:
		targets.append((area, *area_managers(area)))
	messages, told, no_way, users = [], [], [], set()
	for area, staff, user in targets:
		if not staff and not user:
			no_way.append(_("{0} (no Area Manager set)").format(area))
			continue
		employee = frappe.db.get_value("Field Staff", staff, "employee") if staff else None
		tokens = list(employee_tokens([employee]).values()) if employee else []
		tokens += [t for t in user_tokens([user]).values() if t not in tokens] if user else []
		for token in tokens:
			messages.append(build_area_manager_message(doc, token, area, both))
		if user:
			users.add(user)
		who = f"{staff or user} ({area})"
		(told if tokens or user else no_way).append(who)

	failed = send_expo(messages) if messages else []
	if users:
		from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification

		subject = _("Complaint {0} needs a team").format(doc.name)
		if both:
			subject = _("Complaint {0} lies between {1} and {2}: please assign a team").format(
				doc.name, doc.team_area, doc.second_team_area)
		enqueue_create_notification(list(users), {
			"type": "Alert", "document_type": doc.doctype, "document_name": doc.name,
			"subject": subject, "from_user": "Administrator",
		})

	parts = []
	if told:
		parts.append(_("Area Manager notified: {0}").format(", ".join(told)))
	if no_way:
		parts.append(_("Area Manager not reachable (no phone app or login): {0}").format(", ".join(no_way)))
	if failed:
		parts.append(_("{0} notification(s) failed, see Error Log").format(len(failed)))
	if parts:
		doc.add_comment("Info", "; ".join(parts))


# Date: 2026-12-12
def build_area_manager_message(doc, token, area, both):
	"""Push to an Area Manager: which complaint, where, and that it waits for a team."""
	place = doc.society_name if doc.complaint_type == "FTTH" else doc.section
	place = place or doc.location or doc.area
	title = _("Assign a team: {0}").format(" · ".join(filter(None, [doc.operatorcustomer, doc.complaint_type])) or doc.name)
	lines = [
		place,
		_("Between {0} and {1}").format(doc.team_area, doc.second_team_area) if both else area,
		doc.incident_number,   # already "INC000…"
		_("Node {0}").format(doc.node_id) if doc.node_id else None,
	]
	return {
		"to": token,
		"title": title,
		"body": "\n".join(str(line) for line in lines if line),
		"sound": "default",
		"priority": "high",
		"channelId": "default",
		# not "field_job": the manager is not asked to accept it as a field worker
		"data": {"type": "complaint", "complaint": doc.name},
	}


# Date: 2026-11-30
def notify_field_team(doc):
	"""Queue a phone notification for each newly assigned Splicer / Assistant Splicer."""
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

	# 2026-12-28: also a desk bell on each person's own login (their Employee's User ID), so someone
	# without the app is told too (user: "anyone who has assigned a task should be notified")
	logins = {e: u for e, u in frappe.get_all("Employee", filters={"name": ["in", list(recipients)]},
		fields=["name", "user_id"], as_list=True) if u}
	if logins:
		from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification

		enqueue_create_notification(list(dict.fromkeys(logins.values())), {
			"type": "Alert", "document_type": doc.doctype, "document_name": doc.name,
			"subject": _("Complaint {0} assigned to you").format(doc.name), "from_user": "Administrator",
		})

	parts = []
	if sent_to:
		parts.append(_("Phone notification sent to {0}").format(", ".join(sent_to)))
	if logins:
		parts.append(_("bell sent to {0}").format(", ".join(f"{e} ({recipients[e]})" for e in logins)))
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
		# 2026-12-15: the complaint alert tone (was "default" / channel "default").
		"sound": COMPLAINT_SOUND,
		"priority": "high",
		# The app creates this Android channel (utils/pushNotifications.js).
		"channelId": COMPLAINT_CHANNEL_ID,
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
		# 2026-12-15: same channel and tone as a real complaint, so the test is heard as the team will.
		json=[{"to": token, "title": _("Test notification"), "body": _("Complaint notifications are working."),
			"sound": COMPLAINT_SOUND, "priority": "high", "channelId": COMPLAINT_CHANNEL_ID}],
		timeout=20,
	)
	return response.json()
