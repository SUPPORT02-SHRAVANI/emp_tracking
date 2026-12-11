# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

"""Weekly offs per employee: set from the Employee Roster calendar or the weekly-off rotation tool.

Created: 2026-12-11

Why: in RKBG the weekly off is not fixed (one week Monday, the next week Wednesday, and different
employees on different days). HRMS 16.53.0 takes an employee's holidays only from submitted
"Holiday List Assignment" records (the latest one whose From Date is on or before the day, the
employee's first, then the company's). Attendance (auto attendance does not mark a holiday Absent),
leave (holidays inside a leave) and payroll (payment days) all read them from there.

How it works (one Holiday List per employee):
- Each employee who gets a weekly off from here has their own Holiday List, named
  "<company list> - <employee>" (e.g. "RKBG Holiday List 2026 - RKBG-MID-00001"), with the same
  dates as the company's list. It holds:
    * the company holidays (weekly_off = 0), always the same as the company list's: kept in step
      by sync_company_holidays() whenever the company list is saved (doc_events in hooks.py);
    * the employee's own weekly offs (weekly_off = 1), set day by day.
- The first time an employee is changed inside a company list's dates, the list is made from what
  is in effect for them now (so nothing moves), their other employee assignments starting inside
  those dates are cancelled, and one assignment of the new list is submitted from the list's
  first day. From then on HRMS reads only that list for those dates.
- set_weekly_offs() changes days in it. Rules (user's choices, 2026-12-11):
    * a company holiday or a day with approved leave cannot be changed here;
    * a day inside a submitted Salary Slip of the employee is locked (payroll already done);
    * a past day made a weekly off: a submitted "Absent" attendance of that day is cancelled
      (an off day is not an absence); Present / Half Day attendance stays (worked on the off day).
- create_weekly_off_roster(): the rotation tool (Employee Roster page, "Weekly Off Rotation"):
  week i of employee k gets rotation[(i + k) % len] (stagger) or rotation[i % len]; each week ends
  up with exactly that one weekly off (other weekly offs of that week are removed). dry_run=1
  only returns the plan.

Also here: employee_holidays(), the date-wise holiday lookup used by the Employee Roster page, the
Employee Attendance Detail report, the Workforce Dashboard and the punch reminders.

Upgrade safety: no HRMS / ERPNext code is changed; Holiday Lists, Holiday List Assignments and
Attendance go through the normal document API (HRMS validation runs). Writes are allowed to
ROSTER_ROLES only, checked here, then done with ignore_permissions (HR User may not have Holiday
List rights). hrms.utils.holiday_list (HRMS 16) is imported inside a guard: on an HRMS without
Holiday List Assignment the old Employee / Company "Holiday List" fields are used.
Checked against HRMS 16.53.0 and ERPNext 16.53.0 (Holiday List fields: holiday_list_name,
from_date, to_date, weekly_off, holidays[holiday_date, description, weekly_off, is_half_day]).

Change log:
	2026-12-11  Created: rotation tool making one Holiday List Assignment per employee per week,
	            with one shared list per weekday ("<base> - WO Monday").
	2026-12-11  Same day, before any deploy (user: "make a calendar view of the employee roster and
	            add the weekly holiday there, then sync it with attendance and payroll"): one
	            Holiday List per employee instead of per-week assignments, so the calendar can set
	            any day; set_weekly_offs(), Absent cancel, payroll lock, sync_company_holidays();
	            the rotation tool writes into the same lists.
"""

import calendar
import json
from datetime import timedelta

import frappe
from frappe import _
from frappe.utils import add_days, formatdate, get_fullname, getdate, today

MAX_WEEKS = 26
MAX_EMPLOYEES = 200
DAYS = list(calendar.day_name)  # Monday .. Sunday (English, as stored in Holiday List.weekly_off)
HLA = "Holiday List Assignment"
# Who may change weekly offs (same as checkin_attendance.APPROVER_ROLES).
ROSTER_ROLES = {"HR Manager", "HR User", "System Manager"}


def can_edit(user=None):
	return bool(ROSTER_ROLES & set(frappe.get_roles(user or frappe.session.user)))


def check_can_edit():
	if not can_edit():
		frappe.throw(_("Only HR Manager or HR User can change weekly offs."), frappe.PermissionError)


def _as_list(value):
	"""Accept a list or a JSON string (frappe.call sends lists as JSON)."""
	if isinstance(value, str):
		value = json.loads(value) if value.strip().startswith("[") else [value]
	return [v for v in (value or []) if v]


# ---------------------------------------------------------------------------------------------
# Company list and the employee's own list
# ---------------------------------------------------------------------------------------------

def company_list_on(company, day):
	"""The company's Holiday List in effect on `day` (its Holiday List Assignment, else the
	Company's default list), as a dict with name / from_date / to_date; None if none covers it."""
	day = getdate(day)
	names = []
	try:
		from hrms.utils.holiday_list import get_holiday_list_assignments
		names = [a.holiday_list for a in get_holiday_list_assignments([company]).get(company, [])
			if getdate(a.from_date) <= day][-1:]
	except ImportError:
		pass
	names.append(frappe.get_cached_value("Company", company, "default_holiday_list"))
	for name in filter(None, names):
		hl = frappe.db.get_value("Holiday List", name, ["name", "from_date", "to_date"], as_dict=True)
		if hl and getdate(hl.from_date) <= day <= getdate(hl.to_date):
			return hl
	return None


def own_list_name(company_list, employee):
	return f"{company_list} - {employee}"


def ensure_own_list(employee, company, day):
	"""The employee's own Holiday List covering `day` (made and assigned when missing). Returns
	(list name, company list dict)."""
	base = company_list_on(company, day)
	if not base:
		frappe.throw(_("No company Holiday List covers {0} for {1}. Make one and assign it to the company.").format(
			formatdate(day), company))
	name = own_list_name(base.name, employee)
	if frappe.db.exists("Holiday List", name):
		return name, base

	# Start from what is in effect for the employee now, so making the list changes nothing.
	in_effect = employee_holidays([frappe._dict(name=employee, company=company,
		holiday_list=frappe.db.get_value("Employee", employee, "holiday_list"))], base.from_date, base.to_date)
	offs = sorted(d for d, wo in in_effect.get(employee, {}).items() if wo)
	company_days = frappe.get_all("Holiday", filters={"parent": base.name, "weekly_off": 0},
		fields=["holiday_date", "description", "is_half_day"], parent_doctype="Holiday List")
	taken = {getdate(h.holiday_date) for h in company_days}

	doc = frappe.get_doc({"doctype": "Holiday List", "holiday_list_name": name,
		"from_date": base.from_date, "to_date": base.to_date})
	for h in company_days:
		doc.append("holidays", {"holiday_date": h.holiday_date, "description": h.description,
			"weekly_off": 0, "is_half_day": h.is_half_day})
	for d in offs:
		if d not in taken:
			doc.append("holidays", {"holiday_date": d, "description": _(DAYS[d.weekday()]), "weekly_off": 1})
	doc.insert(ignore_permissions=True)

	# Only this list may decide the employee's holidays inside its dates: cancel their other
	# assignments starting there (their offs were copied above), then assign the list.
	for old in frappe.get_all(HLA, filters={"applicable_for": "Employee", "assigned_to": employee, "docstatus": 1,
		"from_date": ["between", [base.from_date, base.to_date]]}, pluck="name"):
		a = frappe.get_doc(HLA, old)
		a.flags.ignore_permissions = True
		a.cancel()
	emp = frappe.db.get_value("Employee", employee, ["employee_name", "company"], as_dict=True)
	a = frappe.get_doc({"doctype": HLA, "applicable_for": "Employee", "assigned_to": employee,
		"employee_name": emp.employee_name, "employee_company": emp.company,
		"holiday_list": name, "from_date": base.from_date})
	a.flags.ignore_permissions = True
	a.insert()
	a.submit()
	return name, base


# ---------------------------------------------------------------------------------------------
# Changing weekly offs
# ---------------------------------------------------------------------------------------------

def day_blocks(employees, start, end):
	"""What stops a day from being changed: {"leave": {(emp, date): leave type},
	"locked": {(emp, date)}} for approved leave and submitted Salary Slips."""
	start, end = getdate(start), getdate(end)
	leave, locked = {}, set()
	for la in frappe.get_all("Leave Application", filters={"employee": ["in", employees], "docstatus": 1,
		"status": "Approved", "from_date": ["<=", end], "to_date": [">=", start]},
		fields=["employee", "from_date", "to_date", "leave_type"]):
		for d in _dates(max(getdate(la.from_date), start), min(getdate(la.to_date), end)):
			leave[(la.employee, d)] = la.leave_type
	for ss in frappe.get_all("Salary Slip", filters={"employee": ["in", employees], "docstatus": 1,
		"start_date": ["<=", end], "end_date": [">=", start]}, fields=["employee", "start_date", "end_date"]):
		for d in _dates(max(getdate(ss.start_date), start), min(getdate(ss.end_date), end)):
			locked.add((ss.employee, d))
	return {"leave": leave, "locked": locked}


def _dates(start, end):
	return [start + timedelta(days=i) for i in range((end - start).days + 1)]


def set_weekly_offs(employee, changes, dry_run=False):
	"""changes: {date: True (weekly off) / False (working day)}. Returns {date: (status, message)},
	status "done", "unchanged" or "blocked". Caller checks the role."""
	changes = {getdate(d): bool(v) for d, v in changes.items()}
	if not changes:
		return {}
	emp = frappe.db.get_value("Employee", employee, ["name", "company", "employee_name", "holiday_list"], as_dict=True)
	if not emp:
		frappe.throw(_("Employee {0} not found.").format(employee))
	blocks = day_blocks([employee], min(changes), max(changes))
	current = employee_holidays([emp], min(changes), max(changes)).get(employee, {})

	result, todo = {}, {}
	for d, off in sorted(changes.items()):
		wo = current.get(d)
		# nothing to change (also a company holiday asked to stay a non-weekly-off day)
		if bool(wo) == off:
			result[d] = ("unchanged", "")
		elif (employee, d) in blocks["locked"]:
			result[d] = ("blocked", _("Salary slip already made for this day"))
		elif (employee, d) in blocks["leave"]:
			result[d] = ("blocked", _("On leave ({0})").format(blocks["leave"][(employee, d)]))
		elif wo == 0:
			result[d] = ("blocked", _("Company holiday"))
		else:
			todo[d] = off
			result[d] = ("done", "")
	if dry_run or not todo:
		return result

	# Group by the employee's own list (one per company list, e.g. per year).
	by_list = {}
	for d, off in todo.items():
		name, _base = ensure_own_list(employee, emp.company, d)
		by_list.setdefault(name, {})[d] = off
	for name, days in by_list.items():
		doc = frappe.get_doc("Holiday List", name)
		keep = []
		for h in doc.holidays:
			d = getdate(h.holiday_date)
			if d in days and h.weekly_off and not days[d]:
				continue  # weekly off removed
			keep.append(h)
		have = {getdate(h.holiday_date) for h in keep}
		doc.set("holidays", keep)
		for d, off in sorted(days.items()):
			if off and d not in have:
				doc.append("holidays", {"holiday_date": d, "description": _(DAYS[d.weekday()]), "weekly_off": 1})
		doc.save(ignore_permissions=True)

	# Attendance: an off day is not an absence. Cancel a submitted Absent of a past day made off.
	past_offs = [d for d, off in todo.items() if off and d <= getdate(today())]
	for att in frappe.get_all("Attendance", filters={"employee": employee, "docstatus": 1, "status": "Absent",
		"attendance_date": ["in", past_offs]}, pluck="name") if past_offs else []:
		doc = frappe.get_doc("Attendance", att)
		doc.flags.ignore_permissions = True
		doc.cancel()
		doc.add_comment("Comment", _("Cancelled: the day was made a weekly off in the Employee Roster by {0}.").format(
			get_fullname()))
		result[getdate(doc.attendance_date)] = ("done", _("Absent attendance cancelled"))
	return result


# Date: 2026-12-11
def sync_company_holidays(doc, method=None):
	"""doc_events Holiday List on_update: when a company list is saved, its company holidays
	(weekly_off = 0) are copied into every employee's own list made from it (added and removed),
	so a holiday added later reaches everyone. Weekly offs in the own lists are not touched."""
	own = frappe.get_all("Holiday List", filters={"name": ["like", f"{doc.name} - %"]}, pluck="name")
	if not own:
		return
	company_days = {getdate(h.holiday_date): h for h in doc.holidays if not h.weekly_off}
	for name in own:
		if not frappe.db.exists("Employee", name[len(doc.name) + 3:]):
			continue  # not an employee's own list
		hl = frappe.get_doc("Holiday List", name)
		rows = [h for h in hl.holidays if h.weekly_off and getdate(h.holiday_date) not in company_days]
		for d, h in sorted(company_days.items()):
			rows.append(frappe._dict(holiday_date=d, description=h.description, weekly_off=0, is_half_day=h.is_half_day))
		old = sorted((str(getdate(h.holiday_date)), int(h.weekly_off or 0)) for h in hl.holidays)
		new = sorted((str(getdate(h.holiday_date)), int(h.weekly_off or 0)) for h in rows)
		if old == new:
			continue
		hl.set("holidays", [])
		for h in rows:
			hl.append("holidays", {"holiday_date": h.holiday_date, "description": h.description,
				"weekly_off": h.weekly_off, "is_half_day": h.is_half_day})
		hl.save(ignore_permissions=True)


# ---------------------------------------------------------------------------------------------
# Rotation tool (Employee Roster page, "Weekly Off Rotation")
# ---------------------------------------------------------------------------------------------

@frappe.whitelist()
def create_weekly_off_roster(employees, off_days, start_date, weeks, stagger=0, dry_run=0, **kwargs):
	"""Set one weekly off per week for each employee, following the rotation. Returns
	{"rows": [{employee, employee_name, week, start_date, end_date, off_day, off_date, status,
	message}], "created", "skipped", "failed", "warnings"}; status "To Set" (dry run), "Set",
	"Skipped" or "Failed". (kwargs: the old base_holiday_list argument is ignored.)"""
	check_can_edit()
	employees = list(dict.fromkeys(_as_list(employees)))
	off_days = _as_list(off_days)
	weeks, stagger, dry_run = int(weeks or 0), int(stagger or 0), int(dry_run or 0)
	start = getdate(start_date)

	if not employees:
		frappe.throw(_("Select at least one employee."))
	if not off_days:
		frappe.throw(_("Add at least one weekly off day to the rotation."))
	if any(d not in DAYS for d in off_days):
		frappe.throw(_("Weekly off days must be one of: {0}").format(", ".join(DAYS)))
	if not 1 <= weeks <= MAX_WEEKS:
		frappe.throw(_("Number of weeks must be between 1 and {0}.").format(MAX_WEEKS))
	if len(employees) > MAX_EMPLOYEES:
		frappe.throw(_("Select at most {0} employees at a time.").format(MAX_EMPLOYEES))

	emp_info = {e.name: e for e in frappe.get_all("Employee", filters={"name": ["in", employees]},
		fields=["name", "employee_name", "company", "status", "default_shift"])}
	missing = [e for e in employees if e not in emp_info]
	if missing:
		frappe.throw(_("Employee not found: {0}").format(", ".join(missing)))

	rows, counts = [], {"Set": 0, "Skipped": 0, "Failed": 0}
	for k, emp in enumerate(employees):
		info = emp_info[emp]
		for i in range(weeks):
			week = _dates(add_days(start, 7 * i), add_days(start, 7 * i + 6))
			day = off_days[(i + (k if stagger else 0)) % len(off_days)]
			off_date = next(d for d in week if d.weekday() == DAYS.index(day))
			row = {"employee": emp, "employee_name": info.employee_name, "week": i + 1,
				"start_date": week[0], "end_date": week[-1], "off_day": day, "off_date": off_date, "message": ""}
			if info.status != "Active":
				row.update(status="Skipped", message=_("Employee is {0}").format(info.status))
				counts["Skipped"] += 1
				rows.append(row)
				continue
			# exactly one weekly off this week: the chosen day on, the other days off
			changes = {d: d == off_date for d in week}
			savepoint = "weekly_off_rotation_row"
			frappe.db.savepoint(savepoint)
			try:
				res = set_weekly_offs(emp, changes, dry_run=bool(dry_run))
				status, msg = res.get(off_date, ("unchanged", ""))
				if status == "blocked":
					row.update(status="Skipped", message=msg)
					counts["Skipped"] += 1
				else:
					row["status"] = "To Set" if dry_run else "Set"
					counts["Set"] += 0 if dry_run else 1
					blocked = [f"{formatdate(d)}: {m}" for d, (s, m) in res.items() if s == "blocked" and d != off_date
						and m != _("Company holiday")]
					row["message"] = "; ".join(blocked)
			except Exception as e:
				frappe.db.rollback(save_point=savepoint)
				frappe.clear_messages()
				row.update(status="Failed", message=str(e)[:200])
				counts["Failed"] += 1
			rows.append(row)

	return {"rows": rows, "created": counts["Set"], "skipped": counts["Skipped"], "failed": counts["Failed"],
		"warnings": _shift_holiday_list_warnings(emp_info.values())}


def _shift_holiday_list_warnings(employees):
	"""HRMS auto attendance uses a Shift Type's own Holiday List instead of the employee's when the
	shift has one, which would ignore these weekly offs. Warn for the employees' default shifts."""
	employees = list(employees)
	shifts = {e.default_shift for e in employees if e.get("default_shift")}
	# 2026-12-11: on the main site shifts come from open-ended Shift Assignments (not Default Shift)
	shifts |= set(frappe.get_all("Shift Assignment", filters={"employee": ["in", [e.name for e in employees] or [""]],
		"docstatus": 1, "status": "Active", "start_date": ["<=", today()]}, pluck="shift_type", distinct=True))
	if not shifts:
		return []
	return [
		_("Shift Type {0} has its own Holiday List ({1}); auto attendance for that shift ignores these weekly offs. "
			"Clear the Holiday List on the Shift Type to use them.").format(s.name, s.holiday_list)
		for s in frappe.get_all("Shift Type", filters={"name": ["in", list(shifts)], "holiday_list": ["is", "set"]},
			fields=["name", "holiday_list"])
	]


# ---------------------------------------------------------------------------------------------
# Date-wise holidays per employee, for this app's pages, reports and reminders.
# ---------------------------------------------------------------------------------------------

def employee_holidays(employees, start, end):
	"""{employee: {date: weekly_off (1 / 0)}} for start..end.

	`employees` is a list of dicts with name, company and (optional) holiday_list.
	Follows HRMS 16 Holiday List Assignments date by date; an employee with no assignment at all,
	or an HRMS without assignments, falls back to the Employee's Holiday List, else the Company's
	default Holiday List.
	A list with no dates at all in the period shows its "Weekly Off" day (display fallback added
	2026-11-23 for "RKBG Holiday List 2026", whose Sunday dates were missing at the time).
	"""
	start, end = getdate(start), getdate(end)
	ranges = _assignment_ranges(employees, start, end)

	company_default = {}
	for e in employees:
		if ranges.get(e.name):
			continue
		hl = e.get("holiday_list")
		if not hl and e.company:
			if e.company not in company_default:
				company_default[e.company] = frappe.get_cached_value("Company", e.company, "default_holiday_list")
			hl = company_default[e.company]
		ranges[e.name] = [frappe._dict(holiday_list=hl, from_date=start, to_date=end)] if hl else []

	lists = {r.holiday_list for rs in ranges.values() for r in rs}
	dates = {hl: {} for hl in lists}
	if lists:
		for h in frappe.get_all("Holiday", filters={"parent": ["in", list(lists)],
			"holiday_date": ["between", [start, end]]}, fields=["parent", "holiday_date", "weekly_off"],
			parent_doctype="Holiday List"):
			dates[h.parent][getdate(h.holiday_date)] = h.weekly_off
	for hl in lists:
		if not dates[hl]:
			wday = frappe.get_cached_value("Holiday List", hl, "weekly_off")
			if wday in DAYS:
				idx = DAYS.index(wday)
				dates[hl] = {start + timedelta(days=i): 1 for i in range((end - start).days + 1)
					if (start + timedelta(days=i)).weekday() == idx}

	out = {}
	for emp, rs in ranges.items():
		out[emp] = {d: wo for r in rs for d, wo in dates.get(r.holiday_list, {}).items()
			if getdate(r.from_date) <= d <= getdate(r.to_date)}
	return out


def _assignment_ranges(employees, start, end):
	"""HRMS 16: {employee: [{holiday_list, from_date, to_date}]} from Holiday List Assignments.
	Returns {} when this HRMS has no assignments (then the caller uses the old fields)."""
	try:
		from hrms.utils.holiday_list import get_holiday_list_ranges_for_employees
	except ImportError:
		return {}
	if not frappe.db.exists("DocType", HLA):
		return {}
	return get_holiday_list_ranges_for_employees(
		{e.name: e.company for e in employees}, start, end, raise_exception=False) or {}
