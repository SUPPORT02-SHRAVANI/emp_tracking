# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-04 (user: "give yes or no instead of checkbox"): A / B End Permission Received
# are Yes / No selects now (were ticks). After the column type change the old ticks read "1" / "0":
# ticked -> "Yes"; unticked -> blank (not answered yet; "No" is only what someone chooses).
# Safe to run again (only "1" / "0" are changed). Direct SQL: 'modified' and notifications untouched.

import frappe


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	t = "`tabFTTH Work Order`"
	for field in ("a_end_permission", "b_end_permission"):
		frappe.db.sql(f"update {t} set `{field}` = 'Yes' where `{field}` = '1'")
		frappe.db.sql(f"update {t} set `{field}` = null where `{field}` = '0' or `{field}` = ''")
		yes = frappe.db.sql(f"select count(*) from {t} where `{field}` = 'Yes'")[0][0]
		print(f"{field}: {yes} Yes")
