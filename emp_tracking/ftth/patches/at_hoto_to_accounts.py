# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): the AT & HOTO stage is Accounts' now (user: "send AT & HOTO stage to
# accounts"). Work orders saved at "AT & HOTO by Project Head" get the new name "AT & HOTO by
# Accounts" (logic.STAGE_AT_HOTO). Written straight to the database: "modified" stays as it was and
# nobody is notified again (the stage itself does not move).

import frappe

from emp_tracking.ftth.logic import STAGE_AT_HOTO, STAGE_AT_HOTO_OLD


# Date: 2026-12-19
def execute():
	if not frappe.db.exists("DocType", "FTTH Work Order"):
		return
	frappe.db.sql(
		"update `tabFTTH Work Order` set stage = %s where stage = %s", (STAGE_AT_HOTO, STAGE_AT_HOTO_OLD)
	)
