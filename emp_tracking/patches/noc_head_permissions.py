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
}

# reloaded first, so the "Allow Import" fix of 2026-11-30 is in the database before the
# permission rules are checked ("Cannot set import as DocType ... is not importable")
RELOAD = [("ftth", name) for name in ("kmz_point", "kmz_route", "kmz_polygon", "gis_node", "field_staff",
	"fiber_team", "ftth_import", "ftth_link", "ftth_work_order", "ibd_team", "node_site")]


def execute():
	if not frappe.db.exists("Role", ROLE):
		return
	for module, name in RELOAD:
		frappe.reload_doc(module, "doctype", name)
	for doctype, rights in RIGHTS.items():
		if not frappe.db.exists("DocType", doctype):
			continue
		# a rule for NOC Head at level 0 (Custom DocPerm; the doctype's standard rules are copied first)
		if not frappe.db.get_value("Custom DocPerm", {"parent": doctype, "role": ROLE, "permlevel": 0, "if_owner": 0}):
			add_permission(doctype, ROLE, 0)
		rule = frappe.db.get_value("Custom DocPerm", {"parent": doctype, "role": ROLE, "permlevel": 0, "if_owner": 0},
			list(FULL), as_dict=True) or {}
		for right in rights:
			if not rule.get(right):
				update_permission_property(doctype, ROLE, 0, right, 1)
	frappe.clear_cache()
