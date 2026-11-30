# ---------------------------------------------------------------------------------------------
# Patch: EVision Settings gets its Map hover rows (what each NOC Map / Team Map / KMZ Map point
# shows on hover), ticked as the hover boxes were before. Created 2026-11-28.
# Saving the settings adds missing rows (EVisionSettings.sync_hover_rows); saved rows are kept.
# ---------------------------------------------------------------------------------------------

import frappe


def execute():
	frappe.reload_doc("emp_tracking", "doctype", "evision_map_hover_row")
	frappe.reload_doc("emp_tracking", "doctype", "evision_settings")
	frappe.get_single("EVision Settings").save(ignore_permissions=True)
