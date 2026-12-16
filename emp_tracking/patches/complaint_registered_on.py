# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-16 (user: "when we created the complaint, that date should also be mentioned and
# visible in the list"): fills Complaint Information "Registered On" (registered_on) from each
# complaint's creation time, and puts the column after Operator in the list's saved columns (List
# View Settings, when the site has them; otherwise the doctype's in_list_view shows it).
# Safe to run again: only empty values are filled and an existing column is left as it is.

import json

import frappe


def execute():
	# only empty ones: registered_on is read only and set on every new complaint (validate)
	frappe.db.sql("""update `tabComplaint Information` set registered_on = creation
		where registered_on is null""")

	name = "Complaint Information"
	if not frappe.db.exists("List View Settings", name):
		return
	fields = json.loads(frappe.db.get_value("List View Settings", name, "fields") or "[]")
	names = [f.get("fieldname") for f in fields]
	if "registered_on" in names:
		return
	col = {"fieldname": "registered_on", "label": "Registered On"}
	at = names.index("operatorcustomer") + 1 if "operatorcustomer" in names else len(fields)
	fields.insert(at, col)
	frappe.db.set_value("List View Settings", name, "fields", json.dumps(fields), update_modified=False)
	print("Complaint list columns:", ", ".join(f.get("label") or f.get("fieldname") for f in fields))
