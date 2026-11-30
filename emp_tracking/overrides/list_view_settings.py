# ---------------------------------------------------------------------------------------------
# List Settings for NOC Head on the NOC Helpdesk lists. Created 2026-11-30.
# User: "on the main site give NOC Head the option to add, remove and rearrange list fields".
#
# Frappe's List Settings dialog saves through save_listview_settings, which writes the List View
# Settings record and a Property Setter ("in list view") per column; both need System Manager
# rights. Giving NOC Head Property Setter rights would let him change any doctype, so instead this
# wrapper (hooks.py override_whitelisted_methods) runs Frappe's own save as Administrator, but only
# for a NOC Head and only on the NOC_LISTS doctypes. Every other user and doctype goes through
# Frappe's normal function and permission checks unchanged.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe.desk.doctype.list_view_settings import list_view_settings as core

# the NOC Helpdesk lists NOC Head may set up (same list as evision.NOC_LISTS in public/js/evision.js)
NOC_LISTS = ("Complaint Information", "Area", "GIS Node", "Site", "Network Link", "Maintenance Team",
	"Maintenance Vendor", "Field Staff")


# Date: 2026-11-30
@frappe.whitelist()
def save_listview_settings(doctype, listview_settings, removed_listview_fields):
	roles = frappe.get_roles()
	if doctype in NOC_LISTS and "NOC Head" in roles and "System Manager" not in roles:
		frappe.has_permission(doctype, "read", throw=True)
		user = frappe.session.user
		try:
			frappe.set_user("Administrator")
			out = core.save_listview_settings(doctype, listview_settings, removed_listview_fields)
		finally:
			frappe.set_user(user)
		return out
	return core.save_listview_settings(doctype, listview_settings, removed_listview_fields)
