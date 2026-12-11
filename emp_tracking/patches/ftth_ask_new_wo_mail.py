# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: switch on "Ask to mail a new work order after its first save". Created 2026-12-10.
#
# User: "after saving the WO for first it should ask should i send it into mail to someone". The
# FTTH Settings switch (new_wo_mail) used to send a mail by itself and was off; it now only makes
# the form ask, so it is turned on once. It can be switched off again in FTTH Settings.
# ---------------------------------------------------------------------------------------------

import frappe


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_settings")
	frappe.db.set_single_value("FTTH Settings", "new_wo_mail", 1)
