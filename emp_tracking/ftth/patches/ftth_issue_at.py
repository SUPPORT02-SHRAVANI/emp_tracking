# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): fill the new Issue At / Issue Reason of existing Issue Sites from their
# old Issue Type, for the Sites Dashboard's issue drill-down (Pending > Issue sites > A End ...).
# The user chose to map only the clear ones (logic.OLD_ISSUE_MAP):
#   Permission Issue A End -> A End / Permission Issue
#   Permission Issue B End -> B End / Permission Issue
#   OLT Pending            -> OLT End / Port Availability Issue
#   Mail Approval Required -> Planning Approval (reason left blank)
# Every other Issue Type stays without an Issue At and shows as "Other issue" on the dashboard.
# Only Issue Sites (Site Status "Issue Site") whose Issue At is still empty are touched, so an
# Issue At typed by hand is never replaced. Written straight to the database: no notifications and
# "modified" stays as it was.

import frappe

from emp_tracking.ftth.logic import OLD_ISSUE_MAP


# Date: 2026-12-19
def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	for issue_type, (issue_at, reason) in OLD_ISSUE_MAP.items():
		names = frappe.get_all(
			"FTTH Work Order",
			filters={"site_status": "Issue Site", "issue_type": issue_type, "issue_at": ["is", "not set"]},
			pluck="name",
		)
		for name in names:
			frappe.db.set_value("FTTH Work Order", name, {"issue_at": issue_at, "issue_reason": reason},
								update_modified=False)
