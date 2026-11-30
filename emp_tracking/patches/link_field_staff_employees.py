# ---------------------------------------------------------------------------------------------
# Patch: link existing Field Staff to their Employee. Created 2026-11-30 (user: "field staff take
# from employee list"). Only a Name that matches exactly one Employee name (case and spaces
# ignored) is linked; nothing else is changed, renamed or deleted. Records that match no
# Employee (spelling differences, or names that are not people) stay as they are.
# ---------------------------------------------------------------------------------------------

import re

import frappe


def norm(text):
	return re.sub(r"\s+", " ", (text or "").strip().lower())


def execute():
	frappe.reload_doc("ftth", "doctype", "field_staff")
	by_name = {}
	for e in frappe.get_all("Employee", fields=["name", "employee_name"]):
		by_name.setdefault(norm(e.employee_name), []).append(e.name)
	taken = set(frappe.get_all("Field Staff", filters={"employee": ["is", "set"]}, pluck="employee"))
	linked = 0
	for f in frappe.get_all("Field Staff", filters={"employee": ["is", "not set"]}, fields=["name", "staff_name"]):
		match = by_name.get(norm(f.staff_name)) or []
		if len(match) == 1 and match[0] not in taken:
			frappe.db.set_value("Field Staff", f.name, "employee", match[0], update_modified=False)
			taken.add(match[0])
			linked += 1
	print(f"Field Staff linked to Employee: {linked}")
