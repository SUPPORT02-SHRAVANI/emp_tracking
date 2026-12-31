# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# FTTH Work Order controller: cleans the WO number, connects the Link Register and KMZ data,
# and fills the automatic fields (status, stage, warnings, route map) from logic.py.
# Stage notifications to the next person are sent by emp_tracking (hooks.py doc_events).
#
# Change log
#   2026-10-29  set_area_manager_user(): Area Manager (Login) filled from the Area Manager name.
#   2026-10-29  set_billing_values(): Billing tab filled from the Link Register's HOTO rows (only
#               empty fields), and Final Amount = Base + GST.
#   2026-12-02  Site aging: Financial / Final Closure Date and the two agings come from
#               logic.derive(); update_site_aging() refreshes the agings daily (hooks.py).
#   2026-12-02  Area Manager editable: changing it looks up Area Manager (Login) again.
#   2026-12-02  B End Lat, Long from the master when empty, ignoring the ODF words of the B Point
#               (b_end_location / find_b_end_location).
#   2026-12-04  Logins node-wise (user: "area manager assigned node wise, add manager also"): Area
#               Manager (Login) and the new Manager (Login) come from the GIS Node's person via
#               Field Staff > Employee > User (login_of), else a user with that full name.
#   2026-12-04  Section Name shown on the Billing tab too: virtual read-only billing_section_name_view
#               (user: "keep section name in billing tab also").
#   2026-12-04  B End Location from Nearest ODF / JC (set_b_end_from_odf, logic.b_end_from_odf);
#               b_end_choices() for its dropdown. A Fiber Team cannot be given while A End
#               Permission is not Yes (check_a_end_permission). Road route B end -> A end from
#               OpenRouteService (update_road_route), drawn on the Route Map instead of a straight line.
#   2026-12-04  Splicing teams 1-4 (Splicer + Assistant Splicer, was "Rider"); onload() passes FTTH
#               Settings' team count to the form; validate_people() checks teams 3 / 4 too.
#   2026-12-10  Save first, then send (user: "before sending any data or stage forward ... first give
#               save button and then sent to whoever"): a plain Save keeps the saved Stage when the
#               new one would go to someone else (logic.needs_send); send_to_next_stage() (the form's
#               "Send to ..." button) moves it on. A new work order is saved unsent (stage_sent = 0):
#               no notification / new work order mail until it is sent (ftth_stages.on_update).
#   2026-12-10  Area Manager node-wise (user: "is area manager assigned node wise in OH project" -> "do
#               both"): a new work order, or one whose GIS changed, takes its GIS Node's Area Manager
#               and number whenever the node has one (set_area_manager_from_node; was only when empty,
#               so imported sheet names such as "Shyam Morale" stayed). A name typed by hand in the same
#               save is kept. Patch wo_area_manager_from_node refreshed the open work orders.
#   2026-12-10  A End Permission "No" stops the work order (user: "if said No permission for A end then
#               stop further process"): check_a_end_permission() refuses every later-stage field
#               (PROGRESS_FIELDS, was only Fiber Team) while blocked; send_to_next_stage() refuses to send.
#   2026-12-10  Road route from OpenStreetMap: road_route() uses the public OSRM routing servers (no key)
#               by default, OpenRouteService only when chosen in OH Settings with a key (user: "to show
#               route roadwise can we use openstreetmap api" -> "build OSRM").
#   2026-12-10  KMZ route drawn on the form's map (user: "give option to map point on map and already have
#               start and end point on it"): save_drawn_route() stores the A end -> checkpoints -> B end
#               line as this work order's KMZ Route; drawn_route() gives it back for editing.
#   2026-12-10  nearby_kmz_points(): KMZ Points around the two ends with their KMZ Map pin type, for the
#               drawing map's Index (trees, enclosers, poles ...).
#   2026-12-10  Checkpoints snapped to a KMZ Point stay linked to it: saved in the route's "checkpoints"
#               property, placed at the point's current position when reopened (drawn_route,
#               kmz_point_info), listed in the new Route Via field (route_via_text).
#   2026-12-10  approve_kmz(): Project Head's "Approve KMZ" (from Final Details on) sets KMZ Approved Date /
#               By, KMZ Done and the Work Completed Date (user: "when Project Head will approve KMZ that
#               date will be counted as work order completion date"). save_drawn_route saves with
#               ignore_permissions after the write check, so the KMZ Route link is kept for any editor.
#   2026-12-10  Section Name = "<A end> to <B end>" (set_section_name, section_name_of): A end new, B end
#               existing; filled when empty and kept in step while automatic. HOTO Distance field (Billing).
#   2026-12-14  A End Permission "No" stops entry there (user: "if A end permission is no no moving
#               further we will stop entry there itself"): check_stopped_entry() refuses a change to any
#               field after it (stopped_locked_fields) except STOPPED_OPEN_FIELDS; the form locks them.
#   2026-12-14  add_checkpoint_kmz_point(): a route checkpoint inserted as a new ODF / Encloser KMZ Point
#               (user: "checkpoint 2 odf ya encloser hoga toh vo insert ka bhi option de do").
#   2026-12-19  Issue At / Issue Reason (Sites Dashboard drill-down): validate_issue_reason() refuses a
#               reason that is not one of its Issue At's (logic.ISSUE_REASONS); both stay open on a
#               stopped work order (STOPPED_OPEN_FIELDS).
#   2026-12-19  send_to_next_stage() returns {stage, sent, to} (to = names of the people told, as
#               ftth_stages.stage_users), so the form can confirm "Sent to <names>" (user's request).
#   2026-12-19  KMZ_APPROVAL_STAGES: the AT & HOTO stage is "AT & HOTO by Accounts" now.
#   2026-12-19  validate_distance_issue(): Distance Issue ticked needs a Survey Distance (user: "if Distance
#               Issue ticked then give Area manager Distance option"); the field sits under the tick now.
#   2026-12-19  validate_fiber_team_after_survey(): a Fiber Team needs the Survey Distance first (user: "make
#               survey distance required before choosing fiber team").
#   2026-12-19  send_to_next_stage(): "to" leaves out the sender (same people ftth_stages.on_update tells).
#   2026-12-21  Splicer assignment is sent on Save (user: "make splicer assignment send automatically on
#               save"): a work order saved at Splicer Assignment that is ready for Splicing moves on and is
#               marked sent, as with the "Send to Splicing Team" button (auto_send_splicer).
#   2026-12-21  Route Video sends it back on Save (user: "once they will upload the video, send it back to
#               area manager"): at Fiber Work, with the Route Video in and the fiber work complete, the work
#               order goes to Splicer Assignment (Area Manager), or to Splicing if a Splicer is already chosen
#               (auto_send_splicer).
#   2026-12-21  ... also from Fiber Team Assignment (team chosen, never sent): the Route Video then sends it to
#               the Area Manager too (user, as Fiber Team on FTTH-41492: "why not able to upload video?").
#   2026-12-22  download_kmz() (user: "give option to download kmz"): the Route Map (A end, B end, planned /
#               road route and the KMZ route) as a .kmz file for Google Earth; anyone who may read the
#               work order can download it.
#   2026-12-23  Testing switch (FTTH Settings test_notify): onload passes it to the form; no "Sent" message on an
#               automatic send while it is on (the form asks who to notify, ftth_stages.notify_test).
#   2026-12-23  validate_new_b_end_lat_long(): with B End Issue ticked the New B End Lat, Long is required on the
#               server too (user: "if new B end location then ask for new B end lat long too").
#   2026-12-23  Fiber Team assignment is sent on Save too (auto_send_splicer; user: "yes send fiber team
#               automatically on save"): choosing the Fiber Team moves the work order to Fiber Work and
#               tells the team, with a "Sent" message, as the splicer step does.
#   2026-12-23  clear_issue_type_on_clear_site(): Work Status / Issue is hidden for a Clear Site and emptied when
#               the Site Status is set to Clear Site (user: "if clear site then no need of work issue field").
#   2026-12-23  set_payment_totals(): Payments Received table -> Amount Received / Amount Pending and the
#               Payment Status (user: "we should get history of this too like how much paid how much remaining").
#   2026-12-23  set_billing_year(): Billing Year filled by default, the financial year of the HOTO Date, else the
#               current one once with Accounts (user: "should come default"); a typed year is kept.
#   2026-12-23  set_kmz_done_from_file(): KMZ Done ticked once a KMZ File is attached, unticked when that file is
#               removed (user: "after uploading the KMZ file, the KMZ done field should get ticked automatically").
#   2026-12-23  send_to_next_stage(): from Splicing only the Area Manager (or Project Head / office) sends it on,
#               after checking the splicing photos (user: "area manager should check photos and send to project
#               head"); the app's second photo no longer sends it (field_app.work_order_photo).
#   2026-12-24  team_area_login(): Area Manager (Login) falls back to the login set on the GIS Node's Team Area when
#               the Area Manager (the Team Area's field manager) has no login of their own (user: "fix the Area
#               Manager login for S9X"; Akash Pardeshi's employee has no User ID, so Send went to every Area Manager).
#   2026-12-24  check_splicing_photo_stage(): a Splicing Team desk login changes the splicing photos only at the
#               Splicing stage, like the mobile app (user: "fix all three"; a splicer saved a photo at Survey).
#   2026-12-29  set_vendor_team(): new field Team (Vendor), the Fiber Team(s) whose Team Area is the GIS Node's
#               Team Area (user: "add one more field named team in wo where vendor mapped to that area vendor
#               name should come"; chosen: the Fiber Team's Team Area). refresh_vendor_team() re-fills saved work
#               orders when a Fiber Team's Team Area changes (fiber_team.py) and in a patch.
#   2026-12-29  nearby_kmz_points(): no Building points (the "Everything else" pin type) on the Draw Route map
#               (user: "no need of building to be shown on kmz map"; chosen: the work order's map only).
#   2026-12-29  set_manager_no(): new field Manager Number, the Manager's Field Staff Contact No, else that Field
#               Staff's Employee's mobile (user: "manager name and number should be visible in details tab of area
#               manager"). Vendor Number (ibd_team_no) is fetched from the OH Vendor by the doctype itself.
#   2026-12-30  vendor_team_for_gis(): the form fills Team (Vendor) as soon as the GIS is picked (it was set only
#               on save, and read-only empty fields are hidden, so the user saw no Team field; screenshot).
#   2026-12-30  Team (Vendor) is a Fiber Team link: one team mapped to the area fills it (locked); otherwise the user
#               picks from the list and the pick is kept (user: "if not picked automatically then at least give list
#               of vendors"). mapped_teams(); set_vendor_team / refresh_vendor_team keep picks.
#   2026-12-30  Team (Vendor) links to OH Vendor, not Fiber Team (user: "here vendor ke naam not fiber team"; chose
#               OH Vendor). mapped_teams() reads the active OH Vendors whose new Team Area is the GIS Node's.
#   2026-12-30  KMZ Done is read only on the form (user: "make kmz done read only"): only the KMZ File
#               (set_kmz_done_from_file) and Approve KMZ set it. Ticks given by hand earlier stay.
#   2026-12-30  Team (Vendor) from FTTH Master Data first (user: "B end in master data is mapped to vendors"; chose
#               "From Master Data by node"): master_vendors() reads the Master Data rows whose Survey B End is the
#               GIS node or the work order's B End, their "Team" column = vendor. One vendor fills an empty field
#               (changeable); several: pick one of them. None: the Team Area mapping as before (vendor_candidates).
#   2026-12-31  refill_logins(): empty Manager (Login) / Area Manager (Login) filled on saved work orders (user:
#               "this should be auto filled"); run by the patch fill_manager_logins, when an Employee gets a User
#               ID (refill_logins_for_employee, hooks.py) and when a Field Staff is linked to an Employee.
#   2026-12-31  logins_for(): the same logins for the form before saving (user: "still not coming").
#   2026-12-31  send_to_next_stage(): the day the Area Manager sends it from Splicing to the Project Head (photos
#               checked) becomes the Work Completed Date (user: "when the splicer images are uploaded, and then the
#               area manager approves it and send to project head, then that date should be automatically filled
#               in work completed date"). approve_kmz() now keeps a Work Completed Date already set.
#   2026-12-31  KMZ_APPROVAL_STAGES: the AT & HOTO stage is "AT & HOTO by Senior O&M Manager" now.
#   2026-12-31  set_final_distance_from_fiber(): Final Distance = Fiber Used (|Reading A - Reading B|, the Fiber Team's
#               distance) when empty or still the automatic value (Pramod: "final distance fiber team ch distance aal
#               pahije"); Distance Shared to Airtel stays typed by the office.

import io
import json
import math
import re
import zipfile
from xml.sax.saxutils import escape

import frappe
import requests
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, cstr, flt, getdate

from emp_tracking.ftth.doctype.ftth_settings.ftth_settings import SPLICING_TEAM_FIELDS, splicing_team_count
from emp_tracking.ftth.linking import Matcher
from emp_tracking.ftth.logic import (
	ISSUE_REASONS,
	STAGE_FIBER_TEAM,
	STAGE_FIBER_WORK,
	STAGE_SPLICER,
	STAGE_AT_HOTO,
	STAGE_BILLING,
	STAGE_CLOSED,
	STAGE_SPLICING,
	STAGE_FINAL,
	a_end_blocked,
	b_end_building,
	b_end_from_odf,
	b_end_pin_names,
	derive,
	final_amount,
	financial_year,
	payment_totals,
	haversine_m,
	hoto_values,
	issue_reason_allowed,
	line_from_geojson,
	parse_lat_long,
	parse_wo_number,
	route_map_geojson,
)

MAX_KMZ_MATCH_DISTANCE_M = 500
# 2026-12-10: data of the stages after Survey; refused while A End Permission blocks the work order
PROGRESS_FIELDS = ["fiber_team", "fiber_id", "route_video", "splicer", "splicer_2", "splicer_3", "splicer_4",
				   "splicing_snap_a", "splicing_snap_b", "ho_date", "rfs_date", "work_completed_date", "hoto_date"]

# 2026-12-14: A End Permission "No" stops entry at that field (user: "if A end permission is no no moving
# further we will stop entry there itself"): every field after it is locked, except these, which stay
# open to change the answer, keep the refusal's photo and record why / cancel (same list in the form JS,
# STOPPED_OPEN_FIELDS).
# 2026-12-19: + issue_at / issue_reason (where and why an Issue Site is stuck)
STOPPED_OPEN_FIELDS = {"a_end_permission", "a_end_photo", "site_status", "issue_type", "issue_at", "issue_reason",
					   "rework_required_date", "issue_detail", "next_action"}
# 2026-12-23: Work Status values kept when the Site Status becomes Clear Site (clear_issue_type_on_clear_site;
# same list in the form JS, KEEP_ON_CLEAR_SITE): outcomes that set the Status, not issues
KEEP_ON_CLEAR_SITE = {"Completed", "Cancelled"}
# 2026-12-23: who may send a work order on from Splicing (after checking the splicing photos), in
# send_to_next_stage; same list in the form JS (SPLICING_CHECK_ROLES)
SPLICING_CHECK_ROLES = {"Area Manager", "Project Head", "FTTH Manager", "FTTH User", "System Manager"}
# field types that hold no value of their own
LAYOUT_FIELDTYPES = {"Section Break", "Column Break", "Tab Break", "HTML", "Heading", "Image", "Fold", "Button"}


class FTTHWorkOrder(Document):
	# ------------------------------------------------------------ validation
	def validate(self):
		self.check_stopped_entry()  # 2026-12-14: first, before the server fills anything itself
		self.check_splicing_photo_stage()  # 2026-12-24
		self.wo_number = " ".join((self.wo_number or "").split()) or None
		self.unique_id = (self.unique_id or "").strip().upper() or None
		if not self.wo_received_date:
			self.wo_received_date = parse_wo_number(self.wo_number).get("wo_date") or getdate()
		self.set_b_end_from_odf()  # 2026-12-04: before the B end coordinates are looked up
		self.connect_link_register()
		self.connect_kmz_pins()
		self.match_kmz_route()
		self.set_kmz_done_from_file()  # 2026-12-23: before derive, whose KMZ bucket reads kmz_done
		self.clear_issue_type_on_clear_site()  # 2026-12-23: before derive, which reads issue_type
		self.set_final_distance_from_fiber()  # 2026-12-31: before derive, which works out the Distances Used
		self.apply_derived_values()
		self.set_section_name()  # 2026-12-10: after derive (final B end), before the HOTO billing values
		self.set_stage_sent()  # 2026-12-10
		self.check_duplicate_wo()
		self.check_a_end_permission()  # 2026-12-04
		self.validate_people()
		self.set_area_manager_from_node()  # 2026-12-10: before the login is looked up
		self.set_area_manager_user()
		self.set_vendor_team()  # 2026-12-29
		self.set_manager_user()  # 2026-12-04
		self.manager_no = number_of(self.manager)  # 2026-12-29: always from the master, like a fetch
		self.set_billing_values()
		self.validate_issue_reason()  # 2026-12-19
		self.validate_distance_issue()  # 2026-12-19
		self.validate_fiber_team_after_survey()  # 2026-12-19
		self.validate_new_b_end_lat_long()  # 2026-12-23

	# Date: 2026-12-23
	def set_kmz_done_from_file(self):
		"""KMZ Done follows the KMZ File (user: "after uploading the KMZ file, the KMZ done field should get
		ticked automatically"): a KMZ File attached ticks it. A KMZ File removed in this save unticks it, but
		only when it had a file before; a tick given by Approve KMZ (or by hand before 2026-12-30, when the field
		became read only) without a file is left alone."""
		if self.kmz_file:
			self.kmz_done = 1
			return
		before = self.get_doc_before_save()
		if before and before.get("kmz_file"):
			self.kmz_done = 0

	# Date: 2026-12-23
	def clear_issue_type_on_clear_site(self):
		"""Clear Site: no Work Status / Issue (user: "if clear site then no need of work issue field"; chose "hide
		it fully"). The form hides the field for a Clear Site (depends_on); here it is emptied when the Site
		Status becomes Clear Site in this save (or a new work order is saved as one). Work orders that were
		already Clear Site keep their stored value (on newsite ~950, e.g. 556 "Completed"), so their Status and
		the Sites Dashboard do not change until their Site Status is changed. Imports keep the sheet's value.
		With nothing in it a Clear Site counts as "Work in progress" on the Sites Dashboard; cancelling needs
		Site Status Issue Site (or blank) and Cancelled.
		"Completed" and "Cancelled" are kept (KEEP_ON_CLEAR_SITE): they are outcomes, not issues, and set the
		Status (RFS Done / Cancelled); emptying "Completed" turned an RFS Done work order back to New (newsite
		test, FTTH-34046)."""
		if self.flags.from_ftth_import or frappe.flags.in_import or frappe.flags.in_patch:
			return
		if self.site_status != "Clear Site" or not self.issue_type or self.issue_type in KEEP_ON_CLEAR_SITE:
			return
		before = self.get_doc_before_save()
		if not before or before.site_status != self.site_status:
			self.issue_type = None

	# Date: 2026-12-23
	def validate_new_b_end_lat_long(self):
		"""B End Issue ticked: the new B end needs its coordinates too (user: "if new B end location then ask
		for new B end lat long too"). The form marks the field required (mandatory_depends_on), which Frappe
		does not check on the server, so it is checked here as well. Only when B End Issue, New B End Location
		or its Lat, Long is set or changed in this save, and not on imports, so older work orders with the
		tick but no coordinates still save."""
		if self.flags.from_ftth_import or frappe.flags.in_import or frappe.flags.in_patch:
			return
		if not self.b_end_issue or (self.new_b_end_lat_long or "").strip():
			return
		before = self.get_doc_before_save()
		changed = (not before or cint(before.b_end_issue) != cint(self.b_end_issue)
				   or before.new_b_end != self.new_b_end or before.get("new_b_end_lat_long") != self.new_b_end_lat_long)
		if changed:
			frappe.throw(_("B End Issue is ticked: fill the New B End Lat, Long (the new B end's coordinates)."),
						 title=_("New B End Lat, Long required"))

	# Date: 2026-12-19
	def validate_fiber_team_after_survey(self):
		"""A Fiber Team is chosen only after the survey: Survey Distance must be filled first (user: "make
		survey distance required before choosing fiber team"; without it the work order stays at Survey
		and cannot be sent to the team). Checked only when the Fiber Team is newly set or changed, or the
		distance cleared, and not on imports, so older work orders with a team but no distance still save."""
		if self.flags.from_ftth_import or frappe.flags.in_import or frappe.flags.in_patch:
			return
		if not self.fiber_team or flt(self.survey_distance) > 0:
			return
		before = self.get_doc_before_save()
		changed = (not before or before.fiber_team != self.fiber_team
				   or flt(before.survey_distance) != flt(self.survey_distance))
		if changed:
			frappe.throw(_("Fill the Survey Distance (m) first, then choose the Fiber Team."),
						 title=_("Survey Distance required"))

	# Date: 2026-12-19
	def validate_distance_issue(self):
		"""Distance Issue ticked = the Area Manager must give the Survey Distance (user: "if Distance Issue
		ticked then give Area manager Distance option"). The field's mandatory_depends_on shows it as
		required in the form; this is the server check, since Frappe does not count 0 as empty. Only when
		the tick or the distance is being changed (not on imports), so older work orders that were ticked
		without a distance still save."""
		if self.flags.from_ftth_import or frappe.flags.in_import or frappe.flags.in_patch:
			return
		if not cint(self.distance_issue) or flt(self.survey_distance) > 0:
			return
		if self.is_new() or self.has_value_changed("distance_issue") or self.has_value_changed("survey_distance"):
			frappe.throw(_("Distance Issue is ticked: please enter the Survey Distance (m)."),
						 title=_("Survey Distance required"))

	# Date: 2026-12-19
	def validate_issue_reason(self):
		"""Issue Reason must be one of its Issue At's reasons (logic.ISSUE_REASONS), e.g. "Terrace Key
		Issue" only at the B End. A reason without an Issue At is refused too."""
		if not issue_reason_allowed(self.issue_at, self.issue_reason):
			frappe.throw(_("Issue Reason {0} does not belong to Issue At {1}. Choose one of: {2}").format(
				frappe.bold(self.issue_reason), frappe.bold(self.issue_at or _("(not set)")),
				", ".join(ISSUE_REASONS.get(self.issue_at or "", ())) or _("set Issue At first")))

	# Date: 2026-12-04
	def set_b_end_from_odf(self):
		"""B End Location = the building in Nearest ODF / JC (user: "B end location should come from
		Nearest ODF"), when Nearest ODF is given or changed and the B End was not also changed by hand
		in the same save (picked from its dropdown), or when the B End is still empty."""
		if not self.nearest_odf:
			return
		odf_changed = self.is_new() or self.has_value_changed("nearest_odf")
		b_end_by_hand = not self.is_new() and self.has_value_changed("b_end")
		if (odf_changed and not b_end_by_hand) or not self.b_end:
			name = b_end_from_odf(self.nearest_odf)
			if name:
				self.b_end = name

	# Date: 2026-12-24
	def check_splicing_photo_stage(self):
		"""A Splicing Team desk login may change the splicing photos (Snap A / B, the Splicing Snaps tick) only
		while the saved work order is at Splicing, as the mobile app already allows (field_app.work_order_photo).
		A real splicer login saved a photo at Survey (2026-12-24 test). The Area Manager, who checks and may
		upload the splicers' photos (2026-12-23), the Project Head and the office (SPLICING_CHECK_ROLES) are not
		limited; neither are new work orders, imports / patches, or the app's shared API user (no Splicing Team)."""
		if self.is_new() or self.is_bulk_save():
			return
		roles = set(frappe.get_roles())
		if "Splicing Team" not in roles or roles & SPLICING_CHECK_ROLES:
			return
		changed = [f for f in ("splicing_snap_a", "splicing_snap_b", "splicing_snaps_done") if self.has_value_changed(f)]
		before = self.get_doc_before_save()
		saved_stage = before.stage if before else self.stage
		if changed and saved_stage != STAGE_SPLICING:
			frappe.throw(_("Splicing photos can be added only at the Splicing stage (now: {0}).").format(saved_stage),
						 title=_("Not at Splicing yet"))

	# Date: 2026-12-14
	def check_stopped_entry(self):
		"""A End Permission "No": no field after it may be changed (stopped_locked_fields), on a work
		order that was already saved. Run first in validate(), so only what the user changed counts, not
		what the server fills itself (B end from the ODF, HOTO values ...). Values already there stay.
		A new work order is not checked: what Extract & Fill took from the WO message is not progress.
		Imports / patches (is_bulk_save) are not checked either."""
		if self.a_end_permission != "No" or self.is_new() or self.is_bulk_save():
			return
		if not self.get_doc_before_save():
			return
		changed = [df for df in stopped_locked_fields(self.meta) if self.has_value_changed(df.fieldname)]
		if changed:
			frappe.throw(
				_("A End Permission is {0}: entry stops there, so {1} cannot be changed. Set it to Yes once "
				  "the A end permission is received.").format(
					frappe.bold(_("No")), ", ".join(_(df.label or df.fieldname) for df in changed)),
				title=_("Work order stopped"),
			)

	# Date: 2026-12-04
	def check_a_end_permission(self):
		"""No Fiber Team while A End Permission is not Yes on a surveyed work order (user: "if A end
		permission not received, no need to proceed further"). Only when the Fiber Team is being given,
		so older work orders that already have one still save.
		2026-12-10 (user: "if said No permission for A end then stop further process"): while blocked,
		none of the later-stage data (PROGRESS_FIELDS) may be entered or changed; values already there
		are left alone, so an older work order set to No still saves."""
		if self.is_bulk_save() or not a_end_blocked(self.as_dict()):
			return
		changed = [f for f in PROGRESS_FIELDS if self.get(f) and (self.is_new() or self.has_value_changed(f))]
		if changed:
			labels = ", ".join(_(self.meta.get_label(f)) for f in changed)
			frappe.throw(
				_("A End Permission is {0}: the work order is stopped, so {1} cannot be entered. Set it to "
				  "Yes once the A end permission is received.").format(
					frappe.bold(_("No") if self.a_end_permission == "No" else _("not Yes yet")), labels),
				title=_("A End permission pending"),
			)

	# Date: 2026-10-29
	def set_billing_values(self):
		"""Billing tab: HOTO details from the linked Link Register (fills only what is empty, so a
		value typed by Accounts is never overwritten), and Final Amount = Base + GST."""
		if self.ftth_link:
			rows = frappe.get_all("FTTH Link HOTO", filters={"parent": self.ftth_link, "parenttype": "FTTH Link"},
								  fields=["hoto_no", "hoto_date", "year", "section_name"])
			for field, value in hoto_values(rows).items():
				if not self.get(field):
					self.set(field, value)
		self.set_billing_year()  # 2026-12-23: after the Link Register's HOTO year, which comes first
		self.final_amount = final_amount(self.base_amount, self.gst_amount)
		self.set_payment_totals()  # 2026-12-23: after Final Amount, which Amount Pending is taken from

	# Date: 2026-12-23
	def set_payment_totals(self):
		"""Payments Received (user: "we should get history of this too like how much paid how much remaining"):
		each row is one payment; Amount Received = their total, Amount Pending = Final Amount - received, and
		the Payment Status follows the rows (logic.payment_totals). A new row records who entered it. More
		received than the Final Amount is allowed (rounding, late fee) but the user is told."""
		for row in self.get("payments") or []:
			if not row.entered_by:
				row.entered_by = frappe.session.user
		amounts = [row.amount for row in self.get("payments") or []]
		self.amount_received, self.amount_pending, self.payment_status = payment_totals(
			self.final_amount, amounts, self.payment_status)
		# every payment row deleted in this save: the status the rows gave no longer holds. Only then, so old
		# imported work orders marked Fully Received without any rows keep their status.
		before = None if self.is_new() else self.get_doc_before_save()
		if (not amounts and before and before.get("payments")
				and self.payment_status in ("Partially Received", "Fully Received")):
			self.payment_status = "Awaiting Payment"
		if amounts and self.final_amount and self.amount_received > self.final_amount:
			frappe.msgprint(_("Amount Received ({0}) is more than the Final Amount ({1}).").format(
				frappe.format_value(self.amount_received, {"fieldtype": "Currency"}),
				frappe.format_value(self.final_amount, {"fieldtype": "Currency"})),
				title=_("Payments Received"), indicator="orange")

	# Date: 2026-12-23
	def set_billing_year(self):
		"""Billing Year by default (user: "should come default"): the financial year (April-March) of the HOTO
		Date, as every billed work order on the sheet has it. With no HOTO Date yet, once the work order is with
		Accounts (AT & HOTO / Billing / Closed), the current financial year. A changed HOTO Date moves the year
		on only when it still holds the default worked out before (from the old HOTO Date or today), so a year
		typed by Accounts is kept."""
		if self.hoto_date:
			if not self.billing_year:
				self.billing_year = financial_year(self.hoto_date)
			elif not self.is_new() and self.has_value_changed("hoto_date"):
				before = self.get_doc_before_save()
				old_default = financial_year(before.hoto_date) if before and before.hoto_date else financial_year(getdate())
				if self.billing_year == old_default:
					self.billing_year = financial_year(self.hoto_date)
		elif not self.billing_year and self.stage in (STAGE_AT_HOTO, STAGE_BILLING, STAGE_CLOSED):
			self.billing_year = financial_year(getdate())

	# Date: 2026-12-04
	@property
	def billing_section_name_view(self):
		"""Virtual field on the Billing tab: the Section Name kept on the Details tab."""
		return self.get("billing_section_name")

	# Date: 2026-10-29
	# Date: 2026-12-10
	def set_area_manager_from_node(self):
		"""The Area Manager is node-wise: a new work order, or one moved to another GIS Node, takes the
		node's Area Manager and number when the node has one. On an existing work order a name changed
		by hand in the same save is kept; a node without an Area Manager leaves the work order's as is."""
		if not self.gis or not (self.is_new() or self.has_value_changed("gis")):
			return
		if not self.is_new() and self.has_value_changed("area_manager"):
			return
		node = frappe.db.get_value("GIS Node", self.gis, ["area_manager", "area_manager_no"], as_dict=True)
		if node and node.area_manager:
			self.area_manager = node.area_manager
			self.area_manager_no = node.area_manager_no or self.area_manager_no

	def set_area_manager_user(self):
		"""Area Manager (Login) from the Area Manager name (2026-12-04: login_of - Field Staff >
		Employee > User, else the one user with that full name). Left alone when chosen by hand."""
		# 2026-12-02: Area Manager can now be typed over; a changed name looks the login up again,
		# unless the login was also changed by hand in the same save.
		if (not self.is_new() and self.has_value_changed("area_manager")
				and not self.has_value_changed("area_manager_user")):
			self.area_manager_user = None
		if self.area_manager_user or not self.area_manager:
			return
		self.area_manager_user = login_of(self.area_manager) or self.team_area_login()

	# Date: 2026-12-24
	def team_area_login(self):
		"""Fallback for set_area_manager_user: the Area Manager (Login) set on the GIS Node's Team Area, when the
		work order's Area Manager is that Team Area's Area Manager (field_manager) and has no login of their own.
		(S9X / Team Area "Area 1": Akash Pardeshi's employee has no User ID, so every Send went to all Area Managers.)
		Only an enabled user; another name typed as Area Manager gets no Team Area login."""
		if not self.gis:
			return None
		team_area = frappe.db.get_value("GIS Node", self.gis, "team_area")
		if not team_area:
			return None
		area = frappe.db.get_value("Team Area", team_area, ["field_manager", "area_manager"], as_dict=True)
		if not area or not area.area_manager or area.field_manager != self.area_manager:
			return None
		return area.area_manager if frappe.db.get_value("User", area.area_manager, "enabled") else None

	# Date: 2026-12-29
	def set_vendor_team(self):
		"""Team (Vendor): the vendor mapped to the GIS Node's Team Area (2026-12-30: OH Vendor > Team Area; was
		Fiber Team > Team Area). 2026-12-30 (user: "if not picked automatically then at least give list of
		vendors"; the field is a link): exactly one vendor mapped -> that vendor, always; several -> the user's pick
		is kept if it is one of them, else emptied; none -> the user's pick from all OH Vendors is kept.
		2026-12-30 (later): FTTH Master Data comes first (vendor_candidates; user: "B end in master data is mapped to
		vendors"). One vendor there fills an empty Team (Vendor) but stays changeable; several: as for the area."""
		candidates, source = vendor_candidates(self.gis, wo_b_end(self))
		if len(candidates) == 1:
			if source == "area" or not self.vendor_team:
				self.vendor_team = candidates[0]
		elif candidates and self.vendor_team not in candidates:
			self.vendor_team = None

	# Date: 2026-12-04
	def set_manager_user(self):
		"""Manager (Login) from the Manager (GIS Node), like Area Manager (Login); a changed Manager
		looks it up again unless the login was also changed by hand in the same save."""
		if (not self.is_new() and self.has_value_changed("manager")
				and not self.has_value_changed("manager_user")):
			self.manager_user = None
		if self.manager_user or not self.manager:
			return
		self.manager_user = login_of(self.manager)

	def check_duplicate_wo(self):
		if not self.wo_id:
			return
		other = frappe.db.get_value("FTTH Work Order", {"wo_id": self.wo_id, "name": ["!=", self.name]})
		if other:
			frappe.throw(
				_("WO {0} is already saved as {1}.").format(
					frappe.bold(self.wo_id), f'<a href="/app/ftth-work-order/{other}">{other}</a>'
				),
				frappe.UniqueValidationError,
				title=_("Duplicate work order"),
			)

	# ------------------------------------------------------------ connections
	def connect_link_register(self):
		"""Link ID typed -> link it. Otherwise find the link whose A/B end or HOTO section is this building."""
		if self.evisions_link_id and frappe.db.exists("FTTH Link", self.evisions_link_id):
			self.ftth_link = self.evisions_link_id
			return
		if self.ftth_link:
			self.evisions_link_id = self.evisions_link_id or self.ftth_link
			return
		if self.evisions_link_id or not self.end_location:
			return
		name = self.end_location.strip()
		m = Matcher()
		for field in ("a_end", "b_end"):
			for l in frappe.get_all("FTTH Link", filters={field: name}, fields=["name", "a_end", "b_end", "gis"], limit=20):
				m.add_link(l.name, (l.a_end, l.b_end), (l.gis,))
		for h in frappe.get_all("FTTH Link HOTO", filters={"section_name": name}, fields=["parent", "section_name", "gis"],
								limit=20):
			m.add_link(h.parent, (h.section_name,), (h.gis,))
		found = m.match_link(name, self.gis)
		if found:
			self.ftth_link = self.evisions_link_id = found

	def connect_kmz_pins(self):
		"""Find the KMZ pins for the A end and B end; use their coordinates when none were typed."""
		for name, ll_field, point_field in ((self.end_location, "end_lat_long", "end_point"),
											(self.new_b_end or self.b_end, "b_end_lat_long", "b_end_point")):
			# 2026-12-02: a pin chosen by hand fills an empty Lat, Long from the pin (user's request)
			if self.get(point_field):
				if parse_lat_long(self.get(ll_field))[0] is None:
					ll = frappe.db.get_value("KMZ Point", self.get(point_field), ["latitude", "longitude"])
					if ll and ll[0] and ll[1]:
						self.set(ll_field, f"{ll[0]:.7f}, {ll[1]:.7f}")
				continue
			if not name:
				continue
			m = Matcher()
			for p in frappe.get_all("KMZ Point", filters={"point_name": name.strip()},
									fields=["name", "point_name", "latitude", "longitude", "gis"], limit=50):
				m.add_point(p.name, p.point_name, p.latitude, p.longitude, p.gis)
			near = parse_lat_long(self.get(ll_field))
			pin = m.match_point(name, self.gis, near if near[0] else None)
			if pin:
				self.set(point_field, pin[0])
				if not near[0]:
					self.set(ll_field, f"{pin[1]:.7f}, {pin[2]:.7f}")
		# 2026-12-02: B End still without coordinates -> look the building up without its ODF words
		# ("Vitthal Seva Sadan-Plan ODF" -> "Vitthal Seva Sadan") in KMZ pins, FTTH Master Data and
		# other work orders (user's request: "b end lat long from master ignoring odf").
		if (self.new_b_end or self.b_end) and parse_lat_long(self.b_end_lat_long)[0] is None:
			found = b_end_location(self.new_b_end or self.b_end, self.gis, self.name)
			if found:
				self.b_end_lat_long = found["lat_long"]
				if found.get("point") and not self.b_end_point:
					self.b_end_point = found["point"]

	def match_kmz_route(self):
		"""Link the KMZ route named '<End Location> to …'. When several share the name, take the one
		whose end is closest to the site's coordinates (and reject routes more than 500 m away)."""
		settings = frappe.get_cached_doc("FTTH Settings")
		if self.kmz_route or not cint(settings.auto_match_kmz) or not self.end_location:
			return
		pattern = f"{self.end_location.strip()} to %"
		candidates = frappe.get_all(
			"KMZ Route", filters={"route_name": ["like", pattern]}, fields=["name", "length_m", "gis", "location"],
			limit=50,
		)
		if not candidates:
			return
		lat, lon = parse_lat_long(self.end_lat_long)
		best, best_dist = None, None
		for c in candidates:
			coords = line_from_geojson(c.location)
			if lat and coords:
				dist = min(haversine_m(lon, lat, *coords[0]), haversine_m(lon, lat, *coords[-1]))
			else:
				dist = 0 if c.gis and c.gis == self.gis else 1
			if best_dist is None or dist < best_dist:
				best, best_dist = c, dist
		if lat and best_dist is not None and best_dist > MAX_KMZ_MATCH_DISTANCE_M:
			return
		self.kmz_route = best.name
		self.kmz_route_length = best.length_m

	def apply_derived_values(self):
		settings = frappe.get_cached_doc("FTTH Settings")
		values = self.as_dict()
		# 2026-12-02: + the closure dates, which logic.derive() keeps for the site aging, and the
		# Handover (HO) Date, which now sets the RFS Date
		for key in ("rfs_date", "wo_received_date", "work_completed_date", "financial_closure_date",
					"final_closure_date", "ho_date"):
			values[key] = getdate(values[key]) if values.get(key) else None
		if self.kmz_route and not self.kmz_route_length:
			self.kmz_route_length = frappe.db.get_value("KMZ Route", self.kmz_route, "length_m")
			values["kmz_route_length"] = self.kmz_route_length
		# 2026-12-10: a plain Save keeps the saved Stage when the work order would go to someone else;
		# only send_to_next_stage() (flags.send_stage) and imports / patches move it on directly.
		keep = None
		if not self.is_new() and not self.flags.send_stage and not self.is_bulk_save():
			keep = frappe.db.get_value(self.doctype, self.name, "stage")
		derived = derive(values, flt(settings.survey_diff_pct) or 50, flt(settings.kmz_diff_pct) or 30,
						 keep_stage=keep)
		self.flags.next_stage = derived.pop("next_stage", None)
		for field, value in derived.items():
			if self.meta.has_field(field):
				self.set(field, value)
		self.auto_send_splicer(keep)  # 2026-12-21
		route_coords = None
		if self.kmz_route:
			route_coords = line_from_geojson(frappe.db.get_value("KMZ Route", self.kmz_route, "location"))
		self.update_road_route()  # 2026-12-04
		road = json.loads(self.road_route) if self.road_route else None
		self.route_map = route_map_geojson(self.as_dict(), route_coords, self.kmz_route, road)

	# Date: 2026-12-31
	def set_final_distance_from_fiber(self):
		"""Final Distance = the Fiber Team's distance, Fiber Used = |Reading A End - Reading B End| (the cable meter
		marks at the two ends), as logic.derive works out Fiber Used (Pramod, 2026-12-31: "final distance fiber
		team ch distance aal pahije"; the Final Distances typed on main match A - B, e.g. FTTH-31572 2070 / 1900 ->
		170). Filled when Final Distance is empty or still the previous automatic value, so a distance typed by hand
		is kept. Distance Shared to Airtel is left for the office to type ("mag airtel shared distance me fill karel").
		No readings (both 0 / empty): nothing changes."""
		if not (flt(self.fiber_reading_a) or flt(self.fiber_reading_b)):
			return
		used = abs(flt(self.fiber_reading_a) - flt(self.fiber_reading_b))
		if not used:
			return
		before = self.get_doc_before_save()
		previous_auto = flt(before.fiber_used) if before else 0
		if not flt(self.final_distance) or (previous_auto and flt(self.final_distance) == previous_auto):
			self.final_distance = used

	# Date: 2026-12-10
	def set_section_name(self):
		"""Section Name = "<A end> to <B end>" (user: "in section name it should be A end and B end, A end is
		new and B end is existing"): the End Location (new building) and the B End Location (existing
		building). Filled when empty, and kept in step while it still is the automatic name, so a changed
		end updates it; a name typed by hand or taken from the HOTO sheet is never overwritten."""
		auto = section_name_of(self)
		if not auto:
			return
		before = self.get_doc_before_save()
		if not self.billing_section_name or (before and self.billing_section_name == section_name_of(before)):
			self.billing_section_name = auto

	# Date: 2026-12-21
	def auto_send_splicer(self, kept_stage):
		"""User: "make splicer assignment send automatically on save". When a plain Save held the work order
		at Splicer Assignment although its data is ready for Splicing (a Splicer is chosen), it moves on now
		and is marked sent (set_stage_sent), so ftth_stages.on_update tells the Splicing Team and WhatsApps
		the splicers, as the "Send to Splicing Team" button would. A jump past Splicing (splicing photos
		already in) is not sent here.
		2026-12-21 (later): also Fiber Work -> Splicer Assignment / Splicing once the Route Video is in (see
		below). 2026-12-23: also Fiber Team Assignment -> Fiber Work once a Fiber Team is chosen. Every other
		hand-over still waits for the button."""
		# 2026-12-21 (later): + Fiber Work: once the Fiber Team has uploaded the Route Video and the fiber
		# work is complete, it goes back to the Area Manager for the splicer (user: "once they will upload
		# the video, send it back to area manager"). With a Splicer already chosen it goes on to Splicing.
		# 2026-12-21 (later): also from Fiber Team Assignment, when the Area Manager chose the team but never
		# sent it (FTTH-41492). There Splicer Assignment has the same owner (Area Manager), so derive already
		# moved the stage on without next_stage, but the work order was unsent and nobody would be told: the
		# target is then the derived stage itself, and it is sent so the Area Manager hears of it.
		target = self.flags.next_stage or self.stage
		fiber_done = (kept_stage in (STAGE_FIBER_TEAM, STAGE_FIBER_WORK) and bool(self.route_video)
					  and target in (STAGE_SPLICER, STAGE_SPLICING) and target != kept_stage)
		# 2026-12-23: Fiber Team Assignment -> Fiber Work on Save once a Fiber Team is chosen (user: "yes send
		# fiber team automatically on save"; on FTTH-41494 the team was chosen and saved but never sent, so
		# the team was not told). The Fiber Team then gets the bell, WhatsApp and phone push.
		fiber_team_chosen = kept_stage == STAGE_FIBER_TEAM and self.flags.next_stage == STAGE_FIBER_WORK
		splicer_chosen = kept_stage == STAGE_SPLICER and self.flags.next_stage == STAGE_SPLICING
		if not (fiber_done or fiber_team_chosen or splicer_chosen):
			return
		self.stage = target
		self.flags.next_stage = None
		self.flags.send_stage = True
		self.flags.auto_sent_splicer = True

	# Date: 2026-12-10
	def is_bulk_save(self):
		"""Saved by an FTTH Import, a data import or a patch: stages move on directly, nobody is told."""
		return bool(self.flags.from_ftth_import or frappe.flags.in_import or frappe.flags.in_patch)

	# Date: 2026-12-10
	def set_stage_sent(self):
		"""stage_sent = the people at the current Stage have been told. A new work order typed on the
		form starts unsent (its creator still checks it and then presses Send); the Send button sets it.
		Imports keep the field's default 1, as they never notify anyone."""
		if self.flags.send_stage:
			self.stage_sent = 1
		elif self.is_new() and not self.is_bulk_save():
			self.stage_sent = 0

	# Date: 2026-12-04
	def update_road_route(self):
		"""Road route B end -> A end from OpenRouteService (FTTH Settings key), asked only when the two
		ends' coordinates changed, so ordinary saves do not use the daily quota. Imports never ask.
		No key, an end missing or a failed request: no road route (the map shows the straight line)."""
		a = (self.get("latitude"), self.get("longitude"))
		b = (self.get("b_end_latitude"), self.get("b_end_longitude"))
		if not (a[0] and a[1] and b[0] and b[1]):
			self.road_route = self.road_route_for = None
			self.road_distance = 0
			return
		key = f"{flt(b[0], 6)},{flt(b[1], 6)}>{flt(a[0], 6)},{flt(a[1], 6)}"
		if key == self.road_route_for or self.flags.from_ftth_import or frappe.flags.in_import or frappe.flags.in_patch:
			return
		found = road_route((b[0], b[1]), (a[0], a[1]))
		if found is None:
			return  # not configured or failed: keep what there was; tried again on the next save
		coords, metres = found
		self.road_route = json.dumps(coords)
		self.road_distance = metres
		self.road_route_for = key

	# Date: 2026-12-04
	def onload(self):
		"""The form shows as many Splicer + Assistant Splicer teams as FTTH Settings says."""
		self.set_onload("splicing_teams", splicing_team_count())
		# 2026-12-23: testing switch, so the form asks who to notify after a send
		self.set_onload("test_notify", cint(frappe.db.get_single_value("FTTH Settings", "test_notify")))

	def validate_people(self):
		# 2026-12-04: "Rider" is called Assistant Splicer now (user); Field Staff typed Rider still fit.
		# Teams 3 and 4 added (FTTH Settings > Splicing Teams per Work Order).
		splicer, assistant = ("Splicer",), ("Assistant Splicer", "Rider")
		checks = [("assistant_splicer", assistant)]
		for s_field, a_field in SPLICING_TEAM_FIELDS:
			checks += [(s_field, splicer), (a_field, assistant)]
		for field, expected in checks:
			name = self.get(field)
			if name and self.flags.get("from_ftth_import") is not True:
				kind = frappe.db.get_value("Field Staff", name, "staff_type")
				if kind and kind not in expected:
					frappe.msgprint(
						_("{0} is registered as {1}, not {2}.").format(frappe.bold(name), kind, _(expected[0])),
						indicator="orange", alert=True,
					)

	# ------------------------------------------------------------ after save
	def on_update(self):
		self.mark_node_site()
		if self.flags.auto_sent_splicer:  # 2026-12-21: say who it went to, as the Send button's "Sent"
			from emp_tracking.ftth_stages import stage_users, test_notify_on

			# 2026-12-23: testing (FTTH Settings): nobody was told; the form asks who to notify instead
			if test_notify_on():
				return

			to = [frappe.utils.get_fullname(u) for u in stage_users(self) if u and u != frappe.session.user]
			# 2026-12-21 (later): also after the Fiber Team's Route Video (to the Area Manager)
			if self.stage == STAGE_SPLICING:
				what, nobody = _("Splicer assigned"), _("the Splicing Team")
			elif self.stage == STAGE_FIBER_WORK:  # 2026-12-23: Fiber Team chosen and saved
				what, nobody = _("Fiber Team assigned"), _("the Fiber Team")
			else:
				what, nobody = _("Route Video uploaded"), _("the Area Manager")
			frappe.msgprint(
				_("{0}: work order {1} was sent to {2}.").format(
					what, frappe.bold(self.name), ", ".join(frappe.bold(n) for n in to) or nobody)
				+ "<br>" + _("Now at: {0}").format(frappe.bold(self.stage)),
				title=_("Sent"), indicator="green",
			)

	def mark_node_site(self):
		if not self.end_location:
			return
		sites = frappe.get_all(
			"Node Site",
			filters={"site_name": ["like", f"{self.end_location.strip()}%"], "has_work_order": 0},
			pluck="name",
		)
		for site in sites:
			frappe.db.set_value("Node Site", site, {"has_work_order": 1, "work_order": self.name},
								update_modified=False)


# Date: 2026-12-10
@frappe.whitelist()
def drawn_route(name):
	"""For the form's route drawing map: the points of the KMZ Route drawn earlier on this work order,
	[[lat, lon, kmz point info or None], ...] including both ends, or [] when none was drawn here.
	2026-12-10: a checkpoint snapped to a KMZ Point comes back linked to it ({name, title, type, colour})
	and at that point's current position, so a corrected point moves the route with it."""
	frappe.get_doc("FTTH Work Order", name).check_permission("read")
	location = frappe.db.get_value("KMZ Route", {"dedupe_key": drawn_route_key(name)}, "location")
	if not location:
		return []
	coords = line_from_geojson(location)
	links = {}
	try:
		for c in json.loads(location)["features"][0]["properties"].get("checkpoints") or []:
			links[cint(c.get("index"))] = c.get("kmz_point")
	except (ValueError, KeyError, IndexError, TypeError):
		pass  # a route without the checkpoint list: plain points
	types = kmz_pin_types()
	out = []
	for i, (lon, lat) in enumerate(coords):
		info = kmz_point_info(links.get(i), types) if links.get(i) else None
		out.append([info["lat"], info["lon"], info] if info else [lat, lon, None])
	return out


# Date: 2026-12-10
def kmz_point_info(point, types=None):
	"""Name, title, pin type, colour and position of a KMZ Point, or None when it no longer exists."""
	row = frappe.db.get_value("KMZ Point", point, ["name", "point_name", "latitude", "longitude"], as_dict=True)
	if not row or not (flt(row.latitude) and flt(row.longitude)):
		return None
	types = types or kmz_pin_types()
	t = types[pin_type_index(types, row.point_name)]
	return {"name": row.name, "title": row.point_name or row.name, "type": t["label"], "colour": t["colour"],
			"lat": flt(row.latitude), "lon": flt(row.longitude)}


def drawn_route_key(name):
	return f"wo-drawn|{name}"


# Date: 2026-12-10
NEARBY_KMZ_PAD_M = 300  # how far around the two ends the drawing map shows KMZ points
NEARBY_KMZ_LIMIT = 3000
NEARBY_KMZ_READ = 12000  # 2026-12-29: rows read before the Building points are dropped


@frappe.whitelist()
def nearby_kmz_points(name):
	"""For the route drawing map's Index (user: "on top right add that map ka index so they can see the
	actual points, tree hai, encloser hai"): the KMZ Points within NEARBY_KMZ_PAD_M of the work order's
	two ends, each with its pin type from KMZ Map Settings (same rules as the KMZ Map page).
	Returns {"types": [{label, colour}], "points": [[name, title, lat, lon, type index]], "limit_hit"}."""
	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("read")
	ends = [(flt(doc.latitude), flt(doc.longitude)), (flt(doc.b_end_latitude), flt(doc.b_end_longitude))]
	ends = [e for e in ends if e[0] and e[1]]
	if not ends:
		return {"types": [], "points": [], "limit_hit": False}
	pad_lat = NEARBY_KMZ_PAD_M / 110570
	pad_lon = NEARBY_KMZ_PAD_M / (111320 * max(0.1, abs(math.cos(math.radians(ends[0][0])))))
	# 2026-12-29: buildings are left out below, so read more rows than are shown; the names decide the type,
	# which SQL cannot tell, so the filter runs here
	rows = frappe.db.sql(
		"""select name, point_name, latitude, longitude from `tabKMZ Point`
		where latitude between %s and %s and longitude between %s and %s limit %s""",
		(min(e[0] for e in ends) - pad_lat, max(e[0] for e in ends) + pad_lat,
		 min(e[1] for e in ends) - pad_lon, max(e[1] for e in ends) + pad_lon, NEARBY_KMZ_READ),
	)
	types = kmz_pin_types()
	points = [[r[0], r[1] or "", round(flt(r[2]), 7), round(flt(r[3]), 7), pin_type_index(types, r[1])]
		for r in rows]
	# 2026-12-29: no Building points (user: "no need of building to be shown on kmz map"). Building is the
	# "Everything else" pin type; without KMZ Map Settings (one plain "Point" type) nothing is dropped.
	points = [p for p in points if not types[p[4]].get("catch_all")]
	return {"types": [{"label": t["label"], "colour": t["colour"]} for t in types], "points": points[:NEARBY_KMZ_LIMIT],
			"limit_hit": len(points) > NEARBY_KMZ_LIMIT or len(rows) >= NEARBY_KMZ_READ}


# Date: 2026-12-29
def mapped_teams(team_area):
	"""The vendors (record names) mapped to `team_area`; [] when none.
	2026-12-30: the active OH Vendors whose Team Area it is (was Fiber Team > Team Area; user: "here vendor ke naam
	not fiber team")."""
	if not team_area:
		return []
	return frappe.get_all("OH Vendor", filters={"team_area": team_area, "is_active": 1}, pluck="name",
		order_by="name")


def vendor_team_of(team_area):
	"""Team (Vendor) the area gives by itself: its vendor when exactly one is mapped, else "" (2026-12-30: was
	the comma-joined names; the field is a link now and the user picks when it is not one vendor)."""
	mapped = mapped_teams(team_area)
	return mapped[0] if len(mapped) == 1 else ""


# Date: 2026-12-30
def wo_b_end(doc):
	"""The B end the work order uses: Final B End, else New B End, else B End (close_sync.b_location's rule, the
	value written to the Master Data's Survey B End)."""
	return (doc.get("final_b_end") or doc.get("new_b_end") or doc.get("b_end") or "").strip() or None


def _b_end_keys(*values):
	return tuple({cstr(v).strip().lower() for v in values if cstr(v).strip()})


# Date: 2026-12-30
def master_vendors(gis=None, b_end=None):
	"""The vendors FTTH Master Data names for this B end, latest first (user: "B end in master data is mapped to
	vendors"; chose "From Master Data by node"). Master Data rows whose Survey B End is the work order's GIS
	node or its B End text; their "Team" column holds the vendor (9,132 of 9,730 rows on main). Only names that are
	active OH Vendors (case ignored) are returned, as their OH Vendor names, because Team (Vendor) links there."""
	keys = _b_end_keys(gis, b_end)
	if not keys:
		return []
	rows = frappe.db.sql(
		"""select team, max(coalesce(wo_date, date(creation))) as last_on from `tabFTTH Master Data`
		where lower(trim(survey_b_end)) in %(keys)s and ifnull(team, '') != ''
		group by team order by last_on desc""",
		{"keys": keys})
	if not rows:
		return []
	active = {n.strip().lower(): n for n in frappe.get_all("OH Vendor", filters={"is_active": 1}, pluck="name")}
	out = []
	for team, _last_on in rows:
		name = active.get(team.strip().lower())
		if name and name not in out:
			out.append(name)
	return out


# Date: 2026-12-30
def vendor_candidates(gis=None, b_end=None):
	"""(vendors, source) for Team (Vendor): FTTH Master Data's vendors of this B end ("master") when it has any,
	else the OH Vendors mapped to the GIS Node's Team Area ("area"), else ([], "")."""
	vendors = master_vendors(gis, b_end)
	if vendors:
		return vendors, "master"
	team_area = frappe.db.get_value("GIS Node", gis, "team_area") if gis else None
	mapped = mapped_teams(team_area)
	return (mapped, "area") if mapped else ([], "")


# Date: 2026-12-30
@frappe.whitelist()
def vendor_team_for_gis(gis=None, b_end=None):
	"""For the form while the GIS / B End is picked: {"vendor_team" (the one vendor, or ""), "mapped" (the vendors to
	choose from), "source" ("master" / "area" / ""), "team_area"}; the same rule as set_vendor_team on save. Needs
	read access to work orders.
	2026-12-30 (later): b_end added; FTTH Master Data first (vendor_candidates)."""
	frappe.has_permission("FTTH Work Order", "read", throw=True)
	mapped, source = vendor_candidates(gis, b_end)
	team_area = frappe.db.get_value("GIS Node", gis, "team_area") if gis else None
	return {"vendor_team": mapped[0] if len(mapped) == 1 else "", "mapped": mapped, "source": source,
		"team_area": team_area or ""}


# Date: 2026-12-30
def master_b_end_keys():
	"""Every Survey B End (lower case) that FTTH Master Data maps to a vendor; for the bulk fills below."""
	return {r[0] for r in frappe.db.sql(
		"""select distinct lower(trim(survey_b_end)) from `tabFTTH Master Data`
		where ifnull(survey_b_end, '') != '' and ifnull(team, '') != ''""")}


# Date: 2026-12-29
def refresh_vendor_team(team_areas=None):
	"""Re-fill Team (Vendor) on saved work orders whose GIS Node is in `team_areas` (all work orders when None),
	without saving them (no modified date, stage or notifications touched). Called when an OH Vendor's Team
	Area or Active flag changes (oh_vendor.py; was Fiber Team until 2026-12-30) and by the patches that fill
	the field.
	2026-12-30: only areas with exactly one Fiber Team are written; elsewhere the work orders keep what was picked
	by hand (or filled before), since a pick cannot be told apart from an earlier automatic value.
	2026-12-30 (later): work orders whose B end FTTH Master Data maps to a vendor are skipped (Master Data comes
	first, vendor_candidates)."""
	filters = {"team_area": ["in", list(team_areas)]} if team_areas is not None else {}
	if team_areas is not None and not team_areas:
		return 0
	nodes = frappe.get_all("GIS Node", filters=filters, fields=["name", "team_area"])
	in_master = master_b_end_keys()
	count = 0
	for team_area in {n.team_area for n in nodes}:
		value = vendor_team_of(team_area)
		if not value:
			continue  # 2026-12-30: no single team for this area: picks are kept
		gis = [n.name for n in nodes if n.team_area == team_area]
		# compared here, not in SQL: an empty (NULL) vendor_team never matches "!=" there
		for wo in frappe.get_all("FTTH Work Order", filters={"gis": ["in", gis]},
				fields=["name", "vendor_team", "gis", "b_end", "new_b_end", "final_b_end"]):
			if set(_b_end_keys(wo.gis, wo_b_end(wo))) & in_master:
				continue  # 2026-12-30: Master Data names this B end's vendor(s)
			if (wo.vendor_team or "") != value:
				frappe.db.set_value("FTTH Work Order", wo.name, "vendor_team", value, update_modified=False)
				count += 1
	return count


def kmz_pin_types():
	"""Pin types from KMZ Map Settings, as the KMZ Map page reads them (kmz_map.js km_apply_settings):
	"Name has word" matches whole words (a word ending in * matches any ending), "Short code" matches
	codes such as 1PZ21, "Everything else" matches the rest. Falls back to one "Point" type."""
	types = []
	for r in frappe.get_single("KMZ Map Settings").get("pin_types") or []:
		if r.match_type == "Short code (e.g. 1PZ21)":
			test = re.compile(r"^(?=.*\d)[a-z0-9:-]{2,8}$", re.I)
		elif r.match_type == "Everything else":
			test = re.compile(r"^")
		else:
			words = [w.strip().lower() for w in (r.keywords or "").split(",") if w.strip()]
			parts = [rf"\b{re.escape(w[:-1])}\w*" if w.endswith("*") else rf"\b{re.escape(w)}\b" for w in words]
			test = re.compile("|".join(parts), re.I) if parts else re.compile(r"(?!)")
		# catch_all (2026-12-29): the "Everything else" type, i.e. Building, left off the Draw Route map
		types.append({"label": r.label, "colour": r.colour or "#7c3aed", "test": test,
			"catch_all": r.match_type == "Everything else"})
	return types or [{"label": _("Point"), "colour": "#7c3aed", "test": re.compile(r"^")}]


def pin_type_index(types, title):
	t = (title or "").strip()
	return next((i for i, ty in enumerate(types) if ty["test"].search(t)), len(types) - 1)


# 2026-12-14: kinds of KMZ point a route checkpoint can be inserted as -> the word that makes KMZ Map
# Settings type it ("Name has word": ODF -> odf, Encloser / JC -> encl* / jc), added when the name lacks it
CHECKPOINT_KINDS = {"ODF": ("ODF", re.compile(r"\bodf\b", re.I)),
					"Encloser": ("Encloser", re.compile(r"\bencl\w*|\bjc\b", re.I))}


# Date: 2026-12-14
@frappe.whitelist(methods=["POST"])
def add_checkpoint_kmz_point(name, point_name, kind, lat, lon):
	"""Route drawing map: a checkpoint inserted as a new ODF / Encloser (user: "suppose mera checkpoint
	2 odf ya encloser hoga toh vo insert ka bhi option de do"). Creates a KMZ Point at the checkpoint, on
	the work order's GIS, named so its pin type comes out right ("Shree Heights" + ODF -> "Shree Heights
	ODF"). Anyone who may edit the work order may add one (the KMZ Point itself is written as system
	data: Area Managers cannot create KMZ Points). The same name at the same spot (KMZ upload's dedupe
	key) returns the existing point instead of a second one.
	Returns {name, title, type, colour} for the checkpoint, like nearby_kmz_points' points."""
	from emp_tracking.ftth.logic import norm

	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("write")
	if kind not in CHECKPOINT_KINDS:
		frappe.throw(_("Unknown point type: {0}").format(kind))
	word, has_word = CHECKPOINT_KINDS[kind]
	title = " ".join((point_name or "").split())[:120]
	if not title:
		frappe.throw(_("Please give the point a name."))
	if not has_word.search(title):
		title = f"{title} {word}"
	lat, lon = flt(lat), flt(lon)
	if not (-90 <= lat <= 90 and -180 <= lon <= 180) or not (lat and lon):
		frappe.throw(_("The checkpoint has no valid position."))

	key = f"{norm(title)}|{lat:.5f}|{lon:.5f}"[:255]
	existing = frappe.db.get_value("KMZ Point", {"dedupe_key": key}, "name")
	if not existing:
		point = frappe.get_doc({
			"doctype": "KMZ Point", "point_name": title, "gis": doc.gis or None,
			"latitude": lat, "longitude": lon, "dedupe_key": key,
			"node_folder": _("Added on route of {0}").format(doc.name)[:140],
			"source_file": _("Route drawing")[:140],
		})
		point.insert(ignore_permissions=True)
		existing = point.name
		doc.add_comment("Info", _("Added KMZ point {0} ({1}) from the route drawing map").format(
			frappe.bold(title), _(kind)))
	types = kmz_pin_types()
	t = types[pin_type_index(types, title)]
	return {"name": existing, "title": title, "type": t["label"], "colour": t["colour"]}


# Date: 2026-12-10
@frappe.whitelist(methods=["POST"])
def save_drawn_route(name, points, links=None):
	"""Save the route drawn on the form's map (user: "give option to map point on map and already have
	start and end point on it"): points = [[lat, lon], ...] from the A end through the checkpoints to the
	B end. It is stored as a KMZ Route named "<End Location> to <B end>" (one per work order, updated
	when drawn again) and becomes this work order's KMZ Route; its length is the KMZ Route Length.
	2026-12-10 (user: "if I connect to an already existing checkpoint it will be the same point, right?"
	-> "add all three"): links = the KMZ Point name for each point snapped to one (None otherwise). Such a
	checkpoint takes the KMZ Point's own position, is listed in the route's "checkpoints" property
	(index, kmz_point, title, type), and the work order's Route Via lists them."""
	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("write")
	points = frappe.parse_json(points) if isinstance(points, str) else points
	links = (frappe.parse_json(links) if isinstance(links, str) else links) or []
	types = kmz_pin_types()
	coords, checkpoints = [], []
	for i, p in enumerate(points or []):
		lat, lon = flt(p[0]), flt(p[1])
		if not (-90 <= lat <= 90 and -180 <= lon <= 180) or not (lat or lon):
			frappe.throw(_("A point on the route is not a valid position."))
		# the two ends are the work order's own positions, never a KMZ Point
		info = kmz_point_info(links[i], types) if 0 < i < len(points) - 1 and i < len(links) and links[i] else None
		if info:
			lat, lon = info["lat"], info["lon"]
			checkpoints.append({"index": i, "kmz_point": info["name"], "title": info["title"], "type": info["type"]})
		coords.append([lon, lat])  # GeoJSON order
	if len(coords) < 2:
		frappe.throw(_("The route needs at least its two ends."))
	b_end = doc.get("final_b_end") or doc.get("new_b_end") or doc.get("b_end") or _("B end")
	route_name = f"{(doc.end_location or doc.name).strip()} to {b_end}"[:140]
	location = json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature",
		"properties": {"name": route_name, "checkpoints": checkpoints},
		"geometry": {"type": "LineString", "coordinates": coords}}]})
	doc.route_via = route_via_text(checkpoints, len(coords) - 2)
	key = drawn_route_key(doc.name)
	existing = frappe.db.get_value("KMZ Route", {"dedupe_key": key})
	route = frappe.get_doc("KMZ Route", existing) if existing else frappe.new_doc("KMZ Route")
	route.update({"route_name": route_name, "a_end": doc.end_location, "b_end": b_end, "gis": doc.gis,
		"location": location, "source_file": _("Drawn on work order {0}").format(doc.name), "dedupe_key": key})
	# the user may edit this work order; KMZ Route itself is often read-only for field roles
	route.save(ignore_permissions=True)
	doc.kmz_route = route.name
	doc.kmz_route_length = route.length_m
	# 2026-12-10: write permission on this work order was checked above; KMZ Route is on the Project Head's
	# permission level, so a normal save would quietly drop the link for an Area Manager who drew the route
	doc.save(ignore_permissions=True)
	return {"kmz_route": route.name, "length_m": route.length_m, "via": len(checkpoints)}


# Date: 2026-12-10
def route_via_text(checkpoints, total):
	"""Route Via on the work order: counts per pin type, then the order of the KMZ points, e.g.
	"Tree 2 · Encloser / JC 1 (3 of 5 checkpoints on KMZ points)" and
	"A end → Festival apt encloser (Encloser / JC) → Tree (Tree) → … → B end"."""
	if not checkpoints:
		return _("No checkpoint on a KMZ point ({0} checkpoints drawn).").format(total) if total else None
	counts = {}
	for c in checkpoints:
		counts[c["type"]] = counts.get(c["type"], 0) + 1
	head = " · ".join(f"{t} {n}" for t, n in counts.items())
	head += " " + _("({0} of {1} checkpoints on KMZ points)").format(len(checkpoints), total)
	names = " → ".join(f"{c['title']} ({c['type']})" if c["title"] != c["type"] else c["title"] for c in checkpoints)
	return f"{head}\n{_('A end')} → {names} → {_('B end')}"


# Date: 2026-12-10
def section_name_of(doc):
	"""Automatic Section Name: "<End Location> to <B end>", or None while either end is missing."""
	a = " ".join((doc.get("end_location") or "").split())
	b = " ".join((doc.get("final_b_end") or doc.get("new_b_end") or doc.get("b_end") or "").split())
	return f"{a} to {b}"[:140] if a and b else None


# Date: 2026-12-14
def stopped_locked_fields(meta):
	"""The fields locked while A End Permission is "No": every field after it on the form that a person
	can edit (not read-only / hidden / virtual, no layout or buttons), except STOPPED_OPEN_FIELDS. The
	form JS (stopped_fields) uses the same rule to make them read-only."""
	order = [df.fieldname for df in meta.fields]
	if "a_end_permission" not in order:
		return []
	return [
		df for df in meta.fields[order.index("a_end_permission") + 1:]
		if df.fieldtype not in LAYOUT_FIELDTYPES and df.fieldname not in STOPPED_OPEN_FIELDS
		and not (df.read_only or df.hidden or df.is_virtual)
	]


# Date: 2026-12-10
# Stages at which the work is physically done (fiber work and splicing finished), so the KMZ can be approved
# 2026-12-19: "AT & HOTO by Accounts" (was "... by Project Head")
# 2026-12-31: the AT & HOTO stage is the Senior O&M Manager's now (STAGE_AT_HOTO)
KMZ_APPROVAL_STAGES = ("Final Details by Project Head", STAGE_AT_HOTO, "Billing by Accounts")
KMZ_APPROVER_ROLES = ("Project Head", "System Manager")


@frappe.whitelist(methods=["POST"])
def approve_kmz(name):
	"""The form's "Approve KMZ" button (user: "when Project Head will approve KMZ that date will be
	counted as work order completion date"). Only the Project Head (or System Manager), only with a KMZ
	Route or KMZ File, and only once fiber work and splicing are done (KMZ_APPROVAL_STAGES), so an early
	approval cannot skip those stages. Sets KMZ Approved Date / By, ticks KMZ Done and makes the approval
	date the Work Completed Date (which, as before, also fills an empty Handover Date and lets the work
	order go on to AT & HOTO with "Mark RFS Done")."""
	if not set(KMZ_APPROVER_ROLES) & set(frappe.get_roles()):
		frappe.throw(_("Only the Project Head can approve the KMZ."), frappe.PermissionError)
	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("write")
	if doc.kmz_approved_date:
		frappe.throw(_("The KMZ was already approved on {0}.").format(frappe.format(doc.kmz_approved_date, {"fieldtype": "Date"})))
	if not (doc.kmz_route or doc.kmz_file):
		frappe.throw(_("Attach the KMZ File or draw / pick the KMZ Route first."))
	if doc.stage not in KMZ_APPROVAL_STAGES:
		frappe.throw(_("The KMZ can be approved once fiber work and splicing are done (stage {0}). Now: {1}.").format(
			frappe.bold(_("Final Details by Project Head")), frappe.bold(doc.stage)))
	today = getdate()
	doc.kmz_approved_date = today
	doc.kmz_approved_by = frappe.session.user
	doc.kmz_done = 1
	# the approval day counts as the work order's completion only when none is set: since 2026-12-31 the Area
	# Manager's send to the Project Head (splicing photos approved) sets it first (send_to_next_stage)
	set_date = not doc.work_completed_date
	if set_date:
		doc.work_completed_date = today
	doc.save()
	doc.add_comment("Info", _("KMZ approved; Work Completed Date set to {0}").format(frappe.format(today, {"fieldtype": "Date"}))
		if set_date else _("KMZ approved"))
	return {"date": str(today), "stage": doc.stage}


# 2026-12-22: KML line styles for download_kmz, by the Route Map line's name (KML colour is aabbggrr):
# planned straight line orange, road route blue, the KMZ route (any other line) red and thicker.
KML_LINE_STYLES = {"planned": ("ff0b9ef5", 3), "road": ("ffeb6325", 4), "route": ("ff2626dc", 5)}


@frappe.whitelist()
def download_kmz(name):
	"""2026-12-22: the form's "Download KMZ" (user: "give option to download kmz"). Builds a .kmz from the
	saved Route Map, the same picture the form shows: A end and B end pins, the planned / road route and the
	work order's KMZ Route, so it opens in Google Earth / Maps. Read permission is enough: it gives out
	nothing the form does not already show."""
	from emp_tracking.ftth.logic import PLANNED_LINE, ROAD_LINE

	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("read")
	try:
		geo = json.loads(doc.route_map) if isinstance(doc.route_map, str) else (doc.route_map or {})
	except ValueError:
		geo = {}
	features = (geo or {}).get("features") or []
	if not features:
		frappe.throw(_("This work order has no Route Map yet: fill the End / B End Lat, Long or draw the KMZ route first."))

	placemarks = []
	for f in features:
		geom = f.get("geometry") or {}
		title = escape(str((f.get("properties") or {}).get("name") or ""))
		coords = geom.get("coordinates") or []
		if geom.get("type") == "Point" and len(coords) >= 2:
			placemarks.append(f"<Placemark><name>{title}</name><Point><coordinates>{coords[0]},{coords[1]},0"
							  "</coordinates></Point></Placemark>")
		elif geom.get("type") == "LineString" and len(coords) >= 2:
			raw = (f.get("properties") or {}).get("name")
			style = "planned" if raw == PLANNED_LINE else "road" if raw == ROAD_LINE else "route"
			points = " ".join(f"{c[0]},{c[1]},0" for c in coords if len(c) >= 2)
			placemarks.append(f"<Placemark><name>{title}</name><styleUrl>#{style}</styleUrl><LineString>"
							  f"<tessellate>1</tessellate><coordinates>{points}</coordinates></LineString></Placemark>")

	styles = "".join(f'<Style id="{key}"><LineStyle><color>{colour}</color><width>{width}</width></LineStyle></Style>'
					 for key, (colour, width) in KML_LINE_STYLES.items())
	label = section_name_of(doc) or doc.end_location or doc.name  # "<A end> to <B end>"
	kml = ('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document>'
		   f"<name>{escape(f'{doc.name} - {label}')}</name>{styles}{''.join(placemarks)}</Document></kml>")

	# A KMZ is a zip with the KML inside as doc.kml
	buf = io.BytesIO()
	with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
		z.writestr("doc.kml", kml)
	safe = re.sub(r"[^\w\-]+", "_", f"{doc.name} {label}").strip("_")[:120]
	frappe.local.response.filename = f"{safe}.kmz"
	frappe.local.response.filecontent = buf.getvalue()
	frappe.local.response.type = "download"


@frappe.whitelist()
def send_to_next_stage(name):
	"""2026-12-10: the form's "Send to ..." button. The work order is already saved; this moves it to the
	stage its data allows and marks it sent, so ftth_stages.on_update tells whoever acts next."""
	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("write")
	# 2026-12-10: A End Permission "No" stops the work order: nothing is sent to anyone
	if doc.a_end_permission == "No" and doc.issue_type != "Cancelled":
		frappe.throw(_("A End Permission is No: the work order is stopped and cannot be sent. Set it to Yes "
					   "once the A end permission is received."), title=_("A End permission refused"))
	# 2026-12-23: after Splicing the Area Manager checks the splicing photos and sends the work order to the
	# Project Head (user: "area manager should check photos and send to project head"); the Splicing Team
	# does not send it on itself
	if doc.stage == STAGE_SPLICING and not set(frappe.get_roles()) & SPLICING_CHECK_ROLES:
		frappe.throw(_("The Area Manager checks the splicing photos and sends this work order to the Project Head."),
					 frappe.PermissionError)
	before = (doc.stage, cint(doc.stage_sent))
	doc.flags.send_stage = True
	doc.save()
	if (doc.stage, cint(doc.stage_sent)) == before:
		frappe.msgprint(_("Nothing new to send: the work order is still at {0}.").format(frappe.bold(doc.stage)),
						indicator="orange")
		return {"stage": doc.stage, "sent": 0, "to": []}
	# 2026-12-31: Splicing -> Final Details is the Area Manager's approval of the splicing photos (only they may
	# send from Splicing, see above); that day is the Work Completed Date (user's request). Set after the save on
	# purpose: in logic.compute_stage a Work Completed Date counts as finished work, so set before the save the work
	# order would jump past the Project Head straight to AT & HOTO. A date already there (imported, typed) is kept.
	if before[0] == STAGE_SPLICING and doc.stage == STAGE_FINAL and not doc.work_completed_date:
		today = getdate()
		doc.db_set("work_completed_date", today, update_modified=False)
		doc.add_comment("Info", _("Splicing photos approved and sent to the Project Head; Work Completed Date set to {0}").format(
			frappe.format(today, {"fieldtype": "Date"})))
	# 2026-12-19: who it went to, for the form's "Sent" confirmation (user: "after clicking on sent to
	# area manager it should give acknowledgement"); the same people ftth_stages.on_update notifies
	from emp_tracking.ftth_stages import stage_users

	# 2026-12-19: not the sender themselves (on_update does not notify them either), e.g. a Fiber Team login
	# moving its own team's work order to Fiber Work
	to = [frappe.utils.get_fullname(u) for u in stage_users(doc) if u and u != frappe.session.user]
	return {"stage": doc.stage, "sent": 1, "to": to}


@frappe.whitelist()
def preview_wo_number(wo_number):
	"""Used by the form to show WO ID / date / segment while typing."""
	info = parse_wo_number(wo_number)
	info["existing"] = frappe.db.get_value("FTTH Work Order", {"wo_id": info["wo_id"]}) if info["wo_id"] else None
	return info


# Date: 2026-12-02
def b_end_location(b_end, gis=None, exclude=None):
	"""Coordinates of the B End building: {"building", "lat_long", "source", "point"} or None.
	The ODF words are dropped first (logic.b_end_building). Looked up by exact building name (case
	does not matter) in KMZ Point, then FTTH Master Data (End Location Name), then other FTTH Work
	Orders (End Location); within each, a row on the work order's GIS wins."""
	building = b_end_building(b_end)
	if not building:
		return None
	gis = (gis or "").strip().upper()

	def pick(rows):
		rows = [r for r in rows if r.lat is not None]
		on_gis = [r for r in rows if gis and (r.gis or "").strip().upper() == gis]
		return (on_gis or rows or [None])[0]

	# 2026-12-02: the building's pin, else its encloser pin ("<Building> Encloser"; for an ODF code
	# like "S6F07" the node's "S6F Encloser"), tried in that order (logic.b_end_pin_names).
	for pin_name in b_end_pin_names(building):
		pins = frappe.get_all("KMZ Point", filters={"point_name": pin_name},
							  fields=["name", "point_name", "latitude as lat", "longitude as lon", "gis"], limit=50)
		best = pick([frappe._dict(r, lat=r.lat if r.lat and r.lon else None) for r in pins])
		if best:
			return {"building": best.point_name, "lat_long": f"{best.lat:.7f}, {best.lon:.7f}",
					"source": "KMZ Point", "point": best.name}

	sources = (("FTTH Master Data", "end_location_name", "end_location_lat_long"),
			   ("FTTH Work Order", "end_location", "end_lat_long"))
	for doctype, name_field, ll_field in sources:
		filters = {name_field: building, ll_field: ["is", "set"]}
		if doctype == "FTTH Work Order" and exclude:
			filters["name"] = ["!=", exclude]
		rows = frappe.get_all(doctype, filters=filters, fields=["name", f"{ll_field} as ll", "gis"], limit=50)
		for r in rows:
			r.lat, r.lon = parse_lat_long(r.ll)
		best = pick(rows)
		if best:
			return {"building": building, "lat_long": f"{best.lat}, {best.lon}", "source": doctype}
	return None


@frappe.whitelist()
def find_b_end_location(b_end, gis=None, name=None):
	"""Form: B End coordinates right after Extract & Fill / typing the B End (same as on save)."""
	frappe.has_permission("FTTH Work Order", "read", throw=True)
	return b_end_location(b_end, gis, name)


# Date: 2026-12-02
def update_site_aging():
	"""Daily (hooks.py scheduler) and once from a patch: refresh both site agings of every work order
	in one SQL update, without touching 'modified'. Same rule as logic.derive(): days from the WO
	Received Date to the closure date, or to today while the site is open; none for cancelled sites
	or a received date after the end date (stored as 0: Int columns cannot be NULL)."""
	for column, closure in (("aging_financial", "financial_closure_date"), ("aging_final", "final_closure_date")):
		frappe.db.sql(f"""
			update `tabFTTH Work Order`
			set `{column}` = case
				when `stage` = 'Cancelled' or `wo_received_date` is null
					or `wo_received_date` > coalesce(`{closure}`, curdate()) then 0
				else datediff(coalesce(`{closure}`, curdate()), `wo_received_date`)
			end""")
	frappe.db.commit()


# Date: 2026-12-04
# Date: 2026-12-29
def number_of(person):
	"""Phone number of a person named on the GIS Node (Field Staff name): the Field Staff's Contact No, else the
	mobile (cell_number) of the Field Staff's Employee; "" when neither is set."""
	person = (person or "").strip()
	if not person:
		return ""
	staff = frappe.db.get_value("Field Staff", person, ["contact_no", "employee"], as_dict=True)
	if not staff:
		return ""
	if staff.contact_no:
		return staff.contact_no
	return (frappe.db.get_value("Employee", staff.employee, "cell_number") if staff.employee else None) or ""


def login_of(person):
	"""Login of a person named on the GIS Node (Field Staff name): the Field Staff's Employee's User
	ID, else the one enabled user with that full name (the rule used since 2026-10-29), else None."""
	person = (person or "").strip()
	if not person:
		return None
	employee = frappe.db.get_value("Field Staff", person, "employee")
	user = frappe.db.get_value("Employee", employee, "user_id") if employee else None
	if user and frappe.db.get_value("User", user, "enabled"):
		return user
	users = frappe.get_all("User", filters={"full_name": person, "enabled": 1}, pluck="name")
	return users[0] if len(users) == 1 else None


# Date: 2026-12-31
def refill_logins(persons=None):
	"""Fill an EMPTY Manager (Login) / Area Manager (Login) on saved work orders, by the same rules as on save
	(login_of; for the Area Manager also the Team Area fallback, team_area_login), without saving them (no
	modified date, stage or notifications touched). `persons`: Field Staff names to do (None = every work order).
	User (screenshot of Manager (Login) / Area Manager (Login) left empty): "this should be auto filled". A login
	was only looked up when the work order was saved, so work orders saved before a person got a login stayed
	empty (main, 2026-12-31: 2,970 / 2,993 empty). A login picked by hand is never replaced. Returns the count."""
	if persons is not None:
		persons = [p for p in {cstr(p).strip() for p in persons} if p]
		if not persons:
			return 0
	count = 0
	for field, login_field in (("manager", "manager_user"), ("area_manager", "area_manager_user")):
		filters = [[login_field, "is", "not set"], [field, "in", persons] if persons else [field, "is", "set"]]
		found = {}
		for wo in frappe.get_all("FTTH Work Order", filters=filters, fields=["name", field, "gis"]):
			person = wo.get(field)
			key = (person, wo.gis if field == "area_manager" else None)
			if key not in found:
				login = login_of(person)
				if not login and field == "area_manager":
					# unbound on purpose: team_area_login only reads gis and area_manager
					login = FTTHWorkOrder.team_area_login(frappe._dict(gis=wo.gis, area_manager=person))
				found[key] = login
			if found[key]:
				frappe.db.set_value("FTTH Work Order", wo.name, login_field, found[key], update_modified=False)
				count += 1
	return count


# Date: 2026-12-31
def refill_logins_for_employee(doc, method=None):
	"""doc_events Employee.on_update: the employee got a (new) User ID, so the work orders naming them as Manager or
	Area Manager with an empty login get it (refill_logins). Queued after the commit: one person can be on several
	hundred work orders."""
	if not doc.get("user_id") or not doc.has_value_changed("user_id"):
		return
	persons = frappe.get_all("Field Staff", filters={"employee": doc.name}, pluck="name") + [doc.employee_name]
	frappe.enqueue(refill_logins, persons=persons, queue="short", enqueue_after_commit=True)


# Date: 2026-12-31
@frappe.whitelist()
def logins_for(manager=None, area_manager=None, gis=None):
	"""For the form before saving (user: logins "still not coming" on a new work order): {"manager_user",
	"area_manager_user"} by the same rules as set_manager_user / set_area_manager_user on save ("" when none).
	Needs read access to work orders."""
	frappe.has_permission("FTTH Work Order", "read", throw=True)
	area_login = login_of(area_manager) if area_manager else None
	if area_manager and not area_login:
		area_login = FTTHWorkOrder.team_area_login(frappe._dict(gis=gis, area_manager=area_manager))
	return {"manager_user": login_of(manager) or "", "area_manager_user": area_login or ""}


# 2026-12-10: "Route Along" profile -> server of the public OpenStreetMap routing (routing.openstreetmap.de,
# the router behind "Directions" on openstreetmap.org; fair use, no key)
OSRM_SERVERS = {"foot-walking": "routed-foot", "driving-car": "routed-car", "cycling-regular": "routed-bike"}
OSRM_URL = "https://routing.openstreetmap.de/{server}/route/v1/driving/{a};{b}"
OSM_PROVIDER, ORS_PROVIDER = "OpenStreetMap (OSRM)", "OpenRouteService"


# Date: 2026-12-04 (2026-12-10: provider choice, OpenStreetMap OSRM by default)
def road_route(start, end):
	"""([[lon, lat], ...], metres) of the way from start to end (lat, lon) along the roads, with the
	FTTH Settings (OH Settings) provider and profile: OpenRouteService when chosen and its key is set,
	else the public OpenStreetMap OSRM routing (no key; also used when OpenRouteService fails).
	None when the request fails (logged in Error Log, never stops the save)."""
	settings = frappe.get_cached_doc("FTTH Settings")
	profile = settings.get("road_route_profile") or "foot-walking"
	if (settings.get("road_route_provider") or OSM_PROVIDER) == ORS_PROVIDER and settings.get("ors_api_key"):
		found = ors_road_route(settings, profile, start, end)
		if found:
			return found
	return osrm_road_route(profile, start, end)


# Date: 2026-12-10
def osrm_road_route(profile, start, end):
	"""Route from the public OpenStreetMap OSRM servers. They ask for a User-Agent naming the app and
	at most about one request a second; the work order asks only when its ends change, so this is
	a few requests a day."""
	server = OSRM_SERVERS.get(profile, "routed-foot")
	a = f"{flt(start[1], 6)},{flt(start[0], 6)}"  # OSRM takes lon,lat
	b = f"{flt(end[1], 6)},{flt(end[0], 6)}"
	try:
		r = requests.get(
			OSRM_URL.format(server=server, a=a, b=b),
			params={"overview": "full", "geometries": "geojson"},
			headers={"User-Agent": "emp_tracking-ftth-road-route/1.0 (Frappe app)"},
			timeout=15,
		)
		r.raise_for_status()
		data = r.json()
		if data.get("code") != "Ok" or not data.get("routes"):
			return None  # no road between the two ends (e.g. a point off the map)
		route = data["routes"][0]
		return route["geometry"]["coordinates"], round(flt(route.get("distance")))
	except Exception:
		frappe.log_error(title="FTTH road route (OpenStreetMap OSRM) failed")
		return None


# Date: 2026-12-04 (body of the former road_route, 2026-12-10 split out)
def ors_road_route(settings, profile, start, end):
	"""Route from OpenRouteService's directions API with the settings' key."""
	api_key = settings.get_password("ors_api_key", raise_exception=False)
	if not api_key:
		return None
	try:
		r = requests.post(
			f"https://api.openrouteservice.org/v2/directions/{profile}/geojson",
			json={"coordinates": [[flt(start[1]), flt(start[0])], [flt(end[1]), flt(end[0])]]},
			headers={"Authorization": api_key, "Content-Type": "application/json"},
			timeout=15,
		)
		r.raise_for_status()
		feature = r.json()["features"][0]
		coords = feature["geometry"]["coordinates"]
		metres = flt(feature["properties"]["summary"].get("distance"))
		return coords, round(metres)
	except Exception:
		frappe.log_error(title="FTTH road route (OpenRouteService) failed")
		return None


# Date: 2026-12-04
@frappe.whitelist()
def b_end_choices(txt=None):
	"""B End Location dropdown: buildings of work orders already RFS (an existing RFS ODF) and B ends
	used before, matching what is typed (up to 20)."""
	frappe.has_permission("FTTH Work Order", "read", throw=True)
	like = f"%{(txt or '').strip()}%"
	rfs = frappe.get_all("FTTH Work Order", filters=[["end_location", "like", like], ["rfs_date", "is", "set"]],
						 pluck="end_location", distinct=True, order_by="end_location asc", limit=20)
	used = frappe.get_all("FTTH Work Order", filters=[["b_end", "like", like]], pluck="b_end", distinct=True,
						  order_by="b_end asc", limit=20)
	names = list(dict.fromkeys(n.strip() for n in rfs + used if n and n.strip()))
	return names[:20]


# Date: 2026-12-04
@frappe.whitelist()
def b_end_from_nearest_odf(nearest_odf=None):
	"""The building name the form puts in B End Location when Nearest ODF / JC is typed."""
	return b_end_from_odf(nearest_odf)
