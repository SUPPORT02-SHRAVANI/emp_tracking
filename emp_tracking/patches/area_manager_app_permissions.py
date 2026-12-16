# ---------------------------------------------------------------------------------------------
# Patch: Area Manager can open the mobile app's manager tabs. Created 2026-12-16.
# User logged in to the app as the demo Area Manager (areamanager@demo.local) and the Report tab
# said "Request failed with status code 403" (Approvals: fetchPendingRegularizationRequests too).
# The manager tabs read through the manager's own Frappe login (services/managerApi.ts), and the
# Area Manager role could read only Employee, Leave Application and Complaint Information.
# Checked on newsite.local with frappe.has_permission: missing were
#   - Team tab (fetchTeamToday): Employee Checkin, Shift Assignment, Shift Type, Location Ping;
#   - Report tab (fetchTeamMonth): Attendance;
#   - Approvals tab: Employee Regularization Request, Employee Home Location.
# Read (and report) only: the approve / reject buttons write through the app's own API user, not
# the manager's login, so no write right is needed. Added as Custom DocPerm (Role Permissions
# Manager rules) with the same grant() as noc_head_permissions: upgrade-safe, rights the role
# already has are left as they are, nothing is removed.
# Also level 1 of Employee Checkin: its "time" field is on permission level 1 (HRMS), and the Team
# tab filters check-ins by time ("You do not have permission to access field: Employee Checkin.time").
# ---------------------------------------------------------------------------------------------

import frappe
from frappe.permissions import add_permission, update_permission_property

from emp_tracking.patches.noc_head_permissions import grant

ROLE = "Area Manager"
READ = ("read", "report")
DOCTYPES = (
	"Employee Checkin",
	"Shift Assignment",
	"Shift Type",
	"Location Ping",
	"Attendance",
	"Employee Regularization Request",
	"Employee Home Location",
)


# Fields above level 0 the tabs read: doctype -> permission levels (read only).
LEVELS = {"Employee Checkin": (1,)}


def execute():
	for doctype in DOCTYPES:
		grant(doctype, ROLE, READ)
	for doctype, levels in LEVELS.items():
		for level in levels:
			if not frappe.db.get_value("Custom DocPerm", {"parent": doctype, "role": ROLE, "permlevel": level}):
				add_permission(doctype, ROLE, level)
			update_permission_property(doctype, ROLE, level, "read", 1)
	frappe.clear_cache()
