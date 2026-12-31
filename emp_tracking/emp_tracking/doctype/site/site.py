# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Site: server code
#
# How this file works
#   A Site is one society/building on a Node, with its ETIPL code, B Location, vendor and month.
#   Sites are picked on a complaint and drawn in the Node diagram.
#
# Change log
#   2026-10-07  Created.
#   2026-10-07  Added this header.
#   2026-12-28  create_from_complaint(): a building that is not in the Site master is added from the
#               Complaint form (NOC executives may not create Sites themselves), with a Master Data
#               Reminder so the rest of its details are filled and checked later (user's choice).
# ---------------------------------------------------------------------------------------------

import re

import frappe
from frappe import _
from frappe.model.document import Document


class Site(Document):
	pass


# Date: 2026-12-28
@frappe.whitelist(methods=["POST"])
def create_from_complaint(site_name, node, complaint=None):
	"""Adds a Society / Building chosen on the Complaint form that is not in the Site master yet (user:
	"the building is not in our data, what can we do"; chosen: add it from the form). Anyone who may
	create complaints may add one this way, like area.create_locality; it is inserted with
	ignore_permissions on purpose because NOC executives have read-only Master Data. A building of the
	same name on the same node is returned as it is. A Master Data Reminder asks for its other details
	(ETIPL code, B Location ...) so NOC Manager / Project Head can fill and check it."""
	frappe.has_permission("Complaint Information", "create", throw=True)
	site_name = re.sub(r"\s+", " ", (site_name or "")).strip()
	node = (node or "").strip()
	if not re.search(r"[A-Za-z0-9]", site_name):
		frappe.throw(_("Please give the building's name."))
	if not node or not frappe.db.exists("GIS Node", node):
		frappe.throw(_("Pick the complaint's Node first: a building belongs to a node."))
	# same building already there (any case / spacing)
	existing = frappe.db.sql(
		"select name from `tabSite` where node = %s and lower(trim(site_name)) = lower(%s) limit 1",
		(node, site_name))
	if existing:
		return existing[0][0]
	doc = frappe.get_doc({"doctype": "Site", "site_name": site_name, "node": node})
	doc.insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Master Data Reminder", "reference_doctype": "Site", "reference_name": doc.name,
		"created_from_doctype": "Complaint Information",
		"created_from_name": complaint if complaint and frappe.db.exists("Complaint Information", complaint) else None,
	}).insert(ignore_permissions=True)
	return doc.name
