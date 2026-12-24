# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# Old KMZ files of an FTTH Work Order are kept. Created: 2026-12-23.
#
# User, on re-uploading the KMZ File: "keep old in history tab". In Frappe 16 the Attach field's
# "Clear" (and the sidebar's remove) calls frappe.desk.form.utils.remove_attach, which deletes the File
# and its file on disk before any app hook could save it. That call is overridden here
# (hooks.override_whitelisted_methods):
#   - the work order's current KMZ File (File attached to FTTH Work Order, field kmz_file) is not
#     deleted: it is re-marked as an old version (attached_to_field = OLD_FIELD) and stays attached,
#     with a comment on the work order; the form then empties the field and saves as usual, and the
#     new file is attached the normal way;
#   - every other attachment is deleted by Frappe's own remove_attach, exactly as before.
# kmz_files() lists the current and old KMZ files for the History tab (newest first).
# A deleted work order still takes all its files with it (Frappe's delete_doc, not this call).
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _

DOCTYPE = "FTTH Work Order"
KMZ_FIELD = "kmz_file"
OLD_FIELD = "kmz_file_old"  # attached_to_field of a kept old version (not a real field)


# Date: 2026-12-23
@frappe.whitelist(methods=["DELETE", "POST"])
def remove_attach():
	"""Same call as frappe.desk.form.utils.remove_attach (form_dict: fid, dt, dn). A work order's KMZ File is
	kept as an old version instead of being deleted; anything else goes to Frappe's own function."""
	from frappe.desk.form.utils import remove_attach as frappe_remove_attach

	fid = frappe.form_dict.get("fid")
	row = frappe.db.get_value("File", fid, ["attached_to_doctype", "attached_to_name", "attached_to_field",
		"file_name"], as_dict=True) if fid else None
	if not row or row.attached_to_doctype != DOCTYPE or row.attached_to_field != KMZ_FIELD:
		return frappe_remove_attach()
	# the same right Frappe asks for to delete an attachment: write on the work order
	frappe.get_doc(DOCTYPE, row.attached_to_name).check_permission("write")
	frappe.db.set_value("File", fid, "attached_to_field", OLD_FIELD)
	frappe.get_doc(DOCTYPE, row.attached_to_name).add_comment(
		"Info", _("Old KMZ File kept (History tab): {0}").format(row.file_name or fid))


# Date: 2026-12-23
@frappe.whitelist()
def kmz_files(work_order):
	"""Current and old KMZ files of a work order, newest first: name, file name, url, uploaded on / by,
	current (the one in the KMZ File field now)."""
	doc = frappe.get_doc(DOCTYPE, work_order)
	doc.check_permission("read")
	rows = frappe.get_all("File", filters={"attached_to_doctype": DOCTYPE, "attached_to_name": work_order,
		"attached_to_field": ["in", [KMZ_FIELD, OLD_FIELD]]},
		fields=["name", "file_name", "file_url", "attached_to_field", "creation", "owner"], order_by="creation desc")
	for r in rows:
		# a re-upload of the same file gets the same url, so the kept old copy is never "current"
		r.current = 1 if doc.kmz_file and r.attached_to_field == KMZ_FIELD and r.file_url == doc.kmz_file else 0
		r.owner_name = frappe.utils.get_fullname(r.owner)
	return rows
