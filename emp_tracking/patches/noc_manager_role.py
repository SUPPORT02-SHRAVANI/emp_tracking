# ---------------------------------------------------------------------------------------------
# Patch: NOC Manager role; NOC executives see Master Data read only and no NOC settings.
# Created 2026-12-17. User (NOC sidebar screenshot): "don't show this to NOC executive" (NOC Reports,
# Performance & Teams, Settings) and "for NOC executive FULL MASTER DATA should show, not editable".
#
# NOC executives and Rishi / the managers all have NOC Head, so the new role NOC Manager carries what
# only managers may do (see emp_tracking/noc_access.py). Give it to them together with NOC Head.
#   - Master Data (MASTER_DATA): NOC Manager gets full rights; NOC Head keeps read / report / export /
#     print and loses write, create, delete, import, share, email.
#   - Settings (SETTINGS): NOC Manager gets read / write; the NOC Head and "All" read rules are
#     removed, so Frappe's sidebar drops the Settings links for an executive. The app reads these
#     settings on the server without permission checks (EVision Settings.setting(), get_colours()),
#     so the complaint form, list colours and maps keep working. Other rules (System Manager, Mobile
#     App API) are left as they are.
#   - Complaint Information: NOC Manager gets the same full rights as NOC Head.
#   - The Complaint edit approver (EVision Settings), when set, gets the NOC Manager role.
# The NOC report and page roles moved from NOC Head to NOC Manager in their own JSON files.
# Done as Custom DocPerm (Role Permissions Manager rules), the upgrade-safe way. Note: re-running the
# older patch noc_head_permissions (by changing its patches.txt line) would give NOC Head full Master
# Data rights back.
#
# Change history:
#   2026-12-17  Created (ran on newsite.local 2026-12-17 14:14).
#   2026-12-26  Restored: the file was found truncated to 0 bytes (2026-12-19) and committed empty in
#               a8fc3f5, which would stop a migrate on a site that has not run it yet (no execute()).
#               Code recovered unchanged from the 2026-12-17 session transcript.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe.permissions import setup_custom_perms, update_permission_property

MANAGER = "NOC Manager"
EXECUTIVE = "NOC Head"

FULL = ("read", "write", "create", "delete", "report", "export", "print", "email", "share")
# what NOC Head keeps on Master Data ("not editable")
READ_ONLY = ("read", "report", "export", "print")
TAKEN_AWAY = ("write", "create", "delete", "import", "email", "share", "amend", "submit", "cancel")

MASTER_DATA = ("Area", "GIS Node", "Site", "Network Link", "Maintenance Team", "Maintenance Vendor",
	"RFO Type", "Field Staff")
SETTINGS = ("EVision Settings", "Complaint List Colours")
SETTINGS_RIGHTS = ("read", "write", "print", "email", "share")


def execute():
	if not frappe.db.exists("Role", MANAGER):
		frappe.get_doc({"doctype": "Role", "role_name": MANAGER, "desk_access": 1}).insert(ignore_permissions=True)

	for doctype in MASTER_DATA:
		if not frappe.db.exists("DocType", doctype):
			continue
		_ensure_rule(doctype, MANAGER)
		_set(doctype, MANAGER, FULL, 1)
		if _rule(doctype, EXECUTIVE):
			_set(doctype, EXECUTIVE, READ_ONLY, 1)
			_set(doctype, EXECUTIVE, TAKEN_AWAY, 0)

	for doctype in SETTINGS:
		if not frappe.db.exists("DocType", doctype):
			continue
		_ensure_rule(doctype, MANAGER)
		_set(doctype, MANAGER, SETTINGS_RIGHTS, 1)
		# executives (NOC Head) and everyone ("All") no longer read the settings: no Settings links
		frappe.db.delete("Custom DocPerm", {"parent": doctype, "role": ("in", (EXECUTIVE, "All"))})

	if frappe.db.exists("DocType", "Complaint Information"):
		_ensure_rule("Complaint Information", MANAGER)
		_set("Complaint Information", MANAGER, FULL, 1)

	_grant_approver()
	frappe.clear_cache()


def _rule(doctype, role):
	"""The role's level-0 Custom DocPerm row name, or None."""
	return frappe.db.get_value("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0, "if_owner": 0})


def _ensure_rule(doctype, role):
	"""Copies the doctype's standard rules to Custom DocPerm (once) and adds an empty row for role.
	Inserted directly, as setup.grant_oh_link_permissions does: add_permission re-validates the
	standard rows and fails on GIS Node ("import" on a non-importable doctype)."""
	setup_custom_perms(doctype)
	if not _rule(doctype, role):
		frappe.get_doc({"doctype": "Custom DocPerm", "parent": doctype, "parenttype": "DocType",
			"parentfield": "permissions", "role": role, "permlevel": 0}).insert(ignore_permissions=True)


def _set(doctype, role, rights, value):
	meta = frappe.get_meta(doctype)
	for right in rights:
		# only rights the doctype can have (no submit on a non-submittable one, no import unless allowed)
		if right in ("submit", "cancel", "amend") and not meta.is_submittable:
			continue
		if right == "import" and not meta.allow_import:
			continue
		update_permission_property(doctype, role, 0, right, value, validate=False)


def _grant_approver():
	"""Rishi (the Complaint edit approver) is a manager: give the login NOC Manager."""
	from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

	try:
		user = setting("complaint_edit_approver")
	except KeyError:  # settings field not there yet
		return
	if user and frappe.db.exists("User", user):
		frappe.get_doc("User", user).add_roles(MANAGER)
