# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-02 (user's request: replace every EVision name with RKBG, data values included).
# The select options were renamed in the doctype JSONs; this moves the stored values to the new
# names, renames the KMZ folder of the team-area polygons and the IBD Team "Evisions Tele Infra
# Pvt. Ltd". Internal names (doctype "EVision Settings", fieldnames such as evisions_link_id,
# evision_sla) are not changed, so code, URLs and reports keep working.
# Rows are updated directly (no save), so 'modified' and the stage notifications are not touched.

import frappe

# (doctype, field, old value, new value)
VALUES = [
	("Maintenance Team", "team_type", "EVisions", "RKBG"),
	("Network Link", "maintenance_responsibility", "EVisions", "RKBG"),
	("Complaint Information", "rfo", "Not Belongs to EVisions", "Not Belongs to RKBG"),
	("Complaint Information", "rfo_type", "FIBER DOES NOT BELONG TO EVISIONS", "FIBER DOES NOT BELONG TO RKBG"),
	("Complaint List Colour", "column_name", "EVisions SLA", "RKBG SLA"),
	("FTTH Work Order", "issue_type", "B End Not Evisions", "B End Not RKBG"),
	("KMZ Polygon", "kmz_path", "EVision Team Areas", "RKBG Team Areas"),
	("KMZ Polygon", "node_folder", "EVision Team Areas", "RKBG Team Areas"),
]
IBD_OLD, IBD_NEW = "Evisions Tele Infra Pvt. Ltd", "RKBG Tele Infra Pvt. Ltd"


def execute():
	for doctype, field, old, new in VALUES:
		if frappe.db.table_exists(doctype) and frappe.db.has_column(doctype, field):
			frappe.db.sql(f"update `tab{doctype}` set `{field}` = %s where `{field}` = %s", (new, old))

	# IBD Team is named by team_name: rename the record (links on work orders follow), merging
	# into an existing "RKBG Tele Infra Pvt. Ltd" if someone made one already.
	if frappe.db.exists("IBD Team", IBD_OLD):
		merge = bool(frappe.db.exists("IBD Team", IBD_NEW))
		frappe.rename_doc("IBD Team", IBD_OLD, IBD_NEW, merge=merge, force=True, show_alert=False)
		if not merge:
			frappe.db.set_value("IBD Team", IBD_NEW, "team_name", IBD_NEW, update_modified=False)

	frappe.cache.delete_value("kmz_map_index")
	frappe.clear_cache()
