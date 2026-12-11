# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-04 (user: "give settings to decide how many Assistant Splicer and Splicer teams,
# default keep 2 teams"): FTTH Settings "Splicing Team Size" is now "Splicing Teams per Work Order".
# The old automatic default was 1; 1 or empty becomes 2. Any other value (2-4) was chosen and is kept;
# a value above 4 (the form has 4 teams) becomes 4. Runs once (Patch Log), so a 1 chosen later stays.

import frappe
from frappe.utils import cint


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_settings")
	teams = cint(frappe.db.get_single_value("FTTH Settings", "splicing_team_size"))
	new = 2 if teams <= 1 else min(teams, 4)
	if new != teams:
		frappe.db.set_single_value("FTTH Settings", "splicing_team_size", new)
	print(f"Splicing Teams per Work Order: {teams} -> {new}")
