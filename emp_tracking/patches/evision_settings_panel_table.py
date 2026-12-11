# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-02: move the NOC map side-panel rows out of the Map hover table into their own
# table "Side panel rows" (map_panel_rows); user: "keep hover and side panel separate". Saving the
# settings does it (sync_hover_rows -> set_hover_rows); Show, labels and order are kept.

import frappe


def execute():
	frappe.reload_doc("emp_tracking", "doctype", "evision_settings")
	frappe.get_single("EVision Settings").save(ignore_permissions=True)
