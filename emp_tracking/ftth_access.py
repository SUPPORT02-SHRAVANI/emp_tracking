# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# FTTH Work Order access for Fiber Team logins (created 2026-12-02, user: "make fiber team login").
#
# A user whose only work role is Fiber Team sees and opens only the work orders whose Fiber Team
# has them as "Team Login" (Fiber Team doctype). Every other user is not affected. Registered in
# hooks.py (permission_query_conditions for lists / reports, has_permission for single records).
# Frappe's has_permission hooks can only deny, and a None answer counts as a denial, so users
# this does not apply to get True.

import frappe

WORK_ORDER = "FTTH Work Order"
# Any of these roles means the user works with all work orders (or by area), not as a fiber team
OTHER_WORK_ROLES = {
	"System Manager", "Administrator", "Project Head", "FTTH Manager", "FTTH User", "Area Manager",
	"Splicing Team", "Accounts User", "Accounts Manager", "Management",
}


def is_fiber_team_only(user):
	roles = set(frappe.get_roles(user))
	return user != "Administrator" and "Fiber Team" in roles and not roles & OTHER_WORK_ROLES


def user_fiber_teams(user):
	return frappe.get_all("Fiber Team", filters={"team_login": user}, pluck="name")


# Date: 2026-12-02
def get_permission_query_conditions(user=None):
	"""SQL condition for work order lists / reports: only the user's team(s); none without a team."""
	user = user or frappe.session.user
	if not is_fiber_team_only(user):
		return ""
	teams = user_fiber_teams(user)
	if not teams:
		return "1=0"
	return "`tabFTTH Work Order`.`fiber_team` in ({0})".format(", ".join(frappe.db.escape(t) for t in teams))


# Date: 2026-12-02
def has_permission(doc, ptype=None, user=None, debug=False):
	"""Single work order: a fiber-team-only user may open it only when it is assigned to their team."""
	user = user or frappe.session.user
	if not is_fiber_team_only(user):
		return True
	return bool(doc.get("fiber_team")) and doc.get("fiber_team") in user_fiber_teams(user)
