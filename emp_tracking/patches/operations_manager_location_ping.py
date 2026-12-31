# ---------------------------------------------------------------------------------------------
# Patch: Operations Manager may read Location Ping. Created 2026-12-30.
# An Operations Manager (e.g. Shyam Morale, over the Area Managers of Area 4 and 5) now gets the mobile app's
# manager view; its Team tab reads each person's last GPS point (fetchTeamToday -> Location Ping) through the
# manager's own login, and that read failed with 403 ("Frappe manager API error" toast, "last seen" empty).
# User, 2026-12-30: "yes give location ping read to operations manager" (after being told the role is not
# limited to a team, so it reads every employee's pings, as it already reads every Employee Checkin).
# Read and report only, as a Custom DocPerm with the same grant() as the other role patches: upgrade-safe,
# rights the role already has are left as they are, nothing is removed.
# ---------------------------------------------------------------------------------------------

import frappe

from emp_tracking.patches.noc_head_permissions import grant

ROLE = "Operations Manager"


def execute():
	if not frappe.db.exists("Role", ROLE):
		return
	grant("Location Ping", ROLE, ("read", "report"))
	frappe.clear_cache()
