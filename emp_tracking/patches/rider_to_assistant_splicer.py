# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-12 (user: "first keep splicer then assistant splicer"): the NOC "Rider" is called
# Assistant Splicer now, as in FTTH work orders. Maintenance Team members with role "Rider" get the
# new role, which is the value the Complaint form's Assistant Splicer picker lists.
# Safe to run again (only "Rider" rows change). Direct SQL: 'modified' and notifications untouched.

import frappe


def execute():
	frappe.reload_doc("emp_tracking", "doctype", "maintenance_team_member")
	frappe.db.sql("""update `tabMaintenance Team Member` set role = 'Assistant Splicer' where role = 'Rider'""")
	left = frappe.db.sql("""select count(*) from `tabMaintenance Team Member` where role = 'Rider'""")[0][0]
	print(f"Maintenance Team Member: Rider rows left {left}")
