# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# Fiber Team
# Change log
#   2026-11-28  Team Area (Area 1-6) added (user: "put this in fiber team"); it must be one of the
#               six team areas, not a locality.
#   2026-12-02  Team Login (user: "make fiber team login"): one login per team; it gets the Fiber
#               Team role, sees only its team's work orders (ftth_access) and gets the Fiber Work
#               notifications (ftth_stages.stage_users).
#   2026-12-02  Search fields series_no, team_area: Fiber Team dropdowns show the Team Area too.
#   2026-12-19  Team Area links to the new Team Area master (Area 1-6 moved out of Area), so the
#               "not a locality" check is no longer needed.
#   2026-12-29  on_update / after_delete: work orders' Team (Vendor) re-filled when a team's Team Area or name
#               changes, or the team is deleted (ftth_work_order.refresh_vendor_team).

import frappe
from frappe import _
from frappe.model.document import Document


class FiberTeam(Document):
	# Date: 2026-11-28 (2026-12-19: Team Area check dropped, the field links to Team Area)
	def validate(self):
		# 2026-12-02: a login belongs to one team, so its work order list is that team's
		if self.team_login:
			other = frappe.db.get_value("Fiber Team", {"team_login": self.team_login, "name": ["!=", self.name]})
			if other:
				frappe.throw(_("{0} is already the login of Fiber Team {1}.").format(self.team_login, other))

	# Date: 2026-12-02
	def on_update(self):
		"""The team's login gets the Fiber Team role (needed to open work orders)."""
		if self.team_login and "Fiber Team" not in frappe.get_roles(self.team_login):
			frappe.get_doc("User", self.team_login).add_roles("Fiber Team")
		# 2026-12-29: the work orders of the old and the new Team Area show the right Team (Vendor)
		before = self.get_doc_before_save()
		if not before or before.team_area != self.team_area or before.team_name != self.team_name:
			self._refresh_work_orders({self.team_area, before.team_area if before else None})

	# Date: 2026-12-29
	def after_delete(self):
		self._refresh_work_orders({self.team_area})

	def _refresh_work_orders(self, team_areas):
		from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import refresh_vendor_team

		refresh_vendor_team({a for a in team_areas if a})
