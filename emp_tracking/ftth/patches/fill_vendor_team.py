# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (created 2026-12-29): fills the new FTTH Work Order field Team (Vendor) on saved work
# orders: the Fiber Team(s) mapped to the GIS Node's Team Area (ftth_work_order.vendor_team_of). Only that
# column is written, straight to the database: "modified" stays as it was and no notifications or stage
# hand-overs happen. Work orders saved later fill it themselves (FTTHWorkOrder.set_vendor_team).

import frappe

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import refresh_vendor_team


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	refresh_vendor_team()
