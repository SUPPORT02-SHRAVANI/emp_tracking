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
#                (custom_network_link, or a link whose project is the work order).
# Until 2026-12-30 a limited Area Manager also kept the 2026-12-18 rule (area_manager_access: the whole of
# their team areas), joined with OR; since then they see only the rows related to their complaints /
# work orders, like everyone else (see the change log).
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
#   2026-12-28  + the FTTH project masters (user: "Area Manager, Fiber Team and all, leaving NOC Head and Project
#               Head, only show required data from master related to their project or complaint"): Field Staff
#               (splicers on their work orders, Area Managers on their complaints, their own record), Fiber Team
#               (their work orders' team, the team they log in as), FTTH Link, KMZ Point / Route / Polygon, Node
#               Site and OH Vendor (from their work orders). A Maintenance Team they are a member of counts too.
#               Area Managers' work orders now count (ftth_access limits them since 2026-12-24).
#   2026-12-30  Area Managers: only the Master Data related to their complaints (and their own work orders /
#               own records), no longer the whole of their team areas (user: "master data ka bhi vo complaint
#               related data dikhega"). Drop-downs on forms stay open as before.

import frappe

from emp_tracking.area_manager_access import (
	is_doc_request,
	is_list_request,
)
from emp_tracking.ftth_access import SPLICER_FIELDS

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
	# 2026-12-28: + the Area Managers picked on the complaint
	"Field Staff": ("area_manager_staff", "second_area_manager_staff"),
}

# Date: 2026-12-28
# FTTH (project) masters -> work order fields that link to them (user: "Area Manager, Fiber Team and all,
# leaving NOC Head and Project Head, only show required data from master related to their project or
# complaint"). KMZ Polygon and Node Site go by the work order's node (related_sql).
WO_FIELDS = {
	"Field Staff": SPLICER_FIELDS,
	"Fiber Team": ("fiber_team",),
	"FTTH Link": ("ftth_link",),
	"KMZ Point": ("end_point", "b_end_point"),
	"KMZ Route": ("kmz_route",),
	"OH Vendor": ("ibd_team",),
}
MASTERS = tuple(dict.fromkeys([*COMPLAINT_FIELDS, *WO_FIELDS, "KMZ Polygon", "Node Site"]))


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
	# 2026-12-28: no longer skipped for a limited Area Manager: since 2026-12-24 ftth_access limits their work
	# orders to their own, so "their" work orders are now a real set (their team areas are still added by
	# _condition).
	for field in WO_FIELDS.get(doctype, ()):
		sub = _visible_sql(WORK_ORDER, field, user)
		if sub:
			parts.append(f"{t}.`name` in ({sub})")
	parts += _own_rows(doctype, user)
	nodes = _visible_sql(WORK_ORDER, "gis", user)
	if doctype == "KMZ Polygon" and nodes:
		parts.append(f"{t}.`gis` in ({nodes})")
	elif doctype == "Node Site":
		orders = _visible_sql(WORK_ORDER, "name", user)
		if orders:
			parts.append(f"{t}.`work_order` in ({orders})")
		if nodes:
			parts.append(f"{t}.`gis` in ({nodes})")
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


# Date: 2026-12-28
def _own_rows(doctype, user):
	"""SQL conditions for the rows that are the user's own, whatever the complaints / work orders: their own
	Field Staff record, the Fiber Team they log in as, the Maintenance Team they are a member of."""
	t = f"`tab{doctype}`"
	u = frappe.db.escape(user)
	mine = f"select `name` from `tabEmployee` where `user_id` = {u}"
	if doctype == "Field Staff":
		return [f"{t}.`employee` in ({mine})"]
	if doctype == "Fiber Team":
		return [f"{t}.`team_login` = {u}"]
	if doctype == "Maintenance Team":
		return [f"{t}.`name` in (select `parent` from `tabMaintenance Team Member` where "
			f"`parenttype` = 'Maintenance Team' and `employee` in ({mine}))"]
	return []


# Date: 2026-12-22
def _condition(doctype, user):
	"""The full condition for a limited user: the rows related to their complaints / work orders.
	2026-12-30: a limited Area Manager no longer also gets the whole of their team areas (user: "master
	data ka bhi vo complaint related data dikhega"); was `or` area_manager_access._master_sql(master_areas)."""
	cond = related_sql(doctype, user)
	return cond or "1=0"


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
