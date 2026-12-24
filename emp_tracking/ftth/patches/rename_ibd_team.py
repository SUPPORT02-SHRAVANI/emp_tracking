# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19), run BEFORE the doctypes are synced (patches.txt [pre_model_sync]):
# the DocType "IBD Team" is renamed to "OH Vendor" (user: "rename IBD Team master to Vendor too";
# chose "OH Vendor" so it is not confused with the NOC "Vendors" list, Maintenance Vendor).
# frappe.rename_doc renames the table and moves what points at the doctype: Link options (FTTH Work
# Order.ibd_team, FTTH Link.vendor), Custom DocPerm rules, Property Setters, sidebar / workspace links,
# report and list settings. The vendor records and their names are unchanged.
# It must run before the sync: the app no longer ships ibd_team, and Frappe removes orphan doctypes
# (and so their table) after a migrate.

import frappe

OLD, NEW = "IBD Team", "OH Vendor"


# Date: 2026-12-19
def execute():
	if not frappe.db.exists("DocType", OLD) or frappe.db.exists("DocType", NEW):
		return
	frappe.rename_doc("DocType", OLD, NEW, force=True)
	frappe.clear_cache()
