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
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.workflow import apply_workflow
from frappe.utils import get_datetime, now_datetime, time_diff_in_seconds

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
}

# Steps after which the complaint is no longer open.
DONE_STATES = ("Resolved", "Closed")


class ComplaintInformation(Document):
	# Date: 2026-09-30
	def validate(self):
		"""Runs before every save: fill from the link and site, then check the operator rules.

		2026-10-09: also records who registered / closed it, stamps the workflow times, moves
		the Link Status along and works out MTTR, SLA and aging.
		"""
		self.fill_from_link()
		self.fill_from_site()
		self.set_default_team()
		self.validate_operator_fields()
		self.set_people()
		self.stamp_workflow_times()
		self.set_times_and_sla()
		self.set_unique_cut()
		self.clear_people_for_vendor()

	# Date: 2026-11-28
	def set_default_team(self):
		"""No team and no vendor (neither from the LINKID nor chosen): the EVisions team working the
		complaint's team area (Maintenance Team > Area), e.g. Area 6 -> TEAM 6, so the complaint
		can be assigned. A team or vendor already there is never changed (NOC flow check)."""
		if self.maintenance_team or self.mapped_vendor or not self.team_area:
			return
		self.maintenance_team = frappe.db.get_value("Maintenance Team",
			{"area": self.team_area, "team_type": "RKBG", "status": "Active"}, "name")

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
		if self.workflow_state == "Fiber Restored" and not self.evision_closed_on:
			self.evision_closed_on = now
		if self.workflow_state == "Resolved" and not self.company_closed_on:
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
				"Network Link", self.linkid, ["network_type", "section", "society_building", "area", "node_id"], as_dict=True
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
				if not self.area and link.area:
					self.area = link.area
		self.set_team_area_manager()
		if self.area and not self.area_manager:
			self.area_manager = frappe.db.get_value("Area", self.area, "area_manager")

	# Date: 2026-11-27
	def set_team_area_manager(self):
		"""Area and Area Manager from the node's EVision team area (Area 1-6), user's request
		"assign area manager according to area in complaint". The node decides, as a link's own
		area may lie just over a boundary. The manager follows the area; the login (area_manager)
		is only filled when empty, so NOC can still pick someone else."""
		from emp_tracking.emp_tracking.doctype.area.area import area_managers, team_area_of

		team_area = frappe.db.get_value("GIS Node", self.node_id, "team_area") if self.node_id else None
		if team_area:
			area_changed = self.area != team_area
			self.area = team_area
		else:
			# no node (e.g. imported NOC complaints): the Area is a locality such as Baner, which
			# stays; its Team Area gives the manager
			team_area = team_area_of(self.area)
			area_changed = self.has_value_changed("area")
		self.team_area = team_area  # 2026-11-27: shown (coloured) in the list's Area column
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
CUT_CLOSED_STATES = ("Fiber Restored", "Awaiting Operator Confirmation", "Resolved", "Closed")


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


# Date: 2026-09-30
@frappe.whitelist(methods=["POST"])
def field_job_action(complaint, employee, action, reason=None):
	"""Accept or reject a complaint from the mobile app on behalf of its Rider or Splicer."""
	if action not in APP_ACTIONS:
		frappe.throw(_("Unknown action {0}").format(action))

	doc = frappe.get_doc("Complaint Information", complaint)
	doc.check_permission("read")
	# 2026-11-30: the 2nd Rider / 2nd Splicer are notified too (complaint_push.py), so they may answer
	if employee not in (doc.rider, doc.splicer, doc.second_rider, doc.second_splicer):
		frappe.throw(_("{0} is not the Rider or Splicer on {1}").format(employee, complaint), frappe.PermissionError)
	if doc.workflow_state != AWAITING_ACCEPTANCE:
		frappe.throw(_("{0} is no longer waiting for acceptance (now: {1})").format(complaint, doc.workflow_state))

	reason = (reason or "").strip()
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

	role = _("Splicer") if employee in (doc.splicer, doc.second_splicer) else _("Rider")
	note = _("{0} from the mobile app by {1} ({2})").format(action, employee, role)
	doc.add_comment("Info", note + (f": {reason}" if reason else ""))
	return {"workflow_state": doc.workflow_state, "assignment_status": doc.assignment_status}
