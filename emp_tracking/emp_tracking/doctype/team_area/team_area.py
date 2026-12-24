# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Team Area: one of the six RKBG team areas (Area 1-6) with its Area Manager (Field Staff, login),
# Operations Manager and boundary from the team areas KMZ. Created 2026-12-19 (user: "make Area 1 to
# 6 different master"; chose a new master): these were rows of Area ticked "RKBG Team Area"; Area
# now holds only localities, each with its Team Area. The names stay "Area 1" ... "Area 6", so the
# values already stored on GIS Nodes, Network Links, complaints and teams stay valid (patch
# move_team_areas). The team-area helpers (team_area_at, area_managers, ...) stay in area.py.
#
# Change log
#   2026-12-19  Created.
# ---------------------------------------------------------------------------------------------

import json

import frappe
from frappe.model.document import Document

from emp_tracking.emp_tracking.doctype.area.area import CACHE_KEY, MANAGER_FIELDS, push_manager_to_localities


class TeamArea(Document):
	# Date: 2026-12-19 (was Area.validate for team areas)
	def validate(self):
		if self.boundary:
			try:
				ring = json.loads(self.boundary)
			except ValueError:
				frappe.throw(frappe._("Boundary must be JSON: [[latitude, longitude], ...]"))
			if not isinstance(ring, list) or len(ring) < 3:
				frappe.throw(frappe._("Boundary needs at least 3 corners."))

	def on_update(self):
		# a changed Area Manager goes to every locality of this team area (was Area.on_update)
		if any(self.has_value_changed(f) for f in MANAGER_FIELDS):
			push_manager_to_localities(self.name)

	def on_change(self):
		# boundaries are cached for team_area_at(); a saved team area may have a new one
		frappe.cache.delete_value(CACHE_KEY)
