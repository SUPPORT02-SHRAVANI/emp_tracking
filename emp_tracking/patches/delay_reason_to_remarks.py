 # Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-15 (user's request: "Reason for Delay in Aligning the Team" becomes the same
# dropdown as RFO Type). Runs before model sync, while delay_reason is still free text: typed
# reasons that are not one of the RFO Type options (e.g. "no any noc persone avalable at this
# time") would make those complaints fail Frappe's Select check on their next save, and could be
# longer than the Select column. The user chose to keep them in the complaint's Remarks
# (closure_remarks) as "Delay reason: <text>" and clear the field. A value that already is an
# RFO Type option stays. Rows are updated directly (no save), so 'modified', the workflow and
# notifications are not touched.

import frappe

COMPLAINT = "Complaint Information"


def execute():
	if not (frappe.db.table_exists(COMPLAINT) and frappe.db.has_column(COMPLAINT, "delay_reason")):
		return
	# RFO Type's options as they are in the database now (the list the dropdown will use)
	options = set((frappe.get_meta(COMPLAINT).get_options("rfo_type") or "").split("\n")) - {""}
	# 2026-12-16: RFO Type became a master (Link): on a site where this runs after that, its records
	if frappe.get_meta(COMPLAINT).get_field("rfo_type").fieldtype == "Link":
		options = set(frappe.get_all("RFO Type", pluck="name")) if frappe.db.table_exists("RFO Type") else set()
		if not options:
			return  # no list to check against yet: leave the typed reasons as they are
	rows = frappe.db.sql(
		f"""select name, delay_reason, closure_remarks from `tab{COMPLAINT}`
		where ifnull(delay_reason, '') != ''""",
		as_dict=True,
	)
	moved = 0
	for r in rows:
		text = r.delay_reason.strip()
		if text in options:
			continue
		note = f"Delay reason: {text}"
		remarks = (r.closure_remarks or "").rstrip()
		# idempotent: a re-run does not add the same note twice
		if note not in remarks:
			remarks = f"{remarks}\n{note}" if remarks else note
		frappe.db.sql(
			f"update `tab{COMPLAINT}` set closure_remarks = %s, delay_reason = null where name = %s",
			(remarks, r.name),
		)
		moved += 1
	if moved:
		print(f"delay_reason_to_remarks: {moved} typed delay reasons moved to Remarks")
