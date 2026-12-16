# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

"""Master Data Reminder. Created 2026-12-14.

User's request: "while filling out details if someone has created new data in master of other,
keep a Reminder at top floating to fill that details too and give arrow to that doctype".
When asked, they chose: every form, and the reminder stays until the new record's details are filled.

How it works
	- register(): one row per master record created from another form. public/js/master_reminder.js
	  calls it when Frappe's "+ Create a new ..." (quick entry or full form) hands the new record
	  back to the calling form; create_locality() (new Area from the Complaint form) adds one too.
	- open_keys(): "Doctype::name" of every open reminder, so the browser only asks for details when
	  the open form actually links to one of them (no server call on most forms).
	- for_form(): the open reminders among the form's linked records, with the main fields still
	  empty and a link to the record. A reminder turns Done here, when the record has been saved
	  again after it was created and none of its main fields is empty. A deleted record closes it too.
	  "Main fields" = the record type's mandatory, list-view, standard-filter or bold fields that a
	  person can fill (not hidden / read-only, no checkboxes, numbers or tables).

Change log
	2026-12-14  Created.
"""

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, get_datetime, now_datetime, time_diff_in_seconds

# record types never worth a reminder (system records made in passing)
SKIP_DOCTYPES = {"File", "Comment", "Version", "ToDo", "Communication", "Master Data Reminder", "DocType"}

# field types that count as "a detail to fill"; numbers and checkboxes always hold a value
DETAIL_FIELDTYPES = {
	"Data", "Link", "Dynamic Link", "Select", "Date", "Datetime", "Time", "Phone", "Small Text", "Text",
	"Long Text", "Text Editor", "Attach", "Attach Image", "Geolocation", "Autocomplete",
}

# a record saved again this long after its creation was edited by someone, not just created
EDITED_AFTER_SECONDS = 30

# reminders older than this are no longer shown (they stay in the list as Open)
SHOW_DAYS = 90


class MasterDataReminder(Document):
	pass


# Date: 2026-12-14
@frappe.whitelist()
def register(reference_doctype, reference_name, created_from_doctype=None, created_from_name=None):
	"""Remember that reference_doctype / reference_name was just created from another form.
	Returns True when a reminder exists for it afterwards."""
	if not reference_doctype or not reference_name or reference_doctype in SKIP_DOCTYPES:
		return False
	meta = frappe.get_meta(reference_doctype)
	if meta.istable or meta.issingle:
		return False
	# only records the user can see; the reminder itself is written as system data
	if not frappe.db.exists(reference_doctype, reference_name) or not frappe.has_permission(
		reference_doctype, "read", reference_name
	):
		return False
	if frappe.db.exists("Master Data Reminder", {"reference_doctype": reference_doctype, "reference_name": reference_name}):
		return True
	# an unsaved form has a temporary name ("new-complaint-information-xyz"): not worth keeping
	if created_from_name and str(created_from_name).startswith("new-"):
		created_from_name = None
	frappe.get_doc({
		"doctype": "Master Data Reminder",
		"reference_doctype": reference_doctype,
		"reference_name": reference_name,
		"created_from_doctype": created_from_doctype if created_from_doctype not in SKIP_DOCTYPES else None,
		"created_from_name": created_from_name,
	}).insert(ignore_permissions=True)
	return True


# Date: 2026-12-14
@frappe.whitelist()
def open_keys():
	"""["Area::Wanwadi", ...]: every open reminder of the last SHOW_DAYS days."""
	rows = frappe.get_all(
		"Master Data Reminder",
		filters={"status": "Open", "creation": (">=", add_days(now_datetime(), -SHOW_DAYS))},
		fields=["reference_doctype", "reference_name"],
		limit=5000,
	)
	return [f"{r.reference_doctype}::{r.reference_name}" for r in rows]


# Date: 2026-12-14
# POST only: it may close reminders (a database write)
@frappe.whitelist(methods=["POST"])
def for_form(keys):
	"""Open reminders among keys (the form's linked records, "Doctype::name"), each with its label,
	the main fields still empty and its URL. Reminders whose record is complete are closed here."""
	keys = frappe.parse_json(keys) if isinstance(keys, str) else (keys or [])
	pairs = {tuple(k.split("::", 1)) for k in keys if isinstance(k, str) and "::" in k}
	if not pairs:
		return []
	reminders = frappe.get_all(
		"Master Data Reminder",
		filters={"status": "Open", "reference_name": ("in", [p[1] for p in pairs])},
		fields=["name", "reference_doctype", "reference_name", "created_from_doctype"],
	)
	out = []
	for rem in reminders:
		if (rem.reference_doctype, rem.reference_name) not in pairs:
			continue
		if not frappe.db.exists(rem.reference_doctype, rem.reference_name):
			close(rem.name)  # the new record was deleted
			continue
		if not frappe.has_permission(rem.reference_doctype, "read", rem.reference_name):
			continue
		doc = frappe.get_doc(rem.reference_doctype, rem.reference_name)
		missing = missing_fields(doc)
		edited = time_diff_in_seconds(get_datetime(doc.modified), get_datetime(doc.creation)) > EDITED_AFTER_SECONDS
		if edited and not missing:
			close(rem.name)
			continue
		meta = frappe.get_meta(rem.reference_doctype)
		title = doc.get(meta.title_field) if meta.title_field else None
		out.append({
			"doctype": rem.reference_doctype,
			"doctype_label": _(rem.reference_doctype),
			"name": rem.reference_name,
			"title": title if title and title != rem.reference_name else "",
			"missing": missing,
			"url": doc.get_url(),
			"can_write": bool(frappe.has_permission(rem.reference_doctype, "write", rem.reference_name)),
		})
	return out


def missing_fields(doc):
	"""Labels of the record's main fields that are still empty (see the module docstring)."""
	labels = []
	for df in doc.meta.fields:
		if df.fieldtype not in DETAIL_FIELDTYPES or df.hidden or df.read_only:
			continue
		if not (df.reqd or df.in_list_view or df.in_standard_filter or df.bold):
			continue
		if doc.get(df.fieldname) in (None, "", "[]"):
			labels.append(_(df.label or df.fieldname))
	return labels


def close(name):
	"""Mark one reminder Done (direct update: no permissions needed, no version history)."""
	frappe.db.set_value("Master Data Reminder", name, {"status": "Done", "completed_on": now_datetime()})
