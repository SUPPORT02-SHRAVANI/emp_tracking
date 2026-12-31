# Copyright (c) 2026, Frappe Technologies and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Complaint Information: server code
#
# How this file works
#   Runs on the server every time a complaint is saved, and serves the mobile app.
#     1. validate() fills empty fields from the chosen LINKID (Network Link) and Site, and
#        checks that both are on the complaint's node.
#     2. It then enforces the operator rules: only Airtel has an incident number, and each
#        operator allows only its own complaint types.
#     3. field_job_action() lets a Rider or Splicer accept or reject an assigned complaint
#        from the EmployeeTracker mobile app.
#
# Change log
#   2026-09-26  File created with the doctype.
#   2026-09-30  Complaint logic added (fill from link, operator rules, mobile accept/reject).
#               Date taken from the git commit "complaint type added".
#   2026-10-07  fill_from_site() added with the Site master (one node has many sites).
#   2026-10-07  Added this header, a description on every function, and a date on each.
#   2026-10-08  Node ID links to the Node master. The Site field is the Society / Building;
#               society_name is a hidden copy of the Site's name.
#   2026-10-09  OH maintenance flow (client's complaint sheet):
#               - Operators Gazon, GBPS, Powergrid, Jio, Sumashilp, Hathway, Other; link types
#                 ILL, LMC and Transport for Airtel and Vodafone.
#               - Registered By / Closed By (NOC executive) and the Team Leader filled in.
#               - Times stamped by the workflow: Call Assigned (team assigned), EVisions closed
#                 (Fiber Restored), Company closed (Confirm Restored, editable).
#                 (2026-12-30: EVisions closed on Inform Operator, Company closed on Fiber Restored; see below.)
#               - Link Status follows the workflow step (NOC can still pick a finer status).
#               - Worked out on save: delay in aligning the team, EVisions / Company MTTR,
#                 SLA In/Out (4 hours), waiting for confirmation, aging.
#               - update_open_aging() runs hourly (hooks.py) for open complaints.
#   2026-11-26  Unique Cut field (NOC sheet UNIQUE CUT): left blank, set_unique_cut() fills it with
#               the Complaint Code (or the record name), so every complaint counts as one cut in
#               the NOC reports (emp_tracking/noc_reports.py).
#   2026-11-26  Form in tabs (user's request, .json only): Complaint / Location / Assignment /
#               Closure & SLA; Time & SLA no longer collapsed (it has its own tab).
#   2026-11-26  Vendor assigned -> no Rider / Splicer (user's request): the four person fields are
#               hidden on the form and cleared when a vendor is newly set (clear_people_for_vendor).
#   2026-10-09  Transport removed as a link type: the client counts it as Backbone.
#   2026-11-27  Area and Area Manager (Field Staff) from the node's EVision team area, Area 1-6
#               (set_team_area_manager); the old User field is "Area Manager (Login)".
#   2026-11-27  SLA hours from EVision Settings (was fixed at 4).
#   2026-11-28  NOC flow check: no team and no vendor -> the EVisions team of the team area
#               (set_default_team); an empty Link Status takes its workflow step's one.
#   2026-11-28  get_unique_cuts(): the Unique Cut dropdown (several operator complaints that are one
#               EVision cut share one Unique Cut; user's request).
#   2026-11-30  get_unique_cuts(txt): typing searches every existing cut; get_cut_complaints(): the
#               complaints of one cut, shown under the field.
#   2026-11-30  field_job_action(): the 2nd Rider / 2nd Splicer may accept or reject too (they get the
#               phone notification, emp_tracking/complaint_push.py).
#   2026-12-12  Area is the locality (from the message's society line); the node only sets the team
#               area (set_team_area_manager). Rider is called Assistant Splicer (user's request; the
#               field names rider / second_rider stay).
#   2026-12-12  2nd Team Area (set_second_team_area): a complaint lying between two team areas gets the
#               other area and its manager, so both Area Managers are notified (complaint_push.py).
#   2026-12-15  field_job_rfo() / field_job_rfo_options(): the Splicer / Assistant Splicer fill in
#               Reason for Outage (RFO) and RFO Type from the mobile app, with the doctype's dropdowns.
#   2026-12-15  Assigned Vendor comes from the LINKID only when the LINKID is set or changed
#               (fill_from_link); a vendor NOC clears is no longer put back on save.
#   2026-12-15  A End Photo / B End Photo (Attach Image, Restoration & Closure) and field_job_photo():
#               the Splicer / Assistant Splicer upload them from the mobile app.
#   2026-12-15  Fixes from the field-flow test run on newsite (security / input checks):
#               - _field_job_doc(): one person check for the three app methods; an empty or null
#                 employee no longer matches an empty 2nd Rider / 2nd Splicer slot.
#               - _clean_param(): missing, list / dict, or over-long parameters get a clear refusal
#                 instead of a 500 (TypeError / ProgrammingError).
#               - field_job_photo() takes the File's name from upload_file (not its URL) and accepts
#                 only a recent upload by the same API user, with an image URL and image content,
#                 whose bytes are not already another document's file. The response and comment use
#                 the cleaned end (A / B).
#   2026-12-15  Second fix round (re-test findings): field_job_photo() receives the image itself
#               (multipart "file"), checks its content with Pillow and creates the File attached to the
#               complaint, so no other upload can be claimed; the previous photo of that end is deleted.
#               This replaces _check_photo_file() and the File-name parameter above. An invalid RFO is
#               shortened in the refusal message.
#   2026-12-15  Photos re-encoded with Pillow (_reencode_photo, replaces _photo_extension): appended
#               data and EXIF / GPS are dropped, WEBP becomes JPEG, and a unique image comment stops
#               Frappe's content-hash de-duplication from giving the photo another file's URL.
#   2026-12-16  NOC executives' edit lock (user's request): validate() first calls check_edit_lock and
#               onload() gives the form edit_lock_info (both in complaint_edit_request.py). A restored
#               complaint, or one created before today (midnight to midnight), can be edited only with
#               the Complaint edit approver's permission; workflow actions are never held up. History
#               tab: get_complaint_history (same file) lists who did what and when. Registered On
#               (registered_on) = creation time, shown in the list (patch complaint_registered_on).
#   2026-12-16  RFO Type (and Reason for Delay) link to the RFO Type master (user: "make a master so
#               they can add more"); _select_options gives the app the master's enabled types.
#   2026-12-16  Field team photos follow Fibre Pulling Required? (user's request): Yes = A end + B end
#               photos, No = one normal photo (new field field_photo, end "P"). field_job_fibre_pulling
#               lets the field team answer Yes / No from the app. When the photos are complete the Area
#               Manager (Login) gets a notification (_notify_area_manager_photos).
#               field_job_history: for the Splicer / Assistant Splicer, what happened on this complaint
#               so far and the earlier complaints on the same route (who worked, how long, RFO, where
#               the fault was, fibre pulled, photos).
#   2026-12-19  Team Area and 2nd Team Area link to the new Team Area master (Area 1-6 moved out of
#               Area). A LINKID's Area is now always its team area, so the complaint's locality is
#               taken from it only when it names an Area (locality).
#   2026-12-26  Area Manager (Login) follows the Area Manager picked (set_login_from_manager): NOC picks
#               only the person; the login (who sees the complaint and gets the bell) comes from them.
#   2026-12-29  field_job_history: each earlier complaint also carries restored_by (who moved it to
#               Fiber Restored, else Closed By), for the app's History sheet.
#   2026-12-30  The History data is built by complaint_history_data(doc), shared by field_job_history and the
#               Area Manager's app screen (emp_tracking.app_manager_complaints). No change for the field team.
#   2026-12-30  check_restore_photos(): Fiber Restored only once the Splicer / Assistant Splicer's photos are in
#               (A end + B end for fibre pulling Yes, the one photo for No), so the Area Manager and the NOC
#               executive can check them before the NOC informs the operator (user: "after the splicer and rider
#               will upload the snap, the area manager and NOC executive will view the images and then send to
#               operator"; chose "Photos required + AM review"). Vendor complaints are left out (no splicer).
#   2026-12-30  New order after In Progress (user: "yeh flow change nahi kiya?"; chose "Drop Resolved"):
#               In Progress -> Operator Confirmation (NOC "Inform Operator", needs the photos) -> Fiber Restored
#               (NOC "Confirm Restored" once the operator says yes) -> Closed. The field team no longer presses
#               Fiber Restored; Resolved is not used any more (patch fiber_restored_after_operator).
#               EVisions closed is now stamped on Inform Operator, Company closed on Fiber Restored. Fiber
#               Restored counts as done (DONE_STATES), as Resolved did; the photo check moved to Inform Operator;
#               the field team fills the RFO / photos at Accepted and In Progress only.
#   2026-12-30  + Confirmation Pending between In Progress and Operator Confirmation (user's handwritten flow:
#               "In progress -> Confirmation pending (NOC executive) -> Operator confirmation -> Fiber Restored").
#               The complaint moves there by itself once the app's photo set is complete (_send_for_confirmation),
#               or the Area Manager / Maintenance Agent presses "Send for Confirmation" (vendor complaints, no
#               photos). The NOC executive then presses Inform Operator, or "Send Back" to In Progress. The photo
#               check and the EVisions closed stamp moved to Confirmation Pending; photos can still be replaced there.
#   2026-12-31  Geotagged field-team photos (user: "the photo which they are uploading, I want geolocation also in
#               it"; chose "Stamp + save" and "Camera only"): field_job_photo() takes the phone's GPS fix (latitude,
#               longitude, accuracy), prints it on the photo with the server's date-time, complaint, photo and person
#               (_stamp_photo, in _reencode_photo), and saves "lat, long" in A End / B End / Photo Location
#               (PHOTO_LOCATION_FIELDS). An app without the fix (older builds) still uploads; the stamp then says so.
#   2026-12-31  Confirmation Pending by button (user: "after uploading photos from splicer give button to send for
#               confirmation"): field_job_send_for_confirmation(); the last photo / the Yes-No answer no longer
#               moves the complaint on by itself. Refused before the photo set is complete.
# ---------------------------------------------------------------------------------------------

import json
import re

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.workflow import apply_workflow
from frappe.utils import cstr, get_datetime, now_datetime, time_diff_in_seconds

# Workflow actions a Rider/Splicer can take from the EmployeeTracker mobile app.
APP_ACTIONS = ("Accept", "Reject")
AWAITING_ACCEPTANCE = "Assigned to Maintenance Team"

# Complaint types each operator uses. Only Airtel gives an incident number; Railtel has no type.
# Operators not listed here (Gazon, Jio, ...) may use any type.
# 2026-10-09: ILL and LMC added for Airtel and Vodafone (Transport = Backbone).
OPERATOR_TYPES = {
	"Airtel": ("Backbone", "FTTH", "ILL", "LMC"),
	"Vodafone": ("Backbone", "Small Cell", "ILL", "LMC"),
	"Railtel": (),
}

# EVisions and company SLA: restored within this many hours = "In".
# 2026-11-27: the default only; the value used is EVision Settings > SLA (hours).
SLA_HOURS = 4

# Link Status set when the complaint reaches a workflow step.
STATE_LINK_STATUS = {
	"New": "NEED TO ASSIGN",
	"NOC Verification": "NEED TO ASSIGN",
	"Assigned to Area Manager": "NEED TO ASSIGN",
	"Rejected": "NEED TO ASSIGN",
	"Assigned to Maintenance Team": "ASSIGNED",
	"Accepted": "ASSIGNED",
	"In Progress": "WIP",
	"Fiber Restored": "RESTORED",
	"Awaiting Operator Confirmation": "CONFIRMATION PENDING",
	"Resolved": "RESTORED",
	"Confirmation Pending": "CONFIRMATION PENDING",  # 2026-12-30
}

# Steps after which the complaint is no longer open.
# 2026-12-30: + Fiber Restored, which now comes after the operator's confirmation (Resolved is no longer used)
DONE_STATES = ("Fiber Restored", "Resolved", "Closed")
# 2026-12-30: the field team's photos are in; the NOC executive checks them here (user's flow note:
# In Progress -> Confirmation Pending (NOC executive) -> Operator Confirmation -> Fiber Restored)
CONFIRM_STEP = "Confirmation Pending"
# 2026-12-30: the step the NOC sends the complaint to once the field team's photos are checked
OPERATOR_STEP = "Awaiting Operator Confirmation"
# 2026-12-30: the steps a complaint goes on to Confirmation Pending from (by hand or when the photos are complete)
WORK_STEPS = ("Accepted", "In Progress")


class ComplaintInformation(Document):
	# Date: 2026-12-16
	def onload(self):
		"""Form opened: tell the form whether it is locked for this NOC executive, and give the
		approver the pending edit requests (complaint_information.js setup_edit_lock)."""
		from emp_tracking.emp_tracking.doctype.complaint_edit_request.complaint_edit_request import edit_lock_info

		self.set_onload("edit_lock", edit_lock_info(self))

	# Date: 2026-09-30
	def validate(self):
		"""Runs before every save: fill from the link and site, then check the operator rules.

		2026-10-09: also records who registered / closed it, stamps the workflow times, moves
		the Link Status along and works out MTTR, SLA and aging.
		2026-12-16: first the NOC executives' edit lock (restored or earlier-day complaints need
		the approver's permission; workflow actions always pass), before any field is filled in.
		"""
		from emp_tracking.emp_tracking.doctype.complaint_edit_request.complaint_edit_request import check_edit_lock

		check_edit_lock(self)
		# 2026-12-16: Registered On = when it was created (shown in the list; the lock counts from it)
		if not self.registered_on:
			self.registered_on = self.creation or now_datetime()
		self.fill_from_link()
		self.fill_from_site()
		self.set_second_team_area()  # 2026-12-12
		self.set_default_team()
		self.validate_operator_fields()
		self.set_people()
		self.check_restore_photos()  # 2026-12-30
		self.stamp_workflow_times()
		self.set_times_and_sla()
		self.set_unique_cut()
		self.clear_people_for_vendor()

	# Date: 2026-12-12
	# Fields whose change means the complaint may sit somewhere else: look for a 2nd team area again.
	POSITION_FIELDS = ("node_id", "linkid", "site", "latitude", "longitude", "operator_latitude", "operator_longitude")

	def set_second_team_area(self):
		"""2nd Team Area for a complaint lying between two team areas (user: "if complaint lies
		between two areas then both area managers should be notified").

		Automatic: on a new complaint, or when its node / link / site / position changes, and only
		while NOC has not set one: the nearest other team area whose boundary is within EVision
		Settings > "Between two areas" metres of the complaint's position. NOC can set or clear it
		by hand; a cleared value is not filled again until the position changes. Its Area Manager
		(Field Staff) is always copied, and the main team area is never the 2nd one."""
		from emp_tracking.emp_tracking.doctype.area.area import area_managers, other_team_area_near
		from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

		before = self.get_doc_before_save()
		moved = not before or any(self.get(f) != before.get(f) for f in self.POSITION_FIELDS)
		if moved and not self.second_team_area and self.team_area:
			lat, lon, source = self.complaint_position()
			area, metres = other_team_area_near(lat, lon, self.team_area, setting("second_area_distance_m"))
			if area:
				self.second_team_area = area
				frappe.msgprint(_("This complaint lies {0} m from {1} ({2}), so {1}'s Area Manager is notified too.").format(
					metres, area, source), indicator="blue", alert=True)
		if self.second_team_area == self.team_area:
			self.second_team_area = None
		self.second_area_manager_staff = area_managers(self.second_team_area)[0] if self.second_team_area else None

	# Date: 2026-12-12
	def complaint_position(self):
		"""(lat, lon, where from) of the complaint, in the NOC map's order (noc_dashboard
		get_complaint_map): its own position, the operator's, its LINKID's, its Site's KMZ pin;
		then the middle of its node's KMZ pins. (None, None, None) when nothing is known."""
		def pos(lat, lon):
			lat, lon = float(lat or 0), float(lon or 0)
			return (lat, lon) if lat and lon else None

		found = pos(self.latitude, self.longitude)
		if found:
			return (*found, _("complaint position"))
		found = pos(self.operator_latitude, self.operator_longitude)
		if found:
			return (*found, _("operator's position"))
		if self.linkid:
			found = pos(*(frappe.db.get_value("Network Link", self.linkid, ["latitude", "longitude"]) or (None, None)))
			if found:
				return (*found, _("LINKID {0}").format(self.linkid))
		if self.site:
			row = frappe.db.get_value("KMZ Point", {"custom_site": self.site}, ["latitude", "longitude"])
			found = pos(*(row or (None, None)))
			if found:
				return (*found, _("building pin"))
		if self.node_id:
			pins = [p for p in (pos(a, b) for a, b in frappe.db.sql(
				"select latitude, longitude from `tabKMZ Point` where gis = %s", self.node_id)) if p]
			if pins:
				return (sum(p[0] for p in pins) / len(pins), sum(p[1] for p in pins) / len(pins),
					_("node {0}'s pins").format(self.node_id))
		return None, None, None

	# Date: 2026-11-28
	def set_default_team(self):
		"""No team and no vendor (neither from the LINKID nor chosen): the EVisions team working the
		complaint's team area (Maintenance Team > Area), e.g. Area 6 -> TEAM 6, so the complaint
		can be assigned. A team or vendor already there is never changed (NOC flow check)."""
		if self.maintenance_team or self.mapped_vendor or not self.team_area:
			return
		self.maintenance_team = frappe.db.get_value("Maintenance Team",
			{"area": self.team_area, "team_type": "RKBG", "status": "Active"}, "name")

	# Date: 2026-12-30
	def check_restore_photos(self):
		"""Moving to Fiber Restored needs the field team's photos (user: the Splicer and Assistant Splicer upload
		the snaps, then the Area Manager and the NOC executive view them and the NOC sends to the operator).
		Fibre pulling Yes: A end + B end photo; No: the one photo (PHOTO_PULLING, added from the mobile app,
		field_job_photo). Only checked on the move itself, so older restored complaints still save. A vendor
		complaint has no Splicer / Assistant Splicer to upload from the app, so it is not held up.
		2026-12-30 (later): checked on the NOC's "Inform Operator" (the move to Operator Confirmation), which now
		comes before Fiber Restored; Fiber Restored follows the operator's confirmation and needs no check.
		2026-12-30 (latest): checked on the move to Confirmation Pending (user's flow note), the step before the NOC
		executive's Inform Operator; it comes from Accepted / In Progress only, so Inform Operator needs no check."""
		if self.workflow_state != CONFIRM_STEP or self.maintenance_responsibility == "Vendor":
			return
		before = self.get_doc_before_save()
		if before and before.workflow_state == CONFIRM_STEP:
			return
		if self.fibre_pulling_required not in PULLING_CHOICES:
			frappe.throw(_("Confirmation Pending needs the field team's photos first: the Splicer / Assistant Splicer "
				"answers Fibre Pulling Required? and adds the photos in the mobile app."), title=_("Photos missing"))
		if not _photos_done(self):
			frappe.throw(_("Confirmation Pending needs the field team's photos first: {0}. The Splicer / Assistant "
				"Splicer adds them in the mobile app.").format(
				_("A end and B end photo") if self.fibre_pulling_required == "Yes" else _("one photo of the work")),
				title=_("Photos missing"))

	# Date: 2026-11-26
	def clear_people_for_vendor(self):
		"""A vendor sends its own people, so no Rider / Splicer is assigned on a vendor complaint
		(user's request; the form hides those fields). Only done when the vendor is newly set, so
		the 39 old closed complaints that name both keep their history on a re-save."""
		if not self.mapped_vendor or not (self.is_new() or self.has_value_changed("mapped_vendor")):
			return
		for field in ("rider", "splicer", "second_rider", "second_splicer"):
			self.set(field, None)

	# Date: 2026-11-26
	def set_unique_cut(self):
		"""Several complaints on one fibre cut share a Unique Cut (typed by NOC). With none typed,
		the complaint is its own cut: its Complaint Code, or its name before a code exists."""
		self.unique_cut = (self.unique_cut or "").strip() or self.complaint_code or self.name

	# Date: 2026-10-09
	def set_people(self):
		"""Registered By on creation, Closed By on closing (both the NOC user's name), and the team leader."""
		if not self.registered_by:
			self.registered_by = frappe.utils.get_fullname(self.owner or frappe.session.user)
		if self.workflow_state == "Closed" and not self.closed_by:
			self.closed_by = frappe.utils.get_fullname(frappe.session.user)
		self.team_leader_name = (
			frappe.db.get_value("Maintenance Team", self.maintenance_team, "team_leader_name") if self.maintenance_team else None
		)

	# Date: 2026-10-09
	def stamp_workflow_times(self):
		"""When the workflow step changes: stamp its time and move the Link Status along."""
		# 2026-11-28 (NOC flow check): a complaint that never had a Link Status (imported, or made
		# before this rule) gets its step's one, even when the step did not change
		# (a brand new complaint has no workflow state yet here; the workflow sets "New" after validate)
		if not self.link_status and (self.workflow_state or "New") in STATE_LINK_STATUS:
			self.link_status = STATE_LINK_STATUS[self.workflow_state or "New"]
		before = self.get_doc_before_save()
		previous = before.workflow_state if before else None
		if self.workflow_state == previous:
			return
		now = now_datetime()
		if self.workflow_state == AWAITING_ACCEPTANCE and not self.call_assigned_on:
			self.call_assigned_on = now
		# 2026-12-30: new order. EVisions closed = the NOC sends it to the operator (field work done and checked);
		# Company closed = Fiber Restored, after the operator's yes. A complaint that skips a step still gets both.
		# 2026-12-30 (latest): EVisions closed from Confirmation Pending, when the field team's work is in
		if self.workflow_state in (CONFIRM_STEP, OPERATOR_STEP, "Fiber Restored") and not self.evision_closed_on:
			self.evision_closed_on = now
		if self.workflow_state in ("Fiber Restored", "Resolved") and not self.company_closed_on:
			self.company_closed_on = now
		if self.workflow_state in STATE_LINK_STATUS:
			self.link_status = STATE_LINK_STATUS[self.workflow_state]
		if self.workflow_state == "Closed" and self.request_type == "Termination":
			self.link_status = "TERMINATION CLOSE"

	# Date: 2026-10-09
	def set_times_and_sla(self):
		"""Durations (in seconds) from the received time, and SLA In/Out against SLA_HOURS."""
		received = self.complaint_date_and_time
		self.delay_in_assigning = seconds_between(received, self.call_assigned_on)
		self.evision_mttr = seconds_between(received, self.evision_closed_on)
		self.company_mttr = seconds_between(received, self.company_closed_on)
		self.waiting_for_confirmation = seconds_between(self.evision_closed_on, self.company_closed_on)
		self.evision_sla = sla(self.evision_mttr)
		self.company_sla = sla(self.company_mttr)
		if self.workflow_state in DONE_STATES:
			self.aging = self.company_mttr or self.evision_mttr
		else:
			self.aging = seconds_between(received, now_datetime())
		if self.workflow_state == "Closed" and not (self.rfo and self.rfo_type):
			frappe.throw(_("Fill Reason for Outage (RFO) and RFO Type before closing"))

	# Date: 2026-10-07 (added with the Site master: one node has many sites)
	def fill_from_site(self):
		"""The Society / Building (Site) belongs to one node: check it against the Node ID.

		Stops the save if the site is on a different node than the complaint. Otherwise fills
		the Node ID when empty and copies the site's name into the hidden society_name.
		2026-10-08: with no Site, a building name from the LINKID that matches a site on the
		node sets it; society_name now always follows the Site.
		"""
		if not self.site and self.node_id and self.society_name:
			self.site = frappe.db.get_value("Site", {"node": self.node_id, "site_name": self.society_name}, "name")
		if not self.site:
			return
		site = frappe.db.get_value("Site", self.site, ["site_name", "node"], as_dict=True)
		if not site:
			return
		if self.node_id and (site.node or "").upper() != self.node_id:
			frappe.throw(
				_("Site {0} is on node {1}, but this complaint is for node {2}. Pick a site on node {2}.").format(
					site.site_name, site.node or _("(none)"), self.node_id
				)
			)
		if not self.node_id and site.node:
			self.node_id = site.node.upper()
		self.society_name = site.site_name

	# Date: 2026-09-30
	def fill_from_link(self):
		"""Copy what the LINKID's Network Link knows into fields NOC left empty."""
		if self.node_id:
			self.node_id = self.node_id.strip().upper()
		if self.linkid:
			link = frappe.db.get_value(
				"Network Link", self.linkid, ["network_type", "section", "society_building", "area", "node_id", "mapped_vendor"],
				as_dict=True,
			)
			if link:
				# The LINKID must be on the node named in the operator's message.
				if self.node_id and (link.node_id or "").upper() != self.node_id:
					frappe.throw(
						_("LINKID {0} is on node {1}, but this complaint is for node {2}. Pick a link on node {2}.").format(
							self.linkid, link.node_id or _("(none)"), self.node_id
						)
					)
				if not self.node_id and link.node_id:
					self.node_id = link.node_id.upper()
				allowed = OPERATOR_TYPES.get(self.operatorcustomer)
				if not self.complaint_type and link.network_type and (allowed is None or link.network_type in allowed):
					self.complaint_type = link.network_type
				if not self.section and link.section:
					self.section = link.section
				if not self.society_name and link.society_building:
					self.society_name = link.society_building
				# 2026-12-12: the Area is a locality; a link filed under a team area (Area 1-6) gives none
				# 2026-12-19: team areas are the Team Area master, so "a locality" = an existing Area
				if not self.area and link.area and frappe.db.exists("Area", link.area):
					self.area = link.area
				# 2026-12-15: the link's vendor only when the LINKID is set or changed (this replaces the
				# field's fetch_from + fetch_if_empty, which put the vendor back on every save after NOC
				# had cleared it). A vendor cleared on the same LINKID stays cleared.
				if not self.mapped_vendor and link.mapped_vendor and self.has_value_changed("linkid"):
					self.mapped_vendor = link.mapped_vendor
		self.set_team_area_manager()
		self.set_login_from_manager()  # 2026-12-26
		if self.area and not self.area_manager and not self.area_manager_staff:
			self.area_manager = frappe.db.get_value("Area", self.area, "area_manager")

	# Date: 2026-12-26
	def set_login_from_manager(self):
		"""Area Manager (Login) follows the Area Manager picked on the complaint (user: "no need to select
		login when selected area manager and clicked send to area manager it should go to area manager").
		The login decides who sees the complaint and who gets the bell, so it is set from the person
		(area.login_of_manager) whenever the person changes, or when it is empty. A person with no login
		leaves it empty rather than keeping the previous manager's."""
		from emp_tracking.emp_tracking.doctype.area.area import login_of_manager

		if not self.area_manager_staff:
			return
		before = self.get_doc_before_save()
		staff_changed = not before or before.area_manager_staff != self.area_manager_staff
		if staff_changed or not self.area_manager:
			self.area_manager = login_of_manager(self.area_manager_staff)

	# Date: 2026-11-27
	def set_team_area_manager(self):
		"""Area and Area Manager from the node's EVision team area (Area 1-6), user's request
		"assign area manager according to area in complaint". The node decides, as a link's own
		area may lie just over a boundary. The manager follows the area; the login (area_manager)
		is only filled when empty, so NOC can still pick someone else."""
		from emp_tracking.emp_tracking.doctype.area.area import area_managers, team_area_of

		# CHANGE NOTE
		# Date: 2026-12-12
		# Change: the node's team area no longer overwrites the Area; the Area stays the locality
		#         (e.g. Wanowarie, read from the message's society line) and only team_area is set.
		# Reason: user's request "replace Area with Team, area picked from the last word like Wanwadi".
		before = self.get_doc_before_save()
		team_area = frappe.db.get_value("GIS Node", self.node_id, "team_area") if self.node_id else None
		# no node (e.g. imported NOC complaints): the locality's own Team Area gives the manager
		team_area = team_area or team_area_of(self.area)
		area_changed = team_area != (before.team_area if before else None)
		self.team_area = team_area  # colours the list's Team column; picks the default team
		if not team_area:
			return
		staff, user = area_managers(team_area)
		if staff and (area_changed or not self.area_manager_staff):
			self.area_manager_staff = staff
		if user and (area_changed or not self.area_manager):
			self.area_manager = user

	# Date: 2026-09-30
	def validate_operator_fields(self):
		"""Airtel needs an incident number; other operators have none. The type must suit the operator."""
		allowed = OPERATOR_TYPES.get(self.operatorcustomer)
		if allowed is None:
			return
		if self.operatorcustomer == "Airtel":
			if not (self.incident_number or "").strip():
				frappe.throw(_("Airtel INC No. is required for Airtel complaints"))
		else:
			self.incident_number = None
		if not allowed:
			self.complaint_type = None
		elif self.complaint_type and self.complaint_type not in allowed:
			frappe.throw(
				_("Complaint Type for {0} must be {1}").format(self.operatorcustomer, _(" or ").join(allowed))
			)


# Date: 2026-10-09
def seconds_between(start, end):
	"""Seconds from start to end (None if either is missing or end is before start)."""
	if not (start and end):
		return None
	seconds = time_diff_in_seconds(get_datetime(end), get_datetime(start))
	return int(seconds) if seconds >= 0 else None


# Date: 2026-10-09
def sla(seconds):
	"""'In' if restored within the SLA hours (EVision Settings), 'Out' if later, empty while not restored."""
	from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import formula, setting

	if seconds is None:
		return None
	# 2026-11-28: the editable "SLA In when" formula (default: restore_hours <= sla_hours)
	inside = formula("sla_in", restore_hours=seconds / 3600, sla_hours=setting("sla_hours"))
	return "In" if inside else "Out"


# Date: 2026-10-09
def update_open_aging():
	"""Hourly (hooks.py): refresh Aging of complaints that are still open, without touching 'modified'."""
	now = now_datetime()
	open_complaints = frappe.get_all(
		"Complaint Information",
		filters={"workflow_state": ["not in", DONE_STATES], "complaint_date_and_time": ["is", "set"]},
		fields=["name", "complaint_date_and_time"],
	)
	for row in open_complaints:
		frappe.db.set_value(
			# Duration columns can't be NULL (a received time in the future gives None).
			"Complaint Information", row.name, "aging", seconds_between(row.complaint_date_and_time, now) or 0,
			update_modified=False,
		)


# Date: 2026-11-28
# States in which the cut is no longer being worked on (same list as the NOC dashboard)
# 2026-12-30: + Confirmation Pending (the field team's work is in, as the old Fiber Restored meant)
CUT_CLOSED_STATES = ("Confirmation Pending", "Fiber Restored", "Awaiting Operator Confirmation", "Resolved", "Closed")


@frappe.whitelist()
def get_unique_cuts(node=None, team_area=None, exclude=None, txt=None):
	"""Choices for the Unique Cut dropdown (user: an operator may send several new complaints that
	are one cut for EVision). Every cut with an open complaint, plus closed cuts received in the last
	EVision Settings "unique_cut_days" days. One row per cut: how many complaints, how many open,
	node, building, team area and the latest received time. Cuts on the same node come first, then
	the same team area, then open ones, newest first. Read through get_list (user permissions).
	2026-11-30: with txt (typed in the field) every existing cut of any date is searched, by cut,
	node, building, INC number or complaint ID, and the found cuts are counted with all their
	complaints (user: "the dropdown should show the cuts that already exist")."""
	from frappe.utils import add_days, cint

	from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

	since = add_days(now_datetime(), -cint(setting("unique_cut_days") or 3))
	fields = ["name", "unique_cut", "workflow_state", "node_id", "society_name", "site", "team_area",
		"complaint_date_and_time", "operatorcustomer"]
	base = [["docstatus", "<", 2], ["unique_cut", "is", "set"]]
	if exclude:
		base.append(["name", "!=", exclude])
	txt = (txt or "").strip()
	if txt:
		like = f"%{txt}%"
		found = {r.unique_cut for r in frappe.get_list("Complaint Information", fields=["unique_cut"], filters=base,
			or_filters=[[f, "like", like] for f in ("unique_cut", "node_id", "society_name", "incident_number", "name")],
			limit_page_length=500, order_by="complaint_date_and_time desc")}
		rows = {r.name: r for r in frappe.get_list("Complaint Information", fields=fields, limit_page_length=5000,
			filters=base + [["unique_cut", "in", list(found) or [""]]])}
		out = _group_cuts(rows, node, team_area)
		# the typed cut itself first, then cuts starting with it, then the rest (order kept)
		low = txt.lower()
		out.sort(key=lambda c: (c["cut"].lower() != low, not c["cut"].lower().startswith(low)))
		return out
	# two reads: open complaints of any date, and recent ones of any state
	rows = {r.name: r for r in frappe.get_list("Complaint Information", fields=fields, limit_page_length=3000,
		filters=base + [["workflow_state", "not in", CUT_CLOSED_STATES]])}
	rows.update({r.name: r for r in frappe.get_list("Complaint Information", fields=fields, limit_page_length=3000,
		filters=base + [["complaint_date_and_time", ">=", since]])})
	return _group_cuts(rows, node, team_area)


def _group_cuts(rows, node, team_area):
	"""One dropdown row per Unique Cut from complaint rows (get_unique_cuts), best match first."""
	cuts = {}
	for r in rows.values():
		c = cuts.setdefault(r.unique_cut, {"cut": r.unique_cut, "count": 0, "open": 0, "node": None, "building": None,
			"team_area": None, "operators": set(), "last": None})
		c["count"] += 1
		c["open"] += r.workflow_state not in CUT_CLOSED_STATES
		c["operators"].add(r.operatorcustomer or "")
		received = get_datetime(r.complaint_date_and_time) if r.complaint_date_and_time else None
		if received and (not c["last"] or received > c["last"]):
			c["last"] = received
		for key, value in (("node", r.node_id), ("building", r.society_name or r.site), ("team_area", r.team_area)):
			c[key] = c[key] or value

	out = sorted(cuts.values(), key=lambda c: (
		not (node and c["node"] == node), not (team_area and c["team_area"] == team_area), not c["open"],
		-(c["last"].timestamp() if c["last"] else 0)))
	for c in out:
		c["operators"] = ", ".join(sorted(o for o in c["operators"] if o))
		c["last"] = str(c["last"] or "")
		c["same_node"] = bool(node and c["node"] == node)
	return out[:200]


# Date: 2026-11-30
@frappe.whitelist()
def get_cut_complaints(cut, exclude=None):
	"""Every complaint in one Unique Cut, oldest first, for the box under the Unique Cut field
	(user: "how will a cut be viewed"). Read through get_list (user permissions)."""
	if not (cut or "").strip():
		return []
	filters = [["docstatus", "<", 2], ["unique_cut", "=", cut.strip()]]
	if exclude:
		filters.append(["name", "!=", exclude])
	return frappe.get_list("Complaint Information", filters=filters, limit_page_length=200,
		fields=["name", "incident_number", "operatorcustomer", "workflow_state", "society_name", "site", "node_id",
			"complaint_date_and_time", "complaint_code"], order_by="complaint_date_and_time asc")


# Date: 2026-12-15
# Longest complaint / employee / RFO / end value the app methods accept (real ones are far shorter);
# keeps refusals from echoing a huge input back.
MAX_PARAM_LENGTH = 140


# Date: 2026-12-15
def _clean_param(value, label, required=True, max_length=MAX_PARAM_LENGTH):
	"""A request parameter as trimmed text. A list or dict (which could reach a database lookup as a
	filter), a missing required value or an over-long one is refused with a clear message instead of
	a server error (field-flow test run, 2026-12-15). max_length=None for free text."""
	if isinstance(value, (list, tuple, dict)):
		frappe.throw(_("{0} must be text").format(label))
	value = cstr(value).strip()
	if required and not value:
		frappe.throw(_("{0} is required").format(label))
	if max_length and len(value) > max_length:
		frappe.throw(_("{0} is too long").format(label))
	return value


# Date: 2026-12-15
def _field_job_doc(complaint, employee):
	"""The complaint and the cleaned employee ID, after checking that the employee is its Splicer,
	Assistant Splicer, 2nd Splicer or 2nd Assistant Splicer. The app signs in as one shared API user,
	so this check stands in for the person's own login.

	Only filled slots count: before 2026-12-15 an empty (null) employee matched an empty 2nd slot."""
	complaint = _clean_param(complaint, _("Complaint"))
	employee = _clean_param(employee, _("Employee"))
	doc = frappe.get_doc("Complaint Information", complaint)
	doc.check_permission("read")
	assigned = {e for e in (doc.rider, doc.splicer, doc.second_rider, doc.second_splicer) if e}
	if employee not in assigned:
		frappe.throw(_("{0} is not the Splicer or Assistant Splicer on {1}").format(employee, doc.name), frappe.PermissionError)
	return doc, employee


# Date: 2026-12-15
def _app_role(doc, employee):
	"""How the employee is named in the complaint's comments ("Rider" is called Assistant Splicer)."""
	return _("Splicer") if employee in (doc.splicer, doc.second_splicer) else _("Assistant Splicer")


# Date: 2026-09-30
# 2026-12-15: parameters default to None and are checked by _clean_param / _field_job_doc, so a
# missing one is refused clearly instead of raising a TypeError (500).
@frappe.whitelist(methods=["POST"])
def field_job_action(complaint=None, employee=None, action=None, reason=None):
	"""Accept or reject a complaint from the mobile app on behalf of its Rider or Splicer."""
	action = _clean_param(action, _("Action"))
	if action not in APP_ACTIONS:
		frappe.throw(_("Unknown action {0}").format(action))

	# 2026-11-30: the 2nd Rider / 2nd Splicer are notified too (complaint_push.py), so they may answer
	doc, employee = _field_job_doc(complaint, employee)
	complaint = doc.name
	if doc.workflow_state != AWAITING_ACCEPTANCE:
		frappe.throw(_("{0} is no longer waiting for acceptance (now: {1})").format(complaint, doc.workflow_state))

	# The reason is free text (no length cap); required only for Reject.
	reason = _clean_param(reason, _("Reason"), required=False, max_length=None)
	if action == "Reject":
		if not reason:
			frappe.throw(_("A rejection reason is required"))
		doc.db_set("rejection_reason", reason)

	# The workflow lets only the Maintenance Agent role press Accept/Reject, but the app signs in
	# as one shared API user. The checks above stand in for that role, so run the transition as
	# Administrator and record who actually did it.
	session_user = frappe.session.user
	frappe.set_user("Administrator")
	try:
		doc = apply_workflow(frappe.get_doc("Complaint Information", complaint), action)
	finally:
		frappe.set_user(session_user)

	# 2026-12-12: "Rider" is called Assistant Splicer now (user)
	note = _("{0} from the mobile app by {1} ({2})").format(action, employee, _app_role(doc, employee))
	doc.add_comment("Info", note + (f": {reason}" if reason else ""))
	return {"workflow_state": doc.workflow_state, "assignment_status": doc.assignment_status}


# Date: 2026-12-15
# Steps at which the assigned field team may fill in the RFO from the app: after accepting, until the
# NOC informs the operator. Later the NOC owns the closure fields (they are mandatory to Close).
# 2026-12-30: Fiber Restored left out: it now comes after the operator's confirmation (the NOC's step).
# Confirmation Pending kept: the field team may still replace a photo while the NOC executive checks them.
RFO_EDIT_STATES = ("Accepted", "In Progress", "Confirmation Pending")
RFO_FIELDS = ("rfo", "rfo_type")


# Date: 2026-12-15
def _select_options(fieldname):
	"""The choices of a Select field on Complaint Information, without the blank one.
	2026-12-16: a Link field (RFO Type, now a master) gives the master's enabled records."""
	df = frappe.get_meta("Complaint Information").get_field(fieldname)
	if df and df.fieldtype == "Link" and df.options == "RFO Type":
		from emp_tracking.emp_tracking.doctype.rfo_type.rfo_type import enabled_rfo_types

		return enabled_rfo_types()
	return [o for o in (df.options or "").split("\n") if o.strip()] if df else []


# Date: 2026-12-15
@frappe.whitelist()
def field_job_rfo_options():
	"""Dropdown choices for the app's RFO sheet: the doctype's own RFO / RFO Type options, so a change
	made in Customize Form or the doctype reaches the app without an app update."""
	return {field: _select_options(field) for field in RFO_FIELDS}


# Date: 2026-12-15
@frappe.whitelist(methods=["POST"])
def field_job_rfo(complaint=None, employee=None, rfo=None, rfo_type=None):
	"""Save Reason for Outage (RFO) and RFO Type from the mobile app for the complaint's Splicer or
	Assistant Splicer (user's request: the assigned field team gives the RFO with the existing dropdowns)."""
	# Same person check as field_job_action: the app signs in as one shared API user.
	doc, employee = _field_job_doc(complaint, employee)
	if doc.workflow_state not in RFO_EDIT_STATES:
		frappe.throw(_("RFO can be given only after accepting and before the NOC informs the operator (now: {0})").format(doc.workflow_state))

	# No length cap: each value must be one of the dropdown's options anyway (checked below).
	values = {
		"rfo": _clean_param(rfo, doc.meta.get_label("rfo"), required=False, max_length=None),
		"rfo_type": _clean_param(rfo_type, doc.meta.get_label("rfo_type"), required=False, max_length=None),
	}
	if not values["rfo"] or not values["rfo_type"]:
		frappe.throw(_("Choose both Reason for Outage (RFO) and RFO Type"))
	for field, value in values.items():
		if value not in _select_options(field):
			# Shortened in the message (2026-12-15 re-test: a 5000-character value came back whole).
			shown = value if len(value) <= 60 else value[:60] + "…"
			frappe.throw(_("{0} is not a valid {1}").format(shown, doc.meta.get_label(field)))

	# db_set, like the rejection reason above: the workflow lets only the Maintenance Agent role edit
	# at these steps, and the shared API user does not have it; the checks above stand in for it.
	# A copy: db_set adds modified / modified_by to the dict it is given.
	doc.db_set(dict(values), notify=True)
	doc.add_comment("Info", _("RFO from the mobile app by {0} ({1}): {2} / {3}").format(
		employee, _app_role(doc, employee), values["rfo"], values["rfo_type"]))
	return values


# Date: 2026-12-15
# Which complaint field each end's photo goes to.
# 2026-12-16: "P" = the one normal photo, used when no fibre was pulled.
PHOTO_FIELDS = {"A": "a_end_photo", "B": "b_end_photo", "P": "field_photo"}
# 2026-12-31: where each photo's GPS position ("lat, long") is saved (read-only Data fields)
PHOTO_LOCATION_FIELDS = {"A": "a_end_photo_location", "B": "b_end_photo_location", "P": "field_photo_location"}
# 2026-12-31: a fix less precise than this (metres) is still stamped, but marked "approx."
PHOTO_GPS_GOOD_METRES = 100
# 2026-12-16: the "Fibre Pulling Required?" answer each photo belongs to (user: A end / B end photos
# only when fibre pulling is Yes; with No, one normal photo).
PHOTO_PULLING = {"A": "Yes", "B": "Yes", "P": "No"}
PULLING_CHOICES = ("Yes", "No")
# 2026-12-15: image formats accepted, as detected from the content by Pillow (never from the name).
# HEIC is left out: the app re-encodes photos to JPEG.
PHOTO_FORMATS = ("JPEG", "PNG", "WEBP")
# Largest photo accepted. The app sends JPEGs at quality 0.6, normally well under 2 MB.
PHOTO_MAX_BYTES = 10 * 1024 * 1024
# Quality of the re-encoded JPEG (the app already compresses to 0.6, so this loses little more).
PHOTO_JPEG_QUALITY = 85


# Date: 2026-12-15
def _reencode_photo(content, tag, stamp=None):
	"""Check that the uploaded bytes are a JPEG / PNG / WEBP photo and re-encode them with Pillow.
	Returns (bytes, extension). PNG stays PNG (it may be transparent); JPEG and WEBP become JPEG.
	2026-12-31: `stamp` (lines of text) is printed along the bottom of the picture (_stamp_photo).

	Re-encoding (user's request after re-test #2) keeps only the picture:
	- anything appended to or hidden in the file (an HTML "polyglot") is dropped;
	- EXIF metadata, including the phone's GPS position and model, is dropped (the picture is first
	  turned upright, since EXIF carried its orientation);
	- `tag` (complaint, end and a random part) goes into the image comment, so every upload has unique
	  bytes. Frappe re-uses the URL of any earlier File with the same bytes (content-hash de-duplication
	  in File.save_file), which made a photo's URL show another file's name."""
	from io import BytesIO

	from PIL import Image, ImageOps, PngImagePlugin

	try:
		# verify() checks the file structure but leaves the image unusable, so it is opened again.
		with Image.open(BytesIO(content)) as image:
			image_format = image.format
			image.verify()
		if image_format not in PHOTO_FORMATS:
			raise ValueError(image_format)
		with Image.open(BytesIO(content)) as image:
			# Also decodes the whole picture: a cut-off file or a decompression bomb fails here.
			image = ImageOps.exif_transpose(image)
			if stamp:  # 2026-12-31: after turning it upright, so the text is the right way up
				image = _stamp_photo(image, stamp)
			out = BytesIO()
			if image_format == "PNG":
				info = PngImagePlugin.PngInfo()
				info.add_text("Comment", tag)
				image.save(out, "PNG", optimize=True, pnginfo=info)
				return out.getvalue(), "png"
			if image.mode not in ("RGB", "L"):
				image = image.convert("RGB")
			image.save(out, "JPEG", quality=PHOTO_JPEG_QUALITY, optimize=True, comment=tag.encode())
			return out.getvalue(), "jpg"
	except Exception:
		frappe.throw(_("Only a photo can be used"))


# Date: 2026-12-31
STAMP_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
STAMP_FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _stamp_font(path, size):
	"""DejaVu (Ubuntu's fonts-dejavu); Pillow's own scalable font when it is missing on a server."""
	from PIL import ImageFont

	try:
		return ImageFont.truetype(path, size)
	except OSError:
		return ImageFont.load_default(size=size)


def _stamp_photo(image, lines):
	"""Print `lines` on a dark band across the bottom of the photo, like a GPS camera app (the first line in
	bold). Text size follows the photo's width, so it reads the same on a small or large picture."""
	from PIL import Image, ImageDraw

	if image.mode not in ("RGB", "RGBA"):
		image = image.convert("RGB")
	width, height = image.size
	size = max(14, round(min(width, height) / 32))
	pad = round(size * 0.7)
	gap = round(size * 0.35)
	fonts = [_stamp_font(STAMP_FONT_BOLD, size)] + [_stamp_font(STAMP_FONT, size)] * (len(lines) - 1)
	band = pad * 2 + len(lines) * size + (len(lines) - 1) * gap
	# Translucent black band, so the picture still shows through a little
	overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
	draw = ImageDraw.Draw(overlay)
	draw.rectangle([0, height - band, width, height], fill=(0, 0, 0, 150))
	y = height - band + pad
	for text, font in zip(lines, fonts):
		draw.text((pad, y), text, font=font, fill=(255, 255, 255, 255))
		y += size + gap
	stamped = Image.alpha_composite(image.convert("RGBA"), overlay)
	return stamped if image.mode == "RGBA" else stamped.convert("RGB")


def _gps_params(latitude, longitude, accuracy):
	"""The app's GPS fix as (lat, long, accuracy in metres or None), or None when not sent. A value that is not
	a number or out of range is refused, so nothing odd is printed on the photo or saved."""
	if latitude in (None, "") and longitude in (None, ""):
		return None
	try:
		lat, lng = float(latitude), float(longitude)
		acc = float(accuracy) if accuracy not in (None, "") else None
	except (TypeError, ValueError):
		frappe.throw(_("Invalid location"))
	if not (-90 <= lat <= 90 and -180 <= lng <= 180) or (lat == 0 and lng == 0) or (acc is not None and acc < 0):
		frappe.throw(_("Invalid location"))
	return round(lat, 6), round(lng, 6), (round(acc) if acc is not None else None)


def _photo_stamp_lines(doc, label, employee, gps):
	"""The stamp's text: position, date-time (the server's clock, not the phone's), complaint / photo / person."""
	from frappe.utils import format_datetime

	if gps:
		lat, lng, acc = gps
		where = f"Lat {lat:.6f}  Long {lng:.6f}"
		if acc is not None:
			where += f"  ±{acc} m" + ("" if acc <= PHOTO_GPS_GOOD_METRES else " (approx.)")
	else:
		where = _("Location not sent by the app")
	who = frappe.db.get_value("Employee", employee, "employee_name") or employee
	place = cstr(doc.get("location") or doc.get("area")).strip()
	lines = [where, format_datetime(now_datetime(), "dd-MM-yyyy hh:mm:ss a"),
		" · ".join(x for x in (doc.name, label, who) if x)]
	if place:
		lines.append(place[:80])
	return lines


# Date: 2026-12-15
# 2026-12-15 (second fix round, after the re-test): the photo comes in this request (multipart field
# "file") and the server creates the File itself, attached to the complaint. Before, the app uploaded
# with upload_file first and passed the File here; any recent unattached image of the shared API user
# (a punch photo, for example) could then be claimed, and replaced photos stayed attached.
@frappe.whitelist(methods=["POST"])
def field_job_photo(complaint=None, employee=None, end=None, latitude=None, longitude=None, accuracy=None):
	"""Set the A End or B End photo from the mobile app for the complaint's Splicer or Assistant Splicer
	(user's request: "give option to them to upload A end and B end photo").

	Multipart POST: complaint, employee, end (A / B, or P for the one normal photo) and the image as
	"file". The checks come first, so nothing is stored for a wrong person, step or fibre-pulling answer.
	The previous photo of that end is then deleted.
	2026-12-31: + latitude / longitude / accuracy (metres): the phone's GPS fix when the photo was taken. It is
	printed on the photo and saved in the end's Location field (see the header)."""
	end = _clean_param(end, _("End")).upper()
	field = PHOTO_FIELDS.get(end)
	if not field:
		frappe.throw(_("Unknown end {0}: use A, B or P").format(end))
	gps = _gps_params(latitude, longitude, accuracy)  # 2026-12-31; checked before anything is stored
	# Same person and step checks as field_job_rfo: the app signs in as one shared API user.
	doc, employee = _field_job_doc(complaint, employee)
	if doc.workflow_state not in RFO_EDIT_STATES:
		frappe.throw(_("Photos can be added only after accepting and before the NOC informs the operator (now: {0})").format(doc.workflow_state))
	# 2026-12-16: which photos depend on Fibre Pulling Required? (Yes: A end + B end; No: one photo).
	pulling = doc.fibre_pulling_required
	if pulling not in PULLING_CHOICES:
		frappe.throw(_("First answer Fibre Pulling Required? (Yes / No)"))
	if PHOTO_PULLING[end] != pulling:
		frappe.throw(_("A end and B end photos are only for fibre pulling Yes") if pulling == "No"
			else _("With fibre pulling Yes, add the A end and B end photos"))

	upload = frappe.request.files.get("file") if frappe.request and frappe.request.files else None
	if not upload:
		frappe.throw(_("{0} is required").format(_("Photo")))
	content = upload.stream.read(PHOTO_MAX_BYTES + 1)
	if len(content) > PHOTO_MAX_BYTES:
		frappe.throw(_("The photo is too large (more than {0} MB)").format(PHOTO_MAX_BYTES // (1024 * 1024)))
	# Re-encoded: only the picture is stored, with unique bytes (see _reencode_photo).
	what = f"{end} end" if end in ("A", "B") else "photo"
	label = _("{0} End photo").format(end) if end in ("A", "B") else _("Photo")
	# 2026-12-31: geotag stamp printed on the picture (position, server date-time, complaint, photo, person)
	content, extension = _reencode_photo(content, f"{doc.name} {what} {frappe.generate_hash(length=10)}",
		stamp=_photo_stamp_lines(doc, label, employee, gps))

	# Earlier photos of this end, deleted once the new one is stored.
	old_files = frappe.get_all("File", pluck="name", filters={
		"attached_to_doctype": doc.doctype, "attached_to_name": doc.name, "attached_to_field": field})

	# The file name comes from the complaint and the detected format, never from the phone. Public like
	# the punch photo (the app shows it as a thumbnail without a login). ignore_permissions: the checks
	# above stand in for the person's rights, as for db_set below.
	file_doc = frappe.get_doc({
		"doctype": "File",
		"file_name": f"{doc.name}-{what.replace(' ', '-')}.{extension}",
		"attached_to_doctype": doc.doctype,
		"attached_to_name": doc.name,
		"attached_to_field": field,
		"is_private": 0,
		"content": content,
	})
	file_doc.save(ignore_permissions=True)

	# db_set for the same reason as field_job_rfo (workflow edit rights of the shared API user).
	# 2026-12-31: with the photo's position ("lat, long"; empty when the app sent none, so an old one never stays)
	location = f"{gps[0]:.6f}, {gps[1]:.6f}" if gps else ""
	doc.db_set({field: file_doc.file_url, PHOTO_LOCATION_FIELDS[end]: location}, notify=True)
	for name in old_files:
		if name != file_doc.name:
			# Frappe keeps the file on disk while another File row still uses the same URL.
			frappe.delete_doc("File", name, ignore_permissions=True)
	note = _("{0} from the mobile app by {1} ({2})").format(label, employee, _app_role(doc, employee))
	if gps:
		note += " " + _("at {0}").format(location) + (f" (±{gps[2]} m)" if gps[2] is not None else "")
	doc.add_comment("Info", note)
	_notify_area_manager_photos(doc, employee)
	# 2026-12-31: no longer moves on by itself; the field team presses "Send for confirmation" in the app
	# (field_job_send_for_confirmation)
	return {"end": end, "file_url": file_doc.file_url}


# Date: 2026-12-16
def _photos_done(doc):
	"""The photos the field team owes for the Fibre Pulling answer, once all are there, else None."""
	ends = [e for e, answer in PHOTO_PULLING.items() if answer == doc.fibre_pulling_required]
	urls = [doc.get(PHOTO_FIELDS[e]) for e in ends]
	return urls if ends and all(urls) else None


# Date: 2026-12-30
# 2026-12-31: called only by field_job_send_for_confirmation (the app's button), no longer after every upload /
# answer (user: "after uploading photos from splicer give button to send for confirmation"); it now raises.
def _send_for_confirmation(doc, employee):
	"""Move the complaint to Confirmation Pending, where the NOC executive checks the photos and informs the operator
	(user's flow note: In Progress -> Confirmation Pending (NOC executive) -> Operator Confirmation -> Fiber
	Restored). Run as Administrator like field_job_action (the app's shared API user has no workflow role) and noted
	on the complaint with the person. Refused at another step, for a vendor complaint, or before the photo set
	is complete."""
	if doc.workflow_state not in WORK_STEPS:
		frappe.throw(_("Only an accepted / in-progress complaint can be sent for confirmation (now: {0})").format(
			doc.workflow_state))
	if doc.maintenance_responsibility == "Vendor":
		frappe.throw(_("A vendor complaint is sent for confirmation by the Area Manager"))
	if not _photos_done(doc):
		frappe.throw(_("Add all the photos first: {0}").format(
			_("A end and B end photo") if doc.fibre_pulling_required == "Yes" else _("one photo of the work")))
	session_user = frappe.session.user
	frappe.set_user("Administrator")
	try:
		apply_workflow(frappe.get_doc("Complaint Information", doc.name), "Send for Confirmation")
	finally:
		frappe.set_user(session_user)
	doc.add_comment("Info", _("Sent for confirmation from the mobile app by {0} ({1})").format(
		employee, _app_role(doc, employee)))


# Date: 2026-12-31
@frappe.whitelist(methods=["POST"])
def field_job_send_for_confirmation(complaint=None, employee=None):
	"""The app's "Send for confirmation" button, for the complaint's Splicer / Assistant Splicer once their photos
	are in (see _send_for_confirmation). Same person checks as the other field_job_* methods."""
	doc, employee = _field_job_doc(complaint, employee)
	_send_for_confirmation(doc, employee)
	return {"workflow_state": frappe.db.get_value("Complaint Information", doc.name, "workflow_state")}


# Date: 2026-12-16
def _notify_area_manager_photos(doc, employee):
	"""Tell the complaint's Area Manager (Login) that the field team's photos are in (user: the A / B
	end photos, or the one photo, go to the Area Manager): a desk notification with the photos and a
	phone notification when the manager's login has an app token. Sent each time the set is complete
	(a replaced photo sends it again). Never fails the upload."""
	urls = _photos_done(doc)
	if not urls or not doc.area_manager:
		return
	try:
		who = frappe.db.get_value("Employee", employee, "employee_name") or employee
		subject = _("{0}: photos from {1} (fibre pulling {2})").format(doc.name, who, doc.fibre_pulling_required)
		frappe.get_doc({
			"doctype": "Notification Log",
			"for_user": doc.area_manager,
			"type": "Alert",
			"document_type": doc.doctype,
			"document_name": doc.name,
			"subject": subject,
			"email_content": "".join(f'<p><a href="{u}"><img src="{u}" style="max-width:240px"></a></p>' for u in urls),
		}).insert(ignore_permissions=True)

		from emp_tracking.app_push import _queue, user_tokens

		_queue(user_tokens([doc.area_manager]).values(), _("Complaint photos"), subject,
			{"type": "complaint_photos", "complaint": doc.name})
	except Exception:
		frappe.log_error(title=f"Complaint photo notification {doc.name}")


# Date: 2026-12-16
@frappe.whitelist(methods=["POST"])
def field_job_fibre_pulling(complaint=None, employee=None, required=None):
	"""Answer "Fibre Pulling Required?" (Yes / No) from the mobile app for the complaint's Splicer or
	Assistant Splicer. It decides which photos they add: Yes = A end + B end, No = one photo.
	Photos already added for the other answer are kept (the desk shows them while they have a value)."""
	required = _clean_param(required, _("Fibre Pulling Required?")).capitalize()
	if required not in PULLING_CHOICES:
		frappe.throw(_("Fibre Pulling Required? must be Yes or No"))
	# Same person and step checks as field_job_rfo: the app signs in as one shared API user.
	doc, employee = _field_job_doc(complaint, employee)
	if doc.workflow_state not in RFO_EDIT_STATES:
		frappe.throw(_("This can be given only after accepting and before the NOC informs the operator (now: {0})").format(doc.workflow_state))
	if doc.fibre_pulling_required != required:
		doc.db_set("fibre_pulling_required", required, notify=True)
		doc.add_comment("Info", _("Fibre Pulling Required? {0} from the mobile app by {1} ({2})").format(
			required, employee, _app_role(doc, employee)))
		# 2026-12-31: no automatic Send for Confirmation any more (the app's button does it)
	return {"fibre_pulling_required": required}


# Date: 2026-12-16
# Field that identifies the complaint's route for its history, most specific first (same order as
# historyKey in the app's fieldJobLogic.ts).
HISTORY_KEYS = ("linkid", "section", "site", "node_id")
HISTORY_LIMIT = 10
PEOPLE_FIELDS = ("rider", "splicer", "second_rider", "second_splicer")


# Date: 2026-12-16
def _versions(names):
	"""{complaint: [(creation, owner, changed rows)]} from the Version log, oldest first."""
	out = {}
	for v in frappe.get_all("Version", filters={"ref_doctype": "Complaint Information", "docname": ["in", names]},
			fields=["docname", "owner", "creation", "data"], order_by="creation asc"):
		try:
			changed = json.loads(v.data or "{}").get("changed") or []
		except ValueError:
			continue
		out.setdefault(v.docname, []).append((v.creation, v.owner, changed))
	return out


# Date: 2026-12-16
def _stage_time(versions, state):
	"""When the complaint first reached a workflow step, from its Version log (None if never)."""
	for creation, _owner, changed in versions:
		for field, _old, new in changed:
			if field == "workflow_state" and new == state:
				return creation
	return None


# Date: 2026-12-16
# An app action's comment, as field_job_action / field_job_rfo / field_job_photo / field_job_fibre_pulling
# write it: "<what> from the mobile app by <employee> (<role>)[: <extra>]".
APP_NOTE = re.compile(r"^(?P<what>.+?) from the mobile app by (?P<emp>\S+) \([^)]*\)(?::\s*(?P<extra>.*))?$", re.S)
# Workflow steps worth a line in the field team's history; Accepted / Rejected come from the app's own
# comment instead (it names who did it), unless that comment is missing.
HISTORY_STEPS = ("Assigned to Maintenance Team", "Accepted", "Rejected", "In Progress", "Fiber Restored",
	"Awaiting Operator Confirmation", "Resolved", "Closed")
# Users whose name means nothing to the field team (the change itself says what happened).
SYSTEM_USERS = ("Administrator", "Guest")


# Date: 2026-12-16
def _simple_events(doc, versions, person, api_user=None):
	"""This complaint's history as short lines for the app, oldest first: [{on, title, by}].

	User, on the first version: "too much info, make it look simple". So:
	- one plain line per real step: assigned (who), stage reached, accepted / rejected (who, why),
	  RFO, fibre pulling, photos, remarks;
	- left out: Assignment Status (repeats the stage), system notices (e.g. "no phone app
	  registered"), employee IDs, and "Administrator" / the app's API user as the author;
	- a desk user's own comment stays, with their name.
	2026-12-29: api_user = the app's shared API user to leave out as the author (the field team's call
	passes the session user; an Area Manager's own call passes "", so their own name stays)."""
	from frappe.utils import strip_html

	if api_user is None:
		api_user = frappe.session.user
	events = []

	def add(on, title, by=""):
		events.append({"on": str(on), "title": title, "by": "" if by in SYSTEM_USERS or by == api_user else by})

	# App actions (comments), mapped to plain words with the employee's name.
	app_steps = set()
	for c in frappe.get_all("Comment", filters={"reference_doctype": doc.doctype, "reference_name": doc.name,
			"comment_type": ["in", ("Info", "Comment")]}, fields=["creation", "owner", "comment_type", "content"],
			order_by="creation"):
		text = strip_html(cstr(c.content)).strip()
		m = APP_NOTE.match(text)
		if m:
			what, who, extra = m["what"].strip(), person(m["emp"]), (m["extra"] or "").strip()
			if what in ("Accept", "Reject"):
				app_steps.add(("Accepted" if what == "Accept" else "Rejected", str(c.creation)[:16]))
				title = _("Accepted") if what == "Accept" else _("Rejected: {0}").format(extra) if extra else _("Rejected")
			elif what == "RFO":
				title = _("RFO: {0}").format(extra.replace(" / ", " · "))
			elif what.startswith("Fibre Pulling Required?"):
				title = _("Fibre pulling: {0}").format(what.rsplit(" ", 1)[-1])
			else:  # "A End photo", "B End photo", "Photo"
				title = _("{0} added").format(what)
			add(c.creation, title, who)
		elif c.comment_type == "Comment" and text:
			# a person's own note on the desk form
			add(c.creation, text[:200], frappe.utils.get_fullname(c.owner))
		# other Info comments are system notices: left out

	labels = {"rider": _("Assistant Splicer"), "splicer": _("Splicer"), "second_rider": _("2nd Assistant Splicer"),
		"second_splicer": _("2nd Splicer")}
	for creation, owner, changed in versions:
		by = frappe.utils.get_fullname(owner) if owner else ""
		values = {f: (old, new) for f, old, new in changed}
		for f, label in labels.items():
			if f in values:
				old, new = values[f]
				add(creation, _("{0}: {1}").format(label, person(new)) if new
					else _("{0} removed: {1}").format(label, person(old)), by)
		if "workflow_state" in values:
			state = values["workflow_state"][1]
			# skip Accepted / Rejected when the app's comment (with the person) already says it
			if state in HISTORY_STEPS and (state, str(creation)[:16]) not in app_steps:
				add(creation, _("Stage: {0}").format(_(state)), by)
		if "rfo" in values or "rfo_type" in values:
			rfo = values.get("rfo", (None, doc.rfo))[1]
			rfo_type = values.get("rfo_type", (None, doc.rfo_type))[1]
			if rfo or rfo_type:
				add(creation, _("RFO: {0}").format(" · ".join(filter(None, (rfo, rfo_type)))), by)
		if values.get("fibre_pulling_required", (None, None))[1]:
			add(creation, _("Fibre pulling: {0}").format(values["fibre_pulling_required"][1]), by)
		if values.get("closure_remarks", (None, None))[1]:
			add(creation, _("Remarks: {0}").format(cstr(values["closure_remarks"][1])[:200]), by)

	events.sort(key=lambda e: e["on"])
	return events


# Date: 2026-12-16
@frappe.whitelist()
def field_job_history(complaint=None, employee=None):
	"""History for the mobile app's History sheet, for the complaint's Splicer or Assistant Splicer
	(user's request: who worked on it before, for how long, where the fault was, photos and issues).

	{events: this complaint's steps, (re)assignments, rejections, RFO and app actions, oldest first,
	 key: {field, value} of the route, previous: up to HISTORY_LIMIT earlier complaints on that route,
	 newest first, each with the team (names), accepted / restored times, worked_seconds (accepted to
	 Fiber Restored, else assigned to RKBG closed), evision_mttr / evision_sla, RFO, remarks, the fault
	 place (location, coordinates, fibre pulled rows) and the photos}."""
	# Same person check as the other field-job methods: the app signs in as one shared API user.
	doc, employee = _field_job_doc(complaint, employee)
	return complaint_history_data(doc, api_user=frappe.session.user)


# Date: 2026-12-29
def complaint_history_data(doc, api_user=""):
	"""The History sheet's data for one complaint (see field_job_history). Split out of it on 2026-12-29
	so the Area Manager's own app screen can show the same History (emp_tracking.app_manager_complaints,
	which checks the manager may read the complaint). api_user: the shared app user to leave out as an
	author ("" = nobody)."""
	key = next(((f, cstr(doc.get(f)).strip()) for f in HISTORY_KEYS if cstr(doc.get(f)).strip()), None)
	previous = frappe.get_all("Complaint Information",
		filters={key[0]: key[1], "name": ["!=", doc.name], "docstatus": ["<", 2]},
		fields=["name", "complaint_date_and_time", "workflow_state", "operatorcustomer", "complaint_type",
			"location", "latitude", "longitude", "maintenance_team", *PEOPLE_FIELDS, "call_assigned_on",
			"evision_closed_on", "evision_mttr", "evision_sla", "rfo", "rfo_type", "closure_remarks",
			"rejection_reason", "complaint_details", "fibre_pulling_required", "a_end_photo", "b_end_photo",
			"field_photo", "closed_by"],
		order_by="complaint_date_and_time desc", limit_page_length=HISTORY_LIMIT) if key else []

	# Employee names for every person shown (this complaint's changes and the earlier teams).
	versions = _versions([doc.name] + [p.name for p in previous])
	ids = {p.get(f) for p in previous for f in PEOPLE_FIELDS} | {doc.get(f) for f in PEOPLE_FIELDS}
	for _c, _o, changed in versions.get(doc.name, []):
		ids |= {v for f, old, new in changed if f in PEOPLE_FIELDS for v in (old, new)}
	ids.discard(None)
	ids.discard("")
	names = dict(frappe.get_all("Employee", filters={"name": ["in", list(ids) or [""]]},
		fields=["name", "employee_name"], as_list=True))

	# 2026-12-16 (user, on the first version: "too much info, make it look simple"): names only, no IDs.
	def person(e):
		return names.get(e) or e or ""

	events = _simple_events(doc, versions.get(doc.name, []), person, api_user=api_user)

	# Fibre pulled on the earlier complaints (where the fault was, with how much fibre).
	pulled = {}
	if previous:
		for r in frappe.get_all("Complaint Fiber Pulling", filters={"parenttype": "Complaint Information",
				"parent": ["in", [p.name for p in previous]]},
				fields=["parent", "fiber_pulling_team", "fibre_core", "fibre_length", "latitude", "longitude"],
				order_by="idx"):
			pulled.setdefault(r.pop("parent"), []).append(r)

	# 2026-12-29 (user: "in history show previous complaint ... rfo, photos and restored by"): who
	# restored each earlier complaint = the person who moved it to Fiber Restored on the desk; when that
	# was the system / the app's API user, or the complaint was imported, "Closed By" (field closed_by; its label
	# lost "(NOC Executive)" on 2026-12-30: a NOC Head registers and closes too).
	def restored_by(versions_of, closed_by):
		for _creation, owner, changed in versions_of:
			if any(f == "workflow_state" and new == "Fiber Restored" for f, _old, new in changed) \
					and owner and owner not in SYSTEM_USERS and owner != api_user:
				return frappe.utils.get_fullname(owner)
		return cstr(closed_by).strip() or None

	out = []
	for p in previous:
		v = versions.get(p.name, [])
		accepted = _stage_time(v, "Accepted")
		restored = _stage_time(v, "Fiber Restored") or p.evision_closed_on
		start = accepted or p.call_assigned_on
		worked = time_diff_in_seconds(restored, start) if start and restored else None
		out.append({**p, **{f + "_name": person(p.get(f)) for f in PEOPLE_FIELDS if p.get(f)},
			"restored_by": restored_by(v, p.closed_by),
			"accepted_on": str(accepted) if accepted else None, "restored_on": str(restored) if restored else None,
			"worked_seconds": worked if worked and worked > 0 else None,
			"complaint_details": cstr(p.complaint_details)[:300], "fibre_pulled": pulled.get(p.name, [])})

	return {"key": {"field": key[0], "value": key[1]} if key else None, "events": events, "previous": out}
