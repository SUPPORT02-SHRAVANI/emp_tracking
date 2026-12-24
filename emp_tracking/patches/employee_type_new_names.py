# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: Employee Type old values to the current option names. Created 2026-12-24.
#
# Employee.custom_employee_type allows "Field Employee" / "Office Employee" (workforce_dashboard/setup.py, the
# names the mobile app uses), but the fixture still listed the old "Office" / "Field" until 2026-12-24, and
# employees saved with those old values can no longer be saved at all ("Employee Type cannot be Office").
# On newsite 24 had "Office" and 2 "Field" (found while linking real employee logins; user: "fix all three").
#
# What it does (safe to run again): "Office" -> "Office Employee", "Field" -> "Field Employee". Direct update,
# so "modified" and the employees' other data are not touched. Other values (and blank) are left as they are.
# ---------------------------------------------------------------------------------------------

import frappe

OLD_TO_NEW = {"Office": "Office Employee", "Field": "Field Employee"}


def execute():
	if not frappe.db.has_column("Employee", "custom_employee_type"):
		return
	for old, new in OLD_TO_NEW.items():
		frappe.db.sql("update `tabEmployee` set custom_employee_type = %s where custom_employee_type = %s", (new, old))
