# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (created 2026-12-21): Status of saved FTTH work orders recalculated with the new
# logic.compute_status(), which now counts fiber work and splicing as done by the same checks as the
# Stage (fiber_work_done / splicing_done). Before, "Fiber Laid" needed a Fiber ID, so a work order with
# both reading snaps and the Route Video showed Stage "Splicer" but Status "Survey" (FTTH-41270).
# Only the status column is written, straight to the database: "modified" stays as it was, no
# notifications or stage hand-overs happen, and rows whose status is already right are not touched.

import frappe

from emp_tracking.ftth.logic import compute_status

# Every field compute_status() reads (creation and ftth_import for proof_files_required()).
FIELDS = [
	"name", "status", "issue_type", "rfs_date", "work_completed_date", "splicing_snap_a", "splicing_snap_b",
	"splicing_snaps_done", "fiber_id", "reading_a_snap", "reading_b_snap", "route_video",
	"planning_distance", "ftth_import", "creation",
]


# Date: 2026-12-21
def execute():
	if not frappe.db.exists("DocType", "FTTH Work Order"):
		return
	changed = 0
	for row in frappe.get_all("FTTH Work Order", fields=FIELDS):
		status = compute_status(row)
		if status != row.status:
			frappe.db.set_value("FTTH Work Order", row.name, "status", status, update_modified=False)
			changed += 1
	print(f"FTTH work order status recalculated: {changed} changed")
