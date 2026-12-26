# ---------------------------------------------------------------------------------------------
# Patch: open complaints with no Area Manager (Login) get their team area's manager login.
# Created 2026-12-26. On the main site Area Managers saw no assigned complaints and got no
# notifications: area.area_managers() only knew the Team Area's own login field and a full-name
# match, while the managers' logins (Create User) are linked through Field Staff > Employee >
# User ID. area_managers() now follows that link; this fills the complaints already saved without
# a manager. Only open complaints (not Resolved / Closed) and only an empty area_manager: a manager
# NOC picked by hand is never replaced. No notification is sent for these. Safe to run again.
# ---------------------------------------------------------------------------------------------

import frappe

from emp_tracking.emp_tracking.doctype.area.area import area_managers

DONE = ("Resolved", "Closed")


def execute():
	rows = frappe.db.sql("""
		select c.name, coalesce(nullif(c.team_area, ''), n.team_area) as team_area, c.area_manager_staff
		from `tabComplaint Information` c
		left join `tabGIS Node` n on n.name = upper(c.node_id)
		where ifnull(c.area_manager, '') = '' and ifnull(c.workflow_state, '') not in %(done)s""",
		{"done": DONE}, as_dict=True)
	managers, filled = {}, 0
	for row in rows:
		if not row.team_area:
			continue
		if row.team_area not in managers:
			managers[row.team_area] = area_managers(row.team_area)
		staff, user = managers[row.team_area]
		if not user:
			continue
		values = {"area_manager": user, "team_area": row.team_area}
		if staff and not row.area_manager_staff:
			values["area_manager_staff"] = staff
		frappe.db.set_value("Complaint Information", row.name, values, update_modified=False)
		filled += 1
	frappe.db.commit()
	print(f"Complaint Area Manager login: {filled} of {len(rows)} open complaints without one filled")
