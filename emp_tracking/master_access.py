# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Who sees which Master Data. Created 2026-12-22.
# User, 2026-12-22: "dont show master data to everyone except noc head and project head and for rest
# of them show data only related to their complaint or project".
#
# Who sees everything: NOC Head (this includes NOC Manager and the NOC executives, who have NOC Head),
# NOC Manager, Project Head, System Manager and Administrator (EXEMPT_ROLES).
#
# Everyone else, in the Master Data lists (MASTERS: Team Area, Area, GIS Node, Site, Network Link, RKBG
# Teams, Vendors, RFO Types), sees only the rows linked to the complaints (Complaint Information) or
# FTTH work orders they can see themselves. "Can see" is worked out by frappe.get_list(run=0) as that
# user, so every existing rule counts: role permissions, User Permissions and the hooks that already
# narrow complaints (Area Manager: area_manager_access.complaint_conditions) and work orders (Fiber
# Team: ftth_access). A user who can read neither sees no Master Data rows.
#   complaint -> Area (area), Team Area (team_area, second_team_area), GIS Node (node_id), Site (site),
#                Network Link (linkid), RKBG Team (maintenance_team), Vendor (mapped_vendor),
#                RFO Type (rfo_type, delay_reason)
#   work order -> GIS Node (gis), its Team Area, the Sites on that node, Network Link
#                (custom_network_link, or a link whose project is the work order). Not for a limited
#                Area Manager: that role reads every work order, so their projects are taken as those
#                of their team areas (the rule below).
# A limited Area Manager also keeps the 2026-12-18 rule (area_manager_access: the whole of their team
# areas), joined with OR, so this change takes nothing away from them.
#
# Like the 2026-12-18 Area Manager rule, only the desk's list / report / count / export requests
# (area_manager_access.LIST_METHODS) and opening a record in the form (FORM_OPEN_METHOD) are limited.
# Drop-downs (link search), field fetches and server code stay open, so people can still pick any
# node / team / vendor / RFO type on a form, and the mobile app (shared API user, /api/resource) is
# not affected. Registered in hooks.py (permission_query_conditions, has_permission).
#
# Change log
#   2026-12-23  The limit also covers the generic read APIs (frappe.client.get_list / get_count / get and
#               REST reads under /api/resource and /api/v2), through area_manager_access.is_list_request /
#               is_doc_request. Security review: a limited user read all 610 GIS Nodes through REST while
#               the desk list showed 0. The mobile app's shared API user (role Mobile App API) is now
#               exempt by role, since its REST reads (e.g. the Profile tab's Maintenance Team) would
#               otherwise be limited. Link search, link-and-fetch and get_value stay open.

import frappe

from emp_tracking.area_manager_access import (
	_master_sql,
	is_doc_request,
	is_limited,
	is_list_request,
	master_areas,
)

# 2026-12-23: Mobile App API = the app's shared login, which reads for every employee
EXEMPT_ROLES = {"NOC Head", "NOC Manager", "Project Head", "System Manager", "Mobile App API"}
COMPLAINT = "Complaint Information"
WORK_ORDER = "FTTH Work Order"

# Master Data doctype -> complaint fields that link to it
COMPLAINT_FIELDS = {
	"Area": ("area",),
	"Team Area": ("team_area", "second_team_area"),
	"GIS Node": ("node_id",),
	"Site": ("site",),
	"Network Link": ("linkid",),
	"Maintenance Team": ("maintenance_team",),
	"Maintenance Vendor": ("mapped_vendor",),
	"RFO Type": ("rfo_type", "delay_reason"),
}
MASTERS = tuple(COMPLAINT_FIELDS)


# Date: 2026-12-22
def is_exempt(user):
	"""True when the user sees all Master Data (see the header)."""
	return user == "Administrator" or bool(set(frappe.get_roles(user)) & EXEMPT_ROLES)


# Date: 2026-12-22
def _visible_sql(doctype, field, user):
	"""SQL of the distinct `field` values of the `doctype` records `user` can see (their permission rules
	included), for use as a sub-query; None when the user cannot read the doctype. Cached per request."""
	cache = getattr(frappe.local, "master_access_sql_cache", None)
	if cache is None:
		cache = {}
		frappe.local.master_access_sql_cache = cache
	key = (doctype, field, user)
	if key not in cache:
		try:
			query = frappe.get_list(doctype, fields=[field], filters=[[field, "is", "set"]], distinct=True,
				limit_page_length=0, order_by="", user=user, run=0)
			cache[key] = str(query)
		except frappe.PermissionError:
			cache[key] = None
		finally:
			frappe.clear_last_message()
	return cache[key]


# Date: 2026-12-22
def related_sql(doctype, user):
	"""SQL condition: rows of the Master Data `doctype` linked to the user's complaints or work orders."""
	t = f"`tab{doctype}`"
	parts = []
	for field in COMPLAINT_FIELDS.get(doctype, ()):
		sub = _visible_sql(COMPLAINT, field, user)
		if sub:
			parts.append(f"{t}.`name` in ({sub})")
	# A limited Area Manager can read every work order (no work-order limit for that role), so "their"
	# work orders are those of their team areas, which _condition's team-area rule already covers.
	if is_limited(user):
		return "(" + " or ".join(parts) + ")" if parts else ""
	nodes = _visible_sql(WORK_ORDER, "gis", user)
	if doctype == "GIS Node" and nodes:
		parts.append(f"{t}.`name` in ({nodes})")
	elif doctype == "Team Area" and nodes:
		parts.append(f"{t}.`name` in (select `team_area` from `tabGIS Node` where `name` in ({nodes}))")
	elif doctype == "Site" and nodes:
		parts.append(f"{t}.`node` in ({nodes})")
	elif doctype == "Network Link":
		links = _visible_sql(WORK_ORDER, "custom_network_link", user)
		orders = _visible_sql(WORK_ORDER, "name", user)
		if links:
			parts.append(f"{t}.`name` in ({links})")
		if orders:
			parts.append(f"{t}.`project` in ({orders})")
	return "(" + " or ".join(parts) + ")" if parts else ""


# Date: 2026-12-22
def _condition(doctype, user):
	"""The full condition for a limited user: related rows, plus a limited Area Manager's team areas."""
	parts = [related_sql(doctype, user)]
	if is_limited(user):
		areas = master_areas(user)
		if areas:
			parts.append(_master_sql(doctype, areas))
	parts = [p for p in parts if p]
	return "(" + " or ".join(parts) + ")" if parts else "1=0"


# Date: 2026-12-22
def master_conditions(user=None, doctype=None):
	"""permission_query_conditions for the Master Data doctypes, in list requests (desk lists / reports,
	generic list APIs, REST; 2026-12-23) only."""
	user = user or frappe.session.user
	if not doctype or not is_list_request() or is_exempt(user):
		return ""
	return _condition(doctype, user)


# Date: 2026-12-22
def master_permission(doc, ptype=None, user=None, debug=False):
	"""has_permission for the Master Data doctypes: opening a record in the desk form is refused when it is
	not related to the user's complaints / work orders. Every other check passes (hooks can only deny)."""
	user = user or frappe.session.user
	# 2026-12-23: also frappe.client.get and REST reads of one record (is_doc_request)
	if not is_doc_request() or not doc.get("creation") or is_exempt(user):
		return True
	cond = _condition(doc.doctype, user)
	return bool(frappe.db.sql(f"select 1 from `tab{doc.doctype}` where `name` = %s and {cond}", doc.name))
