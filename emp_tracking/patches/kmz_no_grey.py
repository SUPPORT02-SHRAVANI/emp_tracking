# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): no grey on the KMZ Map (user: "dont use grey color").
# The saved KMZ Map Settings row "Pole / Light" (KMZ Pin Type) still on the old default grey
# #64748b gets the new default brown #92400e (kmz_map_settings.DEFAULT_PIN_TYPES). A colour someone
# picked by hand is left alone. Written straight to the database, so "modified" stays as it was.

import frappe

OLD_GREY = "#64748b"
NEW_BROWN = "#92400e"


# Date: 2026-12-19
def execute():
	if not frappe.db.exists("DocType", "KMZ Pin Type"):
		return
	# match case-insensitively: a colour picker may have saved it upper case
	for name in frappe.get_all("KMZ Pin Type", filters={"parent": "KMZ Map Settings", "colour": ["like", OLD_GREY]}, pluck="name"):
		frappe.db.set_value("KMZ Pin Type", name, "colour", NEW_BROWN, update_modified=False)
	frappe.clear_cache()
