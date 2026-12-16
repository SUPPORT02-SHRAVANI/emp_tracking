# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-16. The team areas' Operations Manager (new Area field), from the user's hierarchy
# (2026-12-16: crews -> TEAM 1-6 -> Area Manager -> Amol / Shyam) and the client's leave-approval
# list ("Leave approval.docx", 2026-12-16):
#   Amol Jagdale  -> Akash Pardeshi (Area 1), Rahul Dilliwala (Area 2), Amar Belapurkar (Area 6)
#   Shyam Morale  -> Sachin Khude (Area 4), Vilas Gaikwad (Area 5)
# Area 3 (Sanket Kandhare) is not under either one in that list, so it is left empty (to be set on
# the Area by hand once the user confirms).
# The managers are found by name among active Employees (ids differ between sites); an area is set
# only when its Area Manager is the expected person and the field is still empty, so a value set by
# hand is never overwritten. Safe to run again.

import frappe

# manager name parts -> {team area: a word of its Area Manager's name, as a check}
PLAN = {
	("Amol", "Jagdale"): {"Area 1": "Akash", "Area 2": "Rahul", "Area 6": "Amar"},
	("Shyam", "Morale"): {"Area 4": "Sachin", "Area 5": "Vilas"},
}


def execute():
	if not frappe.db.has_column("Area", "operations_manager"):
		return
	for (first, last), areas in PLAN.items():
		found = frappe.get_all("Employee", filters={"status": "Active", "employee_name": ["like", f"%{first}%{last}%"]},
			fields=["name", "employee_name"])
		if len(found) != 1:  # none or more than one: leave it for the user to set by hand
			print(f"area_operations_managers: {first} {last}: {len(found)} active employees match, skipped")
			continue
		emp = found[0]
		for area, manager_word in areas.items():
			row = frappe.db.get_value("Area", area, ["is_team_area", "field_manager", "operations_manager"], as_dict=True)
			if not row or not row.is_team_area or row.operations_manager:
				continue
			if manager_word.lower() not in (row.field_manager or "").lower():
				print(f"area_operations_managers: {area} manager is {row.field_manager!r}, not {manager_word}; skipped")
				continue
			frappe.db.set_value("Area", area, {"operations_manager": emp.name, "operations_manager_name": emp.employee_name},
				update_modified=False)
