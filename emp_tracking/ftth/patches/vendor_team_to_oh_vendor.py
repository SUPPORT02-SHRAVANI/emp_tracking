# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (created 2026-12-30): FTTH Work Order "Team (Vendor)" now links to OH Vendor instead of Fiber
# Team (user: "here vendor ke naam not fiber team"; chose OH Vendor). Values saved before (Fiber Team names,
# filled by fill_vendor_team) that are not OH Vendor names are cleared, so no work order points at a record of
# the wrong master; then areas with exactly one OH Vendor mapped are filled (refresh_vendor_team). Only that
# column is written, straight to the database: "modified", stages and notifications are not touched.

import frappe

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import refresh_vendor_team


def execute():
	frappe.reload_doc("ftth", "doctype", "oh_vendor")
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	frappe.db.sql(
		"""update `tabFTTH Work Order` set vendor_team = null
		where ifnull(vendor_team, '') != ''
		and vendor_team not in (select name from `tabOH Vendor`)"""
	)
	refresh_vendor_team()
