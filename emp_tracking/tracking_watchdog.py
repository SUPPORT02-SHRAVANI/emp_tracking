# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

"""Location tracking watchdog. Created 2026-12-29.

User's request (2026-12-29): keep location tracking going on field staff phones ("server watchdog").

Why
	Field staff's phones send a Location Ping every 3 minutes while they are punched in (mobile app,
	TRACK_LOCATION_HOURS). Office / home / field hours are worked out from those pings, and a gap of
	more than 15 minutes (EVision Settings max_ping_gap_minutes) counts for nothing. Phones stop the
	app in the background (battery saver, "Allow only while using", the brand's own app killer), so
	hours are lost without anybody noticing.

What it does (check_tracking, every 10 minutes from scheduler_events "cron" in hooks.py)
	For every active field employee who is punched in now (today's day row in Employee Checkin is an
	IN without Check Out) and whose phone has sent no Location Ping for SILENT_MINUTES, the phone gets
	a push "Location tracking stopped — open the app". Opening the app restarts tracking (the app
	re-arms tracking whenever it comes to the front while punched in) and asks again for the battery
	setting.
	- Field employee: the same rule as the app's tracksLocationDoc (api/config.ts): Employee Type
	  Field Employee / Field / Field Staff, Work Type Field, or a designation with rider / splicer /
	  maintenance (app_attendance.FIELD_DESIGNATION). Office staff are never tracked, so never alerted.
	- Not more than once per REPEAT_MINUTES for the same person, at most MAX_ALERTS_PER_DAY a day, and
	  not after MAX_HOURS_AFTER_PUNCH_IN hours from the punch in (someone who forgot to punch out is
	  told by punch_reminders, not woken at night by this).
	- Who was alerted when is kept in one Default Value (frappe.db.set_global), like punch_reminders,
	  so a restart does not repeat alerts.
	- Only employees with a phone token (Employee.custom_expo_push_token, saved by the app) can be told.

Change log
	2026-12-29  Created.
"""

import json

import frappe
from frappe import _
from frappe.utils import add_to_date, get_datetime, getdate, now_datetime

from emp_tracking.app_attendance import FIELD_DESIGNATION
from emp_tracking.complaint_push import employee_tokens

SILENT_MINUTES = 20  # a bit over the 15-minute gap after which the hours are lost
REPEAT_MINUTES = 60
MAX_ALERTS_PER_DAY = 4
MAX_HOURS_AFTER_PUNCH_IN = 12
# Same values as the app (api/config.ts FIELD_EMPLOYEE_TYPE_VALUES); compared case-insensitively.
FIELD_EMPLOYEE_TYPES = {"field employee", "field", "field staff"}
SENT_KEY = "emp_tracking_tracking_watchdog_sent"  # {"date": "YYYY-MM-DD", "sent": {employee: [iso, ...]}}


def is_tracked(employee_type=None, work_type=None, designation=None):
	"""True for staff the app tracks (mirror of the app's tracksLocationDoc)."""
	return (
		(employee_type or "").strip().lower() in FIELD_EMPLOYEE_TYPES
		or (work_type or "").strip().lower() == "field"
		or bool(FIELD_DESIGNATION.search(designation or ""))
	)


# Date: 2026-12-29
def silent_employees(now=None):
	"""Punched-in field employees whose phone has been silent for SILENT_MINUTES or more, as rows
	{employee, employee_name, punch_in, last_ping, silent_since}. No side effects (also for tests)."""
	now = get_datetime(now or now_datetime())
	day = getdate(now)
	meta = frappe.get_meta("Employee Checkin")
	if not meta.has_field("custom_day_entry"):
		return []
	rows = frappe.get_all(
		"Employee Checkin",
		filters={"custom_day_entry": 1, "log_type": "IN", "custom_check_out": ["is", "not set"],
			"time": ["between", [f"{day} 00:00:00", f"{day} 23:59:59"]]},
		fields=["employee", "time"],
		ignore_permissions=True,
	)
	if not rows:
		return []
	emp_fields = ["name", "employee_name", "designation", "status"]
	emp_meta = frappe.get_meta("Employee")
	for f in ("custom_employee_type", "custom_work_type"):
		if emp_meta.has_field(f):
			emp_fields.append(f)
	emps = {e.name: e for e in frappe.get_all("Employee", filters={"name": ["in", [r.employee for r in rows]]},
		fields=emp_fields, ignore_permissions=True)}

	out = []
	for r in rows:
		e = emps.get(r.employee)
		if not e or e.status != "Active":
			continue
		if not is_tracked(e.get("custom_employee_type"), e.get("custom_work_type"), e.designation):
			continue
		punch_in = get_datetime(r.time)
		if now < add_to_date(punch_in, minutes=SILENT_MINUTES) or now > add_to_date(punch_in, hours=MAX_HOURS_AFTER_PUNCH_IN):
			continue
		# Newest ping since the punch in (Frappe 16 refuses "max(...)" as a field string).
		last = frappe.get_all("Location Ping", filters={"employee": r.employee, "timestamp": [">=", punch_in]},
			order_by="timestamp desc", limit=1, pluck="timestamp", ignore_permissions=True)
		last = get_datetime(last[0]) if last else None
		silent_since = last or punch_in
		if now >= add_to_date(silent_since, minutes=SILENT_MINUTES):
			out.append(frappe._dict(employee=r.employee, employee_name=e.employee_name, punch_in=punch_in,
				last_ping=last, silent_since=silent_since))
	return out


def _sent_today(now):
	raw = frappe.db.get_global(SENT_KEY)
	try:
		data = json.loads(raw) if raw else {}
	except ValueError:
		data = {}
	if data.get("date") != str(getdate(now)):
		data = {"date": str(getdate(now)), "sent": {}}
	return data


def _may_alert(times, now):
	if len(times) >= MAX_ALERTS_PER_DAY:
		return False
	return not times or now >= add_to_date(get_datetime(times[-1]), minutes=REPEAT_MINUTES)


# Date: 2026-12-29
def check_tracking():
	"""Scheduler (every 10 minutes): tell field staff whose location has stopped coming in."""
	now = now_datetime()
	silent = silent_employees(now)
	if not silent:
		return
	data = _sent_today(now)
	due = [s for s in silent if _may_alert(data["sent"].get(s.employee, []), now)]
	if not due:
		return
	tokens = employee_tokens([s.employee for s in due])
	title = _("Location tracking stopped")
	for s in due:
		token = tokens.get(s.employee)
		if not token:
			continue  # no phone token yet: nothing to send to
		since = s.silent_since.strftime("%I:%M %p")
		body = _("No location from your phone since {0}. Open the app to resume, and keep location on "
			"\"Allow all the time\" with no battery restriction.").format(since)
		# Queued like the app's other notifications (app_push.send_push); never blocks this job.
		frappe.enqueue("emp_tracking.app_push.send_push", queue="short", enqueue_after_commit=True,
			tokens=[token], title=title, body=body,
			data={"type": "tracking_stopped", "employee": s.employee, "since": str(s.silent_since)})
		data["sent"].setdefault(s.employee, []).append(str(now))
	frappe.db.set_global(SENT_KEY, json.dumps(data))
	frappe.db.commit()
