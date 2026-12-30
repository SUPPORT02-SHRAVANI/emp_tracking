# ---------------------------------------------------------------------------------------------
# Mobile app: the Area Manager's own "Complaints" tab
#
# Created 2026-12-30 (user: "then make area manager screen also like [the field team's]: if he has a
# complaint he also sees it", after: "does the area manager see it on the phone?" — the complaint
# details and History were only on the Splicer / Assistant Splicer's screen).
#
# my_complaints(status)      the complaints of the signed-in Area Manager, newest first, with the
#                            people's names filled in (no employee codes); status "open" or "done".
# complaint_history(complaint)  the same History as the field team's sheet (complaint_history_data).
# home_summary()             the Area Manager's Home tab: counts, the complaints closest to their SLA,
#                            their team right now (on a job / punched in and free / not punched in).
# my_area(kind)              the Area Manager's My Area tab: sites / nodes / links / team. Only the
#                            sites, nodes and links THEIR complaints touch, each with its open count.
#
# Whose complaints: Area Manager (Login) is the user, or the complaint's 2nd Team Area is one of
# their team areas (area_manager_access.team_areas_of), the same rule as their desk list. Every read
# goes through frappe.get_list / has_permission as the signed-in user, so the existing permission
# hooks (area_manager_access.complaint_conditions / complaint_permission, noc_access) still apply.
#
# Safety: only a user signed in with their own session (managerClient: session cookie). A request
# with an API key / token, Guest, and the app's shared API user (role Mobile App API, which can read
# every complaint) are refused, so the shared key can not list anyone's complaints through here.
#
# Change log
#   2026-12-30  my_complaints(): each row keeps only what the Permission Settings "Mobile app" grid shows to the
#               Area Manager (app_visibility.strip_row; user: "in OH and NOC settings also add what to be shown on
#               app and to whom"). Defaults = everything shown before.
#   2026-12-30  + home_summary() and my_area(kind) for the Area Manager's new Home and My Area tabs (user: "build
#               home and my area screens in the app", from the proposed screens design). Read-only, same safety
#               as my_complaints; My Area lists only what their complaints touch (user, same day: "master data
#               ka bhi vo complaint related data dikhega"), not the FTTH work-order rows the desk lists add.
#   2026-12-30  my_complaints(): + <person>_phone for the team shown on each row (call buttons in the app's details).
#   2026-12-30  + my_team_ids(): the signed-in manager's team by Maintenance Team (area_manager_access.team_employees),
#               which the app adds to "Reports To" for its Team / Approvals lists (user: "why in team amar is not able
#               to see his team members?" — nobody has Reports To = Amar; his team is his Maintenance Team).
#   2026-12-30  + area_item(kind, id): one site / node / link's details and its complaints, for My Area's details
#               sheet (user: "on clicking My areas sites and nodes it should display its details"). Only an item
#               on one of the user's own complaints.
# ---------------------------------------------------------------------------------------------
from datetime import timedelta

import frappe
from frappe import _

from emp_tracking.area_manager_access import ROLE as AREA_MANAGER_ROLE
from emp_tracking.area_manager_access import team_areas_of
from emp_tracking.emp_tracking.doctype.complaint_information.complaint_information import (
	PEOPLE_FIELDS,
	complaint_history_data,
)

APP_API_ROLE = "Mobile App API"
COMPLAINT = "Complaint Information"
# "done": restored or later. Everything else that is not cancelled counts as open.
DONE_STATES = ("Fiber Restored", "Awaiting Operator Confirmation", "Resolved", "Closed")
DONE_DAYS = 30  # the "done" list goes back this far (by last change)
LIMIT = 100

FIELDS = [
	"name", "workflow_state", "operatorcustomer", "incident_number", "complaint_type", "section",
	"society_name", "linkid", "area", "team_area", "location", "latitude", "longitude",
	"complaint_date_and_time", "complaint_details", "assignment_remarks", "maintenance_team",
	"mapped_vendor", *PEOPLE_FIELDS, "assignment_status", "rfo", "rfo_type", "fibre_pulling_required",
	"a_end_photo", "b_end_photo", "field_photo", "area_manager_staff", "area_manager_staff_no",
	"second_area_manager_staff", "rejection_reason", "closure_remarks", "evision_sla", "modified",
]


def _own_session_user():
	"""The signed-in person, refused for Guest, API-key / token requests and the app's shared user."""
	user = frappe.session.user
	if not user or user == "Guest":
		frappe.throw(_("Not signed in."), frappe.AuthenticationError)
	if frappe.get_request_header("Authorization"):
		frappe.throw(_("Sign in with your own login."), frappe.PermissionError)
	if APP_API_ROLE in frappe.get_roles(user):
		frappe.throw(_("Not allowed for the app's shared login."), frappe.PermissionError)
	return user


def _mine_or_filters(user):
	"""or_filters: the user is the Area Manager (Login), or the 2nd Team Area is one of theirs."""
	ors = [[COMPLAINT, "area_manager", "=", user]]
	areas = team_areas_of(user)
	if areas:
		ors.append([COMPLAINT, "second_team_area", "in", areas])
	return ors


@frappe.whitelist()
def my_complaints(status="open"):
	"""{show, complaints}. show: whether the app shows the Complaints tab (an Area Manager, or anyone who
	is the Area Manager on a complaint). complaints: newest first, up to LIMIT, people as names."""
	user = _own_session_user()
	filters = [[COMPLAINT, "docstatus", "<", 2]]
	if status == "done":
		filters += [[COMPLAINT, "workflow_state", "in", DONE_STATES],
			[COMPLAINT, "modified", ">=", frappe.utils.add_days(frappe.utils.nowdate(), -DONE_DAYS)]]
	else:
		filters.append([COMPLAINT, "workflow_state", "not in", DONE_STATES])

	# frappe.get_list = as this user: role permissions and the permission hooks still apply
	rows = frappe.get_list(COMPLAINT, fields=FIELDS, filters=filters, or_filters=_mine_or_filters(user),
		order_by="complaint_date_and_time desc", limit_page_length=LIMIT)

	# Names instead of employee codes (user, 2026-12-29: "don't show emp code"). Server-side lookup:
	# only for complaints this user may already read.
	ids = {r.get(f) for r in rows for f in PEOPLE_FIELDS if r.get(f)}
	names = dict(frappe.get_all("Employee", filters={"name": ["in", list(ids) or [""]]},
		fields=["name", "employee_name"], as_list=True))
	for r in rows:
		for f in PEOPLE_FIELDS:
			if r.get(f):
				r[f + "_name"] = names.get(r[f])

	# 2026-12-30: only what the "Mobile app" grid shows to the Area Manager
	from emp_tracking.app_visibility import AREA_MANAGER as APP_AREA_MANAGER
	from emp_tracking.app_visibility import COMPLAINT as APP_COMPLAINT
	from emp_tracking.app_visibility import strip_row

	for r in rows:
		strip_row(APP_COMPLAINT, r, [APP_AREA_MANAGER])

	# 2026-12-30: the team's phone numbers for the details sheet's call buttons (user: make the app like the
	# proposed screens, "Team on this job" with a call button). Added only where the person is still in the
	# row after strip_row, so the grid's "Splicer / Assistant Splicer names" row also hides their phone.
	# Field Staff > Contact No first, else Employee > Mobile.
	shown = {r.get(f) for r in rows for f in PEOPLE_FIELDS if r.get(f)}
	if shown:
		phones = {e: p for e, p in frappe.get_all("Employee", filters={"name": ["in", list(shown)]},
			fields=["name", "cell_number"], as_list=True) if p}
		phones.update({e: p for e, p in frappe.get_all("Field Staff", filters={"employee": ["in", list(shown)]},
			fields=["employee", "contact_no"], as_list=True) if p})
		for r in rows:
			for f in PEOPLE_FIELDS:
				if r.get(f) and phones.get(r[f]):
					r[f + "_phone"] = phones[r[f]]

	show =bool(rows) or AREA_MANAGER_ROLE in frappe.get_roles(user) or bool(
		frappe.db.exists(COMPLAINT, {"area_manager": user}))
	return {"show": show, "complaints": rows}


@frappe.whitelist()
def complaint_history(complaint=None):
	"""The History sheet for one complaint the signed-in user may read (same data as the field team's)."""
	_own_session_user()
	if not complaint or not frappe.db.exists(COMPLAINT, complaint):
		frappe.throw(_("Complaint not found."), frappe.DoesNotExistError)
	doc = frappe.get_doc(COMPLAINT, complaint)
	# raises PermissionError when this user may not read it (their own rules, hooks included)
	doc.check_permission("read")
	return complaint_history_data(doc, api_user="")


# ---------------------------------------------------------------- Home and My Area (2026-12-30)
AT_RISK_MINUTES = 60  # an open complaint with less than this left on its SLA (or past it) is "at risk"
ATTENTION_LIMIT = 5
AREA_LIMIT = 500
AREA_KINDS = {"sites": "site", "nodes": "node_id", "links": "linkid"}  # My Area tab -> complaint field


def _sla_hours():
	"""EVision Settings > SLA hours, read on the server (the Area Manager's own login may not read the
	settings doctype, which made the app fall back to 4 h)."""
	from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

	return frappe.utils.flt(setting("sla_hours")) or 4


def _open_complaints(user, fields):
	"""All of the user's open complaints (as the user: permission hooks apply), oldest first."""
	return frappe.get_list(COMPLAINT, fields=fields,
		filters=[[COMPLAINT, "docstatus", "<", 2], [COMPLAINT, "workflow_state", "not in", DONE_STATES]],
		or_filters=_mine_or_filters(user), order_by="complaint_date_and_time asc", limit_page_length=0)


def _team(user, open_rows):
	"""The user's team (area_manager_access.team_employees, without the user) with today's status:
	on_job (on one of the user's open complaints), free (last punch today is IN), off (else)."""
	from emp_tracking.area_manager_access import team_employees

	own = set(frappe.get_all("Employee", filters={"user_id": user}, pluck="name"))
	ids = [e for e in team_employees(user) if e not in own]
	if not ids:
		return []
	people = frappe.get_all("Employee", filters={"name": ["in", ids], "status": "Active"},
		fields=["name", "employee_name"], order_by="employee_name asc")
	staff = {s.employee: s for s in frappe.get_all("Field Staff", filters={"employee": ["in", ids]},
		fields=["employee", "staff_type", "contact_no"])}
	# last check-in of today per employee (ordered by time, so the last one wins)
	last = {}
	for c in frappe.get_all("Employee Checkin", filters={"employee": ["in", ids],
			"time": [">=", frappe.utils.nowdate()]}, fields=["employee", "log_type"], order_by="time asc"):
		last[c.employee] = c.log_type
	job = {}
	for r in open_rows:
		for f in PEOPLE_FIELDS:
			if r.get(f):
				job.setdefault(r[f], r.name)
	out = []
	for p in people:
		s = staff.get(p.name) or {}
		status = "on_job" if p.name in job else ("free" if last.get(p.name) == "IN" else "off")
		out.append({"name": p.employee_name or p.name, "role": s.get("staff_type"),
			"phone": s.get("contact_no"), "status": status, "complaint": job.get(p.name)})
	return out


AREA_DOCTYPES = {"sites": "Site", "nodes": "GIS Node", "links": "Network Link"}
# field types not shown in the details sheet (files, long text, layout, tables)
SKIP_TYPES = {"Attach", "Attach Image", "Long Text", "Text Editor", "Code", "HTML", "Table", "Table MultiSelect",
	"Button", "Section Break", "Column Break", "Tab Break", "Geolocation", "Password", "Small Text", "Text"}
SKIP_FIELDS = {"series_no", "naming_series", "custom_kmz_path"}


@frappe.whitelist()
def area_item(kind=None, id=None):
	"""My Area details sheet: {title, rows: [{label, value}], lat, lng, complaints: [...]} for one site / node /
	link. Refused unless the item is on one of the user's own complaints (read as the user, so their
	permission hooks apply); then its own fields are read on the server like my_area's lists."""
	user = _own_session_user()
	doctype, field = AREA_DOCTYPES.get(kind), AREA_KINDS.get(kind)
	if not doctype or not id:
		frappe.throw(_("Unknown item."), frappe.ValidationError)
	complaints = frappe.get_list(COMPLAINT, fields=["name", "workflow_state", "complaint_date_and_time"],
		filters=[[COMPLAINT, "docstatus", "<", 2], [COMPLAINT, field, "=", id]],
		or_filters=_mine_or_filters(user), order_by="complaint_date_and_time desc", limit_page_length=20)
	if not complaints or not frappe.db.exists(doctype, id):
		frappe.throw(_("Not one of your sites, nodes or links."), frappe.PermissionError)

	doc = frappe.get_doc(doctype, id)
	meta = frappe.get_meta(doctype)
	rows = []
	for df in meta.fields:
		if df.fieldtype in SKIP_TYPES or df.fieldname in SKIP_FIELDS or df.hidden:
			continue
		value = doc.get(df.fieldname)
		if df.fieldtype == "Check":
			value = _("Yes") if value else _("No")
		if value in (None, ""):
			continue
		rows.append({"label": _(df.label or df.fieldname), "value": str(value)})
	for c in complaints:
		c["open"] = c.workflow_state not in DONE_STATES
	title = doc.get(meta.title_field) if meta.title_field else None
	return {
		"title": title or doc.name,
		"subtitle": doc.name if title and title != doc.name else None,
		"rows": rows,
		"lat": doc.get("latitude") or None,
		"lng": doc.get("longitude") or None,
		"complaints": complaints,
	}


@frappe.whitelist()
def my_team_ids():
	"""Employee IDs of the signed-in manager's team by Maintenance Team (team leader and members of the
	teams in their team areas, area_manager_access.team_employees), without the manager. Only their own
	team, only for their own session. The app adds these to the employees whose Reports To is the manager."""
	from emp_tracking.area_manager_access import team_employees

	user = _own_session_user()
	own = set(frappe.get_all("Employee", filters={"user_id": user}, pluck="name"))
	return sorted(e for e in team_employees(user) if e not in own)


@frappe.whitelist()
def home_summary():
	"""The Area Manager's Home tab: {sla_hours, open, at_risk, restored_today, attention: [complaints
	closest to / past their SLA], team: {on_job, free, off, total}}."""
	user = _own_session_user()
	sla = _sla_hours()
	rows = _open_complaints(user, ["name", "workflow_state", "complaint_date_and_time", "complaint_type",
		"linkid", "section", "society_name", "location", "area", *PEOPLE_FIELDS])

	# SLA deadline = received + SLA hours (same rule as the app's slaInfo)
	now = frappe.utils.now_datetime()
	for r in rows:
		got = frappe.utils.get_datetime(r.complaint_date_and_time) if r.complaint_date_and_time else None
		r["minutes_left"] = (int((got + timedelta(hours=sla) - now).total_seconds() // 60)
			if got else None)
	timed = sorted((r for r in rows if r.minutes_left is not None), key=lambda r: r.minutes_left)

	# restored today = the time the fibre was restored (evision_closed_on, set by the controller) is today
	restored = frappe.get_list(COMPLAINT, fields=["name"],
		filters=[[COMPLAINT, "evision_closed_on", ">=", frappe.utils.nowdate()]],
		or_filters=_mine_or_filters(user), limit_page_length=0)

	attention = timed[:ATTENTION_LIMIT]
	names = dict(frappe.get_all("Employee", filters={"name": ["in", list({r.get(f) for r in attention
		for f in PEOPLE_FIELDS if r.get(f)}) or [""]]}, fields=["name", "employee_name"], as_list=True))
	for r in attention:
		for f in PEOPLE_FIELDS:
			if r.get(f):
				r[f + "_name"] = names.get(r[f])
	# same "Mobile app" visibility grid as my_complaints
	from emp_tracking.app_visibility import AREA_MANAGER as APP_AREA_MANAGER
	from emp_tracking.app_visibility import COMPLAINT as APP_COMPLAINT
	from emp_tracking.app_visibility import strip_row

	for r in attention:
		strip_row(APP_COMPLAINT, r, [APP_AREA_MANAGER])

	team = _team(user, rows)
	return {
		"sla_hours": sla,
		"open": len(rows),
		"at_risk": sum(1 for r in timed if r.minutes_left < AT_RISK_MINUTES),
		"restored_today": len(restored),
		"attention": attention,
		"team": {k: sum(1 for p in team if p["status"] == k) for k in ("on_job", "free", "off")}
		| {"total": len(team)},
	}


@frappe.whitelist()
def my_area(kind="sites"):
	"""The Area Manager's My Area tab. kind: sites | nodes | links | team. Rows: {id, title, subtitle,
	open (open complaints on it), lat, lng, phone, status}. Sites / nodes / links: only those on the
	user's own complaints (read as the user), never the whole master list."""
	user = _own_session_user()
	if kind == "team":
		return {"kind": kind, "rows": _team(user, _open_complaints(user, ["name", *PEOPLE_FIELDS]))}
	field = AREA_KINDS.get(kind)
	if not field:
		frappe.throw(_("Unknown list."), frappe.ValidationError)

	complaints = frappe.get_list(COMPLAINT, fields=["name", "workflow_state", field],
		filters=[[COMPLAINT, "docstatus", "<", 2], [COMPLAINT, field, "is", "set"]],
		or_filters=_mine_or_filters(user), limit_page_length=0)
	open_count = {}
	for c in complaints:
		open_count.setdefault(c[field], 0)
		if c.workflow_state not in DONE_STATES:
			open_count[c[field]] += 1
	ids = list(open_count)[:AREA_LIMIT] or [""]

	# The master rows are looked up on the server only for names taken from the user's own complaints.
	rows = []
	if kind == "sites":
		sites = frappe.get_all("Site", filters={"name": ["in", ids]}, fields=["name", "site_name", "node"])
		node_area = dict(frappe.get_all("GIS Node", filters={"name": ["in", [s.node for s in sites if s.node]
			or [""]]}, fields=["name", "area"], as_list=True))
		rows = [{"id": s.name, "title": s.site_name or s.name,
			"subtitle": " · ".join(x for x in (node_area.get(s.node), s.node) if x)} for s in sites]
	elif kind == "nodes":
		nodes = frappe.get_all("GIS Node", filters={"name": ["in", ids]}, fields=["name", "area", "team_area"])
		rows = [{"id": n.name, "title": n.area or n.name,
			"subtitle": " · ".join(x for x in (n.name if n.area else None, n.team_area) if x)} for n in nodes]
	else:
		links = frappe.get_all("Network Link", filters={"name": ["in", ids]}, fields=["name", "linkid",
			"operator", "network_type", "status", "node_a", "node_b", "latitude", "longitude"])
		rows = [{"id": l.name, "title": l.linkid or l.name,
			"subtitle": " · ".join(x for x in ((" → ".join(y for y in (l.node_a, l.node_b) if y)), l.operator,
				l.network_type) if x),
			"status": l.status, "lat": l.latitude or None, "lng": l.longitude or None} for l in links]
	for r in rows:
		r["open"] = open_count.get(r["id"], 0)
	# open ones first, then by name
	rows.sort(key=lambda r: (-r["open"], (r["title"] or "").lower()))
	return {"kind": kind, "rows": rows}
