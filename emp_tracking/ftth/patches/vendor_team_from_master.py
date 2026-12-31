# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: Team (Vendor) filled from FTTH Master Data. Created 2026-12-30.
#
# User, 2026-12-30: "B end in master data is mapped to vendors"; chose "From Master Data by node". New saves get it
# from FTTH Work Order.set_vendor_team (master_vendors); this fills the work orders saved before.
#
# What it does (safe to run again): for each work order with an EMPTY Team (Vendor), the Master Data rows whose
# Survey B End is its GIS node or its B End (Final, else New, else B End) are read; when their "Team" column names
# exactly one active OH Vendor, Team (Vendor) is set to it. Work orders that already have a Team (Vendor), or whose
# B end has several or no vendors there, are left alone. Direct update: "modified", the stage and notifications are
# not touched. On main (checked 2026-12-30 by a read-only count) about 1,978 of 3,014 work orders have one vendor.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe.utils import cstr

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import _b_end_keys, wo_b_end


def execute():
	if not frappe.db.has_column("FTTH Work Order", "vendor_team") or not frappe.db.table_exists("FTTH Master Data"):
		return
	active = {n.strip().lower(): n for n in frappe.get_all("OH Vendor", filters={"is_active": 1}, pluck="name")}
	# Survey B End (lower case) -> the OH Vendor names its Master Data rows give
	by_key = {}
	for key, team in frappe.db.sql(
			"""select distinct lower(trim(survey_b_end)), team from `tabFTTH Master Data`
			where ifnull(survey_b_end, '') != '' and ifnull(team, '') != ''"""):
		name = active.get(cstr(team).strip().lower())
		if name:
			by_key.setdefault(key, set()).add(name)
	if not by_key:
		return
	work_orders = frappe.get_all("FTTH Work Order", filters={"vendor_team": ["is", "not set"]},
		fields=["name", "gis", "b_end", "new_b_end", "final_b_end"])
	for wo in work_orders:
		vendors = set()
		for key in _b_end_keys(wo.gis, wo_b_end(wo)):
			vendors |= by_key.get(key, set())
		if len(vendors) == 1:
			frappe.db.set_value("FTTH Work Order", wo.name, "vendor_team", vendors.pop(), update_modified=False)
