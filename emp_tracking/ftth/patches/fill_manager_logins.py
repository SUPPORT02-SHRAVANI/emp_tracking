# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: empty Manager (Login) / Area Manager (Login) filled on saved work orders. Created 2026-12-31.
#
# User (screenshot of a work order with both logins empty): "this should be auto filled". The logins were only
# looked up when a work order was saved, so work orders saved before a person got a login stayed empty. This
# runs ftth_work_order.refill_logins() once for every work order: Field Staff > Employee > User (else the one
# enabled user with that full name), and for the Area Manager also the Team Area's login. Only empty logins are
# filled, a hand-picked one is kept; direct update, so "modified", the stage and notifications are not touched.
# On main (read-only count, 2026-12-31): 2,296 Manager and 1,606 Area Manager logins can be filled; Sanket
# Khandare, Amol Jagdale, Akash Pardeshi and Sachin Khude have no login there (Akash may come from the Team Area).
# Safe to run again.
# ---------------------------------------------------------------------------------------------

import frappe

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import refill_logins


def execute():
	if not frappe.db.has_column("FTTH Work Order", "manager_user"):
		return
	refill_logins()
