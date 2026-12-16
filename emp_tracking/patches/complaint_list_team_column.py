# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-12 (user: "in noc module replace Area with Team"): the Complaint Information list's
# saved columns (List View Settings) showed "Area" (the team area, Area 1-6). That column becomes
# "Team" (Maintenance Team, e.g. TEAM 6, coloured by its team area), followed by "Area", which now
# holds the locality (e.g. Wanowarie). Sites without saved columns use the doctype's own list view.
# Safe to run again: a list that already has the Team column is left as it is.

import json

import frappe


def execute():
	name = "Complaint Information"
	if not frappe.db.exists("List View Settings", name):
		return
	fields = json.loads(frappe.db.get_value("List View Settings", name, "fields") or "[]")
	names = [f.get("fieldname") for f in fields]
	if "maintenance_team" in names:
		return
	team = {"fieldname": "maintenance_team", "label": "Team"}
	if "area" in names:
		at = names.index("area")
		fields[at:at + 1] = [team, {"fieldname": "area", "label": "Area"}]
	else:
		fields.append(team)
	frappe.db.set_value("List View Settings", name, "fields", json.dumps(fields), update_modified=False)
	print("Complaint list columns:", ", ".join(f.get("label") or f.get("fieldname") for f in fields))
