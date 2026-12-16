# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Employee Roster (Desk page /app/employee-roster). Created 2026-12-11.
#
# User's request (2026-12-11): "kya hum ek calendar view bana sakte hai employee roster ka and add
# weekly holiday aise karke? then sync it internally with attendance and payroll". User's choices:
# past days may change, a past day made off cancels its Absent attendance, and days inside a
# submitted Salary Slip are locked.
# Later the same day: "when clicked show information, also give option at top to select what they
# have to assign: WO, leave or shift". So a click now shows the day's details (Info mode) or, in the
# mode chosen at the top, sets a weekly off, a one-day leave or the shift for that day.
#
# How this file works
#   get_roster(): one month, employees as rows and days as columns. For each cell: weekly off /
#   company holiday (what HRMS uses for the employee that day, via weekly_off_roster.employee_holidays),
#   approved leave, submitted attendance status, the shift of the day (short code), and whether
#   payroll has locked it.
#   get_day_info(): everything about one employee's day for the Info dialog.
#   set_off(): one cell weekly off on / off. set_month_weekday(): "same day every week" for one
#   employee for the month. Both go through weekly_off_roster.set_weekly_offs, which keeps the
#   employee's own Holiday List (the one HRMS attendance, leave and payroll read) and cancels Absent
#   on past days made off.
#   set_leave() / cancel_leave(): a one-day approved Leave Application (normal HRMS document, so
#   leave balance, ledger and attendance follow HRMS's own rules).
#   set_shift(): the shift for one day, as HRMS Shift Assignments (see the function for how an
#   existing open-ended assignment is split around that day).
#   Only ROSTER_ROLES may change anything (check_can_edit); the documents are then written with
#   ignore_permissions so System Manager works too, and HRMS's own validations still run.
#
# Change log
#   2026-12-11  Created.
#   2026-12-11  Info on click; Leave and Shift modes (get_day_info, set_leave, cancel_leave,
#               set_shift); shift code per cell (_shift_days, shift_codes).
# ---------------------------------------------------------------------------------------------

import calendar
import re
from datetime import date

import frappe
from frappe import _
from frappe.utils import add_days, formatdate, get_datetime, getdate, today

from emp_tracking.weekly_off_roster import (
	DAYS,
	_dates,
	can_edit,
	check_can_edit,
	day_blocks,
	employee_holidays,
	set_weekly_offs,
)

MAX_ROWS = 500
STATUS_CODE = {"Present": "P", "Absent": "A", "Half Day": "HD", "On Leave": "L", "Work From Home": "WFH"}
SA = "Shift Assignment"
LA = "Leave Application"
EMP_FIELDS = ["name", "employee_name", "company", "department", "designation", "holiday_list", "status",
	"relieving_date", "date_of_joining", "default_shift"]


def _month(month):
	"""'2026-12' or any date in the month -> (first day, last day)."""
	d = getdate(month if len(str(month)) > 7 else f"{month}-01")
	return date(d.year, d.month, 1), date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])


def shift_codes():
	"""{shift type: short code} for every Shift Type, e.g. "Office 09:30-18:30 (Mobile App)" -> "O".
	Built from all Shift Types in name order so a code never changes between calls."""
	codes, used = {}, set()
	for name in frappe.get_all("Shift Type", pluck="name", order_by="name asc"):
		letters = re.sub(r"[^A-Za-z]", "", name).upper() or "S"
		code = letters[:1]
		if code in used:
			code = letters[:2]
		n = 2
		while code in used:
			code = f"{letters[:1]}{n}"
			n += 1
		used.add(code)
		codes[name] = code
	return codes


def _active_assignments(employees, start, end):
	"""Submitted, Active Shift Assignments of these employees that touch start..end."""
	return frappe.get_all(SA, filters={"employee": ["in", employees], "docstatus": 1, "status": "Active",
		"start_date": ["<=", end]}, or_filters=[["end_date", ">=", start], ["end_date", "is", "not set"]],
		fields=["name", "employee", "shift_type", "start_date", "end_date"], order_by="start_date asc, creation asc")


def _shift_days(emps, start, end):
	"""{employee: {date: shift type}}: the active Shift Assignment of the day (the latest one when
	several overlap, as with HR Settings "multiple shifts"), else the employee's Default Shift."""
	res = {e.name: {} for e in emps}
	for a in _active_assignments([e.name for e in emps], start, end):
		a_end = getdate(a.end_date) if a.end_date else end
		for d in _dates(max(getdate(a.start_date), start), min(a_end, end)):
			res[a.employee][d] = a.shift_type
	for e in emps:
		if e.default_shift:
			for d in _dates(start, end):
				res[e.name].setdefault(d, e.default_shift)
	return res


def _cells(emps, start, end):
	"""{employee: {"YYYY-MM-DD": cell}} where cell has wo / h / leave / lock / att / s (shift code) / out."""
	ids = [e.name for e in emps]
	holidays = employee_holidays(emps, start, end)
	blocks = day_blocks(ids, start, end)
	shifts = _shift_days(emps, start, end)
	codes = shift_codes()
	attendance = {(a.employee, getdate(a.attendance_date)): a.status for a in frappe.get_all("Attendance",
		filters={"employee": ["in", ids], "docstatus": 1, "attendance_date": ["between", [start, end]]},
		fields=["employee", "attendance_date", "status"])}
	out = {}
	for e in emps:
		hol = holidays.get(e.name, {})
		cells = {}
		for d in _dates(start, end):
			c = {}
			if d in hol:
				c["wo" if hol[d] else "h"] = 1
			if (e.name, d) in blocks["leave"]:
				c["leave"] = blocks["leave"][(e.name, d)]
			if (e.name, d) in blocks["locked"]:
				c["lock"] = 1
			if (e.name, d) in attendance:
				c["att"] = STATUS_CODE.get(attendance[(e.name, d)], attendance[(e.name, d)])
			shift = shifts[e.name].get(d)
			if shift:
				c["s"] = codes.get(shift, "?")
			if (e.date_of_joining and d < getdate(e.date_of_joining)) or (e.relieving_date and d > getdate(e.relieving_date)):
				c["out"] = 1  # not employed that day
			if c:
				cells[str(d)] = c
		out[e.name] = cells
	return out


@frappe.whitelist()
def get_roster(month, company=None, department=None, branch=None, search=None):
	start, end = _month(month)
	filters = {"status": ["in", ["Active", "Left"]]}
	for k, v in (("company", company), ("department", department), ("branch", branch)):
		if v:
			filters[k] = v
	or_filters = None
	if search:
		or_filters = {"name": ["like", f"%{search}%"], "employee_name": ["like", f"%{search}%"]}
	# frappe.get_list: the user's Employee permissions decide whom they see
	emps = frappe.get_list("Employee", filters=filters, or_filters=or_filters, order_by="employee_name asc",
		fields=EMP_FIELDS, limit_page_length=MAX_ROWS)
	# left employees only for months they still worked in
	emps = [e for e in emps if e.status == "Active" or (e.relieving_date and getdate(e.relieving_date) >= start)]
	days = _dates(start, end)
	codes = {v: k for k, v in shift_codes().items()}  # code -> shift type, for the legend / tooltips
	if not emps:
		return {"days": [str(d) for d in days], "employees": [], "can_edit": can_edit(), "shift_codes": codes}

	cells = _cells(emps, start, end)
	rows = []
	for e in emps:
		c = cells.get(e.name, {})
		rows.append({"employee": e.name, "employee_name": e.employee_name, "department": e.department,
			"designation": e.designation, "shift": e.default_shift,
			"wo_count": sum(1 for d in days if c.get(str(d), {}).get("wo")), "cells": c})
	return {"days": [str(d) for d in days], "employees": rows, "can_edit": can_edit(),
		"truncated": len(emps) >= MAX_ROWS, "shift_codes": codes}


def _employee(employee):
	emp = frappe.db.get_value("Employee", employee, EMP_FIELDS + ["leave_approver", "user_id"], as_dict=True)
	if not emp:
		frappe.throw(_("Employee {0} not found.").format(employee))
	return emp


def _cell_state(employee, days):
	"""Fresh cells for these days of one employee (after a change)."""
	emp = _employee(employee)
	cells = _cells([emp], min(days), max(days)).get(employee, {})
	# every asked day is returned, an empty dict clears the cell in the browser
	return {str(d): cells.get(str(d), {}) for d in _dates(min(days), max(days))}


def _check_day_open(employee, d):
	"""Raise when payroll has locked the day or the employee was not employed then."""
	emp = _employee(employee)
	if (emp.date_of_joining and d < getdate(emp.date_of_joining)) or (emp.relieving_date and d > getdate(emp.relieving_date)):
		frappe.throw(_("{0} was not employed on {1}.").format(emp.employee_name, formatdate(d)))
	if (employee, d) in day_blocks([employee], d, d)["locked"]:
		frappe.throw(_("Salary slip already made for this day, so it cannot be changed."))
	return emp


@frappe.whitelist()
def get_day_info(employee, day):
	"""Everything about one employee's day, for the Info dialog."""
	frappe.has_permission("Employee", "read", employee, throw=True)
	d = getdate(day)
	emp = _employee(employee)
	info = {"employee": emp.name, "employee_name": emp.employee_name, "department": emp.department,
		"designation": emp.designation, "day": str(d), "weekday": DAYS[d.weekday()], "can_edit": can_edit()}

	# weekly off / company holiday, with the holiday's description from the list HRMS uses that day
	hol = employee_holidays([emp], d, d).get(emp.name, {})
	if d in hol:
		info["holiday"] = "Weekly Off" if hol[d] else "Holiday"
		try:
			from hrms.utils.holiday_list import get_holiday_list_for_employee

			hl = get_holiday_list_for_employee(emp.name, raise_exception=False, as_on=d)
		except ImportError:  # older HRMS without holiday list assignments
			hl = emp.holiday_list
		if hl:
			info["holiday_list"] = hl
			info["holiday_description"] = frappe.db.get_value("Holiday", {"parent": hl, "holiday_date": d}, "description")

	# shift: assignment of the day, else default shift
	sa = [a for a in _active_assignments([emp.name], d, d)]
	if sa:
		a = sa[-1]
		info["shift"] = {"shift_type": a.shift_type, "assignment": a.name, "start_date": str(a.start_date),
			"end_date": str(a.end_date) if a.end_date else None}
	elif emp.default_shift:
		info["shift"] = {"shift_type": emp.default_shift, "assignment": None}

	info["leaves"] = frappe.get_all(LA, filters={"employee": emp.name, "docstatus": ["<", 2],
		"from_date": ["<=", d], "to_date": [">=", d]},
		fields=["name", "leave_type", "status", "docstatus", "from_date", "to_date", "half_day", "half_day_date",
			"total_leave_days"])
	info["attendance"] = frappe.get_all("Attendance", filters={"employee": emp.name, "docstatus": ["<", 2],
		"attendance_date": d}, fields=["name", "status", "docstatus", "shift", "in_time", "out_time",
		"working_hours", "leave_type", "late_entry", "early_exit"])
	info["checkins"] = frappe.get_all("Employee Checkin", filters={"employee": emp.name,
		"time": ["between", [get_datetime(f"{d} 00:00:00"), get_datetime(f"{d} 23:59:59")]]},
		fields=["name", "time", "log_type"], order_by="time asc")
	info["salary_slip"] = frappe.db.get_value("Salary Slip", {"employee": emp.name, "docstatus": 1,
		"start_date": ["<=", d], "end_date": [">=", d]}, "name")
	return info


@frappe.whitelist(methods=["POST"])
def set_off(employee, day, off):
	"""Make one day a weekly off (off=1) or a working day (off=0)."""
	check_can_edit()
	d = getdate(day)
	res = set_weekly_offs(employee, {d: bool(int(off))})
	status, message = res.get(d, ("unchanged", ""))
	if status == "blocked":
		frappe.throw(message)
	return {"cells": _cell_state(employee, [d]), "message": message}


@frappe.whitelist(methods=["POST"])
def set_month_weekday(employee, month, weekday):
	"""The same weekly off every week of the month (other weekly offs of the month removed).
	weekday "" = no weekly off this month."""
	check_can_edit()
	start, end = _month(month)
	if weekday and weekday not in DAYS:
		frappe.throw(_("Weekly off day must be one of: {0}").format(", ".join(DAYS)))
	days = _dates(start, end)
	res = set_weekly_offs(employee, {d: bool(weekday) and d.weekday() == DAYS.index(weekday) for d in days})
	skipped = [f"{d.strftime('%d %b')}: {m}" for d, (s, m) in sorted(res.items()) if s == "blocked"
		and m != _("Company holiday")]
	return {"cells": _cell_state(employee, days), "skipped": skipped}


@frappe.whitelist(methods=["POST"])
def set_leave(employee, day, leave_type, half_day=0):
	"""One-day approved leave. A normal HRMS Leave Application is created and submitted, so HRMS checks
	the leave balance, overlapping leave and already-marked Present attendance, writes the leave
	ledger and turns the day's attendance into On Leave."""
	check_can_edit()
	d = getdate(day)
	emp = _check_day_open(employee, d)
	if not frappe.db.exists("Leave Type", leave_type):
		frappe.throw(_("Leave Type {0} not found.").format(leave_type))
	hol = employee_holidays([emp], d, d).get(emp.name, {})
	if d in hol:
		# HRMS would count 0 leave days on a holiday / weekly off and refuse the application anyway
		frappe.throw(_("{0} is a weekly off or holiday for {1}; leave is not needed.").format(
			formatdate(d), emp.employee_name))

	la = frappe.get_doc({
		"doctype": LA,
		"employee": emp.name,
		"company": emp.company,
		"leave_type": leave_type,
		"from_date": d,
		"to_date": d,
		"half_day": 1 if int(half_day or 0) else 0,
		"half_day_date": d if int(half_day or 0) else None,
		"posting_date": today(),
		"status": "Approved",
		# HR Settings may make the approver mandatory: the employee's own approver, else the HR user doing it
		"leave_approver": emp.leave_approver or frappe.session.user,
		"description": _("Added from Employee Roster"),
	})
	la.flags.ignore_permissions = True
	la.insert()
	la.submit()
	return {"cells": _cell_state(emp.name, [d]), "message": _("{0} added ({1}).").format(leave_type, la.name)}


@frappe.whitelist(methods=["POST"])
def cancel_leave(employee, day):
	"""Cancel the approved leave on this day. Only a one-day leave is cancelled here; a longer leave
	has to be changed on the Leave Application itself (the user is told which one)."""
	check_can_edit()
	d = getdate(day)
	_check_day_open(employee, d)
	rows = frappe.get_all(LA, filters={"employee": employee, "docstatus": 1, "status": "Approved",
		"from_date": ["<=", d], "to_date": [">=", d]}, fields=["name", "from_date", "to_date"])
	if not rows:
		frappe.throw(_("No approved leave on this day."))
	la = rows[0]
	if getdate(la.from_date) != getdate(la.to_date):
		frappe.throw(_("Leave {0} runs {1} to {2}. Open it to change or cancel the whole leave.").format(
			frappe.utils.get_link_to_form(LA, la.name), formatdate(la.from_date),
			formatdate(la.to_date)))
	doc = frappe.get_doc(LA, la.name)
	doc.flags.ignore_permissions = True
	doc.cancel()  # HRMS reverses the leave ledger and cancels the On Leave attendance
	return {"cells": _cell_state(employee, [d]), "message": _("Leave {0} cancelled.").format(la.name)}


def _new_assignment(emp, shift_type, start, end):
	sa = frappe.get_doc({"doctype": SA, "employee": emp.name, "company": emp.company, "shift_type": shift_type,
		"start_date": start, "end_date": end, "status": "Active"})
	sa.flags.ignore_permissions = True
	sa.insert()
	sa.submit()
	return sa.name


@frappe.whitelist(methods=["POST"])
def set_shift(employee, day, shift_type):
	"""Give the employee this shift on this one day.

	Every active assignment covering the day is cut around it, never deleted (cancelling would fail
	when checkins or attendance link to it):
	  - started before the day: its end date becomes the day before;
	  - starts on the day: marked Inactive (HRMS ignores Inactive assignments);
	  - ran past the day: a copy of it is created from the next day to its old end (open-ended stays
	    open-ended).
	Then a one-day assignment with the chosen shift is created. Picking the shift the employee
	already has that day changes nothing."""
	check_can_edit()
	d = getdate(day)
	emp = _check_day_open(employee, d)
	if not frappe.db.exists("Shift Type", shift_type):
		frappe.throw(_("Shift Type {0} not found.").format(shift_type))

	current = _shift_days([emp], d, d)[emp.name].get(d)
	if current == shift_type:
		return {"cells": _cell_state(emp.name, [d]), "message": _("Already on {0}.").format(shift_type)}

	for a in _active_assignments([emp.name], d, d):
		old_end = getdate(a.end_date) if a.end_date else None
		doc = frappe.get_doc(SA, a.name)
		doc.flags.ignore_permissions = True
		if getdate(a.start_date) < d:
			doc.end_date = add_days(d, -1)
		else:
			doc.status = "Inactive"
		doc.save()  # allowed after submit: end_date and status are "allow on submit" in HRMS
		if old_end is None or old_end > d:
			_new_assignment(emp, a.shift_type, add_days(d, 1), old_end)

	name = _new_assignment(emp, shift_type, d, d)
	msg = _("{0} on {1} ({2}).").format(shift_type, formatdate(d), name)
	if frappe.db.exists("Attendance", {"employee": emp.name, "attendance_date": d, "docstatus": 1}):
		msg += " " + _("Attendance for this day is already marked; it is not changed.")
	return {"cells": _cell_state(emp.name, [d]), "message": msg}
