# Copyright (c) 2026, Frappe Technologies and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# NOC Dashboard page: server side
#
# How this file works
#   get_dashboard_data: open complaints right now (Live complaints tab).
#   get_employee_sheet: one employee's month, hours by place and complaints (Employee sheet tab).
#   get_complaint_map: complaints on a map with their details (Map tab).
#   get_team_availability: each team's members today, present / busy / free, last location (Map tab).
#   The Performance tab is served by emp_tracking/noc_reports.py (get_performance).
#
# Change log (creation date not recorded in this file; earlier history is in git)
#   2026-12-23  add_location_hours: only an Approved Employee Home Location counts as home (Pending,
#               Rejected and blank ones are ignored). User: "only count approved home".
#   2026-12-19  add_complaint_counts: an area supervisor's team areas come from the new Team Area master
#               (Area 1-6 moved out of Area) as well as their localities.
#   2026-12-17  Field hours rule widened (add_location_hours): time in the person's own team area is
#               field at any time; from accepting a complaint until it is restored all time is field
#               wherever they are (another area's complaint counts from acceptance). Home / office first.
#   2026-12-16  get_team_availability's body moved to team_availability(day, list_fn) so the Operations
#               Overview page can reuse it (same result for the NOC map).
#   2026-12-16  get_team_availability also gives each team's crews (make_crews): 1 Splicer + 1 Assistant
#               Splicer = one crew, free / busy / single (user: "one splicer plus one rider is equal to
#               one team, show team-wise").
#   2026-12-16  Field hours rule (add_location_hours, field_windows): from accepting a complaint until it
#               is restored, time in that complaint's team area (or 2nd team area) is field, whichever
#               team the person is in; home and office are checked first. Time at the complaint's
#               own site is field only inside that window too. by_team gives field time per team.
#   2026-12-15  get_team_availability for the Map tab: per team today, who is present (punch or
#               Attendance), busy on an open complaint or free, and each member's last phone location.
#   2026-12-15  get_team_availability: each member's "work" = the open complaints they are on, with
#               building, status, age and their role on it (user: "if occupied then working on which
#               complaint").
#   2026-12-15  Members without a location today get their last ping of an earlier day, else their saved
#               home location ("source"), so every team member can be shown on the map.
#   2026-12-12  add_complaint_counts: an Area Manager also counts complaints of their team area and those
#               where it is the 2nd Team Area (complaint between two areas).
#   2026-12-01  add_location_hours: "field" also covers complaints where the employee is 2nd Rider /
#               2nd Splicer, and complaints without coordinates use their building's KMZ pin.
#   2026-11-27  get_complaint_route also returns each route's building (site, site_name), so the Map tab can
#               highlight all routes of one building on hover. It also returns building points
#               (each building's KMZ pin; Site has no coordinates) for the map.
#   2026-11-26  get_complaint_route: the clicked complaint's node and its KMZ routes on the Map tab.
#   2026-11-26  Header added. get_complaint_map for the new Map tab (user's request: a map with
#               only complaints; clicking one shows its details).
# ---------------------------------------------------------------------------------------------

import math

import frappe
from frappe import _
from frappe.utils import (
	add_days,
	flt,
	formatdate,
	get_datetime,
	get_first_day,
	get_last_day,
	getdate,
	now_datetime,
	time_diff_in_seconds,
)

# 2026-11-27: SLA hours, location radius / ping gap and map limits come from EVision Settings;
# the constants below (MTTR_LIMIT_HOURS, DEFAULT_RADIUS_M, MAX_PING_GAP_SECONDS, MAP_LIMIT,
# ROUTE_LIMIT) are only the documented defaults
from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

# Dashboard status buckets, in display order, and the workflow states that fall in each.
STATUS_BUCKETS = {
	"NEED TO ASSIGN": ("New", "NOC Verification", "Assigned to Area Manager", "Rejected"),
	"WIP": ("Assigned to Maintenance Team", "Accepted", "In Progress", "Restoration"),
}
# 2026-12-30: + Confirmation Pending (field work in; new complaint flow)
CLOSED_STATES = ("Confirmation Pending", "Fiber Restored", "Awaiting Operator Confirmation", "Resolved", "Closed")
MTTR_LIMIT_HOURS = 4
OTHER = "OTHER"

FIELDS = [
	"name",
	"workflow_state",
	"operatorcustomer",
	"complaint_type",
	"linkid",
	"area",
	"mapped_vendor",
	"rider",
	"splicer",
	"complaint_date_and_time",
	"modified",
]


@frappe.whitelist()
def get_dashboard_data(closed_date=None):
	closed_date = getdate(closed_date)
	now = now_datetime()

	open_rows = frappe.get_list(
		"Complaint Information",
		filters={"workflow_state": ["not in", CLOSED_STATES]},
		fields=FIELDS,
		limit_page_length=0,
	)
	# No closing date is stored on the complaint, so the day it was last changed stands in for it.
	closed_rows = frappe.get_list(
		"Complaint Information",
		filters={
			"workflow_state": ["in", CLOSED_STATES],
			"modified": ["between", [closed_date, closed_date]],
		},
		fields=FIELDS,
		limit_page_length=0,
	)

	employees = {r.rider for r in open_rows + closed_rows} | {r.splicer for r in open_rows + closed_rows}
	employees.discard(None)
	names = dict(
		frappe.get_all(
			"Employee", filters={"name": ["in", list(employees)]}, fields=["name", "employee_name"], as_list=True
		)
	) if employees else {}

	for row in open_rows + closed_rows:
		row.bucket = bucket_of(row.workflow_state)
		# Several complaints on one LINKID are the same fibre cut.
		row.cut = row.linkid or row.name
		row.owner_group = (row.mapped_vendor or row.area or OTHER).upper()
		worker = row.splicer or row.rider
		row.worker = (names.get(worker) or worker or OTHER).upper()
		row.age = max(time_diff_in_seconds(now, get_datetime(row.complaint_date_and_time)), 0)

	overdue = [r for r in open_rows if r.age > setting("sla_hours") * 3600]
	wip = [r for r in open_rows if r.bucket == "WIP"]

	return {
		"closed_date": str(closed_date),
		"mttr_limit_hours": setting("sla_hours"),
		"status": status_summary(open_rows),
		"status_description": grouped(open_rows, "bucket", "owner_group"),
		"company": company_summary(open_rows),
		"working": flat(wip, "worker"),
		"closed": flat(closed_rows, "worker"),
		"overdue": grouped(overdue, "bucket", "owner_group", with_age=True),
	}


def bucket_of(state):
	for bucket, states in STATUS_BUCKETS.items():
		if state in states:
			return bucket
	return (state or _("No Status")).upper()


def bucket_order(rows):
	"""Known buckets first in their fixed order, then any state the workflow gains later."""
	seen = {r.bucket for r in rows}
	known = [b for b in STATUS_BUCKETS if b in seen]
	return known + sorted(seen - set(known))


def cuts(rows):
	return len({r.cut for r in rows})


def status_summary(rows):
	out = []
	for bucket in bucket_order(rows):
		members = [r for r in rows if r.bucket == bucket]
		out.append(
			{
				"label": bucket,
				"unique_cut": cuts(members),
				"sr_received": len(members),
				# lets the dashboard tile open the complaint list filtered to this bucket
				"states": sorted({r.workflow_state for r in members if r.workflow_state}),
			}
		)
	return {"rows": out, "unique_cut": sum(r["unique_cut"] for r in out), "sr_received": len(rows)}


def grouped(rows, group_key, child_key, with_age=False):
	"""Two-level pivot: group -> children, each with a unique-cut count (and oldest age)."""
	out, total = [], 0
	for group in bucket_order(rows) if group_key == "bucket" else sorted({r[group_key] for r in rows}):
		members = [r for r in rows if r[group_key] == group]
		children = []
		for child in sorted({r[child_key] for r in members}):
			sub = [r for r in members if r[child_key] == child]
			entry = {"label": child, "unique_cut": cuts(sub)}
			if with_age:
				entry["age"] = max(r.age for r in sub)
			children.append(entry)
		group_total = sum(c["unique_cut"] for c in children)
		total += group_total
		out.append({"label": group, "unique_cut": group_total, "children": children})
	return {"rows": out, "unique_cut": total}


def company_summary(rows):
	"""Operator -> complaint type rows against status-bucket columns."""
	columns = bucket_order(rows)

	def counts(members):
		by_bucket = {c: cuts([r for r in members if r.bucket == c]) for c in columns}
		return {"by_bucket": by_bucket, "total": sum(by_bucket.values())}

	out = []
	for operator in sorted({r.operatorcustomer or OTHER for r in rows}):
		members = [r for r in rows if (r.operatorcustomer or OTHER) == operator]
		children = []
		for ctype in sorted({r.complaint_type or OTHER for r in members}):
			sub = [r for r in members if (r.complaint_type or OTHER) == ctype]
			children.append({"label": ctype.upper(), **counts(sub)})
		by_bucket = {c: sum(ch["by_bucket"][c] for ch in children) for c in columns}
		out.append(
			{"label": operator.upper(), "by_bucket": by_bucket, "total": sum(by_bucket.values()), "children": children}
		)
	by_bucket = {c: sum(o["by_bucket"][c] for o in out) for c in columns}
	return {"columns": columns, "rows": out, "by_bucket": by_bucket, "total": sum(by_bucket.values())}


def flat(rows, key):
	out = [
		{"label": label, "unique_cut": cuts([r for r in rows if r[key] == label])}
		for label in sorted({r[key] for r in rows})
	]
	return {"rows": out, "unique_cut": sum(r["unique_cut"] for r in out)}


# ---- Employee / area supervisor monthly sheet --------------------------------------------

SHEET_ROLES = ("NOC Head", "Area Manager", "System Manager")
LOCATION_TYPES = ("field", "home", "office", "other")
DEFAULT_RADIUS_M = 200
# A gap longer than this between two pings means the phone was not reporting; it is not counted.
MAX_PING_GAP_SECONDS = 15 * 60


@frappe.whitelist()
def get_employee_sheet(employee, month=None):
	"""One row per day of the month: hours by location type and complaint counts for an employee."""
	frappe.only_for(SHEET_ROLES)
	start = get_first_day(getdate(month))
	end = get_last_day(start)
	days = {add_days(start, i): new_day() for i in range((end - start).days + 1)}

	add_location_hours(days, employee, start, end)
	add_complaint_counts(days, employee, start, end)

	rows = []
	for day, values in days.items():
		restored = values.pop("restore_seconds")
		values["mttr"] = sum(restored) / len(restored) if restored else 0
		rows.append({"date": str(day), **values})

	total = {key: sum(r[key] for r in rows) for key in (*LOCATION_TYPES, "complaints", "restored", "in_sla", "out_sla")}
	total["mttr"] = sum(r["mttr"] * r["restored"] for r in rows) / total["restored"] if total["restored"] else 0
	return {
		"employee_name": frappe.db.get_value("Employee", employee, "employee_name") or employee,
		"month": formatdate(start, "MMMM yyyy"),
		"rows": rows,
		"total": total,
	}


def new_day():
	return {**dict.fromkeys(LOCATION_TYPES, 0), "complaints": 0, "restored": 0, "in_sla": 0, "out_sla": 0, "restore_seconds": []}


def add_location_hours(days, employee, start, end, by_team=None):
	"""Seconds at field / home / office / other per day, from the employee's Location Pings.

	2026-12-16 field rule (user: "when he accepts the complaint, if he is in that complaint's area,
	that is field; an Area 1 splicer on an Area 2 complaint is field too"): while a complaint of his
	is accepted and not yet restored (field_windows), time inside that complaint's team area (or its
	2nd team area) counts as field, whichever team the person belongs to. Order of the checks: at an
	assigned complaint's site in its window -> field; at home -> home; at the office -> office; in
	the complaint's area in its window -> field; else other. Home and office come before the area
	so that a night at home inside the area during a long open complaint is not field.
	by_team: optional dict, gets field seconds per complaint team ({team: seconds}) for the
	"worked for another team" figure (get_staff_dashboard).

	CHANGE NOTE
	Date: 2026-12-17
	Change: (1) Time inside the person's own team area (the area of their Maintenance Team, e.g. an
	        Area 2 splicer in Area 2) is field at any time, complaint or not. (2) From accepting a
	        complaint until it is restored, all time counts as field wherever the person is (travel
	        to and work in another area, e.g. an Area 2 splicer on an Area 3 complaint), not only
	        time inside the complaint's area. Home and office are still checked first.
	Reason: user: "if he is in area 2 that should be counted as field hours; if he gets a complaint of
	        area 3, his field hours should be counted from the time he accepted the complaint".
	Order of the checks now: at an open complaint's site -> field; at home -> home; at the office ->
	office; a complaint open (accepted, not restored) -> field; in own team area -> field; else other."""
	pings = frappe.get_all(
		"Location Ping",
		filters={"employee": employee, "timestamp": ["between", [start, end]]},
		fields=["timestamp", "latitude", "longitude"],
		order_by="timestamp asc",
		limit_page_length=0,
	)
	if not pings:
		return

	# 2026-12-23: only a home location the approver has Approved counts; a Pending or Rejected one
	# (or one with no status) must not turn time into "home" hours.
	home = frappe.get_all(
		"Employee Home Location",
		filters={"employee": employee, "approval_status": "Approved"},
		fields=["latitude", "longitude", "geofence_radius_meters as radius"],
	)
	offices = frappe.get_all("Shift Location", fields=["latitude", "longitude", "checkin_radius as radius"])
	# 2026-12-01: the sites of the complaints this employee was sent to (also as 2nd Rider / 2nd
	# Splicer); a complaint without coordinates uses its building's KMZ pin.
	# 2026-12-16: per complaint, and only inside its accepted -> restored window (field_windows).
	windows = field_windows(employee, start, end)
	from emp_tracking.emp_tracking.doctype.area.area import team_area_at

	# 2026-12-17: the person's own team area(s): the areas of the Maintenance Teams they are an active
	# member of (Maintenance Team.area uses the same names as the area boundaries, e.g. "Area 2").
	own_teams = frappe.get_all("Maintenance Team Member",
		filters={"parenttype": "Maintenance Team", "employee": employee, "active": 1}, pluck="parent")
	own_areas = set(frappe.get_all("Maintenance Team", filters={"name": ["in", own_teams]}, pluck="area")) if own_teams else set()
	own_areas.discard(None)

	def location_type(ping):
		"""(type, window) of one ping; window is the complaint it counts for when type is field."""
		t = get_datetime(ping.timestamp)
		open_now = [w for w in windows if w["start"] <= t < w["end"]]
		for w in open_now:
			if near(ping, w["places"]):
				return "field", w
		if near(ping, home):
			return "home", None
		if near(ping, offices):
			return "office", None
		area = team_area_at(ping.latitude, ping.longitude) if (open_now or own_areas) else None
		if open_now:
			# 2026-12-17: a complaint is open since he accepted it: field wherever he is. It counts for
			# the complaint whose area he is in, else the first open one (by_team).
			return "field", next((w for w in open_now if area and area in w["areas"]), open_now[0])
		if area and area in own_areas:
			return "field", None  # 2026-12-17: in his own team area
		return "other", None

	for ping, following in zip(pings, pings[1:]):
		gap = time_diff_in_seconds(following.timestamp, ping.timestamp)
		day = getdate(ping.timestamp)
		if 0 < gap <= setting("max_ping_gap_minutes") * 60 and day == getdate(following.timestamp) and ping.latitude and ping.longitude:
			kind, window = location_type(ping)
			days[day][kind] += gap
			if by_team is not None and window:
				by_team[window["team"]] = by_team.get(window["team"], 0) + gap


# Steps from which a complaint counts as accepted by the field team, and its restore steps
# (fixtures/workflow.json). 2026-12-16.
ACCEPTED_STATES = ("Accepted", "In Progress")
RESTORED_STATES = ("Confirmation Pending", "Fiber Restored", "Awaiting Operator Confirmation", "Resolved", "Closed")  # 2026-12-30: + Confirmation Pending


# Date: 2026-12-16
def field_windows(employee, start, end):
	"""The employee's complaints (any of the four people fields) open for field work between start and
	end, each as {complaint, team, areas, places, start, end}:
	  start = when the complaint first reached Accepted / In Progress (the Version log), else the
	          time the team was assigned (call_assigned_on: imported complaints have no log);
	  end   = RKBG SR Closed On (Fiber Restored), else when it first reached a restored step, else
	          now while it is still open;
	  areas = its team area and 2nd team area (the boundaries field time is counted in);
	  places = its own position / its building's KMZ pins (time there is field even at home)."""
	import json

	start_dt, end_dt = get_datetime(start), get_datetime(add_days(getdate(end), 1))
	rows = frappe.get_all("Complaint Information",
		or_filters={"rider": employee, "splicer": employee, "second_rider": employee, "second_splicer": employee},
		filters=[["call_assigned_on", "<", end_dt]],
		fields=["name", "maintenance_team", "team_area", "second_team_area", "call_assigned_on", "evision_closed_on",
			"workflow_state", "latitude", "longitude", "operator_latitude", "operator_longitude", "site"],
		limit_page_length=0)
	rows = [r for r in rows if not r.evision_closed_on or get_datetime(r.evision_closed_on) > start_dt]
	if not rows:
		return []

	# first time each complaint reached an accepted / a restored step, from the Version log
	accepted, restored = {}, {}
	for v in frappe.get_all("Version", filters={"ref_doctype": "Complaint Information", "docname": ["in", [r.name for r in rows]]},
			fields=["docname", "creation", "data"], order_by="creation asc", limit_page_length=0):
		if '"workflow_state"' not in (v.data or ""):
			continue
		try:
			changed = json.loads(v.data).get("changed") or []
		except ValueError:
			continue
		for field, _old, new in changed:
			if field == "workflow_state":
				if new in ACCEPTED_STATES:
					accepted.setdefault(v.docname, v.creation)
				if new in RESTORED_STATES:
					restored.setdefault(v.docname, v.creation)

	buildings = {r.site for r in rows if r.site}
	pins = {}
	if buildings and frappe.get_meta("KMZ Point").has_field("custom_site"):
		for p in frappe.get_all("KMZ Point", filters={"custom_site": ["in", list(buildings)]},
				fields=["custom_site", "latitude", "longitude"], limit_page_length=0):
			pins.setdefault(p.custom_site, []).append({"latitude": p.latitude, "longitude": p.longitude})

	now = now_datetime()
	out = []
	for r in rows:
		w_start = accepted.get(r.name) or r.call_assigned_on
		if not w_start:
			continue
		w_end = r.evision_closed_on or restored.get(r.name) or (None if r.workflow_state in RESTORED_STATES else now)
		if not w_end:
			continue  # restored, but no time known: no window
		lat, lng = r.latitude or r.operator_latitude, r.longitude or r.operator_longitude
		places = [{"latitude": lat, "longitude": lng}] if lat and lng else pins.get(r.site, [])
		out.append({"complaint": r.name, "team": r.maintenance_team or "", "start": get_datetime(w_start),
			"end": get_datetime(w_end), "areas": {a for a in (r.team_area, r.second_team_area) if a}, "places": places})
	return out


def near(ping, places):
	for place in places:
		if place.get("latitude") and place.get("longitude"):
			if distance_m(ping.latitude, ping.longitude, place["latitude"], place["longitude"]) <= (
				place.get("radius") or setting("location_radius_m")
			):
				return True
	return False


def distance_m(lat1, lon1, lat2, lon2):
	"""Haversine distance in metres."""
	p1, p2 = math.radians(lat1), math.radians(lat2)
	a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
	return 6371000 * 2 * math.asin(math.sqrt(a))


def add_complaint_counts(days, employee, start, end):
	# An area supervisor is counted on every complaint in their areas, a rider/splicer on their own.
	user = frappe.db.get_value("Employee", employee, "user_id")
	# 2026-12-19: their localities (Area) and their team areas (Team Area master)
	areas = (frappe.get_all("Area", filters={"area_manager": user}, pluck="name")
		+ frappe.get_all("Team Area", filters={"area_manager": user}, pluck="name")) if user else []
	or_filters = {"rider": employee, "splicer": employee}
	if areas:
		or_filters["area"] = ["in", areas]
		# 2026-12-12: a complaint between two team areas counts for both Area Managers
		or_filters["team_area"] = ["in", areas]
		or_filters["second_team_area"] = ["in", areas]
	fields = ["workflow_state", "complaint_date_and_time", "modified"]

	received = frappe.get_all(
		"Complaint Information",
		filters={"complaint_date_and_time": ["between", [start, end]]},
		or_filters=or_filters,
		fields=fields,
		limit_page_length=0,
	)
	for row in received:
		days[getdate(row.complaint_date_and_time)]["complaints"] += 1

	# No restore time is stored on the complaint, so the last change to a closed one stands in for it.
	restored = frappe.get_all(
		"Complaint Information",
		filters={"workflow_state": ["in", CLOSED_STATES], "modified": ["between", [start, end]]},
		or_filters=or_filters,
		fields=fields,
		limit_page_length=0,
	)
	for row in restored:
		day = days[getdate(row.modified)]
		seconds = max(time_diff_in_seconds(row.modified, get_datetime(row.complaint_date_and_time)), 0)
		day["restored"] += 1
		day["in_sla" if seconds <= setting("sla_hours") * 3600 else "out_sla"] += 1
		day["restore_seconds"].append(seconds)


# ---- complaints map (2026-11-26) -----------------------------------------------------------

MAP_LIMIT = 5000
MAP_FIELDS = [
	"name", "workflow_state", "link_status", "operatorcustomer", "complaint_type", "priority", "complaint_code",
	"unique_cut", "incident_number", "complaint_date_and_time", "evision_closed_on", "evision_sla", "evision_mttr",
	"maintenance_team", "mapped_vendor", "splicer", "rider", "area", "linkid", "site", "society_name",
	"link_as_reported", "location", "latitude", "longitude", "operator_latitude", "operator_longitude",
]


# Date: 2026-11-26
@frappe.whitelist()
def get_complaint_map(from_date=None, to_date=None, status="Open", team=None):
	"""Complaints for the Map tab, each with its details and the best known position:
	its own latitude / longitude, else the operator's (Vodafone), else its LINKID's Network Link,
	else a KMZ pin of its Site. Open = every open complaint (dates ignored); Closed / All = received
	between the dates. Complaints with none of these positions are counted in `missing`, not drawn.
	get_list applies the user's permissions."""
	filters = [["docstatus", "<", 2]]
	if status == "Open":
		filters.append(["workflow_state", "not in", CLOSED_STATES])
	else:
		start, end = getdate(from_date or get_first_day(now_datetime())), getdate(to_date or now_datetime())
		filters.append(["complaint_date_and_time", "between", [start, end]])
		if status == "Closed":
			filters.append(["workflow_state", "in", CLOSED_STATES])
	if team:
		filters.append(["maintenance_team", "=", team])
	rows = frappe.get_list("Complaint Information", filters=filters, fields=MAP_FIELDS,
		order_by="complaint_date_and_time desc", limit_page_length=setting("noc_map_limit"))

	def coords(lat, lon):
		lat, lon = float(lat or 0), float(lon or 0)
		return (lat, lon) if lat and lon else None

	links = {r.name: coords(r.latitude, r.longitude) for r in frappe.get_all("Network Link",
		filters={"name": ["in", list({r.linkid for r in rows if r.linkid})]}, fields=["name", "latitude", "longitude"])} \
		if any(r.linkid for r in rows) else {}
	pins = {}
	sites = list({r.site for r in rows if r.site})
	for p in frappe.get_list("KMZ Point", filters={"custom_site": ["in", sites]}, fields=["custom_site", "latitude", "longitude"],
			limit_page_length=0) if sites else []:
		pins.setdefault(p.custom_site, coords(p.latitude, p.longitude))
	people = {r.splicer for r in rows} | {r.rider for r in rows}
	people.discard(None)
	names = dict(frappe.get_all("Employee", filters={"name": ["in", list(people)]}, fields=["name", "employee_name"],
		as_list=True)) if people else {}

	now = now_datetime()
	points, missing = [], 0
	for r in rows:
		for source, pos in (("Complaint", coords(r.latitude, r.longitude)), ("Operator", coords(r.operator_latitude, r.operator_longitude)),
				("LINKID", links.get(r.linkid)), ("Site pin", pins.get(r.site))):
			if pos:
				break
		else:
			missing += 1
			continue
		received = get_datetime(r.complaint_date_and_time) if r.complaint_date_and_time else None
		is_open = r.workflow_state not in CLOSED_STATES
		age = time_diff_in_seconds(now, received) if is_open and received else None
		points.append({
			"name": r.name, "lat": round(pos[0], 6), "lng": round(pos[1], 6), "source": source,
			"open": is_open, "overdue": bool(age and age > setting("sla_hours") * 3600), "age": age,
			"state": r.workflow_state, "link_status": r.link_status, "operator": r.operatorcustomer,
			"type": r.complaint_type, "priority": r.priority, "code": r.complaint_code, "cut": r.unique_cut,
			"inc": r.incident_number, "received": str(r.complaint_date_and_time or ""), "closed": str(r.evision_closed_on or ""),
			"sla": r.evision_sla, "mttr": r.evision_mttr, "team": r.maintenance_team, "vendor": r.mapped_vendor,
			"splicer": names.get(r.splicer) or r.splicer, "rider": names.get(r.rider) or r.rider, "area": r.area,
			"linkid": r.linkid, "site": r.society_name or r.site, "link": r.link_as_reported, "place": r.location,
		})
	return {"points": points, "missing": missing, "total": len(rows), "limited": len(rows) >= setting("noc_map_limit"),
		"mttr_limit_hours": setting("sla_hours")}


# Date: 2026-12-15
# Map tab: team availability today (user: "show team availability on NOC map").
PRESENT_STATUSES = ("Present", "Half Day", "Work From Home")  # as noc_reports.PRESENT
PEOPLE_FIELDS = ("splicer", "second_splicer", "rider", "second_rider")
# the person's role on a complaint, as the form names the fields (Rider = Assistant Splicer since 2026-12-12)
JOB_ROLES = {"splicer": "Splicer", "second_splicer": "2nd Splicer", "rider": "Assistant Splicer",
	"second_rider": "2nd Assistant Splicer"}
PING_FRESH_MINUTES = 60


@frappe.whitelist()
def get_team_availability(day=None):
	"""Each maintenance team's active members (Maintenance Team > Members) today:
	present: punched in today (any Employee Checkin) or a submitted Attendance of Present / Half Day /
	  Work From Home. Attendance alone is not enough, because attendance marking can be paused;
	busy: put on an open complaint as splicer, assistant splicer or their 2nd (with those complaints);
	free: present and not busy;
	last phone location today (Location Ping), with fresh = sent in the last PING_FRESH_MINUTES.
	day: another date for presence and locations (the page always asks for today); busy is always
	the complaints open now."""
	frappe.has_permission("Complaint Information", "read", throw=True)
	return team_availability(day, frappe.get_list)


# 2026-12-16: the body of get_team_availability, also used by operations_api (the app's Areas tab), which checks
# the user's areas itself and reads complaints with frappe.get_all (list_fn); the NOC map keeps
# frappe.get_list (the user's own permissions)
def team_availability(day=None, list_fn=frappe.get_all):
	today = getdate(day)
	start, end = get_datetime(today), get_datetime(add_days(today, 1))
	now = now_datetime()

	teams = {t.name: t for t in frappe.get_all("Maintenance Team", filters={"status": ["!=", "Inactive"]},
		fields=["name", "team_colour", "area"], order_by="name asc")}
	members = frappe.get_all("Maintenance Team Member",
		filters={"parenttype": "Maintenance Team", "parent": ["in", list(teams) or [""]], "active": 1},
		fields=["parent", "employee", "employee_name", "role"], order_by="parent asc, idx asc", limit_page_length=0)
	emps = list({m.employee for m in members if m.employee})
	if not emps:
		return {"teams": [], "as_of": str(now)}

	punched = set(frappe.get_all("Employee Checkin", filters={"employee": ["in", emps], "time": ["between", [start, end]]},
		pluck="employee", distinct=True, limit_page_length=0))
	attended = set(frappe.get_all("Attendance", filters={"employee": ["in", emps], "docstatus": 1,
		"attendance_date": today, "status": ["in", PRESENT_STATUSES]}, pluck="employee", limit_page_length=0))

	# open complaints each person is on (any of the four people fields)
	# 2026-12-15: with what the map needs to say what they are working on: building / link, status,
	# how long open, and the person's role on it
	on_job = {}
	job_pairs = []
	for c in list_fn("Complaint Information", filters=[["workflow_state", "not in", CLOSED_STATES], ["docstatus", "<", 2]],
			fields=["name", "society_name", "site", "link_as_reported", "workflow_state", "complaint_date_and_time",
				"maintenance_team", *PEOPLE_FIELDS], order_by="complaint_date_and_time asc", limit_page_length=0):
		for k in PEOPLE_FIELDS:
			if c.get(k):
				on_job.setdefault(c.get(k), []).append({
					"name": c.name, "as": JOB_ROLES[k], "site": c.society_name or c.site or c.link_as_reported or "",
					"state": c.workflow_state, "team": c.maintenance_team or "",
					"age": int(time_diff_in_seconds(now, c.complaint_date_and_time)) if c.complaint_date_and_time else None,
				})
		# 2026-12-16: who works together on it (Splicer + Assistant Splicer, and the 2nd pair), for crews
		job_pairs.extend([(c.splicer, c.rider), (c.second_splicer, c.second_rider)])

	# last ping today per person: newest timestamp first, the first row per employee wins
	last = {}
	for p in frappe.get_all("Location Ping", filters={"employee": ["in", emps], "timestamp": ["between", [start, end]]},
			fields=["employee", "timestamp", "latitude", "longitude"], order_by="timestamp desc", limit_page_length=0):
		if p.employee not in last and flt(p.latitude) and flt(p.longitude):
			last[p.employee] = p
	for p in last.values():
		p.source = "today"
	# 2026-12-15: every member on the map (user: "also show team members on the NOC map"): without a
	# location today, the last one from an earlier day, else the saved home location; the page puts
	# someone with neither next to the complaint they are on
	rest = [e for e in emps if e not in last]
	if rest:
		for p in frappe.db.sql("""select p.employee, p.timestamp, p.latitude, p.longitude from `tabLocation Ping` p
				join (select employee, max(timestamp) ts from `tabLocation Ping`
					where employee in %(e)s and timestamp < %(s)s and coalesce(latitude, 0) != 0 group by employee) m
				on m.employee = p.employee and m.ts = p.timestamp""", {"e": rest, "s": start}, as_dict=True):
			if p.employee not in last and flt(p.latitude) and flt(p.longitude):
				p.source = "earlier"
				last[p.employee] = p
		for h in frappe.get_all("Employee Home Location", filters={"employee": ["in", [e for e in rest if e not in last] or [""]]},
				fields=["employee", "latitude", "longitude"]):
			if h.employee not in last and flt(h.latitude) and flt(h.longitude):
				last[h.employee] = frappe._dict(h, timestamp=None, source="home")

	out = {}
	for m in members:
		t = teams[m.parent]
		row = out.setdefault(m.parent, {"team": m.parent, "colour": t.team_colour or "", "area": t.area or "",
			"members": [], "present": 0, "busy": 0, "free": 0})
		present = m.employee in punched or m.employee in attended
		work = on_job.get(m.employee, [])  # oldest complaint first
		jobs = [w["name"] for w in work]
		ping = last.get(m.employee)
		row["members"].append({
			"employee": m.employee, "name": m.employee_name or m.employee, "role": m.role or "",
			"present": present, "busy": bool(jobs), "jobs": jobs, "work": work,
			"lat": round(flt(ping.latitude), 6) if ping else None, "lng": round(flt(ping.longitude), 6) if ping else None,
			"seen": str(ping.timestamp) if ping and ping.timestamp else "",
			# where the position comes from: today / earlier (last ping of a past day) / home; the page
			# adds "job" (next to their complaint) for members with none of these
			"source": ping.source if ping else "",
			"fresh": bool(ping and ping.source == "today" and time_diff_in_seconds(now, ping.timestamp) <= PING_FRESH_MINUTES * 60),
		})
		row["present"] += present
		row["busy"] += present and bool(jobs)
		row["free"] += present and not jobs
	# 2026-12-16: availability team-wise (user: "one splicer plus one rider is equal to one team")
	for row in out.values():
		row.update(make_crews(row["members"], job_pairs))
	return {"teams": list(out.values()), "as_of": str(now), "fresh_minutes": PING_FRESH_MINUTES}


# Date: 2026-12-16
def make_crews(members, job_pairs):
	"""A team's crews today: one crew = 1 Splicer + 1 Assistant Splicer (user's request). Only people
	present or on an open complaint take part; Team Leaders and Helpers are not in crews.
	  1. a splicer and an assistant put on the same open complaint are one crew (busy);
	  2. the other free splicers and free assistants pair up in the team's member order (free);
	  3. whoever is left has no partner: busy when on a complaint, else "single".
	Returns {"crews": [{"splicer": i, "assistant": i, "status": free | busy | single}], "crews_free",
	"crews_busy", "crews_single"}; i = index into members (None when the place is empty)."""
	idx = {m["employee"]: i for i, m in enumerate(members)}
	available = [i for i, m in enumerate(members) if m["present"] or m["busy"]]
	S = [i for i in available if members[i]["role"] == "Splicer"]
	A = [i for i in available if members[i]["role"] == "Assistant Splicer"]
	used, crews = set(), []

	def add(s, a):
		used.update(i for i in (s, a) if i is not None)
		people = [members[i] for i in (s, a) if i is not None]
		status = "busy" if any(m["busy"] for m in people) else ("free" if s is not None and a is not None else "single")
		crews.append({"splicer": s, "assistant": a, "status": status})

	for sp, ap in job_pairs:
		s, a = idx.get(sp), idx.get(ap)
		if s in S and a in A and s not in used and a not in used:
			add(s, a)
	free_a = [a for a in A if a not in used and not members[a]["busy"]]
	for s in S:
		if s not in used and not members[s]["busy"] and free_a:
			add(s, free_a.pop(0))
	for i in S + A:
		if i not in used:
			add(i, None) if i in S else add(None, i)
	count = lambda st: sum(1 for c in crews if c["status"] == st)
	return {"crews": crews, "crews_free": count("free"), "crews_busy": count("busy"), "crews_single": count("single")}


# Date: 2026-11-26
# Map tab: the clicked complaint's node and its KMZ fibre routes (user's request: "show the
# complaint's node route on the map").
ROUTE_LIMIT = 400
# 2026-11-27: get_complaint_route also returns the node's Encloser / JC pins (node_enclosures)
# 2026-11-27: limits, SLA, radius and ping gap read from EVision Settings (setting(...))


@frappe.whitelist()
def get_complaint_route(complaint):
	"""The complaint's GIS Node, worked out from its Node ID, else its GIS Node ID, else its Site's
	node, else its LINKID's Network Link; then that node's KMZ Routes as [[lat, lon], ...] lines.
	Routes of the complaint's own Site (building) are flagged so the map can draw them stronger."""
	from emp_tracking.emp_tracking.page.kmz_map.kmz_map import route_coords

	doc = frappe.get_doc("Complaint Information", complaint)
	doc.check_permission("read")
	candidates = [doc.get("node_id"), doc.get("gis_node_id")]
	if doc.site:
		candidates.append(frappe.db.get_value("Site", doc.site, "node"))
	if doc.linkid:
		link = frappe.db.get_value("Network Link", doc.linkid, ["gis_node_id", "node_id"], as_dict=True) or {}
		candidates += [link.get("gis_node_id"), link.get("node_id")]
	node = next((c for c in candidates if c and frappe.db.exists("GIS Node", c)), None)
	if not node:
		return {"node": None, "routes": [], "site": doc.site}

	rows = frappe.get_list("KMZ Route", filters={"gis": node}, fields=["name", "route_name", "location", "length_m", "custom_site"],
		limit_page_length=setting("noc_route_limit") + 1)
	# building names for the hover tooltip, fetched in one query
	site_ids = list({r.custom_site for r in rows if r.custom_site})
	site_names = dict(frappe.get_all("Site", filters={"name": ["in", site_ids]}, fields=["name", "site_name"],
		as_list=True)) if site_ids else {}
	routes = []
	for r in rows[:setting("noc_route_limit")]:
		coords = route_coords(r.location)
		if len(coords) >= 2:
			routes.append({"name": r.name, "title": r.route_name, "coords": coords, "length_m": r.length_m,
				"site": r.custom_site, "site_name": site_names.get(r.custom_site),
				"own_site": bool(doc.site and r.custom_site == doc.site)})

	# 2026-11-27: building points. Site has no coordinates, so a building's position is its first
	# KMZ Point (pin) with that site; buildings without a pin are only counted (no_pin).
	pin_sites = set(site_ids) | ({doc.site} if doc.site else set())
	pins = {}
	for p in frappe.get_list("KMZ Point", filters={"custom_site": ["in", list(pin_sites)]},
			fields=["custom_site", "latitude", "longitude"], limit_page_length=0) if pin_sites else []:
		if flt(p.latitude) and flt(p.longitude):
			pins.setdefault(p.custom_site, [round(flt(p.latitude), 6), round(flt(p.longitude), 6)])
	if doc.site and doc.site not in site_names:
		site_names[doc.site] = frappe.db.get_value("Site", doc.site, "site_name")
	route_count = {}
	for r in routes:
		if r["site"]:
			route_count[r["site"]] = route_count.get(r["site"], 0) + 1
	buildings = [{"site": s, "site_name": site_names.get(s), "lat": pos[0], "lng": pos[1],
		"routes": route_count.get(s, 0), "own_site": s == doc.site} for s, pos in pins.items()]
	return {"node": node, "site": doc.site, "routes": routes, "limited": len(rows) > setting("noc_route_limit"),
		"buildings": buildings, "no_pin": len(pin_sites - set(pins)), "enclosures": node_enclosures(node)}


# Date: 2026-11-27
def node_enclosures(node):
	"""The node's Encloser / JC pins (user's request: a symbol for the encloser on the complaint
	map). A pin counts when its name has one of the words of the KMZ Map Settings type "Encloser /
	JC" (default: encl*, jc, tapping; "encl*" = any word starting with encl)."""
	import re

	from emp_tracking.emp_tracking.doctype.kmz_map_settings.kmz_map_settings import get_map_settings

	words = "encl*, jc, tapping"
	for t in (get_map_settings() or {}).get("pin_types") or []:
		if "encl" in (t.get("label") or "").lower() and (t.get("keywords") or "").strip():
			words = t["keywords"]
	parts = [re.escape(w.strip().rstrip("*")) + (r"\w*" if w.strip().endswith("*") else "") for w in words.split(",") if w.strip()]
	if not parts:
		return []
	test = re.compile(r"\b(" + "|".join(parts) + r")\b", re.I)
	return [{"name": p.name, "title": p.point_name, "lat": round(flt(p.latitude), 6), "lng": round(flt(p.longitude), 6)}
		for p in frappe.get_list("KMZ Point", filters={"gis": node}, fields=["name", "point_name", "latitude", "longitude"],
			limit_page_length=0)
		if flt(p.latitude) and flt(p.longitude) and test.search(p.point_name or "")]
