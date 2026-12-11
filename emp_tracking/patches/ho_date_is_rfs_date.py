# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-02 (user: "Handover date and RFS date are same, keep only handover date"):
# the form now shows only Handover (HO) Date and the RFS Date follows it (logic.derive). Existing
# work orders had almost only RFS Date, so HO Date is filled from it. A HO Date before 2000 (an
# Excel blank read as 1900-01-18) is replaced. Direct SQL: 'modified' and notifications untouched.

import frappe


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	t = "`tabFTTH Work Order`"
	# wrong HO dates first, then HO from RFS, then RFS from HO (where only HO was given)
	frappe.db.sql(f"update {t} set ho_date = null where ho_date < '2000-01-01'")
	frappe.db.sql(f"update {t} set ho_date = rfs_date where ho_date is null and rfs_date is not null")
	frappe.db.sql(f"update {t} set rfs_date = ho_date where rfs_date is null and ho_date is not null")
	differ = frappe.db.sql(f"select count(*) from {t} where ho_date != rfs_date")[0][0]
	print(f"HO Date = RFS Date; rows still different: {differ}")
