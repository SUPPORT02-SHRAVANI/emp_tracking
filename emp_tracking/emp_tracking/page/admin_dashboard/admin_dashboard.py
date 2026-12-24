# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Admin Dashboard page (/app/admin-dashboard): server side. Created 2026-12-22.
#
# User's request (2026-12-22): "make an Admin dashboard where he will see overall of OH, NOC and the
# underground project" (the Underground app is support03's `underground` app).
#
# How it works
#   get_overview(period) returns three sections, each built by the code its own dashboard already uses,
#   so the figures here are the same as on those dashboards:
#     oh   OverHead Project (FTTH Work Orders): ftth/dashboards.py get_sites / build_drill /
#          build_billing_board (Sites and Billing Dashboards).
#     noc  Complaints: open now by NOC Dashboard bucket (noc_dashboard.bucket_of), Out of SLA (EVision
#          Settings SLA hours), received / restored / In-Out SLA / MTTR in the period (same fields as
#          operations_api.get_overview) and today's crews (noc_dashboard.team_availability).
#     ug   Underground: underground.dashboard.get_data (the UG Dashboard's own call).
#            - When the underground app is installed on this site it is called directly.
#            - Otherwise it is read from the UG site over its REST API, with the URL / API key / secret
#              saved in RKBG Settings (EVision Settings > Underground tab). The figures are then those
#              the API user may see (UG Settings decides whether money is sent).
#            - Neither: the section says "not connected".
#   Each section is built on its own: a failure in one is logged (Error Log) and shown in that section
#   only, the other two still load.
#   Only ADMIN_ROLES may call it (the page has the same roles in admin_dashboard.json).
#   Work orders and complaints are counted with frappe.get_all: the ADMIN_ROLES check stands in for record
#   permissions (as operations_api does), because Management has no read on either doctype. A figure opens
#   its list only for a user who may read that doctype (tile()). The OH billing figures still follow the
#   Billing Dashboard's own rule (Accounts / System Manager), and the Underground figures follow UG's.
#
# Change log
#   2026-12-22  Created.
#   2026-12-22  + Management role (user: "add Management role too"); counts read with get_all, clicks only
#               where the user can open the list.
#   2026-12-22  get_overview(from_date, to_date): any dates picked on the page (period "custom").
#   2026-12-22  OH and UG sections send "progress" (done / total) for the page's progress ring (UI redo).
#   2026-12-22  "Demo Admin" role (DEMO_ROLE, after_migrate): lands on this page after login; the page asks
#               for the company first (IPtech: OH + NOC, Infratech: Underground, Autotech: none yet).
#   2026-12-22  "areas" section (areas_section): the user's maintenance parameters per team area (cable km
#               under maintenance / laid / new, sq km, teams, maintenance cable, calls, SLA and valid
#               reasons, working / field / office hrs, leaves without approval) for the IPtech Areas tab.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.utils import (
	add_days,
	add_to_date,
	flt,
	get_datetime,
	get_first_day,
	get_first_day_of_week,
	getdate,
	now_datetime,
	nowdate,
	time_diff_in_seconds,
)

from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

# 2026-12-22: demo admin login (user: "create one demo admin login ... 3 options IPtech, Infratech or
# Autotech"): a role whose home page is this dashboard, so its users land here after login. Made by
# after_migrate() below, which also adds it to the page's roles (not in admin_dashboard.json, so a site
# where the role does not exist yet still imports the page).
DEMO_ROLE = "Demo Admin"
HOME_PAGE = "desk/admin-dashboard"  # "desk/..." not "app/..." (Frappe 16, see workforce_dashboard/setup.py)

# Who may open the page and call get_overview (admin_dashboard.json roles + DEMO_ROLE)
# 2026-12-22: + Management (user: "add Management role too"); + Demo Admin
ADMIN_ROLES = ("System Manager", "Management", DEMO_ROLE)
# Period buttons of the page -> first day of the period (the period always ends today)
PERIODS = ("today", "week", "month")
COMPLAINT = "Complaint Information"
WORK_ORDER = "FTTH Work Order"
NOT_SET = _("(not set)")
# The UG answer is cached this long, so reloading the page does not call the UG site every time
UG_CACHE_SECONDS = 300
UG_CACHE_KEY = "emp_tracking:admin_dashboard:ug"
UG_TIMEOUT_SECONDS = 20
UG_METHOD = "underground.dashboard.get_data"


# Date: 2026-12-22
@frappe.whitelist()
def get_overview(period="month", refresh=0, from_date=None, to_date=None):
	"""The three sections of the Admin Dashboard for the period (today / week / month), or for the
	dates picked on the page (from_date / to_date; 2026-12-22, user: "give option to select date")."""
	frappe.only_for(ADMIN_ROLES)
	if from_date or to_date:
		# a missing end is today, a missing start is the end's month start; reversed dates are swapped
		end = getdate(to_date or nowdate())
		start = getdate(from_date or get_first_day(end))
		if start > end:
			start, end = end, start
		period = "custom"
	else:
		start, end = period_range(period)
		period = period if period in PERIODS else "month"
	out = {
		"period": period,
		"from_date": str(start),
		"to_date": str(end),
		"as_of": str(now_datetime()),
		"oh": section(oh_section, start, end),
		"noc": section(noc_section, start, end),
		"ug": section(ug_section, frappe.utils.cint(refresh)),
		# 2026-12-22: area-wise maintenance figures (IPtech "Areas" tab), see areas_section
		"areas": section(areas_section, start, end),
	}
	# 2026-12-22: a section's "full dashboard" link only when the user's roles open that page
	roles = set(frappe.get_roles())
	for key in ("oh", "noc", "ug"):
		links = out[key].get("links")
		if links:
			out[key]["links"] = [l for l in links if not l.get("route") or page_allowed(l["route"][0], roles)]
	return out


# ---------------------------------------------------------------------------------------------
# Areas: maintenance figures per team area (2026-12-22)
# ---------------------------------------------------------------------------------------------
# User, 2026-12-22, "in dashboard consider these parameters too": total cable km under maintenance;
# total / new cable laid in a particular area; geographical sq km; no. of teams available; maintenance
# cable laid in a particular area; no. of calls received; within / out of SLA; working hrs; field hrs;
# office hrs; leaves without approval; valid reasoning for out-of-SLA calls.
# How each is counted (one row per active Team Area, Area 1-6, plus a Total row):
#   cable under maintenance   KMZ Route length (m) of the routes whose GIS Node is in the team area
#   cable laid (total / new)  FTTH Work Order Final Distance (m) of RFS Done sites, by its GIS Node's team
#                             area; "new" = RFS Date in the period
#   sq km                     the Team Area boundary ([[lat, lng], ...]) measured on a flat projection
#   teams                     active RKBG Teams (Maintenance Team) of the area; crews free / busy today
#   maintenance cable laid    Fibre Pulled lengths (Complaint Fiber Pulling) of complaints restored in the
#                             period, by the complaint's team area
#   calls / SLA               complaints received in the period; restored ones In / Out of SLA; Out of SLA
#                             with a "Reason for Delay" (delay_reason) counts as with valid reason
#   hours                     Employee Checkin day entries in the period (Hours Worked / Field / Office
#                             Hours, "7h 22m"), staff counted in the area of their active RKBG Team
#   leaves without approval   Leave Applications still Open (not approved) overlapping the period, and
#                             Absent attendance days in the period without a leave application
# Our own doctypes are summed with SQL (KMZ Route alone has 10,000+ rows); HRMS doctypes through get_all.
NO_AREA = _("(no team area)")


def km(metres):
	return flt(flt(metres) / 1000, 1)


def parse_hours(text):
	"""'7h 22m' -> 7.37 hours (0 for empty / unreadable values)."""
	import re

	m = re.match(r"\s*(\d+)\s*h\s*(\d+)\s*m", text or "")
	return int(m.group(1)) + int(m.group(2)) / 60 if m else 0


def boundary_sq_km(text):
	"""Area of a Team Area boundary ([[lat, lng], ...], or a list of such rings) in sq km: shoelace on an
	equirectangular projection around the ring's mean latitude (accurate enough for a city area)."""
	import json
	import math

	try:
		data = json.loads(text or "[]")
	except ValueError:
		return 0
	rings = data if data and isinstance(data[0], list) and data[0] and isinstance(data[0][0], list) else [data]
	total = 0
	for ring in rings:
		pts = [(flt(p[0]), flt(p[1])) for p in ring if isinstance(p, list) and len(p) >= 2]
		if len(pts) < 3:
			continue
		lat0 = math.radians(sum(p[0] for p in pts) / len(pts))
		xy = [(math.radians(lng) * math.cos(lat0) * 6371.0, math.radians(lat) * 6371.0) for lat, lng in pts]
		total += abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(xy, xy[1:] + xy[:1]))) / 2
	return round(total, 2)


# Date: 2026-12-22
def areas_section(start, end):
	"""The user's maintenance parameters per team area (see the block above)."""
	from emp_tracking.emp_tracking.page.noc_dashboard.noc_dashboard import team_availability

	after = str(add_days(end, 1))
	areas = frappe.get_all("Team Area", filters={"status": ["!=", "Inactive"]}, fields=["name", "boundary"],
		order_by="name asc")
	cols = ("maint_km", "laid_km", "new_km", "sq_km", "teams", "crews_free", "crews_busy", "pulled_km",
		"received", "in_sla", "out_sla", "out_reason", "work_h", "field_h", "office_h", "leave_open", "absent")
	rows = {a.name: dict.fromkeys(cols, 0) for a in areas}
	row = lambda a: rows.setdefault(a or NO_AREA, dict.fromkeys(cols, 0))
	for a in areas:
		rows[a.name]["sq_km"] = boundary_sq_km(a.boundary)

	node_area = dict(frappe.get_all("GIS Node", fields=["name", "team_area"], as_list=True))
	# cable under maintenance: KMZ routes by GIS Node
	for gis, metres in frappe.db.sql("select gis, sum(length_m) from `tabKMZ Route` group by gis"):
		row(node_area.get(gis))["maint_km"] += flt(metres)
	# cable laid: RFS Done work orders by GIS Node; new = RFS Date in the period
	for gis, total, new in frappe.db.sql("""select gis, sum(final_distance),
			sum(case when rfs_date between %s and %s then final_distance else 0 end)
		from `tabFTTH Work Order` where status = 'RFS Done' group by gis""", (start, end)):
		r = row(node_area.get(gis))
		r["laid_km"] += flt(total)
		r["new_km"] += flt(new)

	# teams and today's crews
	team_area = dict(frappe.get_all("Maintenance Team", filters={"status": ["!=", "Inactive"]},
		fields=["name", "area"], as_list=True))
	for t, a in team_area.items():
		row(a)["teams"] += 1
	try:
		for t in team_availability(None, frappe.get_all)["teams"]:
			r = row(team_area.get(t["team"]))
			r["crews_free"] += t.get("crews_free", 0)
			r["crews_busy"] += t.get("crews_busy", 0)
	except Exception:
		frappe.log_error(title="Admin Dashboard: crews per area failed")

	# complaints: received, restored In / Out of SLA, reasons, fibre pulled
	for a, n in frappe.db.sql("""select team_area, count(*) from `tabComplaint Information`
		where docstatus < 2 and complaint_date_and_time >= %s and complaint_date_and_time < %s group by team_area""",
		(start, after)):
		row(a)["received"] += n
	reasons = {}
	for a, sla, reason, n in frappe.db.sql("""select team_area, evision_sla, ifnull(delay_reason, ''), count(*)
		from `tabComplaint Information` where docstatus < 2 and evision_closed_on >= %s and evision_closed_on < %s
		group by team_area, evision_sla, ifnull(delay_reason, '')""", (start, after)):
		r = row(a)
		if sla == "In":
			r["in_sla"] += n
		elif sla == "Out":
			r["out_sla"] += n
			r["out_reason"] += n if reason else 0
			reasons[reason or ""] = reasons.get(reason or "", 0) + n
	for a, metres in frappe.db.sql("""select c.team_area, sum(p.fibre_length) from `tabComplaint Fiber Pulling` p
		join `tabComplaint Information` c on c.name = p.parent and p.parenttype = 'Complaint Information'
		where c.evision_closed_on >= %s and c.evision_closed_on < %s group by c.team_area""", (start, after)):
		row(a)["pulled_km"] += flt(metres)

	# staff -> team area through their active RKBG Team
	emp_area = {}
	for m in frappe.get_all("Maintenance Team Member", filters={"parenttype": "Maintenance Team", "active": 1},
			fields=["parent", "employee"], limit_page_length=0):
		if m.employee and m.parent in team_area:
			emp_area.setdefault(m.employee, team_area[m.parent])
	for c in frappe.get_all("Employee Checkin", limit_page_length=0,
			filters={"custom_day_entry": 1, "time": ["between", [str(start), f"{end} 23:59:59"]]},
			fields=["employee", "custom_hours_worked", "custom_field_hours", "custom_office_hours"]):
		r = row(emp_area.get(c.employee))
		r["work_h"] += parse_hours(c.custom_hours_worked)
		r["field_h"] += parse_hours(c.custom_field_hours)
		r["office_h"] += parse_hours(c.custom_office_hours)
	# leaves without approval: still Open applications overlapping the period; Absent days without a leave
	for l in frappe.get_all("Leave Application", limit_page_length=0, fields=["employee"],
			filters={"status": "Open", "docstatus": ["<", 2], "from_date": ["<=", str(end)], "to_date": [">=", str(start)]}):
		row(emp_area.get(l.employee))["leave_open"] += 1
	for att in frappe.get_all("Attendance", limit_page_length=0, fields=["employee"],
			filters={"status": "Absent", "docstatus": 1, "attendance_date": ["between", [str(start), str(end)]],
				"leave_application": ["is", "not set"]}):
		row(emp_area.get(att.employee))["absent"] += 1

	# rows in area order, "(no team area)" last and only when it has something
	names = [a.name for a in areas] + ([NO_AREA] if any(rows.get(NO_AREA, {}).values()) else [])
	table_rows = []
	for name in names:
		r = rows[name]
		for k in ("maint_km", "laid_km", "new_km", "pulled_km"):
			r[k] = km(r[k])
		for k in ("work_h", "field_h", "office_h"):
			r[k] = round(r[k], 1)
		table_rows.append({"area": name, **r})
	total = {"area": _("Total"), **{k: round(sum(flt(r[k]) for r in table_rows), 2) for k in cols}}
	T = frappe._dict(total)
	columns = [
		{"key": "area", "label": _("Team Area"), "text": 1},
		{"key": "maint_km", "label": _("Cable under maintenance (km)")},
		{"key": "laid_km", "label": _("Cable laid, total (km)")},
		{"key": "new_km", "label": _("New cable laid (km)")},
		{"key": "pulled_km", "label": _("Maintenance cable laid (km)")},
		{"key": "sq_km", "label": _("Area (sq km)")},
		{"key": "teams", "label": _("Teams")},
		{"key": "crews_free", "label": _("Crews free today")},
		{"key": "received", "label": _("Calls received")},
		{"key": "in_sla", "label": _("Within SLA")},
		{"key": "out_sla", "label": _("Out of SLA")},
		{"key": "out_reason", "label": _("Out of SLA with reason")},
		{"key": "work_h", "label": _("Working hrs")},
		{"key": "field_h", "label": _("Field hrs")},
		{"key": "office_h", "label": _("Office hrs")},
		{"key": "leave_open", "label": _("Leaves not approved")},
		{"key": "absent", "label": _("Absent without leave")},
	]
	done = T.in_sla + T.out_sla
	tiles = [
		tile(_("Cable under maintenance"), f"{flt(T.maint_km, 1)} km", "blue", _("KMZ routes of all team areas")),
		tile(_("Cable laid"), f"{flt(T.laid_km, 1)} km", "green", _("{0} km new in period").format(flt(T.new_km, 1))),
		tile(_("Geographical area"), f"{flt(T.sq_km, 1)} sq km", "none", _("{0} team areas").format(len(areas))),
		tile(_("Teams available"), int(T.teams), "orange",
			_("crews today: {0} free, {1} busy").format(int(T.crews_free), int(T.crews_busy))),
	]
	figures = [
		tile(_("Calls received"), int(T.received), "blue", None, COMPLAINT,
			{"complaint_date_and_time": ["between", [str(start), str(end)]]}),
		tile(_("Within SLA"), int(T.in_sla), "green", _("{0}% of restored").format(share(T.in_sla, done)) if done else None),
		tile(_("Out of SLA"), int(T.out_sla), "red", _("{0}% of restored").format(share(T.out_sla, done)) if done else None),
		tile(_("Out of SLA with valid reason"), int(T.out_reason), "orange",
			_("{0} without a reason").format(int(T.out_sla - T.out_reason))),
		tile(_("Maintenance cable laid"), f"{flt(T.pulled_km, 2)} km", "none", _("fibre pulled on restored calls")),
	]
	workforce = [
		tile(_("Working hrs"), round(T.work_h), "blue", _("check-in to check-out")),
		tile(_("Field hrs"), round(T.field_h), "green"),
		tile(_("Office hrs"), round(T.office_h), "none"),
		tile(_("Leaves without approval"), int(T.leave_open), "orange", _("applications still Open")),
		tile(_("Absent without leave"), int(T.absent), "red", _("days")),
	]
	breakdown = [tile(rfo or _("No reason given"), n, "orange" if rfo else "red", None, COMPLAINT,
		{"evision_sla": "Out", "evision_closed_on": ["between", [str(start), str(end)]],
			"delay_reason": rfo if rfo else ["is", "not set"]})
		for rfo, n in sorted(reasons.items(), key=lambda kv: (-kv[1], kv[0]))]
	return {"tiles": tiles, "figures": figures, "strips": [{"title": _("Workforce"), "items": workforce}],
		"breakdown": breakdown, "table": {"title": _("Area-wise"), "columns": columns, "rows": table_rows,
			"total": total}}


# Date: 2026-12-22
def after_migrate():
	"""Demo Admin role (desk access, home page = this dashboard) and its row on the page. Safe to run again."""
	if not frappe.db.exists("Role", DEMO_ROLE):
		frappe.get_doc({"doctype": "Role", "role_name": DEMO_ROLE, "desk_access": 1,
			"home_page": HOME_PAGE}).insert(ignore_permissions=True)
	else:
		frappe.db.set_value("Role", DEMO_ROLE, {"home_page": HOME_PAGE, "desk_access": 1})
	if frappe.db.exists("Page", "admin-dashboard") and not frappe.db.exists(
		"Has Role", {"parenttype": "Page", "parent": "admin-dashboard", "role": DEMO_ROLE}):
		# the row only: Page.save() in developer mode would rewrite admin_dashboard.json with this role
		frappe.get_doc({"doctype": "Has Role", "parenttype": "Page", "parentfield": "roles",
			"parent": "admin-dashboard", "role": DEMO_ROLE}).db_insert()
	frappe.cache.delete_key("home_page")


def page_allowed(page, roles):
	"""True when one of the roles may open the Desk page (a page without roles is open to all)."""
	page_roles = set(frappe.get_all("Has Role", filters={"parenttype": "Page", "parent": page}, pluck="role"))
	return "System Manager" in roles or not page_roles or bool(page_roles & roles)


def period_range(period):
	"""(first day, today) of the period; an unknown period is the month."""
	today = getdate(nowdate())
	if period == "today":
		return today, today
	if period == "week":
		return getdate(get_first_day_of_week(today)), today
	return getdate(get_first_day(today)), today


def section(build, *args):
	"""Runs one section's builder; a failure becomes {"error": ...} for that section only."""
	try:
		return build(*args)
	except frappe.PermissionError:
		frappe.clear_messages()
		return {"error": _("You have no permission to read these records.")}
	except frappe.ValidationError as e:
		# a message we wrote with frappe.throw (e.g. the UG site refused the API key): shown as it is
		frappe.clear_messages()
		return {"error": str(e)}
	except Exception:
		frappe.clear_messages()
		frappe.log_error(title=f"Admin Dashboard: {build.__name__} failed")
		return {"error": _("These figures could not be loaded. The details are in the Error Log.")}


def tile(label, value, tone="none", sub=None, doctype=None, filters=None, money=False):
	"""One figure. doctype + filters: clicking it opens that list with exactly those records (only when
	the user may read that doctype; otherwise the figure is shown without a link)."""
	if doctype and not frappe.has_permission(doctype, "read"):
		doctype = None
	return {"label": label, "value": value, "tone": tone, "sub": sub, "doctype": doctype,
		"filters": filters, "money": money}


def share(part, whole):
	return round(100 * part / whole) if whole else 0


# ---------------------------------------------------------------------------------------------
# OverHead Project (FTTH Work Orders)
# ---------------------------------------------------------------------------------------------

# Date: 2026-12-22
def oh_section(start, end):
	"""Sites (Total / Pending / Completed / RFS, as the Sites Dashboard boxes), where pending sites are,
	sites received / RFS in the period, and the Billing Dashboard's main figures."""
	from emp_tracking.ftth import dashboards as ohd

	f = frappe._dict()
	sites = ohd.get_sites(f, frappe.get_all)  # all work orders: ADMIN_ROLES checked in get_overview
	live = [s for s in sites if not s.cancelled]
	boxes = {n["key"]: n for n in ohd.build_drill(live, {})}

	def box_tile(key, tone):
		n = boxes[key]
		return tile(n["label"], n["value"], tone, n.get("sub"), WORK_ORDER, n["filters"])

	tiles = [box_tile("total", "blue"), box_tile("pending", "orange"), box_tile("completed", "green"),
		box_tile("rfs", "green")]

	# Where the pending sites are: Clear (Yet to Start / Work in progress) and each "... issue"
	pending = boxes["pending"]
	parts = []
	for child in pending.get("children") or []:
		parts.extend(child.get("children") or [])
	breakdown = [{**tile(n["label"], n["value"], "red" if n["key"].startswith("at_") else "orange", None,
		WORK_ORDER, n["filters"])} for n in parts if n["value"]]

	in_period = lambda value: value and start <= getdate(value) <= end
	between = ["between", [str(start), str(end)]]
	on_hold = [s for s in live if s.status == "On Hold"]
	figures = [
		tile(_("Received in period"), sum(1 for s in live if in_period(s.wo_received_date)), "blue", None,
			WORK_ORDER, {"wo_received_date": between}),
		tile(_("RFS in period"), sum(1 for s in live if in_period(s.rfs_date)), "green", None,
			WORK_ORDER, {"rfs_date": between}),
		tile(_("On Hold"), len(on_hold), "red", None, WORK_ORDER, {"status": "On Hold"}),
		tile(_("Home Passes"), sum(s.hp or 0 for s in live), "none", _("of sites not cancelled")),
	]

	billing = []
	# Billing figures follow the Billing Dashboard's own rule (Accounts / System Manager only)
	if not ohd.billing_denied():
		keep = ("billable", "billing_pending", "billed", "outstanding_amt", "received_amt", "overdue_amt")
		by_key = {t["key"]: t for t in ohd.build_billing_board(f, sites)["tiles"]}
		billing = [tile(by_key[k]["label"], by_key[k]["value"], by_key[k].get("color") or "none", by_key[k].get("sub"),
			WORK_ORDER, by_key[k].get("filters"), by_key[k].get("money")) for k in keep if k in by_key]

	links = [{"label": _("Sites Dashboard"), "route": ["oh-sites-dashboard"]}]
	if billing:
		links.append({"label": _("Billing Dashboard"), "route": ["oh-billing-dashboard"]})
	# 2026-12-22: numbers for the page's progress ring (completed = status "RFS Done", as the Completed box)
	progress = {"label": _("Sites completed"), "done": boxes["completed"]["value"], "total": boxes["total"]["value"],
		"done_label": _("Completed"), "left_label": _("Pending"), "unit": ""}
	return {"tiles": tiles, "figures": figures, "breakdown": breakdown, "billing": billing, "links": links,
		"progress": progress}


# ---------------------------------------------------------------------------------------------
# NOC (Complaint Information)
# ---------------------------------------------------------------------------------------------

# Date: 2026-12-22
def noc_section(start, end):
	"""Open complaints now (Need to assign / WIP / Out of SLA, per team area), the period's received /
	restored / SLA / MTTR, and today's crews."""
	from emp_tracking.emp_tracking.page.noc_dashboard.noc_dashboard import CLOSED_STATES, STATUS_BUCKETS, bucket_of

	now = now_datetime()
	sla_hours = flt(setting("sla_hours"))
	sla_seconds = sla_hours * 3600
	not_closed = {"workflow_state": ["not in", list(CLOSED_STATES)], "docstatus": ["<", 2]}

	# get_all: every complaint (ADMIN_ROLES checked in get_overview; Management has no complaint read)
	open_rows = frappe.get_all(COMPLAINT, filters=not_closed, limit_page_length=0,
		fields=["name", "workflow_state", "complaint_date_and_time", "team_area", "linkid"])
	need_assign = [r for r in open_rows if bucket_of(r.workflow_state) == "NEED TO ASSIGN"]
	late = [r for r in open_rows if r.complaint_date_and_time
		and time_diff_in_seconds(now, get_datetime(r.complaint_date_and_time)) > sla_seconds]
	# Out of SLA = received before (now - SLA hours) and still open, the same rule as the NOC Dashboard
	late_filters = {**not_closed, "complaint_date_and_time": ["<", str(add_to_date(now, hours=-sla_hours))]}
	# Several complaints on one LINKID are one fibre cut (NOC Dashboard rule)
	unique_cuts = len({r.linkid or r.name for r in open_rows})

	tiles = [
		tile(_("Open now"), len(open_rows), "blue", _("{0} unique cuts").format(unique_cuts), COMPLAINT, not_closed),
		tile(_("Need to assign"), len(need_assign), "orange", None, COMPLAINT,
			{**not_closed, "workflow_state": ["in", list(STATUS_BUCKETS["NEED TO ASSIGN"])]}),
		tile(_("Work in progress"), len(open_rows) - len(need_assign), "orange", None, COMPLAINT,
			{**not_closed, "workflow_state": ["in", list(STATUS_BUCKETS["WIP"])]}),
		tile(_("Out of SLA"), len(late), "red", _("open over {0} h").format(f"{sla_hours:g}"),
			COMPLAINT, late_filters),
	]

	# The period: received by Service Request Received On, restored by RKBG SR Closed On
	after = str(add_days(end, 1))
	received = frappe.get_all(COMPLAINT, limit_page_length=0, pluck="name",
		filters=[["complaint_date_and_time", ">=", str(start)], ["complaint_date_and_time", "<", after],
			["docstatus", "<", 2]])
	restored = frappe.get_all(COMPLAINT, limit_page_length=0, fields=["name", "evision_sla", "evision_mttr"],
		filters=[["evision_closed_on", ">=", str(start)], ["evision_closed_on", "<", after], ["docstatus", "<", 2]])
	in_sla = sum(1 for r in restored if r.evision_sla == "In")
	out_sla = sum(1 for r in restored if r.evision_sla == "Out")
	mttr = [flt(r.evision_mttr) for r in restored if flt(r.evision_mttr) > 0]  # Duration field: seconds
	figures = [
		tile(_("Received in period"), len(received), "blue", None, COMPLAINT,
			{"complaint_date_and_time": ["between", [str(start), str(end)]]}),
		tile(_("Restored in period"), len(restored), "green", None, COMPLAINT,
			{"evision_closed_on": ["between", [str(start), str(end)]]}),
		tile(_("Within SLA"), f"{share(in_sla, in_sla + out_sla)}%" if in_sla + out_sla else "–", "green",
			_("{0} in, {1} out").format(in_sla, out_sla)),
		tile(_("Avg MTTR"), hours_text(sum(mttr) / len(mttr)) if mttr else "–", "none", _("restored in period")),
	]

	# Open complaints per team area (complaints without one are counted under "(not set)")
	areas = {}
	for r in open_rows:
		areas[r.team_area or NOT_SET] = areas.get(r.team_area or NOT_SET, 0) + 1
	breakdown = [tile(a, n, "blue", None, COMPLAINT, {**not_closed, "team_area": a if a != NOT_SET else ["is", "not set"]})
		for a, n in sorted(areas.items(), key=lambda kv: (-kv[1], kv[0]))]

	return {"tiles": tiles, "figures": figures, "breakdown": breakdown, "crews": crews_today(),
		"sla_hours": sla_hours,
		"links": [{"label": _("NOC Dashboard"), "route": ["noc-dashboard"]},
			{"label": _("NOC Summary"), "route": ["noc-summary"]}]}


def crews_today():
	"""Today's crews (1 Splicer + 1 Assistant Splicer) over all teams; None when they cannot be read,
	so the rest of the NOC section still shows."""
	from emp_tracking.emp_tracking.page.noc_dashboard.noc_dashboard import team_availability

	try:
		teams = team_availability(None, frappe.get_all)["teams"]
	except Exception:
		frappe.log_error(title="Admin Dashboard: today's crews failed")
		return None
	total = lambda key: sum(t.get(key, 0) for t in teams)
	return {"free": total("crews_free"), "busy": total("crews_busy"), "single": total("crews_single"),
		"present": total("present"), "members": sum(len(t.get("members") or []) for t in teams)}


def hours_text(seconds):
	"""5400 -> "1 h 30 m"."""
	minutes = int(round(seconds / 60))
	return f"{minutes // 60} h {minutes % 60:02d} m" if minutes >= 60 else f"{minutes} m"


# ---------------------------------------------------------------------------------------------
# Underground (support03's `underground` app)
# ---------------------------------------------------------------------------------------------

# Date: 2026-12-22
def ug_section(refresh=0):
	"""The UG Dashboard's figures, from this site or from the UG site (see the header)."""
	if "underground" in frappe.get_installed_apps():
		data = frappe.get_attr(UG_METHOD)()
		return ug_summary(data, base_url="", local=True)

	url, key, secret = ug_connection()
	if not (url and key and secret):
		return {"not_connected": True}
	data = None if refresh else frappe.cache.get_value(UG_CACHE_KEY)
	if not data:
		data = fetch_ug(url, key, secret)
		frappe.cache.set_value(UG_CACHE_KEY, data, expires_in_sec=UG_CACHE_SECONDS)
	return ug_summary(data, base_url=url, local=False)


def ug_connection():
	"""(URL without the trailing slash, API key, API secret) from EVision Settings."""
	doc = frappe.get_cached_doc("EVision Settings")
	url = (doc.get("ug_site_url") or "").strip().rstrip("/")
	secret = doc.get_password("ug_api_secret", raise_exception=False) if doc.get("ug_api_secret") else None
	return url, (doc.get("ug_api_key") or "").strip(), secret


def fetch_ug(url, key, secret):
	"""Calls the UG site's get_data with token auth. Errors come back as a readable message; the
	key / secret are never put into a message or the log."""
	import requests

	try:
		resp = requests.get(f"{url}/api/method/{UG_METHOD}", timeout=UG_TIMEOUT_SECONDS,
			headers={"Authorization": f"token {key}:{secret}", "Accept": "application/json"})
	except requests.RequestException as e:
		frappe.throw(_("Could not reach the Underground site {0}: {1}").format(url, type(e).__name__))
	if resp.status_code in (401, 403):
		frappe.throw(_("The Underground site refused the API key (HTTP {0}). Check RKBG Settings > Underground.")
			.format(resp.status_code))
	if not resp.ok:
		frappe.throw(_("The Underground site answered HTTP {0}.").format(resp.status_code))
	return (resp.json() or {}).get("message") or {}


def ug_summary(data, base_url, local):
	"""The UG Dashboard's KPIs and money as tiles, and its stage counts as the breakdown."""
	k = frappe._dict(data.get("kpis") or {})
	money = data.get("money") or {}
	site = "UG Site" if local else None  # tiles open the UG Site list only when it is on this site
	active = {"final_ug_status": "Active"}
	tiles = [
		tile(_("Total sites"), k.total or 0, "blue", None, site, {}),
		tile(_("Active"), k.active or 0, "orange", _("{0} in execution").format(k.in_execution or 0), site, active),
		tile(_("Completed"), k.completed or 0, "green", _("{0}% of sites").format(share(k.completed or 0, k.total or 0)),
			site, {"final_ug_status": "Completed"}),
		tile(_("Stage overdue"), k.stage_overdue or 0, "red", _("past {0} days: {1}").format(
			data.get("overdue_day") or "", k.past_overdue or 0), site, {**active, "stage_overdue": 1}),
	]
	done, scope = flt(k.td_done_km), flt(k.td_scope_km)
	figures = [
		tile(_("Trenching / ducting"), f"{flt(done, 1)} / {flt(scope, 1)} km", "green",
			_("{0}% done").format(share(done, scope))),
		tile(_("ROW pending"), k.row_pending or 0, "orange", None, site,
			{**active, "row_overall_status": ["in", ["Pending", "Rejected"]]}),
		tile(_("Open punch points"), k.open_pp or 0, "orange"),
		tile(_("Avg site age"), _("{0} days").format(k.avg_ageing or 0), "none", _("active sites")),
	]
	billing = []
	if money:
		billing = [
			tile(_("PO value"), money.get("po_value") or 0, "blue", money=True),
			tile(_("Billing ready, not billed"), money.get("ready_not_billed") or 0, "orange",
				_("{0} sites").format(k.billing_ready or 0), money=True),
			tile(_("Billed"), money.get("billed") or 0, "green", money=True),
			tile(_("Paid"), money.get("paid") or 0, "green", money=True),
		]
	# Active sites per current stage (UG Dashboard Overview chart: on time + overdue per stage). It is
	# empty when UG Settings does not give the API user the Overview tab.
	stages = data.get("stages") or {}
	breakdown = []
	for label, on_time, late in zip(stages.get("labels") or [], stages.get("on_time") or [], stages.get("overdue") or []):
		if on_time + late:
			breakdown.append({"label": label, "value": on_time + late, "tone": "red" if late else "blue",
				"sub": _("{0} overdue").format(late) if late else None,
				"doctype": site, "filters": {**active, "current_stage": label}})
	dash = "/app/ug-dashboard"
	return {"tiles": tiles, "figures": figures, "billing": billing, "breakdown": breakdown,
		# 2026-12-22: numbers for the page's progress ring (trenched and ducted km of the scope)
		"progress": {"label": _("Trenching & ducting"), "done": flt(done, 2), "total": flt(scope, 2),
			"done_label": _("Done"), "left_label": _("Left"), "unit": "km"},
		"source": "this site" if local else base_url,
		"links": [{"label": _("UG Dashboard"), "route": ["ug-dashboard"]} if local
			else {"label": _("UG Dashboard"), "url": base_url + dash}]}
