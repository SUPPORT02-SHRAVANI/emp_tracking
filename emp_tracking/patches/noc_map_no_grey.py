# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): no grey on the NOC Map (user: "change the noc map grey too").
# The saved EVision Settings > Maps row "Closed late" (EVision Map Index Row, NOC Map / closed_late)
# still on the old default grey #94a3b8 gets the new default pink #be185d (evision_settings.MAP_INDEX).
# Without this the old grey would count as a colour picked by hand (it no longer equals the default)
# and keep the pins grey. Any other colour someone chose is left alone. Written straight to the
# database, so "modified" stays as it was.

import frappe

OLD_GREY = "#94a3b8"
NEW_PINK = "#be185d"


# Date: 2026-12-19
def execute():
	if not frappe.db.exists("DocType", "EVision Map Index Row"):
		return
	rows = frappe.get_all(
		"EVision Map Index Row",
		filters={"map_name": "NOC Map", "row_key": "closed_late", "colour": ["like", OLD_GREY]},
		pluck="name",
	)
	for name in rows:
		frappe.db.set_value("EVision Map Index Row", name, "colour", NEW_PINK, update_modified=False)
	frappe.clear_cache()
