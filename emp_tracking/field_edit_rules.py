# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Who may edit which field of a NOC complaint (Complaint Information) and of an OverHead work order
# (FTTH Work Order). Created 2026-12-26 from the user's sheet NOC_and_OH_Fields.xlsx ("E means edit
# and V means view"); an empty cell meant view only (user's answer); since 2026-12-28 it means the field
# is hidden from that role (COMPLAINT_VIEW / WORK_ORDER_VIEW, hidden_fields).
#
# Sheet column -> role (user's answers, 2026-12-26):
#   NOC sheet:  "NOC Head" -> NOC Manager; "NOC" -> NOC Head (the executives);
#               "Manager: Operations & Field" -> Operations Manager (new role); Area Manager;
#               "Splicer" / "Assistant Splicer" -> Splicing Team (+ Maintenance Agent, the field app role)
#   OH sheet:   "Dashrath Yewale" -> Management; "Project Manager" -> Project Head, FTTH Manager, FTTH User;
#               "Manager: Operations & Field" -> Operations Manager; Area Manager;
#               "Fiber Team (Vendor)" -> Fiber Team; "Splicer" -> Splicing Team
#
# Flow steps kept (user: "Keep flow steps"): a role keeps the fields it must fill to move a record on,
# even where the sheet says view: on a work order the Area Manager's survey distance, A / B End
# permission and Fiber Team; the Fiber Team's fiber ID, readings and their photos; the splicing photos;
# Accounts' AT / HOTO / billing. On a complaint the Area Manager still picks the team, Splicer and Rider
# at "Assigned to Area Manager" (the workflow's "Assign Maintenance Team" step).
#
# How it works:
#   onload (doc_events): the form gets the fields this user may not edit (locked_fields); the form makes
#     them read only (public/js/field_edit_rules.js).
#   before_validate (doc_events): a save that changes a field none of the user's roles may edit is
#     refused, so the API / mobile app cannot get round the form. Not checked: new records, imports,
#     patches, saves with ignore_permissions (server code), System Manager / Administrator / the mobile
#     app's API user, and fields no one may edit (the "view only for every role" group), which the
#     server and Extract & Fill still fill in.
# Fields not in the rules (added later, calculated, read only) are not touched.
#
# Change history
#   2026-12-26  Created.
#   2026-12-26  SAVE_UNCHECKED: "Splicing Snaps A & B" not checked on save (it ticks itself from the two
#               splicing photos; the Assistant Splicer's Snap B upload was refused).
#   2026-12-26  apply_read_only_formulas(): the complaint form's own "Read Only Depends On" formulas (Area
#               Manager only) follow the rules now; they overrode the form lock. Area Manager keeps the
#               Vendor (flow step, with Team / Splicer / Rider). Found by the NOC Playwright run.
#   2026-12-28  A blank cell now means HIDDEN for that role (user: "where there is no e or v that field dont
#               show for that particular role"): COMPLAINT_VIEW / WORK_ORDER_VIEW from the sheet's e / v
#               marks, hidden_fields() sent in __onload.hidden_fields, hidden by field_edit_rules.js. A field
#               a role may edit (flow steps) stays visible. Roles outside the sheet are not limited.
#   2026-12-29  Work order: Area Manager may view the Details tab's key fields (WO Number, WO ID, Status,
#               Stage, Link ID, Area, Team, Area Manager …), read only. The sheet left his column blank
#               there, so he saw no Details tab (user: "Key fields, view only").
#   2026-12-29  Work order: Area Manager also views the Fiber Team's photos (Fiber ID, Reading A / B) and Route
#               Video Taken (user: "fiber team snap and video should be seen by AM"); new field Team (Vendor)
#               seen by Area Manager, Project Manager and Operations Manager.
#   2026-12-29  Work order: Area Manager also views Vendor (IBD team) and Manager, and the new Vendor Number /
#               Manager Number (user: "ibd team name and number, manager name and number should be visible in
#               details tab of area manager"); Company Engineer + number were already his.
#   2026-12-30  Permission Settings page (user: "here add permission settings"; chosen: an E / V editor): the
#               sheet's grid (field x column, e / v / blank) can be changed on the site and is saved in Field
#               Permission Settings. edit_rules() / view_rules() give the rules in force: the fixed rules below,
#               with each saved field's sheet columns replaced by the saved grid (roles outside the sheet's
#               columns, e.g. Accounts' flow steps, keep their fixed rules). Project Head / FTTH Manager edit the
#               work order grid, NOC Manager the complaint grid (GRID_EDITORS); System Manager both.
#   2026-12-30  Complaint field_photo (the one photo when fibre pulling is No) visible to every complaint role, like
#               the A / B end photos; it was blank in every sheet column, so no one saw it (user: "the area manager
#               and NOC executive will view the images and then send to operator").
#   2026-12-31  Complaint RFO seen and edited by the NOC executives (NOC Head) too, not only the NOC Manager: Close
#               from Fiber Restored needs RFO + RFO Type (user: "closed why nahi hua?"; chose "Let NOC executives fill
#               RFO").
#   2026-12-31  Work order AT Status / AT Paper Status visible to Management (the Senior O&M Manager fills AT & HOTO
#               now; user: "accounts ka stage should go to Senior Operations & Maintenance Manager").
#   2027-01-02  Work order: edit only at your own stage (user: "once the complaint or wo is created show everyone
#               their part and just give right to create or edit when it is in their stage"; chose desk + app,
#               own part + done steps visible, read-only once the stage is over). stage_locked_fields(): a field
#               role (Area Manager, Operations Manager, Fiber Team, Splicing Team, Management, Accounts) keeps
#               its edit rights only while the work order is at one of its stages (WO_STAGE_EDITORS); at other
#               stages its fields are locked on the form and refused on save. Project Head / FTTH Manager / FTTH
#               User (STAGE_FREE_ROLES) and the exempt roles still correct anything. Complaints are not changed:
#               their workflow already lets each role edit only in its own states (allow_edit).

import json

import frappe
from frappe import _
from frappe.utils import cstr, flt, get_datetime, getdate

# Roles never limited here
EXEMPT_ROLES = {"System Manager", "Administrator", "Mobile App API"}

COMPLAINT = "Complaint Information"
WORK_ORDER = "FTTH Work Order"

NUMERIC_TYPES = {"Int", "Float", "Currency", "Percent", "Check", "Rating"}

# Locked on the form but not checked on save: the form or the server sets them by itself. "Splicing Snaps
# A & B" ticks itself once both splicing photos are in (new work orders), so a splicer's save of the 2nd
# photo changed it and was refused (Playwright run, 2026-12-26).
SAVE_UNCHECKED = {"splicing_snaps_done"}


def _rules(*groups):
	"""(roles, fieldnames) groups -> {fieldname: frozenset(roles)}."""
	out = {}
	for roles, fields in groups:
		for f in fields:
			out[f] = frozenset(out.get(f, ())) | frozenset(roles)
	return out


# Complaint Information: the "NOC Complaint" sheet. Calculated / read-only fields (registered by / on,
# codes, MTTR, SLA, aging, Assignment Status, ...) are left out: no one types in them.
COMPLAINT_RULES = _rules(
	# NOC Head + NOC Manager
	(("NOC Head", "NOC Manager"), (
		"complaint_date_and_time", "received_via", "complaint_details", "request_type", "unique_cut",
		"link_status", "paste_message", "incident_number", "priority", "customers_affected", "complaint_type",
		"section", "site", "operator_site_name", "fault_reported", "operator_district", "area_manager_staff",
		"mapped_vendor", "fibre_pulling_required", "rfo_type", "evision_closed_on", "company_closed_on",
		"delay_reason",
		# 2026-12-31: + RFO (was NOC Manager only): Close from Fiber Restored needs RFO + RFO Type, and a complaint
		# reaching it without an RFO could only be closed by the NOC Manager (user's choice: "Let NOC executives
		# fill RFO"; CMP-2612-41736)
		"rfo",
	)),
	# nobody (view only for every role; filled by the paste message / the server)
	((), (
		"operatorcustomer", "link_as_reported", "node_id", "operator_latitude", "operator_longitude",
		"operator_due_date", "linkid", "area", "area_manager", "closure_remarks", "field_photo", "delay_remarks",
	)),
	# NOC Head + NOC Manager + Operations Manager
	(("NOC Head", "NOC Manager", "Operations Manager"), (
		"splicer", "rider", "assignment_remarks", "rejection_reason",
	)),
	# Area Manager + NOC Head + NOC Manager + Operations Manager
	(("Area Manager", "NOC Head", "NOC Manager", "Operations Manager"), (
		"second_splicer", "second_rider",
	)),
	# Splicer / Assistant Splicer columns
	(("Splicing Team", "Maintenance Agent"), (
		"a_end_photo", "b_end_photo",
	)),
	# Area Manager + NOC Head + NOC Manager
	(("Area Manager", "NOC Head", "NOC Manager"), (
		"second_team_area",
	)),
	# NOC Head only ("NOC" column)
	(("NOC Head",), (
		"message_attachment",
	)),
	# 2026-12-31: the NOC Manager-only group ("NOC Head" column) held only RFO, now in the first group
	# Operations Manager only
	(("Operations Manager",), (
		"maintenance_team",
	)),
	# Flow step kept: the Area Manager assigns the team or vendor, Splicer and Rider ("Assign Maintenance Team")
	(("Area Manager",), (
		"maintenance_team", "mapped_vendor", "splicer", "rider", "assignment_remarks",
	)),
)

# FTTH Work Order: the "OH Project" sheet plus the flow steps kept (see the header).
WORK_ORDER_RULES = _rules(
	# Project Manager + Operations Manager
	(("FTTH Manager", "FTTH User", "Operations Manager", "Project Head"), (
		"wo_received_date", "end_location", "wo_message", "wo_number", "unique_id", "communication_mode",
		"ibd_team", "hp", "connect_from", "city", "company_engineer", "company_engineer_no", "customer_contact_no",
		"area_manager", "area_manager_no", "end_lat_long", "end_point", "b_end_point", "mail_to_planning_date",
		"approval_date", "approval_snap", "approval_kmz", "approved_length", "required_length", "deviation_reason",
		"pincode", "nearest_odf", "feeder_type", "planning_distance", "distance_issue", "fiber_type",
		"final_distance", "distance_shared", "kmz_file", "kmz_done", "kmz_route", "work_completed_date", "ho_date",
		"remarks",
	)),
	# Management (Billing tab); Accounts kept (flow step)
	(("Accounts Manager", "Accounts User", "Management"), (
		"at_status", "at_paper_status", "hoto_no", "hoto_date", "hoto_distance", "hoto_signature_status",
		"billing_year", "billing_status", "po_no", "po_date", "invoice_no", "invoice_date", "invoice_sent", "arn",
		"airtel_approver", "base_amount", "gst_amount", "payment_due_date", "payment_status", "billing_remark",
	)),
	# Project Manager + Operations Manager + Area Manager (survey distance, A / B End permission and
	# Fiber Team for the Area Manager are flow steps)
	(("Area Manager", "FTTH Manager", "FTTH User", "Operations Manager", "Project Head"), (
		"a_end_permission", "b_end_permission", "survey_distance", "fiber_team", "site_status", "issue_type",
		"issue_at", "issue_reason", "rework_required_date", "issue_detail", "next_action",
	)),
	# Area Manager only
	(("Area Manager",), (
		"splicer", "rider_1", "splicer_3", "rider_3", "assistant_splicer", "splicer_2", "rider_2", "splicer_4",
		"rider_4", "splicing_snaps_done",
	)),
	# nobody (view only for every role; filled by Extract & Fill / the GIS Node / the server)
	((), (
		"evisions_link_id", "ftth_link", "gis", "billing_section_name", "manager_user", "customer_person_name",
		"rsu",
	)),
	# Project Manager + Operations Manager + Fiber Team + Splicer (new B end; its Lat, Long goes with it)
	(("FTTH Manager", "FTTH User", "Fiber Team", "Operations Manager", "Project Head", "Splicing Team"), (
		"b_end_issue", "new_b_end", "b_end_photo", "new_b_end_lat_long",
	)),
	# everyone but Management
	(("Area Manager", "FTTH Manager", "FTTH User", "Fiber Team", "Operations Manager", "Project Head",
	  "Splicing Team"), (
		"a_end_photo", "b_end", "b_end_lat_long",
	)),
	# Fiber ID and readings: Project Manager + Operations Manager, and the Fiber Team (flow step)
	(("FTTH Manager", "FTTH User", "Fiber Team", "Operations Manager", "Project Head"), (
		"fiber_id", "fiber_reading_a", "fiber_reading_b",
	)),
	# Fiber Team's proof photos (flow step)
	(("Fiber Team",), (
		"fiber_id_snap", "reading_a_snap", "reading_b_snap",
	)),
	# splicing photos: Area Manager (sheet) + Splicing Team (flow step)
	(("Area Manager", "Splicing Team"), (
		"splicing_snap_a", "splicing_snap_b",
	)),
	(("Area Manager", "Fiber Team", "Splicing Team"), (
		"route_video",
	)),
	# Operations Manager only
	(("Operations Manager",), (
		"area_manager_user",
	)),
)

RULES = {COMPLAINT: COMPLAINT_RULES, WORK_ORDER: WORK_ORDER_RULES}


# Date: 2026-12-28
# Who may SEE each field: the roles with "e" or "v" in the sheet (NOC_and_OH_Fields (1).xlsx). User: "where
# there is no e or v that field dont show for that particular role". Generated from the sheet with the column
# -> role mapping above (Splicer / Assistant Splicer columns = Splicing Team, + Maintenance Agent on
# complaints). hidden_fields() also keeps every field a role may edit (RULES, flow steps included) visible.
COMPLAINT_VIEW = _rules(
	# every role in the sheet
	(("Area Manager", "Maintenance Agent", "NOC Head", "NOC Manager", "Operations Manager", "Splicing Team"), (
		"complaint_code", "unique_cut", "link_status", "incident_number", "priority", "node_id",
		"customers_affected", "complaint_type", "section", "site", "site_b_location", "operator_site_name",
		"fault_reported", "operator_latitude", "operator_longitude", "linkid", "location", "latitude", "area",
		"area_manager_staff", "second_team_area", "second_area_manager_staff", "maintenance_responsibility",
		"longitude", "gis_node_id", "node_a", "node_b", "fibre_pulling_required", "rfo_type", "a_end_photo",
		"b_end_photo", "evision_closed_on", "call_assigned_on", "evision_mttr", "evision_sla",
		"waiting_for_confirmation", "company_mttr", "company_sla", "aging",
		"field_photo",  # 2026-12-30: was in the "no role" group below (no one saw it)
		"rfo",  # 2026-12-31: + the NOC executives (NOC Head), who may fill it now to close
	)),
	# Area Manager + NOC Head + NOC Manager + Operations Manager
	(("Area Manager", "NOC Head", "NOC Manager", "Operations Manager"), (
		"second_splicer", "second_rider", "company_closed_on", "closed_by", "delay_in_assigning",
	)),
	# NOC Head + NOC Manager + Operations Manager
	(("NOC Head", "NOC Manager", "Operations Manager"), (
		"operator_district", "mapped_vendor", "splicer", "rider", "assignment_remarks", "assignment_status",
		"rejection_reason",
	)),
	# NOC Head + NOC Manager
	(("NOC Head", "NOC Manager"), (
		"complaint_date_and_time", "received_via", "complaint_details", "request_type", "registered_by",
		"registered_on", "noc_sheet_no", "paste_message", "message_attachment", "delay_reason",
	)),
	# NOC Manager + Operations Manager
	(("NOC Manager", "Operations Manager"), (
		"maintenance_team",
	)),
	# NOC Manager only
	(("NOC Manager",), (
		"site_etipl_code", "operator_due_date", "area_manager_staff_no", "area_manager",
	)),
	# no role in the sheet (blank in every column)
	((), (
		"operatorcustomer", "link_as_reported", "closure_remarks", "delay_remarks",
	)),
)

WORK_ORDER_VIEW = _rules(
	# Area Manager + Project Manager + Operations Manager + Fiber Team + Splicer
	(("Area Manager", "FTTH Manager", "FTTH User", "Fiber Team", "Operations Manager", "Project Head",
	  "Splicing Team"), (
		"a_end_photo", "b_end", "b_end_lat_long", "route_map", "route_video",
	)),
	# Project Manager + Operations Manager + Fiber Team + Splicer
	(("FTTH Manager", "FTTH User", "Fiber Team", "Operations Manager", "Project Head", "Splicing Team"), (
		"end_lat_long", "end_point", "a_end_permission", "b_end_issue", "new_b_end", "b_end_point",
		"b_end_permission", "b_end_photo",
	)),
	# Area Manager + Project Manager + Operations Manager
	(("Area Manager", "FTTH Manager", "FTTH User", "Operations Manager", "Project Head"), (
		"splicer", "rider_1", "splicer_3", "rider_3", "assistant_splicer", "splicer_2", "rider_2", "splicer_4",
		"rider_4", "splicing_snap_a", "splicing_snap_b", "splicing_snaps_done", "site_status", "issue_type",
		"issue_at", "issue_reason", "rework_required_date", "issue_detail", "next_action",
	)),
	# Project Manager + Operations Manager
	(("FTTH Manager", "FTTH User", "Operations Manager", "Project Head"), (
		"wo_received_date", "end_location", "wo_message", "wo_number", "unique_id", "communication_mode",
		"ibd_team", "hp", "connect_from", "cores_required", "city", "wo_id", "status", "stage", "wo_date",
		"segment", "building_type", "evisions_link_id", "ftth_link", "area", "team", "billing_section_name",
		"company_engineer", "company_engineer_no", "manager", "customer_contact_no", "area_manager",
		"area_manager_no", "mail_to_planning_date", "approval_date", "approval_snap", "approval_kmz",
		"approved_length", "required_length", "deviation_reason", "rsu", "pincode", "nearest_odf", "feeder_type",
		"planning_distance", "final_b_end", "distance_issue", "survey_distance", "road_distance", "fiber_team",
		"fiber_type", "fiber_id", "fiber_reading_a", "fiber_reading_b", "fiber_used", "fiber_id_snap",
		"reading_a_snap", "reading_b_snap", "route_video_done", "final_distance", "distance_shared",
		"eff_survey_distance", "eff_final_distance", "eff_shared_distance", "kmz_file", "kmz_done",
		"kmz_approved_date", "kmz_approved_by", "kmz_route", "kmz_route_length", "route_via",
		"work_completed_date", "ho_date", "aging_final", "aging_financial", "financial_closure_date",
		"has_warnings", "warnings", "remarks", "imported_from", "ftth_import",
	)),
	# 2026-12-29: Area Manager may VIEW the Details tab's key fields (blank in the sheet, so the whole tab
	# was hidden from him). User's choice: "Key fields, view only"; WO Message and Vendor stay hidden.
	# View only: RULES give him no edit on these, so locked_fields keeps them read only.
	(("Area Manager",), (
		"wo_number", "wo_id", "unique_id", "status", "stage", "wo_date", "segment", "building_type",
		"evisions_link_id", "ftth_link", "city", "area", "team", "billing_section_name", "company_engineer",
		"company_engineer_no", "area_manager", "area_manager_no",
		# 2026-12-29: the Fiber Team's photos and the Route Video tick (user: "fiber team snap and video should
		# be seen by AM"; Route Video itself was already his), view only
		"fiber_id_snap", "reading_a_snap", "reading_b_snap", "route_video_done",
		# 2026-12-29 (later): the IBD team (Vendor) and the Manager, with their numbers (user: "company person name
		# and number, ibd team name and number, manager name and number should be visible in details tab of area
		# manager"), view only
		"ibd_team", "manager",
	)),
	# 2026-12-29: new fields, not in the sheet: Team (Vendor), Vendor Number, Manager Number; seen like Team /
	# Vendor / Manager by the Project Manager, Operations Manager and Area Manager
	(("Area Manager", "FTTH Manager", "FTTH User", "Operations Manager", "Project Head"), (
		"vendor_team", "ibd_team_no", "manager_no",
	)),
	# Project Manager only
	(("FTTH Manager", "FTTH User", "Project Head"), (
		"rfs_month", "rfs_year", "days_to_rfs", "final_closure_date",
	)),
	# Management (Dashrath) only: the Billing tab
	(("Management",), (
		"hoto_no", "hoto_date", "hoto_distance", "hoto_signature_status", "custom_network_link", "billing_year",
		"billing_status", "po_no", "po_date", "invoice_no", "invoice_date", "invoice_sent", "arn",
		"airtel_approver", "base_amount", "gst_amount", "final_amount", "payment_due_date", "payment_status",
		"billing_remark",
		# 2026-12-31: AT Status / AT Paper Status (blank in the sheet) seen by the Senior O&M Manager, whose step AT &
		# HOTO is now and who fills it through this role (flow step; they could edit them but not see them)
		"at_status", "at_paper_status",
	)),
	# Operations Manager only
	(("Operations Manager",), (
		"area_manager_user",
	)),
	# no role in the sheet (blank in every column)
	((), (
		"gis", "manager_user", "customer_person_name", "is_billed",
	)),
)

VIEW = {COMPLAINT: COMPLAINT_VIEW, WORK_ORDER: WORK_ORDER_VIEW}

# The roles each sheet has a column for. Only these are limited by VIEW: a user with none of them (e.g.
# Accounts on a work order) sees every field as before; with several, what any of them may see.
SHEET_ROLES = {
	COMPLAINT: {"NOC Manager", "NOC Head", "Operations Manager", "Area Manager", "Splicing Team", "Maintenance Agent"},
	WORK_ORDER: {"Management", "Project Head", "FTTH Manager", "FTTH User", "Operations Manager", "Area Manager",
		"Fiber Team", "Splicing Team"},
}

# 2026-12-30: the sheet's columns, in its order, with the roles each stands for (the mapping at the top of this
# file). The Permission Settings grid has one column per entry; a cell gives "e" / "v" / "" to all its roles.
COLUMNS = {
	WORK_ORDER: [
		# 2026-12-30: the sheet's "Dashrath Yewale" column, named by its post (user: "instead of dashrath use this
		# Senior Operations & Maintenance Manager"); same role. Saved grids use this label (none saved before it).
		("Senior Operations & Maintenance Manager", ("Management",)),
		("Project Manager", ("Project Head", "FTTH Manager", "FTTH User")),
		("Manager: Operations & Field", ("Operations Manager",)),
		("Area Manager", ("Area Manager",)),
		("Fiber Team (Vendor)", ("Fiber Team",)),
		("Splicer", ("Splicing Team",)),
	],
	COMPLAINT: [
		("NOC Head", ("NOC Manager",)),
		("NOC", ("NOC Head",)),
		("Manager: Operations & Field", ("Operations Manager",)),
		("Area Manager", ("Area Manager",)),
		("Splicer / Assistant Splicer", ("Splicing Team", "Maintenance Agent")),
	],
}
# 2026-12-30: who may change each grid on the Permission Settings page (System Manager: both)
GRID_EDITORS = {WORK_ORDER: {"Project Head", "FTTH Manager"}, COMPLAINT: {"NOC Manager"}}
SETTINGS = "Field Permission Settings"
RULES_CACHE_KEY = "emp_tracking:field_permission_rules"
GRID_VALUES = ("e", "v", "")


# Date: 2026-12-30
def _saved_grid():
	"""The grid saved on the Permission Settings page: {doctype: {field: {column label: "e" | "v" | ""}}}."""
	if not frappe.db.exists("DocType", SETTINGS):
		return {}
	raw = frappe.db.get_single_value(SETTINGS, "rules_json")
	try:
		return json.loads(raw) if raw else {}
	except ValueError:
		frappe.log_error(title="emp_tracking: Field Permission Settings JSON unreadable")
		return {}


# Date: 2026-12-30
def _effective():
	"""{"edit": {doctype: {field: roles}}, "view": {...}} in force: the fixed RULES / VIEW, and for every field in
	the saved grid its sheet columns' roles replaced by the grid (e -> edit + view, v -> view). Roles outside the
	sheet's columns keep their fixed rules. Cached until the next save (clear_rules_cache)."""
	cached = frappe.cache.get_value(RULES_CACHE_KEY)
	if cached:
		return cached
	grid = _saved_grid()
	out = {"edit": {}, "view": {}}
	for doctype in (COMPLAINT, WORK_ORDER):
		edit = {f: set(r) for f, r in RULES.get(doctype, {}).items()}
		view = {f: set(r) for f, r in VIEW.get(doctype, {}).items()}
		columns = dict(COLUMNS[doctype])
		column_roles = {r for roles in columns.values() for r in roles}
		for f, cells in (grid.get(doctype) or {}).items():
			e = {r for col, v in cells.items() if v == "e" for r in columns.get(col, ())}
			v = {r for col, val in cells.items() if val in ("e", "v") for r in columns.get(col, ())}
			edit[f] = (edit.get(f, set()) - column_roles) | e
			view[f] = (view.get(f, set()) - column_roles) | v
		out["edit"][doctype] = {f: sorted(r) for f, r in edit.items()}
		out["view"][doctype] = {f: sorted(r) for f, r in view.items()}
	frappe.cache.set_value(RULES_CACHE_KEY, out)
	return out


def edit_rules(doctype):
	"""2026-12-30: {field: frozenset(roles that may edit it)} in force (fixed RULES + saved grid)."""
	return {f: frozenset(r) for f, r in _effective()["edit"].get(doctype, {}).items()}


def view_rules(doctype):
	"""2026-12-30: {field: frozenset(roles that may see it)} in force (fixed VIEW + saved grid)."""
	return {f: frozenset(r) for f, r in _effective()["view"].get(doctype, {}).items()}


def clear_rules_cache():
	frappe.cache.delete_value(RULES_CACHE_KEY)


# Level-0 rights for the roles the sheet added (after_migrate). Field locks above do the rest.
ROLE_PERMS = {
	COMPLAINT: {"Operations Manager": ("read", "write", "report", "export", "print")},
	WORK_ORDER: {
		"Operations Manager": ("read", "write", "report", "export", "print"),
		"Management": ("read", "write", "report", "export", "print"),
	},
}


# Date: 2026-12-26
def after_migrate():
	"""hooks.py after_migrate: give Operations Manager / Management their rights on complaints and work
	orders, and select / read on the records the fields they may edit link to (drop-downs work).
	Never fails the deploy; errors go to the Error Log."""
	from emp_tracking.ftth_stages import _grant, apply_field_levels

	# 2026-12-30: the cached rules were built from the code before this deploy; a changed fixed rule (e.g.
	# field_photo now visible) must take effect at once
	clear_rules_cache()
	from emp_tracking.app_visibility import clear_app_cache

	clear_app_cache()  # 2026-12-30: the mobile app's grid (app_visibility.APP_ITEMS defaults) too
	try:
		for doctype, perms in ROLE_PERMS.items():
			if not frappe.db.exists("DocType", doctype):
				continue
			meta = frappe.get_meta(doctype)
			for role, ptypes in perms.items():
				_grant(doctype, role, ptypes)
				for f, allowed in edit_rules(doctype).items():  # 2026-12-30: rules in force (was RULES)
					df = meta.get_field(f)
					if role in allowed and df and df.fieldtype == "Link" and df.options:
						_grant(df.options, role, ("select", "read"))
		# again, now that the new roles have level-0 rights (ftth_stages' own run came first): their
		# rows on levels 1-6 (read all but Billing, write per LEVEL_WRITERS)
		apply_field_levels()
		apply_read_only_formulas()
		frappe.clear_cache(doctype=COMPLAINT)
	except Exception:
		frappe.log_error(title="emp_tracking: field edit rules after migrate failed")


# Date: 2026-12-26
def apply_read_only_formulas():
	"""Property Setters: a field's "Read Only Depends On" follows the rules.

	Frappe re-evaluates that formula on every refresh and sets the field's read_only from it, so it
	overrides the lock field_edit_rules.js puts on. The complaint's Team / Vendor / Splicer / Rider /
	Assignment Remarks formulas allowed only the Area Manager (after NOC Verification), against the sheet
	(NOC Playwright run, 2026-12-26: Vendor read only for the NOC Head, editable for the Area Manager).
	  - a formula about roles (frappe.user_roles): replaced by the rule's roles; when in the workflow
	    states a role may edit stays the workflow's Allow Edit
	  - a formula about something else (e.g. the state for Evision / Company Closed On): kept, and the
	    field is also read only for roles outside the rule
	Built from the doctype's own formula (DocField) each time, so running it again changes nothing."""
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	for doctype in RULES:
		if not frappe.db.exists("DocType", doctype):
			continue
		rules = edit_rules(doctype)  # 2026-12-30: rules in force (saved grid included)
		own = dict(frappe.get_all("DocField", filters={"parent": doctype, "read_only_depends_on": ["is", "set"]},
			fields=["fieldname", "read_only_depends_on"], as_list=True))
		for fieldname, original in own.items():
			if fieldname not in rules:
				continue
			roles = sorted(rules[fieldname] | {"System Manager"})
			not_allowed = f"!frappe.user_roles.some(r => {frappe.as_json(roles, indent=None)}.includes(r))"
			if "user_roles" in original:
				formula = f"eval:{not_allowed}"
			else:
				kept = original[5:] if original.startswith("eval:") else original
				formula = f"eval:{not_allowed} || ({kept})"
			make_property_setter(doctype, fieldname, "read_only_depends_on", formula, "Code",
				validate_fields_for_doctype=False)
		frappe.clear_cache(doctype=doctype)


def _exempt(user, roles):
	return user == "Administrator" or bool(roles & EXEMPT_ROLES)


# ------------------------------------------------------------------------------------------------------------
# 2027-01-02: work order — edit only at your own stage (see the change history at the top)
# ------------------------------------------------------------------------------------------------------------
from emp_tracking.ftth.logic import (  # noqa: E402  (stdlib-only module, no import cycle)
	STAGE_AT_HOTO,
	STAGE_BILLING,
	STAGE_CLOSED,
	STAGE_FIBER_TEAM,
	STAGE_FIBER_WORK,
	STAGE_SPLICER,
	STAGE_SPLICING,
	STAGE_SURVEY,
)

# Roles that may correct a work order at any stage (imports, fixes): the Project Manager column of the sheet.
STAGE_FREE_ROLES = {"Project Head", "FTTH Manager", "FTTH User"}
# Stage -> the field roles that keep their edit rights while the work order is at it (logic.STAGE_OWNERS). The
# Operations Manager works with the Area Manager's steps (he is over the Area Managers). Stages not listed here
# (B End Approval, Final Details: the Project Head's; Closed, Cancelled) leave every field role read-only.
WO_STAGE_EDITORS = {
	STAGE_SURVEY: {"Area Manager", "Operations Manager"},
	STAGE_FIBER_TEAM: {"Area Manager", "Operations Manager"},
	STAGE_FIBER_WORK: {"Fiber Team"},
	STAGE_SPLICER: {"Area Manager", "Operations Manager"},
	STAGE_SPLICING: {"Splicing Team"},
	STAGE_AT_HOTO: {"Management"},  # the Senior O&M Manager fills AT & HOTO through Management
	STAGE_BILLING: {"Accounts User", "Accounts Manager", "Management"},
}
# Partial rights at a stage: at Splicing the Area Manager may add / replace the splicing photos (user, 2026-12-23:
# "for area manager give option to upload splicers photos"), nothing else of his.
WO_STAGE_FIELDS = {
	STAGE_SPLICING: {"Area Manager": {"splicing_snap_a", "splicing_snap_b"}},
}
# Roles limited by stage (every role named above). Any other role keeps its rights as before.
STAGE_GATED_ROLES = {"Area Manager", "Operations Manager", "Fiber Team", "Splicing Team", "Management",
	"Accounts User", "Accounts Manager"}
# Site Status & Issues stay open at every stage to the roles that may edit them: a site problem or a cancelled
# work order (Issue Type "Cancelled") can come up at any step, and that tab always shows.
WO_ANY_STAGE_FIELDS = {"site_status", "issue_type", "issue_at", "issue_reason", "rework_required_date",
	"issue_detail", "next_action"}


# Date: 2027-01-02
def stage_locked_fields(doctype, roles, stage):
	"""Fields of a work order at `stage` that the user's role rules allow but that are not theirs to edit now,
	because none of their allowing roles acts at this stage. Empty for complaints, for STAGE_FREE_ROLES and for
	users without a stage-limited role."""
	if doctype != WORK_ORDER or roles & STAGE_FREE_ROLES or not roles & STAGE_GATED_ROLES:
		return set()
	# roles that have their rights right now: every role not limited by stage + the stage's own editors
	active = (roles - STAGE_GATED_ROLES) | (roles & WO_STAGE_EDITORS.get(stage, set()))
	partial = WO_STAGE_FIELDS.get(stage, {})
	locked = set()
	for field, allowed in edit_rules(doctype).items():
		mine = allowed & roles
		if not mine or mine & active:
			continue  # not theirs at all (already locked by role), or theirs now
		if field in WO_ANY_STAGE_FIELDS and stage != STAGE_CLOSED:
			continue  # issues can be raised at any open step (a Closed work order is finished)
		if any(field in partial.get(role, ()) for role in mine):
			continue
		locked.add(field)
	return locked


def locked_fields(doctype, user=None, stage=None):
	"""Fields of `doctype` the user may not edit (none of their roles is in the field's rule).
	2027-01-02: with `stage` (a work order's current stage), also the fields that are not theirs at that stage
	(stage_locked_fields)."""
	user = user or frappe.session.user
	roles = set(frappe.get_roles(user))
	if _exempt(user, roles):
		return []
	locked = {f for f, allowed in edit_rules(doctype).items() if not allowed & roles}  # 2026-12-30: was RULES
	if stage is not None:
		locked |= stage_locked_fields(doctype, roles, stage)
	return sorted(locked)


# Date: 2026-12-28
def hidden_fields(doctype, user=None):
	"""Fields of `doctype` the form hides from the user: none of their roles has "e" or "v" for it in the
	sheet (VIEW), and none may edit it (RULES, flow steps included). Only users with a role the sheet has
	a column for are limited; System Manager / Administrator / the app's API user see everything.
	The form hides them (field_edit_rules.js); the values still travel with the record (not a secret)."""
	user = user or frappe.session.user
	roles = set(frappe.get_roles(user))
	if _exempt(user, roles) or not roles & SHEET_ROLES.get(doctype, set()):
		return []
	view, edit = view_rules(doctype), edit_rules(doctype)  # 2026-12-30: rules in force (was VIEW / RULES)
	return sorted(f for f, allowed in view.items() if not (allowed & roles or edit.get(f, frozenset()) & roles))


# Date: 2026-12-26
def onload(doc, method=None):
	"""doc_events onload: the form makes these fields read only (field_edit_rules.js).
	2026-12-28: and hides the fields the user's roles may not see (hidden_fields)."""
	# 2027-01-02: a saved work order is also locked by its stage; a new one is being created, nothing to lock
	stage = (doc.get("stage") or "") if doc.doctype == WORK_ORDER and not doc.is_new() else None
	doc.set_onload("locked_fields", locked_fields(doc.doctype, stage=stage))
	doc.set_onload("hidden_fields", hidden_fields(doc.doctype))
	if stage is not None:
		roles = set(frappe.get_roles())
		if not _exempt(frappe.session.user, roles) and stage_locked_fields(doc.doctype, roles, stage):
			# the form shows why the user's own fields are read only (field_edit_rules.js)
			doc.set_onload("stage_lock_note", _(
				"You can view your part now. You can edit it only while the work order is at your stage "
				"(now: {0}).").format(_(stage) if stage else _("no stage")))


def _same(df, old, new):
	"""True when the stored value and the sent value are the same (None / "" / 0 and date formats aside)."""
	if df and df.fieldtype in NUMERIC_TYPES:
		return flt(old) == flt(new)
	if old in (None, "") or new in (None, ""):
		return old in (None, "") and new in (None, "")
	if df and df.fieldtype == "Date":
		return getdate(old) == getdate(new)
	if df and df.fieldtype == "Datetime":
		return get_datetime(old) == get_datetime(new)
	return cstr(old).strip() == cstr(new).strip()


# Date: 2026-12-26
def before_validate(doc, method=None):
	"""doc_events before_validate: refuse a change to a field none of the user's roles may edit.
	Runs before the controller's validate, so the values the server works out on save are not counted."""
	if doc.is_new() or doc.flags.ignore_permissions or doc.flags.from_ftth_import:
		return
	if frappe.flags.in_import or frappe.flags.in_patch or frappe.flags.in_install or frappe.flags.in_migrate:
		return
	user = frappe.session.user
	roles = set(frappe.get_roles(user))
	if _exempt(user, roles):
		return
	rules = edit_rules(doc.doctype)  # 2026-12-30: rules in force (was RULES)
	meta = frappe.get_meta(doc.doctype)
	# 2027-01-02: a work order is checked against the stage it is saved at (the stored one: a "Send to ..."
	# moves it on only inside this save, after this check)
	stage_locked = set()
	if doc.doctype == WORK_ORDER:
		stored_stage = frappe.db.get_value(doc.doctype, doc.name, "stage") or ""
		stage_locked = {f for f in stage_locked_fields(doc.doctype, roles, stored_stage)
			if f not in SAVE_UNCHECKED and meta.get_field(f)}
	# only fields someone may edit; "nobody" fields are filled by Extract & Fill and the server
	check = [f for f, allowed in rules.items()
		if allowed and not allowed & roles and f not in SAVE_UNCHECKED and meta.get_field(f)]
	if not check and not stage_locked:
		return
	stored = frappe.db.get_value(doc.doctype, doc.name, check + sorted(stage_locked), as_dict=True) or {}
	changed = [f for f in check if not _same(meta.get_field(f), stored.get(f), doc.get(f))]
	if changed:
		labels = ", ".join(_(meta.get_label(f)) for f in changed)
		frappe.throw(
			_("You may not change {0}. Your role can only view these fields.").format(frappe.bold(labels)),
			frappe.PermissionError, title=_("Not allowed"))
	# 2027-01-02: their own fields, but not at this stage
	changed = [f for f in sorted(stage_locked) if not _same(meta.get_field(f), stored.get(f), doc.get(f))]
	if changed:
		labels = ", ".join(_(meta.get_label(f)) for f in changed)
		frappe.throw(
			_("You may not change {0} now: you can edit it only while the work order is at your stage (now: {1}).")
			.format(frappe.bold(labels), frappe.bold(_(stored_stage) if stored_stage else _("no stage"))),
			frappe.PermissionError, title=_("Not your stage"))


# ------------------------------------------------------------------------------------------------------------
# Permission Settings page (2026-12-30; emp_tracking/page/permission_settings)
# ------------------------------------------------------------------------------------------------------------

# Date: 2026-12-30
def _grid_doctypes(user=None):
	"""The grids this user may change: System Manager / Administrator both, else per GRID_EDITORS."""
	user = user or frappe.session.user
	roles = set(frappe.get_roles(user))
	if user == "Administrator" or "System Manager" in roles:
		return [WORK_ORDER, COMPLAINT]
	return [dt for dt in (WORK_ORDER, COMPLAINT) if roles & GRID_EDITORS[dt]]


def _check_grid(doctype):
	if doctype not in (WORK_ORDER, COMPLAINT):
		frappe.throw(_("Unknown form {0}").format(cstr(doctype)[:60]))
	if doctype not in _grid_doctypes():
		frappe.throw(_("You may not change the field permissions of {0}.").format(_(doctype)), frappe.PermissionError)


def _grid_fields(doctype):
	"""Fields shown in the grid, in form order: those with a rule (fixed or saved) that the form still has."""
	ruled = set(RULES.get(doctype, {})) | set(VIEW.get(doctype, {})) | set((_saved_grid().get(doctype) or {}))
	meta = frappe.get_meta(doctype)
	out, tab, section = [], _("Details"), ""
	for df in meta.fields:
		if df.fieldtype == "Tab Break":
			tab, section = _(df.label or ""), ""
		elif df.fieldtype == "Section Break":
			section = _(df.label or "")
		elif df.fieldname in ruled:
			out.append({"fieldname": df.fieldname, "label": _(df.label or df.fieldname), "tab": tab,
						"section": section, "fieldtype": df.fieldtype})
	return out


# Date: 2026-12-30
@frappe.whitelist()
def get_permission_grid(doctype=None):
	"""The grid for the Permission Settings page: grids this user may change, the columns, the fields and each
	cell as now in force ("e" edit, "v" view, "" hidden). A field outside the view rules is visible to all: "v"."""
	allowed = _grid_doctypes()
	if not allowed:
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	doctype = doctype if doctype in allowed else allowed[0]
	edit, view = edit_rules(doctype), view_rules(doctype)
	columns = COLUMNS[doctype]
	rows = []
	for f in _grid_fields(doctype):
		cells = {}
		for label, roles in columns:
			roles = set(roles)
			if roles & edit.get(f["fieldname"], frozenset()):
				cells[label] = "e"
			elif f["fieldname"] not in view or roles & view[f["fieldname"]]:
				cells[label] = "v"
			else:
				cells[label] = ""
		rows.append({**f, "cells": cells})
	return {"doctype": doctype, "doctypes": allowed, "columns": [label for label, _r in columns], "rows": rows,
			"customised": bool((_saved_grid().get(doctype) or {}))}


# Date: 2026-12-30
@frappe.whitelist(methods=["POST"])
def save_permission_grid(doctype=None, cells=None):
	"""Save the grid of `doctype` (all its rows): cells = {field: {column: "e" | "v" | ""}}. Replaces the saved grid
	of that form; the other form's grid is kept. The complaint's "Read Only Depends On" formulas follow at once."""
	_check_grid(doctype)
	cells = frappe.parse_json(cells) if isinstance(cells, str) else (cells or {})
	fields = {f["fieldname"] for f in _grid_fields(doctype)}
	labels = [label for label, _r in COLUMNS[doctype]]
	clean = {}
	for f, row in cells.items():
		if f not in fields or not isinstance(row, dict):
			frappe.throw(_("Unknown field {0}").format(cstr(f)[:60]))
		clean[f] = {}
		for label in labels:
			value = cstr(row.get(label, "")).lower()
			if value not in GRID_VALUES:
				frappe.throw(_("Use E, V or blank (field {0}, column {1})").format(f, label))
			clean[f][label] = value
	_store_grid(doctype, clean)
	return get_permission_grid(doctype)


# Date: 2026-12-30
@frappe.whitelist(methods=["POST"])
def reset_permission_grid(doctype=None):
	"""Back to the sheet's fixed rules for `doctype` (its saved grid removed)."""
	_check_grid(doctype)
	_store_grid(doctype, None)
	return get_permission_grid(doctype)


def _store_grid(doctype, grid):
	"""Write the grid of one form into Field Permission Settings (None removes it). Written with ignore_permissions:
	the page's own check (_check_grid) decides who may; the Single's Version history records who changed what."""
	saved = _saved_grid()
	if grid:
		saved[doctype] = grid
	else:
		saved.pop(doctype, None)
	settings = frappe.get_single(SETTINGS)
	settings.rules_json = json.dumps(saved, indent=1, sort_keys=True)
	settings.flags.ignore_permissions = True
	settings.save()
	clear_rules_cache()
	# the complaint form's own "Read Only Depends On" formulas are rebuilt from the rules (apply_read_only_formulas)
	apply_read_only_formulas()
	frappe.clear_cache(doctype=doctype)
