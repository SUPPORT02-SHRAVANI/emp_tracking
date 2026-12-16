# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Area Manager sees only their own team's people (created 2026-12-16, user: "limit area managers
# to their own team").
#
# Who is limited: a user with the Area Manager role and none of the broader roles below (HR, NOC
# Head, Management, System Manager). Everyone else is not affected.
#
# "Their own team": the Areas whose "Area Manager (Login)" (Area.area_manager) is the user give the
# team area(s) (Area.team_area, or the area itself when it is a team area, e.g. "Area 1"); the
# Maintenance Teams of those team areas (Maintenance Team.area) give the people: every member
# (Maintenance Team Member.employee) and the team leader. The manager's own Employee record counts
# too. A limited user with no area set sees nobody.
#
# Applied to the records the mobile app's manager tabs read through the manager's own login
# (Team / Approvals / Report), and to the desk lists of the same doctypes: Employee, Employee
# Checkin, Attendance, Location Ping, Shift Assignment, Employee Regularization Request, Employee
# Home Location and Leave Application (a leave addressed to the user as Leave Approver also shows,
# whatever the team). Registered in hooks.py: permission_query_conditions for lists / reports,
# has_permission for single records. Frappe's has_permission hooks can only deny, and a None answer
# counts as a denial, so users this does not apply to get True (same as ftth_access.py).

import frappe

ROLE = "Area Manager"
# Any of these roles means the user works with every employee, not one team.
BROADER_ROLES = {"System Manager", "Administrator", "HR Manager", "HR User", "NOC Head", "Management"}

# doctype -> the field holding the employee ("name" for Employee itself)
EMPLOYEE_FIELD = {
	"Employee": "name",
	"Employee Checkin": "employee",
	"Attendance": "employee",
	"Location Ping": "employee",
	"Shift Assignment": "employee",
	"Employee Regularization Request": "employee",
	"Employee Home Location": "employee",
	"Leave Application": "employee",
}


# Date: 2026-12-16
def is_limited(user):
	"""True for an Area Manager login without a broader role."""
	if user == "Administrator":
		return False
	roles = set(frappe.get_roles(user))
	return ROLE in roles and not roles & BROADER_ROLES


# Date: 2026-12-16
def team_employees(user):
	"""Employee IDs of the user's own team(s), worked out once per request (see the header)."""
	# frappe.local (Frappe 16) has no __dict__: use getattr / setattr for the per-request cache
	cache = getattr(frappe.local, "area_manager_team_cache", None)
	if cache is None:
		cache = {}
		frappe.local.area_manager_team_cache = cache
	if user in cache:
		return cache[user]
	areas = frappe.get_all("Area", filters={"area_manager": user}, fields=["name", "team_area"])
	team_areas = list({a.team_area or a.name for a in areas})
	ids = set()
	if team_areas:
		teams = frappe.get_all("Maintenance Team", filters={"area": ["in", team_areas]}, fields=["name", "team_leader"])
		ids |= {t.team_leader for t in teams if t.team_leader}
		if teams:
			ids |= set(frappe.get_all("Maintenance Team Member", filters={"parenttype": "Maintenance Team",
				"parent": ["in", [t.name for t in teams]]}, pluck="employee"))
	own = frappe.db.get_value("Employee", {"user_id": user}, "name")
	if own:
		ids.add(own)
	ids.discard(None)
	cache[user] = ids
	return ids


# Date: 2026-12-16
def _condition(doctype, user=None):
	"""SQL condition for lists / reports of `doctype`: only the team's employees ("" = no limit)."""
	user = user or frappe.session.user
	if not is_limited(user):
		return ""
	ids = team_employees(user)
	column = f"`tab{doctype}`.`{EMPLOYEE_FIELD[doctype]}`"
	cond = f"{column} in ({', '.join(frappe.db.escape(e) for e in sorted(ids))})" if ids else "1=0"
	if doctype == "Leave Application":
		# a leave sent to this user to approve shows even from outside the team
		cond = f"({cond} or `tabLeave Application`.`leave_approver` = {frappe.db.escape(user)})"
	return cond


# Date: 2026-12-16
def _allowed(doc, user=None):
	"""Single record: a limited user may open it only for an employee of their team."""
	user = user or frappe.session.user
	if not is_limited(user):
		return True
	if doc.doctype == "Leave Application" and doc.get("leave_approver") == user:
		return True
	employee = doc.name if doc.doctype == "Employee" else doc.get(EMPLOYEE_FIELD[doc.doctype])
	return bool(employee) and employee in team_employees(user)


# One function per doctype: Frappe calls permission_query_conditions hooks with the user only.
def employee_conditions(user=None):
	return _condition("Employee", user)


def employee_checkin_conditions(user=None):
	return _condition("Employee Checkin", user)


def attendance_conditions(user=None):
	return _condition("Attendance", user)


def location_ping_conditions(user=None):
	return _condition("Location Ping", user)


def shift_assignment_conditions(user=None):
	return _condition("Shift Assignment", user)


def regularization_conditions(user=None):
	return _condition("Employee Regularization Request", user)


def home_location_conditions(user=None):
	return _condition("Employee Home Location", user)


def leave_application_conditions(user=None):
	return _condition("Leave Application", user)


# Date: 2026-12-16
def has_permission(doc, ptype=None, user=None, debug=False):
	"""has_permission hook for every doctype in EMPLOYEE_FIELD."""
	return _allowed(doc, user)
