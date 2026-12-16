# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-16 (user: "for RFO type make a master, so they can add more of them"): Complaint
# Information's RFO Type and Reason for Delay in Aligning the Team were Select fields with a fixed
# list; they now link to the RFO Type master. This fills the master with:
#   1. the old dropdown's options, in their order (OLD_OPTIONS, copied from the doctype on 2026-12-16);
#   2. options a site added by Customize Form (Property Setter "options" on those fields);
#   3. any other value already stored on a complaint, so every saved complaint keeps a valid link.
# Those Property Setters (options / fieldtype) are removed: they would turn the Link back into the old
# list. Safe to run again: existing RFO Types are left as they are.

import frappe

COMPLAINT = "Complaint Information"
FIELDS = ("rfo_type", "delay_reason")
OLD_OPTIONS = """PMC MSEB ACTIVITY
PMC TREE CUTTING ACTIVITY
PMC POLE REMOVAL ACTIVITY
PMC ACTIVITY
FIBER BURN
FIBER BEND
METRO WORK
CLOSURE DISTURBED
ODF ISSUE
LOW RX/ DEGRADE
SINGLE CORE ISSUE
HOARDING REMOVAL ACTIVITY
INTENTIONAL CUT
NORMAL CUT
NO FIBER ISSUE
POWER ISSUE
IGNORE
COMPANY END FIBER ISSUE/ NOT OUR FIBER ISSUE
SFP ISSUE
DOG BITE
CAT BITE
ANT BITE
FIBER CUT DUE TO CONSTRUCTION WORK
FIBER DOES NOT BELONG TO RKBG
ROAD CROSS FIBER CUT
TERMINATION WORK
FIBER CUT DUE TO VEHICLE
FIBER CUT DUE TO KITE (MANJA)
FIBER CUT/ DAMAGE IN AIR
FIBER CUT DUE TO RAT BITE
ROAD WIDENING WORK
PATCH CORD ISSUE AT NODE END
FIBER CUT IN FOREST AREA
CORE CUT IN CLOSURE
FIBER DAMAGE
SWAPPING CLOSURE DISTURBED
TERMINATED LINK
CORE SWAPPING
TREE CUT DUE TO RAIN
CUTOVER ACTIVITY
CORE THROUGH WORK
MULTIPLE LOCATION FIBER CUT
FIBER CUT DUE TO FESTIVAL
ODF CORE CUT
FIBER SHIFTING WORK
RESTORED BY AIRTEL TEAM
NA""".split("\n")


def execute():
	frappe.reload_doc("emp_tracking", "doctype", "rfo_type")
	names = list(OLD_OPTIONS)

	# 2. a site's own options from Customize Form, then drop those Property Setters
	for ps in frappe.get_all("Property Setter", filters={"doc_type": COMPLAINT, "field_name": ["in", FIELDS],
			"property": ["in", ("options", "fieldtype")]}, fields=["name", "property", "value"]):
		if ps.property == "options":
			names += [o for o in (ps.value or "").split("\n") if o.strip()]
		frappe.delete_doc("Property Setter", ps.name, ignore_permissions=True, force=True)

	# 3. every value already on a complaint
	for field in FIELDS:
		names += [v for v in frappe.db.sql_list(f"select distinct `{field}` from `tab{COMPLAINT}` where ifnull(`{field}`, '') != ''")]

	added = 0
	for name in names:
		name = name.strip()
		if name and not frappe.db.exists("RFO Type", name):
			# insert keeps the old dropdown's order (the app lists them by creation)
			frappe.get_doc({"doctype": "RFO Type", "rfo_type": name, "enabled": 1}).insert(ignore_permissions=True)
			added += 1
	frappe.clear_cache(doctype=COMPLAINT)
	print(f"rfo_type_master: {added} RFO Types added, {frappe.db.count('RFO Type')} in the master")
