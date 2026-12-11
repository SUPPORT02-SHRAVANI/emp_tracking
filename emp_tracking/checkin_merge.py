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
		{"fieldname": "custom_day_entry", "label": "Day Entry (In + Out)", "fieldtype": "Check", "read_only": 1,
			"insert_after": "custom_hours_worked", "no_copy": 1,
			"description": "Ticked on the one row that shows the whole day; the list shows only these rows."},
	]
}
TRACKED = ("custom_check_out", "custom_hours_worked", "custom_day_entry")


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
