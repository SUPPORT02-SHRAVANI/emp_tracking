# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

"""Employee Home Location (created 2026-10-21 in this app; previously a hand-made custom DocType on the
cloud site). One record per employee (named by employee). Saved from the mobile app and approved by the
manager; an approved location lets the employee punch IN from home.

Change log
	2026-12-23  Approval is checked on the server (validate). Security review: anyone who can edit the
	            record (the Employee role, the app's shared API user) could set "Approved" on their own
	            home, or move an approved home and keep it approved. Since 2026-12-23 only an Approved
	            home gives Home Hours (noc_dashboard.add_location_hours), so this matters.
	            Rules:
	              - Approving / rejecting needs a deciding role (DECIDER_ROLES) and is refused to the
	                app's shared API user (role Mobile App API) and to the employee themselves.
	              - A new record from anyone else always starts as Pending.
	              - Moving the location (latitude, longitude, radius) sends it back to Pending unless
	                the person saving may decide.
	              - approved_by / approved_on are set by the server from the real login and time.
"""

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime

# Roles that may approve or reject a home location (the managers who use the app's Approvals tab
# are Leave Approvers / Area Managers; HR decides from the desk).
DECIDER_ROLES = {"HR Manager", "HR User", "System Manager", "Area Manager", "Leave Approver"}
# The mobile app's shared API login: it acts for every employee, so it may never decide.
APP_API_ROLE = "Mobile App API"
DECISIONS = ("Approved", "Rejected")
POSITION_FIELDS = ("latitude", "longitude", "geofence_radius_meters")


# Date: 2026-12-23
def can_decide(employee, user=None):
	"""True when `user` may approve / reject the home location of `employee` (see the change log)."""
	user = user or frappe.session.user
	if user == "Administrator":
		return True
	roles = set(frappe.get_roles(user))
	if APP_API_ROLE in roles or not roles & DECIDER_ROLES:
		return False
	# nobody approves their own home
	return frappe.db.get_value("Employee", employee, "user_id") != user


class EmployeeHomeLocation(Document):
	# Date: 2026-12-23
	def validate(self):
		before = self.get_doc_before_save()
		decider = can_decide(self.employee)
		status = self.approval_status or ""
		old_status = (before.approval_status or "") if before else ""

		if not before:
			# a new record: only a decider may create it already decided
			if status in DECISIONS and not decider:
				self._make_pending()
		else:
			moved = any(str(self.get(f) or "") != str(before.get(f) or "") for f in POSITION_FIELDS)
			# setting a decision needs a decider; going back to Pending (a resubmission) is allowed
			if status != old_status and status in DECISIONS and not decider:
				frappe.throw(_("Only the approver can approve or reject a home location."), frappe.PermissionError)
			if moved and not decider:
				self._make_pending()

		# record who really decided, and when (the app's own label is not trusted)
		if self.approval_status in DECISIONS and (not before or self.approval_status != old_status):
			self.approved_by = frappe.session.user
			self.approved_on = now_datetime()

	def _make_pending(self):
		self.approval_status = "Pending"
		self.approved_by = None
		self.approved_on = None
