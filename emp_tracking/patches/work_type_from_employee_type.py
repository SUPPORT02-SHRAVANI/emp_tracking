# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: Work Type copied from Employee Type. Created 2026-12-30.
#
# The user keeps one field: Employee Type (Field Employee / Office Employee) stays on the form and the old
# Work Type (Field / Office) is hidden (workforce_dashboard/setup.py). Work Type is still read by the
# dashboard hours split, the Field Staff reports, the tracking watchdog and the mobile app, so from now on
# Employee.before_save copies Employee Type into it (app_attendance.sync_work_type). This patch does the
# same once for the employees saved before that.
#
# What it does (safe to run again): Field Employee -> Work Type "Field", Office Employee -> "Office".
# Direct update, so "modified" and the employees' other data are not touched. Employees with a blank
# Employee Type keep their Work Type (blank Work Type = the dashboard decides from GPS trips).
# On main (checked 2026-12-30) all 118 active employees have an Employee Type; 109 had a blank Work Type
# and one Office Employee had Work Type "Field" (becomes "Office").
# ---------------------------------------------------------------------------------------------

import frappe

from emp_tracking.app_attendance import EMPLOYEE_TYPE_TO_WORK_TYPE


def execute():
	if not (frappe.db.has_column("Employee", "custom_employee_type") and frappe.db.has_column("Employee", "custom_work_type")):
		return
	for employee_type, work_type in EMPLOYEE_TYPE_TO_WORK_TYPE.items():
		frappe.db.sql(
			"update `tabEmployee` set custom_work_type = %s where custom_employee_type = %s"
			" and ifnull(custom_work_type, '') != %s",
			(work_type, employee_type, work_type),
		)
