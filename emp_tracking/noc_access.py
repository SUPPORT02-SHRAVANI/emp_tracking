# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# What a NOC executive may see in NOC Operations. Created 2026-12-17.
# User, 2026-12-17 (NOC sidebar screenshot): "don't show this to NOC executive" (NOC Reports,
# Performance & Teams, Settings), "only complaints which are open and not restored" (chosen: hide
# Resolved and Closed), "FULL MASTER DATA should show, not editable".
#
# Who is a NOC executive: complaint_edit_request.is_noc_executive (NOC Head role, not the Complaint
# edit approver, not a System Manager, and since 2026-12-17 not a NOC Manager).
#
# How it is enforced
#   - The new role NOC Manager (for Rishi and the managers, given with NOC Head) owns the NOC reports,
#     the NOC Summary and Team Map pages and the two settings doctypes; NOC Head no longer has them
#     (report / page JSON and patches/noc_manager_role.py). Frappe's sidebar lists a report or page
#     only for its roles and a doctype only when the user can read it, so the menu sections go away
#     without any script, and opening them by URL is refused.
#   - Master Data: NOC Head keeps read / report / export / print, NOC Manager gets full rights
#     (patches/noc_manager_role.py). New localities from the complaint form are still made by
#     area.create_locality, which inserts with ignore_permissions on purpose.
#   - Complaints: complaint_conditions() below (permission_query_conditions in hooks.py) leaves
#     Resolved and Closed complaints out of an executive's lists and reports. Single records stay
#     readable, so the form still reloads after "Confirm Restored" moves a complaint to Resolved.
#   - Server methods that only check Complaint / Maintenance Team read (NOC Summary's summary_board,
#     Team Map's get_team_map) call block_noc_executive().
#
# Change log
#   2026-12-21  Restored: the file was found empty (0 bytes since 2026-12-19 17:25, cause unknown),
#               which broke every Complaint Information list ("module 'emp_tracking.noc_access' has
#               no attribute 'complaint_conditions'"), including the mobile app's Complaints tab.
#               Content put back unchanged from the last known copy (read on 2026-12-19).
#   2026-12-30  Fiber Restored hidden too: the complaint flow now runs In Progress -> Operator Confirmation ->
#               Fiber Restored -> Closed, so Fiber Restored is where Resolved used to be.

import frappe
from frappe import _

MANAGER_ROLE = "NOC Manager"
# Workflow states left out of a NOC executive's complaint lists (user's choice, 2026-12-17)
# 2026-12-30: + Fiber Restored, which took Resolved's place after the operator's confirmation (new order)
HIDDEN_STATES = ("Fiber Restored", "Resolved", "Closed")


# Date: 2026-12-17
def complaint_conditions(user=None):
	"""permission_query_conditions for Complaint Information: an executive's lists skip HIDDEN_STATES."""
	from emp_tracking.emp_tracking.doctype.complaint_edit_request.complaint_edit_request import is_noc_executive

	if not is_noc_executive(user or frappe.session.user):
		return ""
	states = ", ".join(frappe.db.escape(s) for s in HIDDEN_STATES)
	# a complaint with no workflow state yet is open, so it stays in the list
	return f"ifnull(`tabComplaint Information`.`workflow_state`, '') not in ({states})"


# Date: 2026-12-17
def block_noc_executive():
	"""Refuse a manager-only NOC screen's data to a NOC executive."""
	from emp_tracking.emp_tracking.doctype.complaint_edit_request.complaint_edit_request import is_noc_executive

	if is_noc_executive():
		frappe.throw(_("This NOC screen is for NOC managers only."), frappe.PermissionError)
