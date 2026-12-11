# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Employee Roster (Desk page /app/employee-roster). Created 2026-12-11.
#
# User's request (2026-12-11): "kya hum ek calendar view bana sakte hai employee roster ka and add
# weekly holiday aise karke? then sync it internally with attendance and payroll". User's choices:
# the calendar sets only weekly offs (shift, leave, holiday and attendance are shown, not edited);
# past days may change, a past day made off cancels its Absent attendance, and days inside a
# submitted Salary Slip are locked.
#
# How this file works
#   get_roster(): one month, employees as rows and days as columns. For each cell: weekly off /
#   company holiday (what HRMS uses for the employee that day, via weekly_off_roster.employee_holidays),
#   approved leave, submitted attendance status, and whether payroll has locked it.
#   set_off(): one cell on / off. set_month_weekday(): "same day every week" for one employee
#   for the month. Both go through weekly_off_roster.set_weekly_offs, which keeps the employee's own
#   Holiday List (the one HRMS attendance, leave and payroll read) and cancels Absent on past days
#   made off. Only ROSTER_ROLES may change anything (checked again there).
#
# Change log
#   2026-12-11  Created.
# ---------------------------------------------------------------------------------------------

import calendar
from datetime import date

import frappe
from frappe import _
from frappe.utils import getdate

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


def _month(month):
	"""'2026-12' or any date in the month -> (first day, last day)."""
	d = getdate(month if len(str(month)) > 7 else f"{month}-01")
	return date(d.year, d.month, 1), date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])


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
		fields=["name", "employee_name", "company", "department", "designation", "holiday_list", "status",
			"relieving_date", "date_of_joining", "default_shift"], limit_page_length=MAX_ROWS)
	# left employees only for months they still worked in
	emps = [e for e in emps if e.status == "Active" or (e.relieving_date and getdate(e.relieving_date) >= start)]
	days = _dates(start, end)
	if not emps:
		return {"days": [str(d) for d in days], "employees": [], "can_edit": can_edit()}
	ids = [e.name for e in emps]

	holidays = employee_holidays(emps, start, end)
	blocks = day_blocks(ids, start, end)
	attendance = {(a.employee, getdate(a.attendance_date)): a.status for a in frappe.get_all("Attendance",
		filters={"employee": ["in", ids], "docstatus": 1, "attendance_date": ["between", [start, end]]},
		fields=["employee", "attendance_date", "status"])}

	rows = []
	for e in emps:
		hol = holidays.get(e.name, {})
		cells = {}
		for d in days:
			c = {}
			if d in hol:
				c["wo" if hol[d] else "h"] = 1
			if (e.name, d) in blocks["leave"]:
				c["leave"] = blocks["leave"][(e.name, d)]
			if (e.name, d) in blocks["locked"]:
				c["lock"] = 1
			if (e.name, d) in attendance:
				c["att"] = STATUS_CODE.get(attendance[(e.name, d)], attendance[(e.name, d)])
			if (e.date_of_joining and d < getdate(e.date_of_joining)) or (e.relieving_date and d > getdate(e.relieving_date)):
				c["out"] = 1  # not employed that day
			if c:
				cells[str(d)] = c
		rows.append({"employee": e.name, "employee_name": e.employee_name, "department": e.department,
			"designation": e.designation, "shift": e.default_shift,
			"wo_count": sum(1 for d in days if hol.get(d) == 1), "cells": cells})
	return {"days": [str(d) for d in days], "employees": rows, "can_edit": can_edit(),
		"truncated": len(emps) >= MAX_ROWS}


def _cell_state(employee, days):
	"""Fresh cells for these days of one employee (after a change)."""
	emp = frappe.db.get_value("Employee", employee, ["name", "company", "holiday_list"], as_dict=True)
	start, end = min(days), max(days)
	hol = employee_holidays([emp], start, end).get(employee, {})
	blocks = day_blocks([employee], start, end)
	att = {getdate(a.attendance_date): a.status for a in frappe.get_all("Attendance",
		filters={"employee": employee, "docstatus": 1, "attendance_date": ["between", [start, end]]},
		fields=["attendance_date", "status"])}
	out = {}
	for d in _dates(start, end):
		c = {}
		if d in hol:
			c["wo" if hol[d] else "h"] = 1
		if (employee, d) in blocks["leave"]:
			c["leave"] = blocks["leave"][(employee, d)]
		if (employee, d) in blocks["locked"]:
			c["lock"] = 1
		if d in att:
			c["att"] = STATUS_CODE.get(att[d], att[d])
		out[str(d)] = c
	return out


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
