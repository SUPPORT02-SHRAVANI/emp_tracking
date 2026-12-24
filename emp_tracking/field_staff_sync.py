# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# Field Staff from Employees by Designation. Created: 2026-12-19.
#
# User: "it should take employee only whose designation is splicer" (the work order's Splicer 1-4
# drop-down listed every Field Staff typed Splicer or Assistant Splicer); asked, the user chose
# "Employees with Designation Splicer" (and Assistant Splicer 1-4 likewise).
#
# The work order's Splicer / Assistant Splicer fields link to Field Staff, so every active Employee
# whose Designation is in DESIGNATION_ROLE gets a Field Staff record, linked to the Employee:
#   1. the Field Staff already linked to the Employee, else
#   2. an unlinked Field Staff with the same name (case ignored), which gets linked, else
#   3. a new Field Staff (named after the Employee; "<name> (<Employee ID>)" if that name is taken).
# Its Role (staff_type) follows the designation and it is Active while the Employee is Active.
# An Employee who leaves (Status not Active) has their synced Field Staff set inactive.
#
# Runs on every Employee save (hooks.py doc_events, on_update) and once for all Employees (patch
# field_staff_from_employees). splicer_query() gives the work order's drop-downs: Field Staff whose
# linked Employee has the wanted designation.
#
# Change history:
#   2026-12-19  Drop-down shows the Employee ID (RKBG-MID-...) instead of the Field Staff STF series,
#               and searches by Employee ID / full name (user: "it is actual employee code").
# ---------------------------------------------------------------------------------------------

import frappe
from frappe.utils import cstr

# Employee Designation -> Field Staff Role. The work order uses these per field (FIELD_DESIGNATIONS).
DESIGNATION_ROLE = {
	"Splicer": "Splicer",
	"Assistant to the Splicer": "Assistant Splicer",
	"Assistant Splicer": "Assistant Splicer",
}
SPLICER_DESIGNATIONS = ("Splicer",)
ASSISTANT_DESIGNATIONS = ("Assistant to the Splicer", "Assistant Splicer")


# Date: 2026-12-19
def sync_employee(emp):
	"""Create / link / update the Field Staff of one Employee (doc or dict with name, employee_name,
	designation, status, cell_number). Returns the Field Staff name, or None when not synced."""
	role = DESIGNATION_ROLE.get(cstr(emp.get("designation")).strip())
	linked = frappe.db.get_value("Field Staff", {"employee": emp.get("name")}, ["name", "is_active"], as_dict=True)
	active = 1 if emp.get("status") == "Active" else 0
	if not role:
		return None  # not a splicer designation: left as it is (other Field Staff are kept by hand)
	if not active:
		# left / inactive Employee: their Field Staff stops showing in the drop-downs
		if linked and linked.is_active:
			frappe.db.set_value("Field Staff", linked.name, "is_active", 0)
		return linked.name if linked else None

	name = linked.name if linked else _unlinked_by_name(emp.get("employee_name"))
	if name:
		doc = frappe.get_doc("Field Staff", name)
		want = {"employee": emp.get("name"), "staff_type": role, "is_active": 1}
		if not doc.contact_no and emp.get("cell_number"):
			want["contact_no"] = emp.get("cell_number")
		# saved only when something differs, so an Employee save does not touch an up-to-date record
		if any(cstr(doc.get(k)) != cstr(v) for k, v in want.items()):
			doc.update(want)
			doc.save(ignore_permissions=True)
		return doc.name

	staff_name = cstr(emp.get("employee_name")).strip() or emp.get("name")
	if frappe.db.exists("Field Staff", staff_name):
		staff_name = f"{staff_name} ({emp.get('name')})"  # that name belongs to someone else
	doc = frappe.get_doc({
		"doctype": "Field Staff", "employee": emp.get("name"), "staff_name": staff_name,
		"staff_type": role, "is_active": 1, "contact_no": emp.get("cell_number"),
	})
	doc.insert(ignore_permissions=True)
	return doc.name


def _unlinked_by_name(employee_name):
	"""An unlinked Field Staff called exactly like the Employee (case and spaces ignored)."""
	key = " ".join(cstr(employee_name).split()).lower()
	if not key:
		return None
	for row in frappe.get_all("Field Staff", filters={"employee": ["is", "not set"]}, fields=["name", "staff_name"]):
		if " ".join(cstr(row.staff_name or row.name).split()).lower() == key:
			return row.name
	return None


# Date: 2026-12-19
def on_employee_update(doc, method=None):
	"""hooks.py doc_events Employee on_update. A sync problem never stops the Employee save."""
	try:
		sync_employee(doc)
	except Exception:
		frappe.log_error(title=f"emp_tracking: Field Staff sync failed for {doc.name}")


# Date: 2026-12-19
def sync_all():
	"""Every Employee with a splicer designation (patch, or by hand:
	bench --site <site> execute emp_tracking.field_staff_sync.sync_all). Returns counts."""
	done = {"synced": 0, "failed": 0}
	for emp in frappe.get_all("Employee", filters={"designation": ["in", list(DESIGNATION_ROLE)]},
			fields=["name", "employee_name", "designation", "status", "cell_number"]):
		try:
			if sync_employee(emp):
				done["synced"] += 1
		except Exception:
			done["failed"] += 1
			frappe.log_error(title=f"emp_tracking: Field Staff sync failed for {emp.name}")
	return done


# Date: 2026-12-19
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def splicer_query(doctype, txt, searchfield, start, page_len, filters):
	"""Link drop-down for the work order's Splicer / Assistant Splicer fields: active Field Staff whose
	linked Employee has one of filters["designations"] (and is Active). Shows the Employee ID (e.g.
	RKBG-MID-00049) under the name, and the ID can be typed to search."""
	designations = (filters or {}).get("designations") or list(SPLICER_DESIGNATIONS)
	if isinstance(designations, str):
		designations = frappe.parse_json(designations)
	# Database: Field Staff joined to its Employee; parameters only, no text pasted into the SQL
	return frappe.db.sql(
		"""select fs.name, e.name
		from `tabField Staff` fs
		join `tabEmployee` e on e.name = fs.employee
		where fs.is_active = 1 and e.status = 'Active' and e.designation in %(designations)s
			and (fs.name like %(txt)s or fs.staff_name like %(txt)s or e.name like %(txt)s
				or e.employee_name like %(txt)s)
		order by fs.staff_name
		limit %(start)s, %(page_len)s""",
		{"designations": tuple(designations), "txt": f"%{txt}%", "start": int(start), "page_len": int(page_len)},
	)
