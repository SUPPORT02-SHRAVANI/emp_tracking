# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Field Staff: the people who work in the field (splicers, riders, area managers ...).
#
# Change log
#   2026-11-30  Employee link (user: "field staff take from employee list"): picking an Employee
#               fills Name and Contact No from it, before the record is named (the record is named
#               after Name). One Field Staff per Employee. Employee stays optional for people who
#               are not employees (e.g. an Airtel engineer).
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.model.document import Document


class FieldStaff(Document):
	# Date: 2026-11-30
	def before_naming(self):
		# checked before naming too: the record is named after the employee, so a second one
		# would otherwise stop on the duplicate name instead of this message
		self.check_one_per_employee()
		self.fill_from_employee()

	def validate(self):
		self.fill_from_employee()
		self.check_one_per_employee()

	# Date: 2026-11-30
	def check_one_per_employee(self):
		if self.employee:
			other = frappe.db.get_value("Field Staff", {"employee": self.employee, "name": ["!=", self.name or ""]})
			if other:
				frappe.throw(_("{0} is already Field Staff {1}.").format(self.employee, other))

	# Date: 2026-11-30
	def fill_from_employee(self):
		"""Name (when empty or new) and Contact No (when empty) from the linked Employee."""
		if not self.employee:
			return
		emp = frappe.db.get_value("Employee", self.employee, ["employee_name", "cell_number"], as_dict=True)
		if not emp:
			return
		if self.is_new() or not self.staff_name:
			self.staff_name = emp.employee_name
		if not self.contact_no and emp.cell_number:
			self.contact_no = emp.cell_number
