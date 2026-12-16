# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# RFO Type: master of Reason for Outage types (created 2026-12-16, user: "for RFO type make a
# master, so they can add more of them"). Complaint Information's RFO Type and Reason for Delay in
# Aligning the Team link to it; the mobile app's RFO sheet lists the enabled ones
# (complaint_information.field_job_rfo_options). Filled from the old dropdown by patch rfo_type_master.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe.model.document import Document


class RFOType(Document):
	# Date: 2026-12-16
	def autoname(self):
		"""Name = the type with single spaces ("FIBER  CUT " = "FIBER CUT"), as the NOC sheet import
		matches it. Done here, not in validate: Frappe names a new record before validate runs."""
		self.rfo_type = " ".join((self.rfo_type or "").split())
		self.name = self.rfo_type


# Date: 2026-12-16
def enabled_rfo_types():
	"""Enabled RFO Types in the order they were added (the old dropdown's order first)."""
	return frappe.get_all("RFO Type", filters={"enabled": 1}, pluck="name", order_by="creation asc, name asc")
