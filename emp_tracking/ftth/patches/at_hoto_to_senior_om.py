# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-31): the AT & HOTO stage is the Senior Operations & Maintenance Manager's now (user:
# "accounts ka stage should go to Senior Operations & Maintenance Manager"; Billing stays with Accounts). Work
# orders saved at "AT & HOTO by Accounts" get the new name "AT & HOTO by Senior O&M Manager"
# (logic.STAGE_AT_HOTO). Written straight to the database, as the 2026-12-19 rename (at_hoto_to_accounts):
# "modified" stays as it was and nobody is notified again (the stage itself does not move).

import frappe

from emp_tracking.ftth.logic import STAGE_AT_HOTO, STAGE_AT_HOTO_ACCOUNTS


# Date: 2026-12-31
def execute():
	if not frappe.db.exists("DocType", "FTTH Work Order"):
		return
	frappe.db.sql(
		"update `tabFTTH Work Order` set stage = %s where stage = %s", (STAGE_AT_HOTO, STAGE_AT_HOTO_ACCOUNTS)
	)
