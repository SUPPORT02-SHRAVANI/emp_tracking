# ---------------------------------------------------------------------------------------------
# Patch: Field Staff that are status notes, not people. Created 2027-01-02.
# User: "there is alot of junk data in field stuff please delete that", then "yes go ahead and delete the 112
# junk records". 87 of them (site and company names) were deleted on the main site by hand that day. These 25
# came from the old Excel import: the note stood in the Rider column, so a "Rider" was made of it.
#
# For each work order naming one as Rider: the note is kept as a comment (on 27 of them it is the only copy),
# then the field is emptied. Written straight to the database on purpose: saving an old work order also
# recalculates its Status, Route Map and aging, which this clean-up must not touch.
# Safe to run again: names already gone are skipped.
# ---------------------------------------------------------------------------------------------

import frappe

NOTES = (
	"B end Mail Approval required",
	"B end not live, B end pending in Mail Approval, no Nearest B end",
	"B end permission avilable on Monday",
	"B end Permission issue, Demo Connection pending",
	"B end Splitter port not avilable",
	"B-end permission issue",
	"Completed",
	"Cust not Available, Please Confirm and update",
	"Cust not avilable",
	"HOLD as Cnfirm FE",
	"Linear Path",
	"Local issue",
	"Mail Approval Required",
	"Node End Access Required",
	"Node Location required",
	"Not possible",
	"OHF Completed",
	"OLT Pending",
	"Permission issie A end",
	"Permission issue A end",
	"Permission issue B end",
	"Permission issue B end, Satyam Residency",
	"Please Confirm and update",
	"Site location not received",
	"WIP",
)
RIDER_FIELDS = ("rider_1", "rider_2", "rider_3", "rider_4")


def execute():
	fields = [f for f in RIDER_FIELDS if frappe.get_meta("FTTH Work Order").has_field(f)]
	for note in NOTES:
		# an Employee linked since then means it is a person after all
		staff = frappe.db.get_value("Field Staff", note, ["name", "employee"], as_dict=True)
		if not staff or staff.employee:
			continue
		for field in fields:
			for name in frappe.get_all("FTTH Work Order", filters={field: staff.name}, pluck="name"):
				frappe.get_doc({
					"doctype": "Comment", "comment_type": "Comment", "reference_doctype": "FTTH Work Order",
					"reference_name": name, "comment_by": "Administrator",
					"content": f"Note from the old sheet (was in the Rider field): {frappe.utils.escape_html(note)}",
				}).insert(ignore_permissions=True)
				frappe.db.set_value("FTTH Work Order", name, field, None, update_modified=False)
		try:
			# refuses by itself when something else still links to it
			frappe.delete_doc("Field Staff", staff.name, ignore_permissions=True)
		except frappe.LinkExistsError:
			frappe.db.set_value("Field Staff", staff.name, "is_active", 0)
