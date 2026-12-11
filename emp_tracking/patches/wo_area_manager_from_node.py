# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: open FTTH Work Orders take their GIS Node's Area Manager. Created 2026-12-10.
#
# User: "is area manager assigned node wise in OH project" -> "do both". The form only filled the
# Area Manager when it was empty, so most open work orders kept the name from the imported sheet
# (e.g. "Shyam Morale") instead of their node's manager (the node's Team Area manager).
#
# What it does (safe to run again):
#   For every work order not Closed / Cancelled whose GIS Node has an Area Manager that differs from
#   the work order's: Area Manager and number from the node, and Area Manager (Login) looked up again
#   (login_of; empty when the person has no login). Work orders whose node has no Area Manager keep
#   theirs (user's choice). Direct update, so stages, notifications and "modified" are not touched.
# ---------------------------------------------------------------------------------------------

import frappe

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import login_of


def execute():
	rows = frappe.db.sql(
		"""select w.name, g.area_manager, g.area_manager_no
		from `tabFTTH Work Order` w join `tabGIS Node` g on g.name = w.gis
		where w.stage not in ('Closed', 'Cancelled')
			and coalesce(g.area_manager, '') != ''
			and coalesce(w.area_manager, '') != g.area_manager""",
		as_dict=True,
	)
	logins = {}
	for r in rows:
		if r.area_manager not in logins:
			logins[r.area_manager] = login_of(r.area_manager)
		values = {"area_manager": r.area_manager, "area_manager_user": logins[r.area_manager]}
		if r.area_manager_no:
			values["area_manager_no"] = r.area_manager_no
		frappe.db.set_value("FTTH Work Order", r.name, values, update_modified=False)
	print(f"Work order Area Manager from GIS Node: {len(rows)} updated; logins found: "
		f"{ {k: v for k, v in logins.items() if v} or 'none' }")
