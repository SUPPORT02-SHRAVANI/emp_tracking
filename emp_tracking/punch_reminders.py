# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

"""Missing punch reminders for mobile-app employees. Created 2026-12-11.

User's request (2026-12-11): "agar check in / check out nahi kiya toh notification aana chahiye".

What is sent (EVision Settings -> Office Attendance -> "Missing punch reminders"):
	- Check in: once the time "Remind to check in at" has passed, an employee with no punch today
	  gets "You have not checked in today".
	- Check out: when "Remind to check out after (hours)" have passed since the day's first
	  check-in and the last punch is still an IN, the employee gets "You have not checked out".
	Each reminder goes to the employee's phone (Expo push, the same as the app's other
	notifications) and to the bell of the employee's User, at most once per employee per day.

Who: Active employees who punch in the app: Mode of Attendance = "Mobile App", or an active Shift
Assignment / Default Shift of one of the app's Shift Types (app_attendance.OUR_SHIFTS; on the main site
every employee got one by Shift Assignment on 2026-12-10). Biometric and Unolo staff without those
shifts are not reminded. Skipped: their weekly off / holiday (Holiday List Assignments,
so the Weekly Off Roster is respected), an approved leave covering today, and days whose attendance
is already marked (e.g. by HR).

When: send_due_reminders() runs every 15 minutes (scheduler_events "cron" in hooks.py). Who was
already reminded today is stored in one Default Value (frappe.db.set_global), so a restart or a
cache clear does not send the same reminder twice.

Change log
	2026-12-11  Created.
	2026-12-11  Also employees on the app's Shift Types by Shift Assignment (main site setup).
"""

import json

import frappe
from frappe import _
from frappe.utils import add_to_date, flt, get_datetime, get_time, getdate, now_datetime

from emp_tracking.app_attendance import MOBILE_APP, MODE_FIELD, OUR_SHIFTS
from emp_tracking.complaint_push import employee_tokens

SENT_KEY = "emp_tracking_punch_reminders_sent"  # {"date": "YYYY-MM-DD", "in": [...], "out": [...]}


def _settings():
	try:
		doc = frappe.get_cached_doc("EVision Settings")
	except Exception:
		return None, 0  # before the migrate that adds the fields
	t = doc.get("checkin_reminder_time")
	return (get_time(t) if t not in (None, "") else None), flt(doc.get("checkout_reminder_hours"))


# Date: 2026-12-11
def send_due_reminders():
	"""Scheduler (every 15 minutes): send the check-in / check-out reminders that are due now."""
	checkin_at, checkout_hours = _settings()
	if not checkin_at and not checkout_hours:
		return
	now = now_datetime()
	due = due_reminders(now, checkin_at, checkout_hours)
	if not due["in"] and not due["out"]:
		return
	sent = _sent_today(now)
	for kind in ("in", "out"):
		fresh = [r for r in due[kind] if r.name not in sent[kind]]
		if fresh:
			_notify(kind, fresh)
			sent[kind].extend(r.name for r in fresh)
	frappe.db.set_global(SENT_KEY, json.dumps(sent))
	frappe.db.commit()  # scheduler job: keep the "sent" list even if a later step fails


def _sent_today(now):
	try:
		sent = json.loads(frappe.db.get_global(SENT_KEY) or "{}")
	except ValueError:
		sent = {}
	if sent.get("date") != str(now.date()):
		sent = {"date": str(now.date()), "in": [], "out": []}  # new day: start again
	return sent


# Date: 2026-12-11
def due_reminders(now, checkin_at=None, checkout_hours=0):
	"""{"in": [employee rows], "out": [employee rows]} that should be reminded at `now`
	(ignores who was already reminded). Kept apart from sending so it can be tested."""
	from emp_tracking.weekly_off_roster import employee_holidays

	day = getdate(now)
	out = {"in": [], "out": []}
	fields = ["name", "employee_name", "company", "holiday_list", "user_id", "date_of_joining"]
	employees = {e.name: e for e in frappe.get_all("Employee", filters={"status": "Active", MODE_FIELD: MOBILE_APP},
		fields=fields)}
	# active assignment covering today (end_date empty = open-ended)
	on_app_shift = {a.employee for a in frappe.get_all("Shift Assignment", filters={"docstatus": 1, "status": "Active",
		"shift_type": ["in", list(OUR_SHIFTS)], "start_date": ["<=", day]}, fields=["employee", "end_date"])
		if not a.end_date or getdate(a.end_date) >= day}
	on_app_shift |= set(frappe.get_all("Employee", filters={"status": "Active", "default_shift": ["in", list(OUR_SHIFTS)]},
		pluck="name"))
	missing = on_app_shift - set(employees)
	if missing:
		employees.update({e.name: e for e in frappe.get_all("Employee",
			filters={"status": "Active", "name": ["in", list(missing)]}, fields=fields)})
	employees = list(employees.values())
	employees = [e for e in employees if not e.date_of_joining or getdate(e.date_of_joining) <= day]
	if not employees:
		return out
	ids = [e.name for e in employees]

	# Not a working day for them: holiday / weekly off, approved leave, or attendance already marked.
	off = employee_holidays(employees, day, day)
	on_leave = set(frappe.get_all("Leave Application", filters={"employee": ["in", ids], "docstatus": 1,
		"status": "Approved", "from_date": ["<=", day], "to_date": [">=", day]}, pluck="employee"))
	marked = set(frappe.get_all("Attendance", filters={"employee": ["in", ids], "docstatus": 1,
		"attendance_date": day}, pluck="employee"))

	punches = {}
	for c in frappe.get_all("Employee Checkin", filters={"employee": ["in", ids],
		"time": ["between", [f"{day} 00:00:00", f"{day} 23:59:59"]]},
		fields=["employee", "time", "log_type"], order_by="time asc"):
		punches.setdefault(c.employee, []).append(c)

	for e in employees:
		if off.get(e.name, {}).get(day) is not None or e.name in on_leave or e.name in marked:
			continue
		logs = punches.get(e.name, [])
		if not logs:
			if checkin_at and now.time() >= checkin_at:
				out["in"].append(e)
			continue
		# Last punch is not an OUT: still checked in. Remind once N hours have passed since the
		# first check-in of the day.
		if checkout_hours and logs[-1].log_type != "OUT":
			first_in = next((get_datetime(c.time) for c in logs if c.log_type != "OUT"), None)
			if first_in and now >= add_to_date(first_in, hours=checkout_hours):
				e.first_in = first_in
				out["out"].append(e)
	return out


def _notify(kind, rows):
	if kind == "in":
		title = _("You have not checked in today")
		body = _("Please punch in on the app. If you are on leave, apply for it in the app.")
	else:
		title = _("You have not checked out")
		body = None  # per employee, with the check-in time

	tokens = employee_tokens([r.name for r in rows])
	for r in rows:
		text = body or _("You checked in at {0}. Please punch out on the app when you finish.").format(
			r.first_in.strftime("%I:%M %p"))
		# Phone: queued like the app's other notifications (app_push.send_push); never blocks this job.
		if tokens.get(r.name):
			frappe.enqueue("emp_tracking.app_push.send_push", queue="short", enqueue_after_commit=True,
				tokens=[tokens[r.name]], title=title, body=text,
				data={"type": "punch_reminder", "kind": kind, "employee": r.name})
		# Bell in Frappe desk / web, for employees who have a User.
		if r.user_id:
			try:
				frappe.get_doc({
					"doctype": "Notification Log",
					"for_user": r.user_id,
					"type": "Alert",
					"subject": f"{title}: {text}",
					"document_type": "Employee",
					"document_name": r.name,
				}).insert(ignore_permissions=True)
			except Exception:
				frappe.log_error(title=f"Punch reminder bell failed for {r.name}")
