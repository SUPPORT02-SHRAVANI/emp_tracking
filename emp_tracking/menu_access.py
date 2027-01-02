# Copyright (c) 2027, Softworld and contributors
# For license information, please see license.txt
#
# menu_access.py: each login's desk menus show only its own module. Created 2027-01-02.
# User: "make sure no other module like hr, erp and all is visible to anyone except their own module".
#
# The blocking itself is Frappe's own Module Profile on the User ("RKBG Staff" / "RKBG HR"), which hides other
# modules from the menus. Two things it does not reach are done here, on the data the desk starts with:
#   - the "Apps" menu still lists ERPNext and Frappe HR: an app whose modules are all blocked is taken off;
#   - OverHead Project and NOC Operations belong to the same module, so blocking cannot tell them apart: a login
#     without the tile's roles (setup.module_tiles) does not get that menu either.
# Menus only: what a login may open is decided by its role permissions, never here. System Managers see all.
# Uses bootinfo.app_data / module_sidebars (checked on Frappe 16.54; if they are renamed, nothing is hidden).

import frappe


# Date: 2027-01-02
def extend_bootinfo(bootinfo):
	"""hooks.py. A problem here must never stop the desk from opening."""
	try:
		if "System Manager" not in frappe.get_roles():
			hide_other_apps(bootinfo)
			hide_other_tiles(bootinfo)
	except Exception:
		frappe.log_error(title="emp_tracking: hiding other modules' menus failed")


def hide_other_apps(bootinfo):
	blocked = set(frappe.get_cached_doc("User", frappe.session.user).get_blocked_modules())
	if not blocked:
		return
	modules = {}
	for row in frappe.get_all("Module Def", fields=["name", "app_name"]):
		modules.setdefault(row.app_name, set()).add(row.name)
	for app in bootinfo.get("app_data") or []:
		own = modules.get(app.get("app_name"))
		if own and own <= blocked:
			app["on_apps_screen"] = False


def hide_other_tiles(bootinfo):
	from emp_tracking.emp_tracking.page.workforce_dashboard.setup import module_tiles

	sidebars = bootinfo.get("module_sidebars") or {}
	roles = set(frappe.get_roles())
	for name, (_icon, tile_roles) in module_tiles().items():
		if name in sidebars and not roles.intersection(tile_roles):
			sidebars.pop(name)
