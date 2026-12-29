# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# FTTH work orders in the EmployeeTracker mobile app (Splicer / Assistant Splicer)
#
# Created 2026-12-21 (user: "see assign to them but it is not showing on app", then chose "list +
# upload photos": the splicing team sees its work orders in the app and uploads Splicing Snap A / B).
#
# How it works
#   - A work order names its splicing team as Field Staff (Splicer 1-4, Assistant Splicer 1-4 and the
#     sheet's Assistant Splicer). The app signs in as one shared API user and passes the person's
#     Employee ID, so the Field Staff records linked to that Employee (Field Staff.employee) say which
#     work orders are theirs. Same trust model as the complaint methods (complaint_information.py
#     field_job_*): the caller must be able to read complaints, and every write re-checks the person.
#   - get_my_work_orders(): the person's work orders at "Splicing by Splicing Team".
#     2026-12-21 (later): at every open stage (user: "show all stages"), Splicing first; photos stay
#     Splicing-only (work_order_photo's stage check is unchanged).
#   - work_order_photo(): Splicing Snap A or B End from the phone (multipart, re-encoded like the
#     complaint photos). Once both are in, the work order stays at Splicing and its Area Manager is told
#     to check the photos and press "Send to Project Head" (2026-12-23; until then it was sent on at once).
#   - splicer_tokens(): the splicing team's phones, which ftth_stages.push_stage tells when a work order
#     reaches Splicing (the WhatsApp to their numbers is sent there as before).
#
# Change log
#   2026-12-23  push_to_splicers() became splicer_tokens(): ftth_stages.push_stage now pushes every
#               stage's people (user: "add notification for everyone ... area manager or fiber team or
#               project head") and adds the splicers' phones at Splicing, so nobody gets it twice.
#   2026-12-23  work_order_photo(): the second photo no longer sends the work order to the Project Head; it
#               stays at Splicing and the Area Manager is told to check and send (ftth_stages.
#               notify_splicing_photos; user: "area manager should check photos and send to project head").
#   2026-12-29  get_my_work_orders(): also the work orders whose Area Manager is the person (role "Area Manager"),
#               who may add the splicing photos too (work_order_photo); rows also carry vendor_team, ibd_team
#               (+ ibd_team_no) and manager (+ manager_no) for the app card (user: "show team vendor and manager in
#               splicer app card too"; "area manager ke field mein hoga toh aana chahiye area manager ko bhi").
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.utils import cstr

from emp_tracking.ftth.doctype.ftth_settings.ftth_settings import SPLICING_TEAM_FIELDS
from emp_tracking.ftth.logic import STAGE_CANCELLED, STAGE_CLOSED, STAGE_SPLICING, STAGES

# Every Field Staff slot of the splicing team, with how the app names it.
PEOPLE_FIELDS = {}
for _n, (_s, _r) in enumerate(SPLICING_TEAM_FIELDS, start=1):
	PEOPLE_FIELDS[_s] = f"Splicer {_n}"
	PEOPLE_FIELDS[_r] = f"Assistant Splicer {_n}"
PEOPLE_FIELDS["assistant_splicer"] = "Assistant Splicer"  # filled by the monthly sheet import

# Which work order field each end's photo goes to.
SNAP_FIELDS = {"A": "splicing_snap_a", "B": "splicing_snap_b"}

LIST_FIELDS = [
	"name", "end_location", "wo_id", "area", "gis", "stage", "area_manager", "area_manager_no",
	"latitude", "longitude", "final_b_end", "b_end_latitude", "b_end_longitude", "nearest_odf",
	"hp", "cores_required", "eff_final_distance", "fiber_id", "wo_received_date",
	"splicing_snap_a", "splicing_snap_b", *PEOPLE_FIELDS,
	"creation",  # 2026-12-21: when the work order was made in the system (user: date and time shown in the app)
	# 2026-12-29: Team (Vendor), the IBD team (Vendor) and the Manager with their numbers (user: "show team vendor
	# and manager in splicer app card too"); "team" stays the splicing team list built below
	"vendor_team", "ibd_team", "ibd_team_no", "manager", "manager_no",
]
# 2026-12-29: the work order's Area Manager (Field Staff name in area_manager) sees it in the app too (user: "area
# manager ke field mein hoga toh aana chahiye area manager ko bhi"), and may add the splicing photos as on the desk
AREA_MANAGER_FIELD = "area_manager"
AREA_MANAGER_ROLE = "Area Manager"


def _clean(value, label):
	value = cstr(value).strip()
	if not value or len(value) > 140:
		frappe.throw(_("{0} is required").format(label))
	return value


# Date: 2026-12-21
def _staff_of(employee):
	"""Field Staff names linked to the Employee (normally one)."""
	return frappe.get_all("Field Staff", filters={"employee": employee}, pluck="name")


# Date: 2026-12-21
def _check_caller(employee):
	"""The shared app user must be able to read complaints (as field_staff_api); the employee must exist."""
	frappe.has_permission("Complaint Information", "read", throw=True)
	employee = _clean(employee, _("Employee"))
	if not frappe.db.exists("Employee", employee):
		frappe.throw(_("Unknown employee {0}").format(employee[:40]))
	return employee


# Date: 2026-12-21
def _roles(row, staff):
	"""This person's slot(s) on the work order, e.g. ["Splicer 1"]; 2026-12-29: + "Area Manager"."""
	roles = [label for field, label in PEOPLE_FIELDS.items() if row.get(field) and row.get(field) in staff]
	if row.get(AREA_MANAGER_FIELD) and row.get(AREA_MANAGER_FIELD) in staff:
		roles.append(AREA_MANAGER_ROLE)
	return roles


# Date: 2026-12-21
# 2026-12-21 (later): every open stage, not only Splicing (user: "show all stages"; on newsite
# RKBG-MID-00049 is Splicer 1 on FTTH-33697, still at Survey). phase says what it means for the team:
# "now" = Splicing (photos can be added), "upcoming" = before Splicing, "done" = past Splicing.
PHASE_ORDER = {"now": 0, "upcoming": 1, "done": 2}


def _phase(stage):
	order = list(STAGES)
	if stage == STAGE_SPLICING:
		return "now"
	return "upcoming" if stage in order and order.index(stage) < order.index(STAGE_SPLICING) else "done"


@frappe.whitelist()
def get_my_work_orders(employee=None):
	"""Open work orders (not Closed / Cancelled) where the employee is on the splicing team or (2026-12-29) is
	the Area Manager: Splicing first, then upcoming, then past Splicing; newest first within each. Each row has the
	person's role, the whole team (role, name), phase (now / upcoming / done) and can_upload (only at Splicing)."""
	employee = _check_caller(employee)
	staff = _staff_of(employee)
	if not staff:
		return []
	rows = frappe.get_all(
		"FTTH Work Order",
		filters={"stage": ["not in", [STAGE_CLOSED, STAGE_CANCELLED]]},
		or_filters=[[field, "in", staff] for field in [*PEOPLE_FIELDS, AREA_MANAGER_FIELD]],  # 2026-12-29: + AM
		fields=LIST_FIELDS,
		order_by="modified desc",
		limit_page_length=200,
	)
	out = []
	for row in rows:
		team = [{"role": label, "name": row.get(field)} for field, label in PEOPLE_FIELDS.items() if row.get(field)]
		row["my_role"] = ", ".join(_roles(row, staff))
		for field in PEOPLE_FIELDS:
			row.pop(field, None)
		row["team"] = team
		row["phase"] = _phase(row.stage)
		row["can_upload"] = 1 if row.phase == "now" else 0
		out.append(row)
	# stable sort: keeps "newest first" inside each phase
	out.sort(key=lambda r: PHASE_ORDER[r["phase"]])
	return out


# Date: 2026-12-21
@frappe.whitelist(methods=["POST"])
def work_order_photo(work_order=None, employee=None, end=None):
	"""Set Splicing Snap A or B End from the mobile app. Multipart POST: work_order, employee, end (A / B)
	and the image as "file". Person and stage are checked before anything is stored; the photo is
	re-encoded (only the picture is kept, EXIF / GPS dropped) and the previous photo of that end deleted.
	2026-12-23: with both photos in, the work order stays at Splicing and its Area Manager is told to check them
	and send it to the Project Head (was: sent on at once, send_stage)."""
	from emp_tracking.emp_tracking.doctype.complaint_information.complaint_information import (
		PHOTO_MAX_BYTES,
		_reencode_photo,
	)

	end = _clean(end, _("End")).upper()
	field = SNAP_FIELDS.get(end)
	if not field:
		frappe.throw(_("Unknown end {0}: use A or B").format(end[:5]))
	employee = _check_caller(employee)
	doc = frappe.get_doc("FTTH Work Order", _clean(work_order, _("Work Order")))
	staff = set(_staff_of(employee))
	roles = _roles(doc.as_dict(), staff)
	if not roles:
		# 2026-12-29: the Area Manager passes too (_roles), as on the desk where he may add the splicing photos
		frappe.throw(_("{0} is not on the splicing team or the Area Manager of {1}").format(employee, doc.name),
			frappe.PermissionError)
	if doc.stage != STAGE_SPLICING:
		frappe.throw(_("Splicing photos can be added only at the Splicing stage (now: {0})").format(doc.stage))

	upload = frappe.request.files.get("file") if frappe.request and frappe.request.files else None
	if not upload:
		frappe.throw(_("{0} is required").format(_("Photo")))
	content = upload.stream.read(PHOTO_MAX_BYTES + 1)
	if len(content) > PHOTO_MAX_BYTES:
		frappe.throw(_("The photo is too large (more than {0} MB)").format(PHOTO_MAX_BYTES // (1024 * 1024)))
	content, extension = _reencode_photo(content, f"{doc.name} splicing {end} {frappe.generate_hash(length=10)}")

	old_files = frappe.get_all("File", pluck="name", filters={
		"attached_to_doctype": doc.doctype, "attached_to_name": doc.name, "attached_to_field": field})
	# Public like the complaint photos, so the app can show the thumbnail without a login.
	file_doc = frappe.get_doc({
		"doctype": "File",
		"file_name": f"{doc.name}-splicing-{end}.{extension}",
		"attached_to_doctype": doc.doctype,
		"attached_to_name": doc.name,
		"attached_to_field": field,
		"is_private": 0,
		"content": content,
	})
	file_doc.save(ignore_permissions=True)

	doc.set(field, file_doc.file_url)
	both = bool(doc.splicing_snap_a and doc.splicing_snap_b)
	# 2026-12-23: a plain save, also with both photos: it keeps the stage at Splicing (logic.derive keep_stage),
	# and the Area Manager checks the photos and sends it to the Project Head from the desk (user: "area manager
	# should check photos and send to project head"; was send_stage = both). ignore_permissions: the checks
	# above stand in for the person's rights (the app uses one shared API user).
	doc.save(ignore_permissions=True)
	if both:
		from emp_tracking.ftth_stages import notify_splicing_photos

		notify_splicing_photos(doc)
	for name in old_files:
		if name != file_doc.name:
			frappe.delete_doc("File", name, ignore_permissions=True)
	who = frappe.db.get_value("Employee", employee, "employee_name") or employee
	doc.add_comment("Info", _("Splicing Snap {0} End from the mobile app by {1} ({2})").format(
		end, who, ", ".join(roles)))
	# 2026-12-23: "waiting": both photos in, now with the Area Manager to check (sent stays 0 until they send)
	return {"end": end, "file_url": file_doc.file_url, "stage": doc.stage, "sent": 1 if doc.stage != STAGE_SPLICING else 0,
			"waiting": "Area Manager" if both and doc.stage == STAGE_SPLICING else None}


# Date: 2026-12-21 (2026-12-23: only the token lookup; the push is sent by ftth_stages.push_stage)
def splicer_tokens(doc):
	"""App tokens of the work order's splicing team (Field Staff -> Employee -> app token).
	2026-12-23: was push_to_splicers(), which also sent the push; the push for every stage, Splicing
	included, is now ftth_stages.push_stage, so one phone gets one push."""
	from emp_tracking.complaint_push import employee_tokens

	staff = [doc.get(f) for f in PEOPLE_FIELDS if doc.get(f)]
	if not staff:
		return []
	employees = frappe.get_all("Field Staff", filters={"name": ["in", staff], "employee": ["is", "set"]},
		pluck="employee")
	return list(employee_tokens(list(set(employees))).values())
