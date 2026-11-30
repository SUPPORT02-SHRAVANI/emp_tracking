# ---------------------------------------------------------------------------------------------
# Patch: NOC Head can work everything in the NOC Helpdesk module. Created 2026-11-30.
# User: "give enough permission to NOC Head so he can operate everything in NOC Helpdesk".
# Checked on newsite.local first: Complaints, Areas, Sites, Network Links, Teams, Vendors, the
# settings, every NOC report and page were already open to NOC Head. Missing were:
#   - GIS Node and Field Staff (Master Data): read only -> full rights (add, edit, delete ...);
#   - KMZ Point / Route / Polygon: none -> read, so the NOC map's routes, buildings and enclosers
#     and the Team Map's nodes show for NOC Head (the pages read them with his permissions);
#   - Attendance and Location Ping: none -> read, for Team Availability, "Team present" on the
#     NOC Summary and Field Staff Location Hours.
#   - List View Settings (2026-11-30): read; NOC Head chooses, removes and reorders the columns of
#     the NOC Helpdesk lists through overrides/list_view_settings.py (patches.txt line changed so
#     this patch runs again).
#   - 2026-11-30 (main site: "You do not have permission to access Maintenance Team: TEAM 1"):
#     Area Manager, Maintenance Agent and Management get read on the NOC master data (teams,
#     vendors, areas, sites, network links, GIS nodes, field staff) - OTHER_NOC_ROLES / MASTER_DATA.
# Added as Custom DocPerm (Role Permissions Manager rules), the upgrade-safe way: core and app
# DocType files are not changed. A right NOC Head already has is left as it is; nothing is removed.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe.permissions import add_permission, update_permission_property

ROLE = "NOC Head"
FULL = ("read", "write", "create", "delete", "report", "export", "print", "email", "share")
READ = ("read", "report")

# doctype -> rights NOC Head gets at permission level 0
RIGHTS = {
	"Complaint Information": FULL,
	"Area": FULL,
	"GIS Node": FULL,
	"Site": FULL,
	"Network Link": FULL,
	"Maintenance Team": FULL,
	"Maintenance Vendor": FULL,
	"Field Staff": FULL,
	"KMZ Point": READ + ("export",),
	"KMZ Route": READ + ("export",),
	"KMZ Polygon": READ + ("export",),
	"Employee": READ,
	"Attendance": READ,
	"Location Ping": READ,
	# 2026-11-30 (user: "NOC Head should add / remove / rearrange list fields"): read only; the save
	# of the NOC Helpdesk lists' settings goes through overrides/list_view_settings.py
	"List View Settings": ("read",),
}

# reloaded first, so the "Allow Import" fix of 2026-11-30 is in the database before the
# permission rules are checked ("Cannot set import as DocType ... is not importable")
RELOAD = [("ftth", name) for name in ("kmz_point", "kmz_route", "kmz_polygon", "gis_node", "field_staff",
	"fiber_team", "ftth_import", "ftth_link", "ftth_work_order", "ibd_team", "node_site")]


# 2026-11-30 (main site: "You do not have permission to access Maintenance Team: TEAM 1"): every
# other role that works in NOC Helpdesk can at least read the master data a complaint links to, so
# opening or saving a complaint never stops on a team, vendor, area, site, link, node or field staff.
# (Custom DocPerm rules replace a doctype's standard rules, so a role missing there loses access.)
OTHER_NOC_ROLES = ("Area Manager", "Maintenance Agent", "Management")
MASTER_DATA = ("Maintenance Team", "Maintenance Vendor", "Area", "Site", "Network Link", "GIS Node", "Field Staff")


def grant(doctype, role, rights):
	"""Adds the rights to the role's level-0 rule (Custom DocPerm, made when missing); rights it
	already has are left as they are and nothing is taken away."""
	if not frappe.db.exists("DocType", doctype) or not frappe.db.exists("Role", role):
		return
	# the doctype's standard rules are copied to Custom DocPerm first (setup_custom_perms)
	if not frappe.db.get_value("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0, "if_owner": 0}):
		add_permission(doctype, role, 0)
	rule = frappe.db.get_value("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0, "if_owner": 0},
		list(FULL), as_dict=True) or {}
	for right in rights:
		if not rule.get(right):
			update_permission_property(doctype, role, 0, right, 1)


def execute():
	for module, name in RELOAD:
		frappe.reload_doc(module, "doctype", name)
	for doctype, rights in RIGHTS.items():
		grant(doctype, ROLE, rights)
	for role in OTHER_NOC_ROLES:
		for doctype in MASTER_DATA:
			grant(doctype, role, ("read",))
	frappe.clear_cache()
