# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: OH Settings (FTTH Settings) road route defaults. Created 2026-12-10.
#
# The new "Road Route Provider" (OpenStreetMap OSRM, no key) and the older "Route Along" profile are
# empty on sites that had the settings before; the code already treats empty as OSRM / foot-walking,
# this only shows those values on the settings form. Values already chosen are kept.
# ---------------------------------------------------------------------------------------------

import frappe


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_settings")
	for field, value in (("road_route_provider", "OpenStreetMap (OSRM)"), ("road_route_profile", "foot-walking")):
		if not frappe.db.get_single_value("FTTH Settings", field):
			frappe.db.set_single_value("FTTH Settings", field, value)
