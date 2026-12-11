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

import frappe
from frappe import _
from frappe.model.document import Document


class FiberTeam(Document):
	# Date: 2026-11-28
	def validate(self):
		if self.team_area and not frappe.db.get_value("Area", self.team_area, "is_team_area"):
			frappe.throw(_("Team Area must be one of the team areas (Area 1-6), not a locality like {0}.").format(self.team_area))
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
