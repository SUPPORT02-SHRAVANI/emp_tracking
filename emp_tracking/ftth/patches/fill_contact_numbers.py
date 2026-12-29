# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (created 2026-12-29): fills the new FTTH Work Order fields Vendor Number (ibd_team_no, the OH
# Vendor's Contact No) and Manager Number (manager_no, ftth_work_order.number_of) on saved work orders. One
# UPDATE per distinct vendor / manager, straight to the database: "modified" stays as it was and no
# notifications or stage hand-overs happen. Work orders saved later fill them themselves.

import frappe

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import number_of


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	for vendor in frappe.get_all("FTTH Work Order", filters={"ibd_team": ["is", "set"]}, pluck="ibd_team", distinct=True):
		number = frappe.db.get_value("OH Vendor", vendor, "contact_no") or ""
		frappe.db.sql("update `tabFTTH Work Order` set ibd_team_no = %s where ibd_team = %s", (number, vendor))
	for manager in frappe.get_all("FTTH Work Order", filters={"manager": ["is", "set"]}, pluck="manager", distinct=True):
		frappe.db.sql("update `tabFTTH Work Order` set manager_no = %s where manager = %s", (number_of(manager), manager))
