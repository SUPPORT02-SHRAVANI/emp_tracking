# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# FTTH Work Order access for field logins (created 2026-12-02, user: "make fiber team login").
#
# A user with one of the office roles (FULL_ACCESS_ROLES) sees every work order. Otherwise a user holding
# one or more of the field roles sees only the work orders that are theirs, the union over those roles:
#   Fiber Team     work orders whose Fiber Team has them as "Team Login" (Fiber Team doctype)
#   Area Manager   work orders whose Area Manager (Login) is them, or whose Area Manager is a Field Staff
#                  linked to their Employee (older work orders without the login filled in)
#   Splicing Team  work orders where one of their Field Staff (linked to their Employee) is on the splicing
#                  team (Splicer / Assistant Splicer of any team)
# Every other user is not affected. Registered in hooks.py (permission_query_conditions for lists / reports,
# has_permission for single records). Frappe's has_permission hooks can only deny, and a None answer counts
# as a denial, so users this does not apply to get True.
#
# Change log
#   2026-12-02  Created: Fiber Team logins see only their team's work orders.
#   2026-12-24  Area Manager and Splicing Team limited to their own work orders too (user: "fix all three"
#               after a test with real employee logins showed a splicer and an Area Manager could list all
#               3,017 work orders). The EVision Settings "Demo Area Manager" login keeps seeing every work
#               order, as it does every complaint (area_manager_access.is_demo_manager, user's 2026-12-22 rule).
#               A user with Fiber Team and Area Manager now sees both sets (was: every work order).

import frappe

from emp_tracking.ftth.doctype.ftth_settings.ftth_settings import SPLICING_TEAM_FIELDS

WORK_ORDER = "FTTH Work Order"
# 2026-12-24: these roles work with all work orders (create, approve, bill); was OTHER_WORK_ROLES, which also
# listed Area Manager and Splicing Team, now limited below
FULL_ACCESS_ROLES = {
	"System Manager", "Administrator", "Project Head", "FTTH Manager", "FTTH User",
	"Accounts User", "Accounts Manager", "Management",
}
LIMITED_ROLES = ("Fiber Team", "Area Manager", "Splicing Team")
# every Splicer / Assistant Splicer field of a work order (teams 1-4 and the sheet import's assistant_splicer)
SPLICER_FIELDS = tuple(f for pair in SPLICING_TEAM_FIELDS for f in pair) + ("assistant_splicer",)


def limited_roles(user):
	"""The field roles that limit this user's work orders; empty = no limit (office role, or none of them)."""
	if user == "Administrator":
		return set()
	roles = set(frappe.get_roles(user))
	if roles & FULL_ACCESS_ROLES:
		return set()
	limited = roles & set(LIMITED_ROLES)
	if "Area Manager" in limited and _is_demo_manager(user):
		return set()  # 2026-12-24: the demo Area Manager login sees every work order
	return limited


# Date: 2026-12-24
def _is_demo_manager(user):
	"""area_manager_access.is_demo_manager (EVision Settings > Demo Area Manager, 2026-12-22). A site whose code
	is older than that setting has no demo login: nobody is one, and Area Managers stay limited."""
	try:
		from emp_tracking.area_manager_access import is_demo_manager
	except ImportError:
		return False
	return is_demo_manager(user)


def is_fiber_team_only(user):
	"""Kept for callers of the 2026-12-02 name: True when the user's only limiting role is Fiber Team."""
	return limited_roles(user) == {"Fiber Team"}


def user_fiber_teams(user):
	return frappe.get_all("Fiber Team", filters={"team_login": user}, pluck="name")


# Date: 2026-12-24
def user_field_staff(user):
	"""Field Staff names linked to the user's Employee record(s) (Employee.user_id = user)."""
	employees = frappe.get_all("Employee", filters={"user_id": user}, pluck="name")
	if not employees:
		return []
	return frappe.get_all("Field Staff", filters={"employee": ["in", employees]}, pluck="name")


def _in(column, values):
	return "`tabFTTH Work Order`.`{0}` in ({1})".format(column, ", ".join(frappe.db.escape(v) for v in values))


# Date: 2026-12-02 (2026-12-24: Area Manager and Splicing Team added)
def get_permission_query_conditions(user=None):
	"""SQL condition for work order lists / reports: the user's own work orders; none when they have none."""
	user = user or frappe.session.user
	roles = limited_roles(user)
	if not roles:
		return ""
	parts = []
	if "Fiber Team" in roles:
		teams = user_fiber_teams(user)
		if teams:
			parts.append(_in("fiber_team", teams))
	staff = user_field_staff(user) if roles & {"Area Manager", "Splicing Team"} else []
	if "Area Manager" in roles:
		parts.append("`tabFTTH Work Order`.`area_manager_user` = {0}".format(frappe.db.escape(user)))
		if staff:
			parts.append(_in("area_manager", staff))
	if "Splicing Team" in roles and staff:
		parts.extend(_in(field, staff) for field in SPLICER_FIELDS)
	return "({0})".format(" or ".join(parts)) if parts else "1=0"


# Date: 2026-12-02 (2026-12-24: Area Manager and Splicing Team added)
def has_permission(doc, ptype=None, user=None, debug=False):
	"""Single work order: a limited user may open it only when it is theirs under one of their roles."""
	user = user or frappe.session.user
	roles = limited_roles(user)
	if not roles:
		return True
	if "Fiber Team" in roles and doc.get("fiber_team") and doc.get("fiber_team") in user_fiber_teams(user):
		return True
	if "Area Manager" in roles and doc.get("area_manager_user") == user:
		return True
	staff = set(user_field_staff(user)) if roles & {"Area Manager", "Splicing Team"} else set()
	if "Area Manager" in roles and doc.get("area_manager") in staff:
		return True
	if "Splicing Team" in roles and any(doc.get(field) in staff for field in SPLICER_FIELDS if doc.get(field)):
		return True
	return False
