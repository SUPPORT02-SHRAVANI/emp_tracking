# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: complaints in "Resolved" moved to "Fiber Restored". Created 2026-12-30.
#
# The OHP Maintenance Workflow's order after In Progress changed (user: "yeh flow change nahi kiya?"; chose "Drop
# Resolved"): In Progress -> Operator Confirmation (NOC: Inform Operator) -> Fiber Restored (NOC: Confirm Restored)
# -> Closed. "Resolved" (operator confirmed, waiting for Close) is not used any more; Fiber Restored now means
# that, so a complaint still in Resolved moves there and can be closed with the new "Close" step.
#
# Old "Fiber Restored" complaints (the field team said restored, NOC had not informed the operator yet) would
# now read as operator-confirmed, so they go to the new "Confirmation Pending" (user's handwritten flow: In
# progress -> Confirmation pending (NOC executive) -> Operator confirmation -> Fiber Restored), where the NOC
# executive checks them and informs the operator.
# On main (checked 2026-12-30): 1 in Resolved, none in Fiber Restored. Direct update: "modified" is not touched;
# Link Status follows the new step; the times already stamped stay.
# ---------------------------------------------------------------------------------------------

import frappe


def execute():
	if not frappe.db.has_column("Complaint Information", "workflow_state"):
		return
	# order matters: the old Fiber Restored ones first, before Resolved becomes Fiber Restored
	frappe.db.sql("""update `tabComplaint Information` set workflow_state = 'Confirmation Pending',
		link_status = 'CONFIRMATION PENDING' where workflow_state = 'Fiber Restored' and docstatus < 2""")
	frappe.db.sql("""update `tabComplaint Information` set workflow_state = 'Fiber Restored', link_status = 'RESTORED'
		where workflow_state = 'Resolved' and docstatus < 2""")
