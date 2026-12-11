# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-02: fill the new FTTH Work Order site agings (aging_final, aging_financial) for the
# work orders saved before the fields existed. The daily scheduler keeps them current afterwards.
# No closure dates are set here: no work order is Closed or paid yet, and a later save sets them.

import frappe

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import update_site_aging


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	update_site_aging()
