# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# FTTH Work Order stages: same people and messages as New Project
#
# How it works
#   FTTH Tracker (ftth_tracker app) works out each work order's Stage on save
#   (ftth/logic.py compute_stage). This module adds what New Project already does:
#     - on_update (doc_events in hooks.py): when the Stage changes, a bell notification, a phone push
#       (2026-12-23, push_stage) and a WhatsApp message (WhatsApp Settings "project_stage_template")
#       go to whoever acts next:
#         Area Manager stages  -> the work order's Area Manager (Login), else role Area Manager
#         Project Head stages  -> role Project Head
#         Fiber Work           -> the Fiber Team's contact number + role Fiber Team
#         Splicing             -> the splicers' / assistant splicers' contact numbers + role Splicing Team
#         Billing              -> roles Accounts User / Accounts Manager
#         Closed / Cancelled   -> WhatsApp to the Project Heads only
#       Rows saved by an FTTH Import are skipped, so a monthly sheet does not send hundreds of
#       messages.
#     - grant_permissions() (after_migrate, via after_migrate()): lets the New Project roles open and edit FTTH Work
#       Orders and pick the teams / staff / GIS / KMZ records they link to.
#
# Change log
#   2026-10-29  Created.
#   2026-10-29  Accounts User / Accounts Manager may edit FTTH Work Orders (Billing tab).
#   2026-10-29  Stage owners exactly as New Project.get_stage_owners: AT & HOTO -> Project Head,
#               Billing -> Accounts; Closed / Cancelled -> WhatsApp to Project Head, no bell.
#   2026-10-31  New Project merged into FTTH Work Order (New Project doctype removed, see
#               patches/remove_new_project.py). Moved here from new_project.py:
#                 - users_with_role / mobiles_of_users helpers;
#                 - the Network Link (maintenance handover) made when the HOTO Date is set,
#                   stored in the custom field custom_network_link (created in after_migrate),
#                   plus create_network_link() for the form's "Create Network Link" button.
#               The form's "Send Mail to Planning" button is in public/js/ftth_work_order.js.
#   2026-10-31  Field levels per role (FIELD_LEVELS / LEVEL_WRITERS, apply_field_levels): each
#               role edits only its own part of a work order, as New Project's tabs did; all
#               parts stay readable. Project Head and FTTH Manager / FTTH User edit everything.
#   2026-12-02  Company Engineer / Area Manager (+ numbers) editable on level 1 (Project Head).
#   2026-12-02  Project Head may create / edit IBD Teams (missing vendor from Extract & Fill).
#   2026-12-02  Area Manager level: + Distance Issue, A / B End Permission Received.
#   2026-12-02  A / B End Lat, Long and KMZ Pins moved to the Area Manager level (Project Head
#               keeps editing them: it writes every level).
#   2026-12-02  A End Photo / B End Photo on the Area Manager level.
#   2026-12-02  Fiber Work notification goes to the assigned Fiber Team's Team Login when set.
#   2026-12-02  Fiber Team / Splicing Team land on the work order list after login
#               (set_work_order_home_pages; was "No permission for Page").
#   2026-12-04  Manager (Login) on level 1 (Project Head), like Area Manager (Login).
#   2026-12-04  Splicing teams 3 / 4 (Splicer + Assistant Splicer) on the Area Manager level and in
#               the Splicing WhatsApp numbers.
#   2026-12-10  Save first, then send: the bell / WhatsApp go out only once the work order is sent
#               (stage_sent, the form's "Send to ..." button). (The new work order mail is no longer
#               sent from here: the form asks after the first save, see ftth_mail.py.)
#   2026-12-10  HOTO Distance (hoto_distance) on the Project Head level with the other HOTO fields.
#   2026-12-19  KMZ Polygon in LINKED_DOCTYPES: Project Head / Area Manager / Fiber / Splicing Team read the
#               KMZ Map's shapes (Area Manager got "Insufficient Permission for KMZ Polygon").
#   2026-12-19  Handover link: Network Link's Area is now a Team Area (Area 1-6 moved to their own
#               master), so the work order's locality gives its Team Area; find_area also matches a
#               Team Area name ("Area 3").
#   2026-12-19  IBD Team renamed "OH Vendor": LINKED_DOCTYPES and the Project Head grant use the new name.
#   2026-12-19  Billing tab hidden from Project Head (user: "dont show billing data and tab to project
#               head"): every field of the tab (AT & HOTO, Network Link, Billed, Section Name, Final
#               Amount) moves to the new level 6; Project Head may not read levels 5 and 6
#               (LEVEL_READ_DENIED), so Frappe drops the empty tab. AT & HOTO are now filled by FTTH
#               Manager / FTTH User (level 6 writers), no longer by Project Head.
#   2026-12-19  Billing tab for Accounts only (user: "dont show billing tab to anyone except accounts"):
#               levels 5 and 6 (BILLING_LEVELS) are read and written only by BILLING_ROLES (System
#               Manager, Accounts User, Accounts Manager), read_denied(); FTTH Manager / FTTH User keep
#               the other levels (WORK_LEVELS). AT & HOTO are now filled by Accounts.
#   2026-12-19  The AT & HOTO stage is Accounts' ("AT & HOTO by Accounts", was "by Project Head"; user:
#               "send AT & HOTO stage to accounts"): stage_users() tells Accounts User / Manager
#               (ACCOUNTS_STAGES), no longer Project Heads.
#   2026-12-19  No WhatsApp to the person who moved the work order (user: "yes skip the whatsapp when team
#               moves it"): stage_mobiles() leaves out the sender's own login and mobile, and the Fiber
#               Team's Contact No when the sender is that team's login.
#   2026-12-21  Splicing: + a phone push to the splicing team's employees (ftth/field_app.py
#               push_to_splicers), who now see their work orders in the EmployeeTracker app.
#   2026-12-23  Testing switch (FTTH Settings test_notify; user: "for testing after sending give me email ka box"):
#               on_update tells nobody while it is on; the form asks for addresses and notify_test() sends the
#               bell / push (users) or an e-mail (other addresses) to them.
#   2026-12-23  New B End Lat, Long (new_b_end_lat_long) on the Area Manager level (2).
#   2026-12-23  Area Manager may also write level 4 (Splicing Snap A / B and the Splicing Snaps tick; user: "for
#               area manager give option to upload splicers photos"). Applied by apply_field_levels on migrate.
#   2026-12-23  Phone push for every stage (push_stage; user: "add notification for everyone like if sent
#               to area manager or fiber team or project head"): the people who get the bell also get a
#               push on the EmployeeTracker app (their login's token and their linked Employee's);
#               Splicing adds the splicers' phones (field_app.splicer_tokens, was push_to_splicers).
#   2026-12-23  notify_test also takes Employees (user: "and some emp dont have email id"): each gets the bell
#               (if they have a login), the app push (their Employee token) and WhatsApp (their mobile).
#   2026-12-23  notify_splicing_photos(): both splicing photos in from the app -> the Area Manager is told to check
#               them and send the work order to the Project Head (user: "area manager should check photos and
#               send to project head").
#   2026-12-23  stage_users(): Accounts stages list each person once (both Accounts roles gave two bells).
#   2026-12-23  LINKED_DOCTYPES + FTTH Work Status (new Work Status / Issue master): the field roles may pick it.
#   2026-12-23  on_update: a work order that has just become Closed goes into the masters (Area, Link Register,
#               Network Link, Node Site, Site, KMZ map), ftth/close_sync.py.
#   2026-12-23  make_network_link(): an Area text matching no Area record no longer stops the link; the GIS Node's
#               Team Area is used (FTTH-41496 "Salunkhe Vihar" vs the Area master's "Salunke Vihar").
#   2026-12-23  HOTO Date entered / "Create Network Link" button: the Network Link and then the other masters
#               (FTTH Master Data, Link Register, Area, Node Site, Site, KMZ map), close_sync.push_to_masters.
#   2026-12-23  FIELD_LEVELS: Payments Received table on the billing level (5), Amount Received / Pending on 6.
#   2026-12-26  LEVEL_WRITERS: every work role (Project Head, FTTH, Area Manager, Fiber / Splicing Team,
#               Operations Manager) writes all work levels 1-4; which field each role may edit is now
#               field_edit_rules.py (user's sheet NOC_and_OH_Fields.xlsx). Management joins the Billing roles.
#   2026-12-28  stage_users at Splicing: the logins of the splicers / riders put on the work order (Field
#               Staff > Employee > User ID, login_of); every Splicing Team user only when none of them has
#               a login (user: "anyone who has assigned a task should be notified").
#   2026-12-31  on_update: a Fiber Team set or changed on a sent work order already at Fiber Work gets the bell,
#               phone push and WhatsApp (team_assigned); before, only a stage change told them.
#   2026-12-31  AT & HOTO is "AT & HOTO by Senior O&M Manager": stage_users tells the Senior Operations & Maintenance
#               Manager(s) by Designation (senior_om_users), Management role as fallback; Accounts only at Billing.
#   2027-01-02  Billing tells the Senior O&M Manager too, besides Accounts (user: "billing is also handled by dasharath").
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification

WORK_ORDER = "FTTH Work Order"
NETWORK_LINK_FIELD = "custom_network_link"

# Stage name -> who acts. Stage names come from emp_tracking.ftth.logic (same wording as New Project).
AREA_MANAGER_STAGES = (
	"Survey by Area Manager",
	"Fiber Team Assignment by Area Manager",
	"Splicer Assignment by Area Manager",
)
# 2026-12-19: AT & HOTO moved to Accounts (ACCOUNTS_STAGES), user: "send AT & HOTO stage to accounts"
PROJECT_HEAD_STAGES = ("B End Approval by Project Head", "Final Details by Project Head")
FIBER_WORK = "Fiber Work by Fiber Team"
SPLICING = "Splicing by Splicing Team"
# 2026-12-31: AT & HOTO is the Senior Operations & Maintenance Manager's step (user: "accounts ka stage should go to
# Senior Operations & Maintenance Manager"; chosen: AT & HOTO only, only them told); Billing stays Accounts'.
# The people are found by Designation (Shyam Morale has the same Operations Manager role but is not senior);
# they fill AT & HOTO through the Management role (BILLING_ROLES, levels 5 and 6).
AT_HOTO = "AT & HOTO by Senior O&M Manager"
SENIOR_OM_DESIGNATION = "Senior Operations & Maintenance Manager"
SENIOR_OM_ROLE = "Management"
BILLING = "Billing by Accounts"
ACCOUNTS_STAGES = (BILLING,)
FINISHED = ("Closed", "Cancelled")
# 2026-12-23: short step name for the phone push title (push_stage)
STAGE_TITLES = {
	"Survey by Area Manager": "Survey",
	"B End Approval by Project Head": "B End Approval",
	"Fiber Team Assignment by Area Manager": "Fiber Team Assignment",
	FIBER_WORK: "Fiber Work",
	"Splicer Assignment by Area Manager": "Splicer Assignment",
	SPLICING: "Splicing",
	"Final Details by Project Head": "Final Details",
	AT_HOTO: "AT & HOTO",
	BILLING: "Billing",
}

# What each New Project role may do on FTTH Work Order.
WORK_ORDER_PERMS = {
	"Project Head": ("read", "write", "create", "report", "export", "print", "email", "share"),
	"Area Manager": ("read", "write", "report", "print", "email"),
	"Fiber Team": ("read", "write"),
	"Splicing Team": ("read", "write"),
	# 2026-10-29: Accounts fills the Billing tab, as on New Project
	"Accounts User": ("read", "write", "report", "export", "print"),
	"Accounts Manager": ("read", "write", "report", "export", "print"),
}
# Records a work order links to; the roles need to pick / open them.
# 2026-12-19: + KMZ Polygon: the KMZ Map draws the KMZ's shapes (area / DSA / cluster boundaries) with
# KMZ Routes / Points, and an Area Manager got "Insufficient Permission for KMZ Polygon" (user's report)
# 2026-12-23: + FTTH Work Status (the Work Status / Issue master)
LINKED_DOCTYPES = ("Fiber Team", "Field Staff", "OH Vendor", "GIS Node", "KMZ Route", "KMZ Point", "KMZ Polygon",
				   "FTTH Link", "FTTH Work Status")

# 2026-10-31: who may edit which part of a work order, as New Project did with its tab levels
# (1 = Project Head, 2 = Area Manager, 3 = Fiber Team, 4 = Splicing Team; 5 = Accounts added).
# Only fields people type in are listed; calculated / read-only fields and Remarks stay at level
# 0, so the server can still set them on any save. A field FTTH Tracker adds later stays at 0.
FIELD_LEVELS = {
	1: (  # Project Head: the work order, locations, final details, AT & HOTO
		"wo_message", "extract_data", "wo_number", "unique_id", "wo_received_date", "communication_mode",
		"ibd_team", "hp", "city", "evisions_link_id", "ftth_link", "gis", "area_manager_user",
		"manager_user",  # 2026-12-04: Manager (Login), like Area Manager (Login)
		# 2026-12-02: editable now (were read-only copies from the GIS Node), user's request
		"company_engineer", "company_engineer_no", "area_manager", "area_manager_no",
		"end_location", "b_end",
		"planning_distance", "final_distance", "distance_shared", "kmz_file", "kmz_done", "kmz_route",
		"mail_to_planning_date", "approval_date", "approval_snap", "approval_kmz", "approved_length",
		"required_length", "deviation_reason", "rsu", "pincode", "nearest_odf", "feeder_type",
		"work_completed_date", "ho_date", "rfs_date",
		# 2026-12-19: AT / HOTO / Billing Year moved to level 6 (Billing tab, hidden from Project Head);
		# billing_section_name (Distance & RFS tab) stays here
		"billing_section_name",
	),
	2: (  # Area Manager: site status, survey, B End issue, team and splicer assignment
		"site_status", "issue_type", "rework_required_date", "issue_detail", "next_action",
		"survey_distance", "b_end_issue", "new_b_end", "fiber_team",
		"new_b_end_lat_long",  # 2026-12-23: coordinates of the new B end (B End Issue)
		# 2026-12-02: Distance Issue (split from B End Issue) and the A / B End permission ticks
		"distance_issue", "a_end_permission", "b_end_permission",
		"a_end_photo", "b_end_photo",  # 2026-12-02: survey photo of each end (user's request)
		# 2026-12-02: the survey's coordinates and KMZ pins (were Project Head only, so an Area
		# Manager could neither see the empty fields nor fill them; user's screenshot)
		"end_lat_long", "end_point", "b_end_lat_long", "b_end_point",
		"splicer", "assistant_splicer", "rider_1", "splicer_2", "rider_2",
		"splicer_3", "rider_3", "splicer_4", "rider_4",  # 2026-12-04: teams 3 and 4
	),
	3: (  # Fiber Team: fiber details and proof photos
		"fiber_type", "fiber_id", "fiber_reading_a", "fiber_reading_b", "route_video_done",
		"fiber_id_snap", "reading_a_snap", "reading_b_snap", "route_video",
	),
	4: ("splicing_snaps_done", "splicing_snap_a", "splicing_snap_b"),  # Splicing Team
	5: (  # Accounts: PO, invoice, amount, payment
		"billing_status", "po_no", "po_date", "invoice_no", "invoice_date", "invoice_sent", "arn",
		"airtel_approver", "base_amount", "gst_amount", "payment_due_date", "payment_status", "billing_remark",
		"payments",  # 2026-12-23: Payments Received table
	),
	# 2026-12-19: the rest of the Billing tab, which Project Head may not see (LEVEL_READ_DENIED).
	# The read-only / calculated ones (Billed, Section Name, Final Amount) are here too, so the tab has
	# nothing left for Project Head; the server still sets them on save (Frappe resets fields of a
	# level the user may not write before validate runs, and validate then recalculates them).
	6: (
		"at_status", "at_paper_status", "hoto_no", "hoto_date", "hoto_signature_status", "hoto_distance",
		"billing_year", "is_billed", "billing_section_name_view", "final_amount",
		"amount_received", "amount_pending",  # 2026-12-23: worked out from the Payments Received table
	),
}
# Levels each role may edit (all roles with access may read every level). Project Head and the
# FTTH office / import roles keep editing everything, so imports and corrections still work.
ALL_LEVELS = tuple(FIELD_LEVELS)
# 2026-12-19: the Billing tab's levels (5 = billing, 6 = AT & HOTO and the rest of the tab). Only
# BILLING_ROLES read or write them (user: "dont show billing tab to anyone except accounts").
BILLING_LEVELS = (5, 6)
# 2026-12-26: + Management (sheet: Dashrath Yewale edits the billing fields)
BILLING_ROLES = ("System Manager", "Accounts User", "Accounts Manager", "Management")
WORK_LEVELS = tuple(lv for lv in ALL_LEVELS if lv not in BILLING_LEVELS)
LEVEL_WRITERS = {
	"System Manager": ALL_LEVELS,
	# 2026-12-19: not the Billing tab (levels 5 and 6)
	"Project Head": (1, 2, 3, 4),
	# 2026-12-19: no Billing tab either (Accounts only); was ALL_LEVELS
	"FTTH Manager": WORK_LEVELS,
	"FTTH User": WORK_LEVELS,
	# 2026-12-23: + level 4, the splicing photos (user: "for area manager give option to upload splicers photos")
	# 2026-12-26: Area Manager / Fiber / Splicing Team / Operations Manager write all work levels; the
	# per-field rules (field_edit_rules.py, user's sheet) lock the fields they may only view. Was (2, 4),
	# (3,), (4,); the sheet gives e.g. the Fiber Team the B End (level 1) and the Area Manager the Route Video (3).
	"Area Manager": WORK_LEVELS,
	"Fiber Team": WORK_LEVELS,
	"Splicing Team": WORK_LEVELS,
	"Operations Manager": WORK_LEVELS,
	# 2026-12-19: + level 6, so Accounts fill AT & HOTO now (only they see the Billing tab)
	"Accounts User": BILLING_LEVELS,
	"Accounts Manager": BILLING_LEVELS,
	"Management": BILLING_LEVELS,  # 2026-12-26
}
# 2026-12-19: levels a role may not even read (every other level stays readable): the Billing levels
# for every role but BILLING_ROLES (read_denied). Was {"Project Head": (5, 6)} only. A user who also
# holds a billing role still reads them (Frappe adds rights up), so ftth_work_order.js hides the
# Billing tab unless the user has one of BILLING_ROLES.
LEVEL_READ_DENIED = {"Project Head": BILLING_LEVELS}


def read_denied(role):
	"""Levels `role` may not read on a work order: the Billing levels unless it is a billing role."""
	if role in BILLING_ROLES:
		return ()
	return tuple(set(LEVEL_READ_DENIED.get(role, ())) | set(BILLING_LEVELS))


# Date: 2026-10-29
def on_update(doc, method=None):
	"""doc_events hook: when the Stage changed, tell whoever has to act next (bell + WhatsApp).

	2026-10-31: when the HOTO Date was just entered or changed, the Network Link for maintenance
	is made (as New Project did). Only on that change, so saving one of the older work orders
	that already had a HOTO Date does not create links unasked; the form button covers those.
	"""
	if doc.flags.from_ftth_import or frappe.flags.in_import or frappe.flags.in_patch:
		return
	before = doc.get_doc_before_save()
	previous = before.stage if before else None
	hoto_entered = doc.get("hoto_date") and str(doc.hoto_date) != str(before.get("hoto_date") if before else None)
	# 2026-12-23: just closed -> the masters get its data (user: "after closing the wo the data should be there in
	# link registers, KMZ map, areas, GIS node, sites, network links, and vendors"); only on the change to Closed.
	# 2026-12-23 (later): already at the handover, i.e. when the HOTO Date makes the Network Link (user: "after
	# creating link network it should also get the data into FTTH master data, then link register, KMZ file, area
	# master data, ... node site"); push_to_masters makes the link first. A save that does both runs it once.
	if doc.get("stage") == "Closed" and previous != "Closed":
		from emp_tracking.ftth.close_sync import on_closed

		on_closed(doc)
	elif hoto_entered:
		from emp_tracking.ftth.close_sync import push_to_masters

		push_to_masters(doc, "handover")
	# 2026-12-10: nobody is told while the work order is unsent (new, not yet sent). The first Send
	# tells the current stage's people even when the stage itself did not change.
	if not doc.get("stage") or not doc.get("stage_sent"):
		return
	first_send = bool(before) and not before.get("stage_sent")
	# 2026-12-31: a Fiber Team put on (or changed) while the sent work order is already at Fiber Work is told
	# too, as if it had just been sent to them (user: "notification to them too when assigned", for the
	# Amrut Rathod / Prakesh Rathod team logins); stage_users gives the new team's login
	team_assigned = (bool(before) and previous == doc.stage == FIBER_WORK and bool(doc.get("fiber_team"))
		and doc.fiber_team != before.get("fiber_team"))
	if previous == doc.stage and not first_send and not team_assigned:
		return
	# 2026-12-23: testing (FTTH Settings > "Testing: ask who to notify on Send"): the usual people are not told;
	# the form asks for the address(es) to notify and calls notify_test() instead
	if test_notify_on():
		return
	users = [u for u in stage_users(doc) if u != frappe.session.user]
	if users:
		enqueue_create_notification(
			users,
			{
				"type": "Alert",
				"document_type": doc.doctype,
				"document_name": doc.name,
				"subject": (_("{0} ({1}): Fiber Work assigned to your team ({2})").format(
					doc.name, doc.end_location or doc.wo_id or "", doc.fiber_team) if team_assigned
					else _("{0} ({1}) is now at: {2}").format(doc.name, doc.end_location or doc.wo_id or "", doc.stage)),
				"email_content": doc.issue_detail if doc.stage == "B End Approval by Project Head" else None,
				"from_user": frappe.session.user,
			},
		)
	# the template's "completed stage" slot says why when the stage itself did not move
	send_whatsapp(doc, _("Fiber Team assigned") if team_assigned and not first_send else previous)
	# 2026-12-21: the splicing team also gets a phone push; the app lists the work order for them.
	# 2026-12-23: every stage's people get the phone push too, not only the splicers (push_stage).
	push_stage(doc, users)


# Date: 2026-12-23
def test_notify_on():
	"""FTTH Settings > "Testing: ask who to notify on Send" (user: "for testing after sending give me email ka box,
	i will type ki kisko jayega toh unko notify kardo, just for testing; once done then flow ke hisaab se jana
	chahiye"). While ticked, on_update tells nobody (no bell, push or WhatsApp) and the form asks instead."""
	return bool(frappe.db.get_single_value("FTTH Settings", "test_notify"))


# Date: 2026-12-23
@frappe.whitelist()
def notify_test(work_order, emails=None, employees=None):
	"""Testing only: the bell and phone push of a sent work order go to the typed address(es) instead of the
	stage's people. An address that is a User (by login or e-mail) gets the bell and, if signed in to the app,
	the push (their login's token and their linked Employee's); any other address gets an e-mail. Allowed only
	while testing is on, and only to someone who may open the work order.

	2026-12-23: `employees` (list of Employee IDs, for staff with no e-mail; user: "and some emp dont have
	email id"). Each gets what they can receive: the bell if linked to a login, the app push if their
	Employee has a token, WhatsApp on their mobile (only while WhatsApp Settings is enabled). The answer
	says, per employee, what went out, so one reached by nothing is visible."""
	import re

	from emp_tracking.app_push import _queue, user_tokens
	from emp_tracking.complaint_push import TOKEN_FIELD, employee_tokens

	if not test_notify_on():
		frappe.throw(_("Testing notifications are off (FTTH Settings)."))
	doc = frappe.get_doc(WORK_ORDER, work_order)
	doc.check_permission("read")
	addresses = [a.strip() for a in re.split(r"[,;\s]+", emails or "") if a.strip()]
	employees = [e for e in (frappe.parse_json(employees) if isinstance(employees, str) else employees) or [] if e]
	if not addresses and not employees:
		frappe.throw(_("Type an email address or choose an employee."))
	subject = _("[Test] {0} ({1}) is now at: {2}").format(doc.name, doc.end_location or doc.wo_id or "", doc.stage)
	users, mails, unknown = [], [], []
	# 2026-12-23: the chosen employees: their login (bell + push), own app token and mobile (WhatsApp)
	whatsapp_on = bool(frappe.db.get_single_value("WhatsApp Settings", "enabled"))
	has_token = frappe.db.has_column("Employee", TOKEN_FIELD)
	extra_tokens, mobiles, reached = set(), [], []
	for emp in employees:
		row = frappe.db.get_value("Employee", emp, ["name", "employee_name", "user_id", "cell_number"]
			+ ([TOKEN_FIELD] if has_token else []), as_dict=True)
		if not row:
			frappe.throw(_("Employee {0} not found.").format(emp))
		via = []
		if row.user_id and frappe.db.get_value("User", row.user_id, "enabled"):
			users.append(row.user_id)
			via.append(_("bell"))
		token = row.get(TOKEN_FIELD) or ""
		if token.startswith("ExponentPushToken"):
			extra_tokens.add(token)
			via.append(_("app"))
		if row.cell_number:
			mobiles.append(row.cell_number)
			via.append(_("WhatsApp") if whatsapp_on else _("WhatsApp (off)"))
		reached.append({"employee": row.name, "name": row.employee_name or row.name, "via": via})
	for address in addresses:
		user = frappe.db.get_value("User", {"name": address, "enabled": 1}) or frappe.db.get_value(
			"User", {"email": address, "enabled": 1})
		if user:
			users.append(user)
		elif frappe.utils.validate_email_address(address):
			mails.append(address)
		else:
			unknown.append(address)
	if unknown:
		frappe.throw(_("Not a user or a valid email address: {0}").format(", ".join(unknown)))
	users = list(dict.fromkeys(users))  # an employee's login may also have been typed
	tokens = set(extra_tokens)
	if users:
		# from Administrator, so a tester notifying their own login still gets the bell
		enqueue_create_notification(users, {"type": "Alert", "document_type": doc.doctype, "document_name": doc.name,
			"subject": subject, "from_user": "Administrator"})
		tokens.update(user_tokens(users).values())
		tokens.update(employee_tokens(frappe.get_all("Employee", filters={"user_id": ["in", users]}, pluck="name",
			ignore_permissions=True)).values())
	if tokens:
		body = " · ".join(filter(None, [doc.end_location, doc.wo_id and f"WO {doc.wo_id}", doc.get("area"),
			_("Stage: {0}").format(doc.stage)]))
		_queue(list(tokens), _("[Test] FTTH work order sent to you: {0}").format(STAGE_TITLES.get(doc.stage, doc.stage)),
			body or doc.name, {"type": "ftth_work_order", "work_order": doc.name, "stage": doc.stage})
	if mails:
		frappe.sendmail(recipients=mails, subject=subject, reference_doctype=doc.doctype, reference_name=doc.name,
			message=_("Work order {0} was sent on and is now at: {1}.").format(doc.name, doc.stage)
			+ "<br>" + frappe.utils.get_url_to_form(doc.doctype, doc.name))
	# 2026-12-23: WhatsApp to the chosen employees' mobiles, same template as a real send (send_whatsapp);
	# send_template does nothing while WhatsApp Settings is disabled
	if mobiles and whatsapp_on:
		from emp_tracking.emp_tracking.doctype.whatsapp_settings.whatsapp_settings import send_template

		send_template(mobiles, frappe.db.get_single_value("WhatsApp Settings", "project_stage_template"),
			[doc.name, doc.end_location or doc.wo_id, _("Test"), doc.stage],
			reference_doctype=doc.doctype, reference_name=doc.name)
	names = users + mails + [r["name"] for r in reached]
	doc.add_comment("Info", _("Test notification sent to: {0}").format(", ".join(dict.fromkeys(names))))
	return {"users": users, "emails": mails, "phones": len(tokens), "employees": reached}


# Date: 2026-12-23
def push_stage(doc, users):
	"""Phone push (EmployeeTracker app) to whoever the work order was just sent to. User: "add
	notification for everyone like if sent to area manager or fiber team or project head".

	Goes to the same people as the bell (stage_users, minus the sender): each login's own app token
	(User.custom_expo_push_token, the app's manager login) and the token of the Employee linked to
	that login. At Splicing the splicing team's phones are added (field_app.splicer_tokens). One
	push per phone; queued after the save commits and never fails the save (errors go to the Error Log)."""
	try:
		from emp_tracking.app_push import _queue, user_tokens
		from emp_tracking.complaint_push import employee_tokens

		tokens = set(user_tokens(users).values())
		if users:
			employees = frappe.get_all("Employee", filters={"user_id": ["in", users]}, pluck="name",
				ignore_permissions=True)
			tokens.update(employee_tokens(employees).values())
		if doc.stage == SPLICING:
			from emp_tracking.ftth.field_app import splicer_tokens

			tokens.update(splicer_tokens(doc))
		# the sender's own phone is never told, even when it is also on a record above
		sender = frappe.session.user
		tokens -= set(user_tokens([sender]).values())
		tokens -= set(employee_tokens(frappe.get_all("Employee", filters={"user_id": sender}, pluck="name",
			ignore_permissions=True)).values())
		if not tokens:
			return
		owner = STAGE_TITLES.get(doc.stage, doc.stage)
		body = " · ".join(filter(None, [doc.end_location, doc.wo_id and f"WO {doc.wo_id}", doc.get("area"),
			_("Stage: {0}").format(doc.stage)]))
		_queue(list(tokens), _("FTTH work order sent to you: {0}").format(owner), body or doc.name,
			{"type": "ftth_work_order", "work_order": doc.name, "stage": doc.stage})
	except Exception:
		frappe.log_error(title=f"FTTH stage push {doc.name}")


# Date: 2026-12-23
def notify_splicing_photos(doc):
	"""Both splicing photos are in (from the mobile app): the work order waits at Splicing for its Area Manager
	to check them and send it to the Project Head (user: "area manager should check photos and send to project
	head"; before, the second photo sent it straight on). Tells the work order's Area Manager login (else every
	Area Manager, as stage_users does): bell + phone push. Nobody while testing is on (FTTH Settings). Never
	fails the upload: errors go to the Error Log."""
	try:
		if test_notify_on():
			return
		users = [doc.area_manager_user] if doc.get("area_manager_user") else users_with_role("Area Manager")
		if not users:
			return
		subject = _("{0} ({1}): splicing photos uploaded, check them and send to Project Head").format(
			doc.name, doc.end_location or doc.wo_id or "")
		enqueue_create_notification(users, {"type": "Alert", "document_type": doc.doctype,
			"document_name": doc.name, "subject": subject, "from_user": "Administrator"})
		from emp_tracking.app_push import _queue, user_tokens
		from emp_tracking.complaint_push import employee_tokens

		tokens = set(user_tokens(users).values())
		tokens.update(employee_tokens(frappe.get_all("Employee", filters={"user_id": ["in", users]}, pluck="name",
			ignore_permissions=True)).values())
		if tokens:
			body = " · ".join(filter(None, [doc.end_location, doc.wo_id and f"WO {doc.wo_id}", doc.get("area")]))
			_queue(list(tokens), _("Splicing photos uploaded: check and send to Project Head"), body or doc.name,
				{"type": "ftth_work_order", "work_order": doc.name, "stage": doc.stage})
	except Exception:
		frappe.log_error(title=f"FTTH splicing photos notice {doc.name}")


# Date: 2026-10-29
# The work order's splicing people (Field Staff links), teams 1-4 (2026-12-04); shared by stage_users
# (bell) and stage_mobiles (WhatsApp)
SPLICING_PEOPLE = ("splicer", "assistant_splicer", "splicer_2", "rider_1", "rider_2", "splicer_3",
	"rider_3", "splicer_4", "rider_4")


def stage_users(doc):
	"""Login users who have to act at the work order's current stage."""
	if doc.stage in AREA_MANAGER_STAGES:
		return [doc.area_manager_user] if doc.get("area_manager_user") else users_with_role("Area Manager")
	if doc.stage in PROJECT_HEAD_STAGES:
		return users_with_role("Project Head")
	if doc.stage == FIBER_WORK:
		# 2026-12-02: the assigned team's own login when it has one, else the Fiber Team users that
		# are not another team's login (those only follow their own team's work orders)
		login = frappe.db.get_value("Fiber Team", doc.fiber_team, "team_login") if doc.get("fiber_team") else None
		if login:
			return [login]
		team_logins = set(frappe.get_all("Fiber Team", filters={"team_login": ["is", "set"]}, pluck="team_login"))
		return [u for u in users_with_role("Fiber Team") if u not in team_logins]
	if doc.stage == SPLICING:
		# 2026-12-28: the people put on the work order, by their own logins; everyone with the role
		# only when none of them has one
		from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import login_of

		logins = [login_of(doc.get(f)) for f in SPLICING_PEOPLE if doc.get(f)]
		logins = list(dict.fromkeys(u for u in logins if u))
		return logins or users_with_role("Splicing Team")
	if doc.stage == AT_HOTO:  # 2026-12-31: the Senior O&M Manager (was Accounts)
		return senior_om_users()
	if doc.stage in ACCOUNTS_STAGES:  # 2026-12-31: Billing only now (AT & HOTO from 2026-12-19 to 2026-12-31)
		# 2026-12-23: once per person (a user with both roles was listed and notified twice)
		# 2027-01-02: + the Senior O&M Manager (user: "billing is also handled by dasharath"); he already edits
		# the billing fields and closes through Management. The sender is left out by the callers.
		return list(dict.fromkeys(users_with_role("Accounts User") + users_with_role("Accounts Manager")
			+ senior_om_users()))
	return []  # Closed / Cancelled: nobody has to act (Project Heads get the WhatsApp only)


# Date: 2026-12-31
def senior_om_users():
	"""Enabled logins of the Active employees whose Designation is SENIOR_OM_DESIGNATION (Dasharath Yewale on the
	main site). When none of them has a login, everyone with the Management role (the same person's role in the
	field sheet), so the work order is never sent to nobody."""
	users = frappe.get_all("Employee", filters={"designation": SENIOR_OM_DESIGNATION, "status": "Active",
		"user_id": ["is", "set"]}, pluck="user_id", ignore_permissions=True)
	users = frappe.get_all("User", filters={"name": ["in", users or [""]], "enabled": 1}, pluck="name")
	return list(dict.fromkeys(users)) or users_with_role(SENIOR_OM_ROLE)


# Date: 2026-10-29
def stage_mobiles(doc):
	"""Mobile numbers for the WhatsApp message. Fiber and splicing staff have no login, so their
	numbers come from the Fiber Team / Field Staff records the work order points to."""
	numbers = []
	sender = frappe.session.user
	if doc.stage == FIBER_WORK and doc.get("fiber_team"):
		contact, login = frappe.db.get_value("Fiber Team", doc.fiber_team, ["contact_no", "team_login"]) or (None, None)
		# 2026-12-19: the team moved it to its own step itself: no WhatsApp to its own number
		if login != sender:
			numbers.append(contact)
	if doc.stage == SPLICING:
		# 2026-12-04: + teams 3 and 4
		for field in SPLICING_PEOPLE:
			if doc.get(field):
				numbers.append(frappe.db.get_value("Field Staff", doc.get(field), "contact_no"))
	if doc.stage in AREA_MANAGER_STAGES and doc.get("area_manager_no") and not doc.get("area_manager_user"):
		numbers.append(doc.area_manager_no)
	users = users_with_role("Project Head") if doc.stage in FINISHED else stage_users(doc)
	# 2026-12-19: not the sender's own login (the bell already skips them, see on_update)
	numbers += mobiles_of_users([u for u in users if u != sender])
	# 2026-12-19: nor their own mobile when it is also on a record above (compared by the last 10 digits)
	own = {digits_tail(n) for n in mobiles_of_users([sender])} - {""}
	return [n for n in numbers if n and digits_tail(n) not in own]


# Date: 2026-12-19
def digits_tail(number):
	"""Last 10 digits of a phone number, so "+91 98765 43210" and "9876543210" compare equal."""
	return "".join(ch for ch in str(number or "") if ch.isdigit())[-10:]


# Date: 2026-10-29
def send_whatsapp(doc, completed_stage):
	"""WhatsApp the next stage's people, with New Project's stage template."""
	from emp_tracking.emp_tracking.doctype.whatsapp_settings.whatsapp_settings import send_template

	template = frappe.db.get_single_value("WhatsApp Settings", "project_stage_template")
	send_template(
		stage_mobiles(doc),
		template,
		[doc.name, doc.end_location or doc.wo_id, completed_stage or _("Work order created"), doc.stage],
		reference_doctype=doc.doctype,
		reference_name=doc.name,
	)


# Date: 2026-10-07 (moved from new_project.py on 2026-10-31)
def users_with_role(role):
	"""All enabled users who have the given role."""
	users = frappe.get_all("Has Role", filters={"role": role, "parenttype": "User"}, pluck="parent", distinct=True)
	return [user for user in users if frappe.db.get_value("User", user, "enabled")]


# Date: 2026-10-08 (moved from new_project.py on 2026-10-31)
def mobiles_of_users(users):
	"""Mobile number of each user: the User's Mobile No, else the linked Employee's Mobile."""
	numbers = []
	for user in users:
		number = frappe.db.get_value("User", user, "mobile_no") or frappe.db.get_value(
			"Employee", {"user_id": user}, "cell_number"
		)
		if number:
			numbers.append(number)
	return numbers


# Date: 2026-10-31
def make_network_link(doc):
	"""Create the Network Link (LINKID = the work order's Evisions Link ID) so complaints can be
	traced to this site after handover. Ported from New Project.make_network_link.

	An existing Network Link with that ID is linked instead of duplicated. If something the
	Network Link needs is missing, the user is told what to fill and nothing is created.
	"""
	if doc.get(NETWORK_LINK_FIELD) or doc.get("issue_type") == "Cancelled":
		return
	link_id = (doc.get("evisions_link_id") or "").strip()
	if link_id and frappe.db.exists("Network Link", link_id):
		doc.db_set(NETWORK_LINK_FIELD, link_id, update_modified=False)
		return
	# Area is plain text on the work order but a Link on Network Link: match it to an Area record
	from emp_tracking.emp_tracking.doctype.area.area import team_area_of  # 2026-12-19

	area = find_area(doc.get("area"))
	# 2026-12-23: the link only keeps the Team Area, so when the Area text matches no Area record (FTTH-41496:
	# GIS Node "Salunkhe Vihar", Area master "Salunke Vihar") the GIS Node's own Team Area is used instead
	team_area = team_area_of(area) if area else None
	if not team_area and doc.get("gis"):
		team_area = frappe.db.get_value("GIS Node", doc.gis, "team_area")
	missing = []
	if not link_id:
		missing.append(_("RKBG Link ID"))
	if not team_area:
		missing.append(_("Area (must match an Area record, or a GIS Node with a Team Area)"))
	if not doc.get("end_location"):
		missing.append(_("End Location Name"))
	if missing:
		frappe.msgprint(
			_("The Network Link for maintenance could not be created yet. Please fill: {0}").format(", ".join(missing)),
			title=_("Handover to Maintenance"),
			indicator="orange",
		)
		return

	team = doc.get("team") if doc.get("team") and frappe.db.exists("Maintenance Team", doc.team) else None
	link = frappe.get_doc({
		"doctype": "Network Link",
		"linkid": link_id,
		"network_type": "FTTH",
		"status": "Active",
		"operator": "Airtel",  # FTTH work orders are Airtel MWOs
		"customer": "Airtel" if frappe.db.exists("Customer", "Airtel") else None,
		"project": doc.name,
		"society_building": doc.end_location,
		"location": doc.end_location,
		# 2026-12-19: the link holds the team area (Team Area master), not the locality
		"area": team_area,
		"latitude": doc.get("latitude") or None,
		"longitude": doc.get("longitude") or None,
		"maintenance_responsibility": "RKBG",
		"maintenance_team": team,
		"operator_link_id": doc.get("unique_id"),
		"gis_node_id": doc.get("gis"),
	})
	# The Project Head may not have rights on Network Link; the checks above stand in for them.
	link.insert(ignore_permissions=True)
	doc.db_set(NETWORK_LINK_FIELD, link.name, update_modified=False)
	frappe.msgprint(
		_("Network Link {0} created: this site is now handed over to maintenance.").format(link.name),
		indicator="green",
		alert=True,
	)


# Date: 2026-10-31
def find_area(text):
	"""Area record for the work order's Area text: exact name first, then a name containing it.
	2026-12-19: a Team Area name ("Area 3") is returned as it is too."""
	text = (text or "").strip()
	if not text:
		return None
	if frappe.db.exists("Area", text) or frappe.db.exists("Team Area", text):
		return text
	return frappe.db.get_value("Area", {"area_name": ["like", f"%{text}%"]}, "name")


# Date: 2026-10-31
@frappe.whitelist(methods=["POST"])
def create_network_link(work_order):
	"""Form button "Create Network Link": for work orders whose HOTO Date was entered before this
	feature, or whose first attempt was missing data."""
	doc = frappe.get_doc(WORK_ORDER, work_order)
	doc.check_permission("write")
	if not doc.hoto_date:
		frappe.throw(_("Fill the HOTO Date first."))
	# 2026-12-23: the Network Link, then the other masters (FTTH Master Data, Link Register, Area, Node Site,
	# Site, KMZ map), as when the HOTO Date is entered
	from emp_tracking.ftth.close_sync import push_to_masters

	push_to_masters(doc, "handover")
	return doc.get(NETWORK_LINK_FIELD)


# Date: 2026-10-31
def make_custom_fields():
	"""after_migrate: the Network Link field on FTTH Work Order (Billing tab, after HOTO).
	A Custom Field because FTTH Tracker can be installed without this app's Network Link."""
	if not frappe.db.exists("DocType", WORK_ORDER):
		return
	create_custom_fields({WORK_ORDER: [{
		"fieldname": NETWORK_LINK_FIELD, "label": "Network Link (Maintenance)", "fieldtype": "Link",
		"options": "Network Link", "insert_after": "hoto_signature_status", "read_only": 1, "no_copy": 1,
		# 2026-12-19: Billing tab level, hidden from Project Head (FIELD_LEVELS 6)
		"permlevel": 6,
		"description": "Made when the HOTO Date is entered; complaints are traced to this link.",
	}]}, update=True)


# Date: 2026-10-29
def grant_permissions():
	"""after_migrate: give the New Project roles their rights on FTTH Work Order (WORK_ORDER_PERMS)
	and select / read on the records it links to. Skipped when FTTH Tracker is not installed.
	Same approach as workforce_dashboard.setup.grant_oh_link_permissions: the standard rows are
	copied to Custom DocPerm first, so FTTH Manager / FTTH User keep their rights."""
	if not frappe.db.exists("DocType", WORK_ORDER):
		return
	for role, ptypes in WORK_ORDER_PERMS.items():
		_grant(WORK_ORDER, role, ptypes)
	for doctype in LINKED_DOCTYPES:
		for role in ("Project Head", "Area Manager", "Fiber Team", "Splicing Team"):
			_grant(doctype, role, ("select", "read"))
	# 2026-12-02: Project Head may add a vendor missing from the master straight from the work
	# order's Extract & Fill ("create it?" prompt, user's request)
	_grant("OH Vendor", "Project Head", ("select", "read", "create", "write"))


# Date: 2026-10-29
def _grant(doctype, role, ptypes):
	"""Add a level-0 permission row for the role (if missing) and tick the given rights."""
	from frappe.permissions import setup_custom_perms, update_permission_property

	if not frappe.db.exists("DocType", doctype) or not frappe.db.exists("Role", role):
		return
	if not frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0}):
		setup_custom_perms(doctype)
		frappe.get_doc({"doctype": "Custom DocPerm", "parent": doctype, "parenttype": "DocType",
			"parentfield": "permissions", "role": role, "permlevel": 0}).insert(ignore_permissions=True)
	for ptype in ptypes:
		update_permission_property(doctype, role, 0, ptype, 1, validate=False)


# Date: 2026-10-31
def apply_field_levels():
	"""after_migrate: put each editable field on its role's permission level (FIELD_LEVELS) with
	Property Setters, then give every role that can open work orders read on all levels and write
	on its own (LEVEL_WRITERS). Re-applied on every migrate, so an FTTH Tracker update that
	rewrites the doctype JSON does not undo it. Runs after grant_permissions(), which made the
	level-0 rows."""
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter
	from frappe.permissions import update_permission_property

	if not frappe.db.exists("DocType", WORK_ORDER):
		return
	existing = set(frappe.get_all("DocField", filters={"parent": WORK_ORDER}, pluck="fieldname"))
	for level, fieldnames in FIELD_LEVELS.items():
		for fieldname in fieldnames:
			if fieldname in existing:
				make_property_setter(WORK_ORDER, fieldname, "permlevel", level, "Int", validate_fields_for_doctype=False)

	# Everyone who can read work orders at level 0 (also roles added later by hand) reads every level
	readers = set(frappe.get_all("Custom DocPerm", filters={"parent": WORK_ORDER, "permlevel": 0, "read": 1}, pluck="role"))
	for role in readers | set(LEVEL_WRITERS):
		if not frappe.db.exists("Role", role):
			continue
		for level in ALL_LEVELS:
			if not frappe.db.exists("Custom DocPerm", {"parent": WORK_ORDER, "role": role, "permlevel": level}):
				frappe.get_doc({"doctype": "Custom DocPerm", "parent": WORK_ORDER, "parenttype": "DocType",
					"parentfield": "permissions", "role": role, "permlevel": level}).insert(ignore_permissions=True)
			# 2026-12-19: except the levels the role may not see (LEVEL_READ_DENIED)
			can_read = 0 if level in read_denied(role) else 1
			update_permission_property(WORK_ORDER, role, level, "read", can_read, validate=False)
			# Explicit 0 too, so taking a level away in LEVEL_WRITERS takes effect on the next migrate
			can_write = 1 if level in LEVEL_WRITERS.get(role, ()) else 0
			update_permission_property(WORK_ORDER, role, level, "write", can_write, validate=False)
	frappe.clear_cache(doctype=WORK_ORDER)


# Date: 2026-12-02
# Home page after login for the roles that only work on work orders. Without one, Frappe opened the
# app's first menu page (Workforce Dashboards), which they may not open: "No permission for Page"
# (user's report for fiberteam@demo.local). Only set when the role has no home page of its own.
WORK_ORDER_HOME = "desk/ftth-work-order"
WORK_ORDER_HOME_ROLES = ("Fiber Team", "Splicing Team")


def set_work_order_home_pages():
	for role in WORK_ORDER_HOME_ROLES:
		if frappe.db.exists("Role", role) and not frappe.db.get_value("Role", role, "home_page"):
			frappe.db.set_value("Role", role, "home_page", WORK_ORDER_HOME)
	frappe.cache.delete_key("home_page")


# Date: 2026-10-29
def after_migrate():
	"""hooks.py after_migrate: grant_permissions(), never failing the deploy (errors go to the Error Log).
	2026-10-31: also make_custom_fields() (Network Link field) and apply_field_levels().
	2026-12-02: also set_work_order_home_pages()."""
	try:
		make_custom_fields()
		grant_permissions()
		apply_field_levels()
		set_work_order_home_pages()
	except Exception:
		frappe.log_error(title="emp_tracking: FTTH Work Order permissions after migrate failed")
