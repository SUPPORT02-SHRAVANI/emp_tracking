# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# What the mobile app shows, and to whom. Created 2026-12-30.
#
# User: "in OH and NOC settings also add what to be shown on app and to whom"; chosen: an "App" view on the
# Permission Settings page (linked from OH Settings and NOC Settings). One row per thing the app shows on a work
# order or a complaint, one column per app person (Splicer, Assistant Splicer, Area Manager); ticked = shown.
#
#   APP_ITEMS         the rows: key, label, the server fields behind it, and who sees it by default (= what the
#                     app showed before this page, so nothing changes until someone edits the grid).
#   app_visibility()  the grid in force: the defaults with the saved grid on top (Field Permission Settings
#                     app_rules_json), cached until the next save.
#   strip_row()       removes from one app row the fields this person may not see. Used by the work order rows
#                     (ftth/field_app.get_my_work_orders) and the Area Manager's complaint list.
#   get_app_field_visibility()  the grid for the app itself: the field team's complaint screen reads complaints
#                     straight from Frappe's REST API, so the app hides the unticked rows there.
#   get_app_grid / save_app_grid / reset_app_grid   the Permission Settings page ("Mobile app" view). Same editors
#                     as the desk grid (field_edit_rules._grid_doctypes): Project Head / FTTH Manager for work
#                     orders, NOC Manager for complaints, System Manager both.
#
# Change log
#   2026-12-31  Complaint "Photos" row also covers each photo's GPS position (a/b_end_photo_location,
#               field_photo_location; user: geolocation with the field team's photos).
# ---------------------------------------------------------------------------------------------

import json

import frappe
from frappe import _
from frappe.utils import cstr

WORK_ORDER = "FTTH Work Order"
COMPLAINT = "Complaint Information"
SPLICER, ASSISTANT, AREA_MANAGER = "Splicer", "Assistant Splicer", "Area Manager"
APP_COLUMNS = [SPLICER, ASSISTANT, AREA_MANAGER]
ALL = (SPLICER, ASSISTANT, AREA_MANAGER)
SETTINGS = "Field Permission Settings"
APP_CACHE_KEY = "emp_tracking:app_visibility"

# (key, label, fields, default columns). The fields are the row fields the server sends for that item.
APP_ITEMS = {
	WORK_ORDER: [
		("stage", "Stage", ("stage",), ALL),
		("creation", "Created on", ("creation",), ALL),
		("end_location", "Building (A end)", ("end_location",), ALL),
		("wo_id", "WO ID", ("wo_id",), ALL),
		("area", "Area", ("area",), ALL),
		("gis", "GIS", ("gis",), ALL),
		("final_b_end", "B End", ("final_b_end",), ALL),
		("nearest_odf", "Nearest ODF", ("nearest_odf",), ALL),
		("hp", "HP", ("hp",), ALL),
		("cores_required", "Cores required", ("cores_required",), ALL),
		("eff_final_distance", "Distance", ("eff_final_distance",), ALL),
		("fiber_id", "Fiber ID", ("fiber_id",), ALL),
		("map", "A / B end on Google Maps", ("latitude", "longitude", "b_end_latitude", "b_end_longitude"), ALL),
		("area_manager", "Area Manager and number", ("area_manager", "area_manager_no"), ALL),
		("vendor_team", "Team (Vendor)", ("vendor_team",), ALL),
		("ibd_team", "Vendor (IBD team) and number", ("ibd_team", "ibd_team_no"), ALL),
		("manager", "Manager and number", ("manager", "manager_no"), ALL),
		("team", "Splicing team", ("team",), ALL),
		("splicing_photos", "Splicing Snap A / B (view and add)", ("splicing_snap_a", "splicing_snap_b"), ALL),
		("fiber_files", "Fiber Team photos and Route Video", ("fiber_files",), (AREA_MANAGER,)),
	],
	COMPLAINT: [
		("operatorcustomer", "Operator", ("operatorcustomer",), ALL),
		("incident_number", "Incident number", ("incident_number",), ALL),
		("complaint_type", "Complaint type", ("complaint_type",), ALL),
		("section", "Section", ("section",), ALL),
		("society_name", "Society", ("society_name",), ALL),
		("complaint_date_and_time", "Down time", ("complaint_date_and_time",), ALL),
		("linkid", "Link ID", ("linkid",), ALL),
		("area", "Area", ("area",), ALL),
		("location", "Location and coordinates", ("location", "latitude", "longitude"), ALL),
		("complaint_details", "Complaint details", ("complaint_details",), ALL),
		("assignment_remarks", "Assignment remarks", ("assignment_remarks",), ALL),
		("maintenance_team", "Maintenance team", ("maintenance_team",), ALL),
		("mapped_vendor", "Vendor", ("mapped_vendor",), ALL),
		("people", "Splicer / Assistant Splicer names", ("rider", "splicer", "second_rider", "second_splicer",
			"rider_name", "splicer_name", "second_rider_name", "second_splicer_name"), ALL),
		("area_manager_staff", "Area Manager and number", ("area_manager_staff", "area_manager_staff_no"), ALL),
		("second_area_manager_staff", "2nd Area Manager", ("second_area_manager_staff",), ALL),
		("assignment_status", "Status", ("assignment_status",), ALL),
		("rfo", "RFO and RFO type", ("rfo", "rfo_type"), ALL),
		("fibre_pulling_required", "Fibre pulling required?", ("fibre_pulling_required",), ALL),
		# 2026-12-31: + each photo's GPS position (shown / hidden with the photos)
		("photos", "Photos (A end, B end, work photo)", ("a_end_photo", "b_end_photo", "field_photo",
			"a_end_photo_location", "b_end_photo_location", "field_photo_location"), ALL),
	],
}


# Date: 2026-12-30
def _saved():
	"""The saved app grid: {doctype: {key: [columns ticked]}}."""
	if not frappe.db.exists("DocType", SETTINGS) or not frappe.get_meta(SETTINGS).get_field("app_rules_json"):
		return {}
	raw = frappe.db.get_single_value(SETTINGS, "app_rules_json")
	try:
		return json.loads(raw) if raw else {}
	except ValueError:
		frappe.log_error(title="emp_tracking: app visibility JSON unreadable")
		return {}


# Date: 2026-12-30
def app_visibility():
	"""{doctype: {key: [columns that see it]}} in force: APP_ITEMS defaults, a saved row replacing its default."""
	cached = frappe.cache.get_value(APP_CACHE_KEY)
	if cached:
		return cached
	saved = _saved()
	out = {}
	for doctype, items in APP_ITEMS.items():
		mine = saved.get(doctype) or {}
		out[doctype] = {key: [c for c in APP_COLUMNS if c in (mine[key] if key in mine else default)]
						for key, _label, _fields, default in items}
	frappe.cache.set_value(APP_CACHE_KEY, out)
	return out


def clear_app_cache():
	frappe.cache.delete_value(APP_CACHE_KEY)


# Date: 2026-12-30
def visible(doctype, key, columns):
	"""True when one of the person's app columns (e.g. ["Splicer"]) may see `key`."""
	return bool(set(columns) & set(app_visibility().get(doctype, {}).get(key, ())))


# Date: 2026-12-30
def strip_row(doctype, row, columns):
	"""Remove from `row` (a dict the app gets) the fields of every item none of `columns` may see. A person with
	no column (should not happen) keeps the row as it is, so nothing disappears by mistake."""
	if not columns:
		return row
	for key, _label, fields, _default in APP_ITEMS[doctype]:
		if not visible(doctype, key, columns):
			for f in fields:
				row.pop(f, None)
	return row


# Date: 2026-12-30
def columns_of_roles(labels):
	"""App columns of a work order person's role labels ("Splicer 1", "Assistant Splicer 2", "Area Manager")."""
	out = set()
	for label in labels:
		if label.startswith(ASSISTANT):
			out.add(ASSISTANT)
		elif label.startswith(SPLICER):
			out.add(SPLICER)
		elif label == AREA_MANAGER:
			out.add(AREA_MANAGER)
	return sorted(out)


# Date: 2026-12-30
@frappe.whitelist()
def get_app_field_visibility():
	"""For the mobile app: {doctype: {key: [columns]}}. Not secret (it says which rows to show, no data); needs a
	login, as every app call."""
	if frappe.session.user == "Guest":
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	return app_visibility()


# ------------------------------------------------------------------------------------------------------------
# Permission Settings page, "Mobile app" view
# ------------------------------------------------------------------------------------------------------------

def _allowed():
	from emp_tracking.field_edit_rules import _grid_doctypes

	return _grid_doctypes()


def _check(doctype):
	if doctype not in APP_ITEMS:
		frappe.throw(_("Unknown form {0}").format(cstr(doctype)[:60]))
	if doctype not in _allowed():
		frappe.throw(_("You may not change what the app shows for {0}.").format(_(doctype)), frappe.PermissionError)


# Date: 2026-12-30
@frappe.whitelist()
def get_app_grid(doctype=None):
	"""The "Mobile app" grid: rows (key, label, cells {column: 1 / 0}) as now in force."""
	allowed = _allowed()
	if not allowed:
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	doctype = doctype if doctype in allowed else allowed[0]
	now = app_visibility()[doctype]
	rows = [{"key": key, "label": _(label), "cells": {c: 1 if c in now.get(key, ()) else 0 for c in APP_COLUMNS}}
			for key, label, _fields, _default in APP_ITEMS[doctype]]
	return {"doctype": doctype, "doctypes": allowed, "columns": APP_COLUMNS, "rows": rows,
			"customised": bool(_saved().get(doctype))}


# Date: 2026-12-30
@frappe.whitelist(methods=["POST"])
def save_app_grid(doctype=None, cells=None):
	"""Save the "Mobile app" grid of `doctype`: cells = {key: {column: 1 / 0}}; the other form's grid is kept."""
	_check(doctype)
	cells = frappe.parse_json(cells) if isinstance(cells, str) else (cells or {})
	keys = {key for key, *_rest in APP_ITEMS[doctype]}
	clean = {}
	for key, row in cells.items():
		if key not in keys or not isinstance(row, dict):
			frappe.throw(_("Unknown item {0}").format(cstr(key)[:60]))
		clean[key] = [c for c in APP_COLUMNS if frappe.utils.cint(row.get(c))]
	_store(doctype, clean)
	return get_app_grid(doctype)


# Date: 2026-12-30
@frappe.whitelist(methods=["POST"])
def reset_app_grid(doctype=None):
	"""Back to the defaults (what the app showed before) for `doctype`."""
	_check(doctype)
	_store(doctype, None)
	return get_app_grid(doctype)


def _store(doctype, grid):
	"""Write one form's app grid into Field Permission Settings (None removes it). ignore_permissions: _check
	decided who may; the Single's Version history records who changed what."""
	saved = _saved()
	if grid is None:
		saved.pop(doctype, None)
	else:
		saved[doctype] = grid
	settings = frappe.get_single(SETTINGS)
	settings.app_rules_json = json.dumps(saved, indent=1, sort_keys=True)
	settings.flags.ignore_permissions = True
	settings.save()
	clear_app_cache()
