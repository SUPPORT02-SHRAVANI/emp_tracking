# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

"""Employee Checkin: check in and check out on one row, with the hours worked. Created 2026-12-11.

User's request (2026-12-11): "employee checkin mein in out ek saath dikhe, ek entry mein, aur kitne
hours complete hue vo bhi"; then "I don't want a report, in Employee Checkin only, merge the two
into one entry".

How it works
	HRMS keeps one Employee Checkin per punch, and its auto attendance needs both the IN and the OUT
	records, so nothing is deleted or merged in the database. Instead each employee-day gets one
	"day entry": its first IN (or first punch when there is no IN) carries three custom fields:
		- Check Out (custom_check_out): the day's last OUT after that IN;
		- Hours Worked (custom_hours_worked): first IN to last OUT, e.g. "8h 30m", the same way the
		  attendance Shift Types count hours (First Check-in and Last Check-out);
		- Day Entry (custom_day_entry): 1 on that row, 0 on the day's other punches.
	2026-12-14: and three more, from the phone's Location Pings of that day (location_split):
		- Office Hours / Home Hours / Field Hours (custom_office_hours, custom_home_hours,
		  custom_field_hours): time within an office's radius (Shift Location), the home radius
		  (Employee Home Location) and at sites of complaints the employee was sent on, the same
		  rules as the Field Staff Location Hours report and the NOC Employee sheet
		  (noc_dashboard.add_location_hours). Empty when the phone sent no location that day.
		  Pings keep coming all day, so refresh_location_hours() (hourly, hooks.py) recomputes
		  today's and yesterday's day entries; a punch saved also recomputes its day.
	The Employee Checkin list (public/js/employee_checkin_list.js) shows only day entries by
	default, so each day is one row with Time (in), Check Out and Hours Worked. "Show All Punches"
	brings back every punch.
	refresh_day() recomputes one employee-day; it runs on every save / delete of a checkin
	(doc_events on_update / after_delete in hooks.py), so a later OUT, an edit or a deletion
	keeps the day's row right.
	Values are written with db.set_value(update_modified=False): no new versions, no other hooks.
	after_migrate() creates the fields and fills the day entries of older checkins (only days that
	have none yet), so it is safe on every migrate.

	The day is the calendar date of the punch time, as in checkin_attendance.py.

Upgrade safety: Custom Fields (custom_ prefix) through create_custom_fields; no HRMS code changed.

Change log
	2026-12-11  Created.
	2026-12-14  Office / Home / Field Hours on the day entry (user: "employee checkin mein office hours,
	            home hours and field hours bhi dal do"): location_split(), refresh_location_hours().
	2026-12-23  Office / Home / Field Hours count only from the day's check-in until its check-out
	            (set_location_hours passes the day entry's IN time and Check Out to location_split);
	            before check-out they count up to now. User: "count ... till checkout": time at home
	            after check-out was being added to Home Hours. Home also needs an Approved home
	            location now (noc_dashboard.add_location_hours).
"""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.utils import get_datetime, getdate

DT = "Employee Checkin"
FIELDS = {
	DT: [
		{"fieldname": "custom_check_out", "label": "Check Out", "fieldtype": "Datetime", "read_only": 1,
			"in_list_view": 1, "insert_after": "time", "no_copy": 1,
			"description": "The day's last check-out, shown on the day's first check-in."},
		{"fieldname": "custom_hours_worked", "label": "Hours Worked", "fieldtype": "Data", "read_only": 1,
			"in_list_view": 1, "insert_after": "custom_check_out", "no_copy": 1,
			"description": "First check-in to last check-out of the day."},
		# 2026-12-14: where the day's hours were spent, from the phone's location pings (location_split)
		{"fieldname": "custom_office_hours", "label": "Office Hours", "fieldtype": "Data", "read_only": 1,
			"in_list_view": 1, "insert_after": "custom_hours_worked", "no_copy": 1,
			"description": "Time within an office's radius that day, from the app's location."},
		{"fieldname": "custom_home_hours", "label": "Home Hours", "fieldtype": "Data", "read_only": 1,
			"in_list_view": 1, "insert_after": "custom_office_hours", "no_copy": 1,
			"description": "Time within the employee's home radius that day, from the app's location."},
		{"fieldname": "custom_field_hours", "label": "Field Hours", "fieldtype": "Data", "read_only": 1,
			"in_list_view": 1, "insert_after": "custom_home_hours", "no_copy": 1,
			"description": "Time at sites of complaints the employee was sent on that day, from the app's location."},
		{"fieldname": "custom_day_entry", "label": "Day Entry (In + Out)", "fieldtype": "Check", "read_only": 1,
			"insert_after": "custom_field_hours", "no_copy": 1,
			"description": "Ticked on the one row that shows the whole day; the list shows only these rows."},
	]
}
TRACKED = ("custom_check_out", "custom_hours_worked", "custom_day_entry")
# 2026-12-14: location hours on the day entry -> the location type they come from (noc_dashboard.LOCATION_TYPES)
LOCATION_FIELDS = {"custom_office_hours": "office", "custom_home_hours": "home", "custom_field_hours": "field"}


def hm(seconds):
	minutes = int(seconds // 60)
	return f"{minutes // 60}h {minutes % 60:02d}m"


# Date: 2026-12-11
def refresh_day(employee, day):
	"""Recompute the day entry of one employee-day (see module doc)."""
	if not employee or not day or not frappe.get_meta(DT).has_field("custom_day_entry"):
		return
	day = getdate(day)
	logs = frappe.get_all(DT, filters={"employee": employee, "time": ["between", [f"{day} 00:00:00", f"{day} 23:59:59"]]},
		fields=["name", "log_type", "time", *TRACKED], order_by="time asc, creation asc")
	if not logs:
		return
	entry = next((c for c in logs if c.log_type != "OUT"), logs[0])
	first_in = get_datetime(entry.time) if entry.log_type != "OUT" else None
	outs = [get_datetime(c.time) for c in logs if c.log_type == "OUT" and (not first_in or get_datetime(c.time) > first_in)]
	last_out = outs[-1] if outs else None
	hours = hm((last_out - first_in).total_seconds()) if (first_in and last_out) else None

	for c in logs:
		want = {"custom_day_entry": 1, "custom_check_out": last_out, "custom_hours_worked": hours} if c.name == entry.name \
			else {"custom_day_entry": 0, "custom_check_out": None, "custom_hours_worked": None}
		have = {"custom_day_entry": c.custom_day_entry or 0,
			"custom_check_out": get_datetime(c.custom_check_out) if c.custom_check_out else None,
			"custom_hours_worked": c.custom_hours_worked or None}
		if want != have:
			frappe.db.set_value(DT, c.name, want, update_modified=False)
	# 2026-12-14: office / home / field hours on the day entry; cleared from the day's other punches
	set_location_hours(entry.name, employee, day)
	others = [c.name for c in logs if c.name != entry.name]
	if others and frappe.get_meta(DT).has_field("custom_office_hours"):
		frappe.db.sql(f"""update `tab{DT}` set custom_office_hours=null, custom_home_hours=null, custom_field_hours=null
			where name in %s and (custom_office_hours is not null or custom_home_hours is not null
			or custom_field_hours is not null)""", [others])


# Date: 2026-12-14
def location_split(employee, day, start=None, end=None):
	"""{"custom_office_hours": "2h 10m", ...} for one employee-day from the Location Pings, or all None
	when the phone sent no location that day (an empty cell, not a misleading "0h 00m").
	2026-12-23: start / end (datetimes, optional) limit the pings to the worked part of the day, i.e.
	check-in to check-out; without them the whole day counts."""
	from emp_tracking.emp_tracking.page.noc_dashboard.noc_dashboard import add_location_hours, new_day

	day = getdate(day)
	days = {day: new_day()}
	add_location_hours(days, employee, start or f"{day} 00:00:00", end or f"{day} 23:59:59")
	seconds = days[day]
	if not any(seconds[t] for t in ("field", "home", "office", "other")):
		return dict.fromkeys(LOCATION_FIELDS)
	return {f: hm(seconds[t]) for f, t in LOCATION_FIELDS.items()}


# Date: 2026-12-14
def set_location_hours(name, employee, day):
	"""Write location_split() on one day entry, only when a value changed (no versions, no hooks)."""
	if not frappe.get_meta(DT).has_field("custom_office_hours"):
		return  # fields not created yet (code deployed before migrate)
	# 2026-12-23: count only check-in -> check-out. The day entry is the day's first IN (its time) and
	# carries the last OUT in custom_check_out; not checked out yet = up to the end of the day (pings
	# stop at "now"). A day with only an OUT punch counts up to that OUT.
	row = frappe.db.get_value(DT, name, ["log_type", "time", "custom_check_out"], as_dict=True)
	if not row:
		return
	start = row.time if row.log_type != "OUT" else None
	end = row.custom_check_out or (row.time if row.log_type == "OUT" else None)
	want = location_split(employee, day, start, end)
	have = frappe.db.get_value(DT, name, list(LOCATION_FIELDS), as_dict=True) or {}
	if any((have.get(f) or None) != want[f] for f in LOCATION_FIELDS):
		frappe.db.set_value(DT, name, want, update_modified=False)


# Date: 2026-12-14
def refresh_location_hours():
	"""Hourly (hooks.py): pings keep arriving while people work, so today's and yesterday's day entries
	get their office / home / field hours again. One failing employee-day does not stop the rest."""
	today = getdate()
	since = frappe.utils.add_days(today, -1)
	for c in frappe.get_all(DT, filters={"custom_day_entry": 1, "time": [">=", f"{since} 00:00:00"]},
			fields=["name", "employee", "time"], limit_page_length=0):
		try:
			set_location_hours(c.name, c.employee, c.time)
		except Exception:
			frappe.log_error(title="Employee Checkin location hours", message=frappe.get_traceback())
	frappe.db.commit()


# Date: 2026-12-11
def on_checkin_change(doc, method=None):
	"""doc_events on_update and after_delete (the row is already gone then): keep the punch's day
	right, and the old day too when the time or the employee was changed."""
	refresh_day(doc.employee, doc.time)
	before = doc.get_doc_before_save() if method == "on_update" else None
	if before and (before.employee != doc.employee or getdate(before.time) != getdate(doc.time)):
		refresh_day(before.employee, before.time)


# Date: 2026-12-11
def after_migrate():
	"""Create the fields, then fill the day entries of employee-days that have none yet."""
	create_custom_fields(FIELDS, update=True)
	frappe.clear_cache(doctype=DT)
	days, has_entry = set(), set()
	for c in frappe.get_all(DT, fields=["employee", "time", "custom_day_entry"]):
		key = (c.employee, getdate(c.time))
		days.add(key)
		if c.custom_day_entry:
			has_entry.add(key)
	for employee, day in sorted(days - has_entry, key=lambda k: (str(k[1]), k[0] or "")):
		refresh_day(employee, day)
	# 2026-12-14: office / home / field hours for day entries of the last BACKFILL_DAYS days that have
	# none yet (later ones get them as they are punched; older pings are of little use on the list)
	since = frappe.utils.add_days(getdate(), -BACKFILL_DAYS)
	for c in frappe.get_all(DT, filters={"custom_day_entry": 1, "time": [">=", f"{since} 00:00:00"],
			"custom_office_hours": ["is", "not set"], "custom_home_hours": ["is", "not set"],
			"custom_field_hours": ["is", "not set"]}, fields=["name", "employee", "time"], limit_page_length=0):
		set_location_hours(c.name, c.employee, c.time)


# 2026-12-14: how far back after_migrate fills office / home / field hours
BACKFILL_DAYS = 60
