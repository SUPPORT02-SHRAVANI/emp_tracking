# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-02: save RKBG (EVision) Settings once so its Map hover table gets the new NOC Map
# "Side panel (clicked complaint)" lines (sync_hover_rows runs on save). Until then the lines are
# only in the map's settings dialog, not in the settings form (user could not find them).

import frappe


def execute():
	frappe.reload_doc("emp_tracking", "doctype", "evision_settings")
	frappe.get_single("EVision Settings").save(ignore_permissions=True)
