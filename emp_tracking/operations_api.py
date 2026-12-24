# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Areas overview for the Operations Managers, read by the mobile app's "Areas" tab. Created 2026-12-16
# (first as the server side of a web page, page/operations_overview).
#
# Change log
#   2026-12-16  Created for the web page "Operations Overview".
#   2026-12-16  The web page is removed (user: "I don't want overview on web, it is very confusing; make
#               it simple for the Android view"); this file moved here from the page folder, unchanged,
#               for the app. has_areas() added so the app shows the tab only to people with areas.
#   2026-12-19  Team areas read from the new Team Area master (Area 1-6 moved out of Area); same fields.
#
# User's request: "a view for Amol and Shyam covering all their areas: complaints, SLA and crews
# free or busy". The hierarchy (user, 2026-12-16): Splicer + Assistant Splicer = a crew -> crews in
# TEAM 1-6 -> each team under an Area Manager (Area 1-6) -> the Operations Managers (Amol Jagdale,
# Shyam Morale) over the Area Managers.
#
# How it works
#   Whose areas (my_scope): a team Area's "Operations Manager" (Employee) sees the areas they are set
#   on, through their login (Employee.user_id). NOC Head / Management / System Manager see every team
#   area and may pick one Operations Manager; an Area Manager sees the areas they are the login of.
#   Because the scope is checked here, complaints are read with frappe.get_all (an Operations Manager
#   may hold only the Management role, which has no Complaint Information permission of its own).
#   A complaint belongs to an area by its Team Area, its 2nd Team Area (a complaint between two areas
#   counts in both) or its Maintenance Team's area; totals count each complaint once.
#   get_overview(manager, from_date, to_date):
#     open      complaints not restored now, with their age and Out of SLA when older than the SLA
#               hours (EVision Settings); "Need to assign" / "WIP" buckets as the NOC Dashboard;
#     period    received (complaint_date_and_time) and restored (evision_closed_on) in the dates,
#               In / Out of SLA (evision_sla) and average MTTR (evision_mttr) of the restored ones;
#     crews     today's crews of the areas' teams (noc_dashboard.team_availability / make_crews):
#               free / busy / without a partner, and what a busy crew is working on.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.utils import add_days, flt, get_datetime, get_first_day, getdate, now_datetime, nowdate, time_diff_in_seconds

from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting
from emp_tracking.emp_tracking.page.noc_dashboard.noc_dashboard import CLOSED_STATES, bucket_of, team_availability

# roles that see every team area (and may pick an Operations Manager)
ALL_AREA_ROLES = {"System Manager", "NOC Head", "Management"}
MAX_DAYS = 366
OPEN_LIMIT = 500
COMPLAINT_FIELDS = ["name", "workflow_state", "complaint_date_and_time", "team_area", "second_team_area",
	"maintenance_team", "society_name", "site", "link_as_reported", "operatorcustomer", "splicer", "rider"]


# Date: 2026-12-16
def my_scope(manager=None):
	"""-> (team areas as dicts, the people's label, can_pick). Throws when the user has no areas."""
	user = frappe.session.user
	roles = set(frappe.get_roles(user))
	areas = frappe.get_all("Team Area", filters={"status": ["!=", "Inactive"]},
		fields=["name", "area_manager", "field_manager", "field_manager_no", "operations_manager", "operations_manager_name"],
		order_by="name asc")
	emp = frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, ["name", "employee_name"], as_dict=True)
	own = [a for a in areas if emp and a.operations_manager == emp.name]

	# an Operations Manager always sees their own areas, even with a role that could see all
	if own:
		return own, emp.employee_name, False
	if roles & ALL_AREA_ROLES or user == "Administrator":
		if manager:
			picked = [a for a in areas if a.operations_manager == manager]
			name = frappe.db.get_value("Employee", manager, "employee_name") or manager
			return picked, name, True
		return areas, _("All areas"), True
	mine = [a for a in areas if a.area_manager == user]
	if mine:
		return mine, frappe.utils.get_fullname(user), False
	frappe.throw(_("You are not set as the Operations Manager or Area Manager of any team area."), frappe.PermissionError)


# Date: 2026-12-16
@frappe.whitelist()
def has_areas():
	"""Whether this login sees any team area (the app shows its Areas tab only then). Never throws."""
	try:
		areas, label, _pick = my_scope()
	except frappe.PermissionError:
		frappe.clear_messages()  # the refusal is the answer here, not an error for the app to show
		return {"ok": False}
	return {"ok": bool(areas), "label": label}


# Date: 2026-12-16
@frappe.whitelist()
def get_overview(manager=None, from_date=None, to_date=None):
	"""Complaints, SLA and crews of the user's team areas (see the header)."""
	areas, label, can_pick = my_scope(manager)
	end = getdate(to_date or nowdate())
	start = getdate(from_date or get_first_day(end))
	if start > end:
		start, end = end, start
	if (end - start).days + 1 > MAX_DAYS:
		frappe.throw(_("Pick at most {0} days").format(MAX_DAYS))
	now = now_datetime()
	sla_seconds = flt(setting("sla_hours")) * 3600

	names = [a.name for a in areas]
	teams = {t.name: t.area for t in frappe.get_all("Maintenance Team",
		filters={"area": ["in", names or [""]], "status": ["!=", "Inactive"]}, fields=["name", "area"])}
	out = {a.name: {
		"area": a.name, "area_manager": a.field_manager or a.area_manager or "", "area_manager_no": a.field_manager_no or "",
		"operations_manager": a.operations_manager_name or "", "teams": sorted(t for t, ar in teams.items() if ar == a.name),
		"open": 0, "need_assign": 0, "wip": 0, "out_sla_open": 0, "oldest": 0,
		"received": 0, "restored": 0, "in_sla": 0, "out_sla": 0, "mttr_sum": 0, "mttr_n": 0,
		"crews_free": 0, "crews_busy": 0, "crews_single": 0, "present": 0, "members": 0,
	} for a in areas}

	def areas_of(c):
		"""The user's areas a complaint counts in: Team Area, 2nd Team Area, its team's area."""
		found = [x for x in (c.team_area, c.second_team_area, teams.get(c.maintenance_team)) if x in out]
		return list(dict.fromkeys(found))

	or_filters = {"team_area": ["in", names or [""]], "second_team_area": ["in", names or [""]],
		"maintenance_team": ["in", list(teams) or [""]]}

	# ---- open now
	open_rows = frappe.get_all("Complaint Information", or_filters=or_filters,
		filters=[["workflow_state", "not in", CLOSED_STATES], ["docstatus", "<", 2]],
		fields=COMPLAINT_FIELDS, order_by="complaint_date_and_time asc", limit_page_length=0)
	people = {e for c in open_rows for e in (c.splicer, c.rider) if e}
	emp_names = dict(frappe.get_all("Employee", filters={"name": ["in", list(people) or [""]]},
		fields=["name", "employee_name"], as_list=True))
	open_list = []
	for c in open_rows:
		in_areas = areas_of(c)
		if not in_areas:
			continue
		age = int(time_diff_in_seconds(now, get_datetime(c.complaint_date_and_time))) if c.complaint_date_and_time else 0
		bucket = bucket_of(c.workflow_state)
		late = bool(sla_seconds) and age > sla_seconds
		for a in in_areas:
			row = out[a]
			row["open"] += 1
			row["need_assign" if bucket == "NEED TO ASSIGN" else "wip"] += 1
			row["out_sla_open"] += late
			row["oldest"] = max(row["oldest"], age)
		open_list.append({
			"name": c.name, "areas": in_areas, "team": c.maintenance_team or "", "state": c.workflow_state or "",
			"bucket": bucket, "site": c.society_name or c.site or c.link_as_reported or "", "operator": c.operatorcustomer or "",
			"splicer": emp_names.get(c.splicer, c.splicer or ""), "rider": emp_names.get(c.rider, c.rider or ""),
			"received": str(c.complaint_date_and_time or ""), "age": age, "late": late,
		})
	# Out of SLA first, then the oldest
	open_list.sort(key=lambda r: (not r["late"], -r["age"]))

	# ---- the chosen dates: received, restored, SLA, MTTR
	after = add_days(end, 1)
	received = frappe.get_all("Complaint Information", or_filters=or_filters,
		filters=[["complaint_date_and_time", ">=", start], ["complaint_date_and_time", "<", after], ["docstatus", "<", 2]],
		fields=["name", "team_area", "second_team_area", "maintenance_team"], limit_page_length=0)
	restored = frappe.get_all("Complaint Information", or_filters=or_filters,
		filters=[["evision_closed_on", ">=", start], ["evision_closed_on", "<", after], ["docstatus", "<", 2]],
		fields=["name", "team_area", "second_team_area", "maintenance_team", "evision_sla", "evision_mttr"], limit_page_length=0)
	total = {"received": set(), "restored": set(), "in_sla": set(), "out_sla": set()}
	mttr_all = {}
	for c in received:
		for a in areas_of(c):
			out[a]["received"] += 1
			total["received"].add(c.name)
	for c in restored:
		for a in areas_of(c):
			row = out[a]
			row["restored"] += 1
			total["restored"].add(c.name)
			if c.evision_sla in ("In", "Out"):
				row["in_sla" if c.evision_sla == "In" else "out_sla"] += 1
				total["in_sla" if c.evision_sla == "In" else "out_sla"].add(c.name)
			if flt(c.evision_mttr) > 0:
				row["mttr_sum"] += flt(c.evision_mttr)
				row["mttr_n"] += 1
				mttr_all[c.name] = flt(c.evision_mttr)

	# ---- crews today (1 Splicer + 1 Assistant Splicer), per team of the areas
	crews = []
	for t in team_availability(None, frappe.get_all)["teams"]:
		area = teams.get(t["team"])
		if area not in out:
			continue
		row = out[area]
		for k in ("crews_free", "crews_busy", "crews_single", "present"):
			row[k] += t.get(k, 0)
		row["members"] += len(t["members"])
		for c in t.get("crews", []):
			m = [t["members"][i] if i is not None else None for i in (c["splicer"], c["assistant"])]
			work = next((p["work"][0] for p in m if p and p["work"]), None)
			crews.append({
				"area": area, "team": t["team"], "status": c["status"],
				"splicer": m[0]["name"] if m[0] else "", "assistant": m[1]["name"] if m[1] else "",
				"job": work["name"] if work else "", "job_site": work["site"] if work else "",
				"seen": max((p["seen"] for p in m if p and p["source"] == "today"), default=""),
			})
	crews.sort(key=lambda c: (c["area"], c["team"], {"busy": 0, "free": 1, "single": 2}.get(c["status"], 3)))

	rows = []
	for row in out.values():
		n = row.pop("mttr_n")
		row["mttr"] = round(row.pop("mttr_sum") / n) if n else 0
		done = row["in_sla"] + row["out_sla"]
		row["sla_pct"] = round(row["in_sla"] * 100 / done, 1) if done else None
		rows.append(row)

	opened = {r["name"] for r in open_list}
	in_n, out_n = len(total["in_sla"]), len(total["out_sla"])
	return {
		"label": label, "can_pick": can_pick, "from_date": str(start), "to_date": str(end), "as_of": str(now),
		"sla_hours": flt(setting("sla_hours")),
		"managers": managers() if can_pick else [],
		"totals": {
			"open": len(opened), "out_sla_open": sum(1 for r in open_list if r["late"]),
			"need_assign": sum(1 for r in open_list if r["bucket"] == "NEED TO ASSIGN"),
			"wip": sum(1 for r in open_list if r["bucket"] != "NEED TO ASSIGN"),
			"received": len(total["received"]), "restored": len(total["restored"]), "in_sla": in_n, "out_sla": out_n,
			"sla_pct": round(in_n * 100 / (in_n + out_n), 1) if in_n + out_n else None,
			"mttr": round(sum(mttr_all.values()) / len(mttr_all)) if mttr_all else 0,
			"crews_free": sum(r["crews_free"] for r in rows), "crews_busy": sum(r["crews_busy"] for r in rows),
			"crews_single": sum(r["crews_single"] for r in rows),
			"present": sum(r["present"] for r in rows), "members": sum(r["members"] for r in rows),
		},
		"areas": rows,
		"crews": crews,
		"open": open_list[:OPEN_LIMIT],
		"open_more": max(len(open_list) - OPEN_LIMIT, 0),
	}


def managers():
	"""The Operations Managers set on team areas, with their areas, for the picker."""
	out = {}
	for a in frappe.get_all("Team Area", filters={"operations_manager": ["is", "set"]},
			fields=["name", "operations_manager", "operations_manager_name"], order_by="name asc"):
		m = out.setdefault(a.operations_manager, {"employee": a.operations_manager,
			"name": a.operations_manager_name or a.operations_manager, "areas": []})
		m["areas"].append(a.name)
	return sorted(out.values(), key=lambda m: m["name"])
