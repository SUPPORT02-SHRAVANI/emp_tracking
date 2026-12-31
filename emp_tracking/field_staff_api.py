# ---------------------------------------------------------------------------------------------
# Field staff dashboard for the mobile app (Splicer / Assistant Splicer)
#
# Created 2026-12-16 (user's request: "rider and splicers should see their dashboard: how many calls
# they have taken monthly or whatever date is selected, which are out of SLA, which are in SLA,
# average MTTR, field / office / home hours, and if they worked for another team, how much").
#
# How it works
#   get_staff_dashboard(employee, from_date, to_date), called by the EmployeeTracker app:
#     - calls: complaints the person was put on (Splicer, Assistant Splicer or their 2nd), counted by
#       the day the team was assigned (call_assigned_on; imported complaints: received on);
#     - In / Out of RKBG SLA and average RKBG MTTR of those calls (as on the complaint);
#     - field / home / office / other hours from the phone's pings, with the 2026-12-16 field rule
#       (noc_dashboard.add_location_hours: from accepting a complaint until it is restored, time in
#       that complaint's team area is field, whichever team the person is in);
#       2026-12-17: now time in the person's own team area is field at any time, and from accepting
#       a complaint until it is restored all time is field wherever they are (home / office first);
#     - other teams: calls and field hours for complaints of a team the person is not a member of.
#   The app signs in as one shared API user (like field_job_action), so the employee comes from the
#   app; the method checks it is an existing Employee and that the caller can read complaints.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.utils import add_days, cint, cstr, flt, get_first_day, getdate, nowdate

# Longest period one call may cover (the hours are worked out ping by ping).
MAX_DAYS = 92
# 2026-12-30: + Confirmation Pending (field work in, NOC executive checks the photos; new complaint flow)
RESTORED_STATES = ("Confirmation Pending", "Fiber Restored", "Awaiting Operator Confirmation", "Resolved", "Closed")
PEOPLE_FIELDS = ("splicer", "rider", "second_splicer", "second_rider")
# how the person is named on a complaint (rider = Assistant Splicer since 2026-12-12)
ROLE_OF = {"splicer": "Splicer", "rider": "Assistant Splicer", "second_splicer": "2nd Splicer",
	"second_rider": "2nd Assistant Splicer"}


# Date: 2026-12-16
@frappe.whitelist()
def get_staff_dashboard(employee=None, from_date=None, to_date=None):
	"""The person's numbers for from_date..to_date (default: this month up to today). See the header."""
	from emp_tracking.emp_tracking.page.noc_dashboard.noc_dashboard import LOCATION_TYPES, add_location_hours, new_day

	frappe.has_permission("Complaint Information", "read", throw=True)
	employee = cstr(employee).strip()
	if not employee or isinstance(employee, (list, dict)) or not frappe.db.exists("Employee", employee):
		frappe.throw(_("Unknown employee {0}").format(employee[:40]))
	end = getdate(to_date or nowdate())
	start = getdate(from_date or get_first_day(end))
	if start > end:
		start, end = end, start
	if (end - start).days + 1 > MAX_DAYS:
		frappe.throw(_("Pick at most {0} days").format(MAX_DAYS))

	own_teams = set(frappe.get_all("Maintenance Team Member",
		filters={"parenttype": "Maintenance Team", "employee": employee, "active": 1}, pluck="parent"))

	# the calls: put on the complaint as one of the four people, by the day the team was assigned
	rows = frappe.db.sql(f"""
		select name, maintenance_team, mapped_vendor, workflow_state, evision_sla, evision_mttr,
			society_name, site, link_as_reported, call_assigned_on, complaint_date_and_time,
			{", ".join(PEOPLE_FIELDS)}
		from `tabComplaint Information`
		where %(emp)s in ({", ".join(f"ifnull({f}, '')" for f in PEOPLE_FIELDS)})
			and coalesce(call_assigned_on, complaint_date_and_time) >= %(start)s
			and coalesce(call_assigned_on, complaint_date_and_time) < %(after)s
			and docstatus < 2
		order by coalesce(call_assigned_on, complaint_date_and_time) desc""",
		{"emp": employee, "start": start, "after": add_days(end, 1)}, as_dict=True)

	mttrs = [flt(r.evision_mttr) for r in rows if flt(r.evision_mttr) > 0]
	calls = []
	other = {}
	for r in rows:
		team = r.maintenance_team or ""
		is_other = bool(team) and bool(own_teams) and team not in own_teams
		if is_other:
			other.setdefault(team, {"team": team, "calls": 0, "field_hours": 0})["calls"] += 1
		calls.append({
			"name": r.name, "site": r.society_name or r.site or r.link_as_reported or "",
			"state": r.workflow_state, "sla": r.evision_sla or "", "mttr": flt(r.evision_mttr),
			"team": team or r.mapped_vendor or "", "other_team": is_other,
			"as": next((ROLE_OF[f] for f in PEOPLE_FIELDS if r.get(f) == employee), ""),
			"on": str(r.call_assigned_on or r.complaint_date_and_time or ""),
		})

	# hours by place, day by day (same rules as the Field Staff Location Hours report)
	days = {add_days(start, i): new_day() for i in range((end - start).days + 1)}
	by_team = {}
	add_location_hours(days, employee, start, end, by_team=by_team)
	hours = {t: round(sum(d[t] for d in days.values()) / 3600, 2) for t in LOCATION_TYPES}
	for team, seconds in by_team.items():
		if team and own_teams and team not in own_teams:
			other.setdefault(team, {"team": team, "calls": 0, "field_hours": 0})["field_hours"] = round(seconds / 3600, 2)

	return {
		"employee": employee,
		"employee_name": frappe.db.get_value("Employee", employee, "employee_name"),
		"from_date": str(start), "to_date": str(end),
		"own_teams": sorted(own_teams),
		"calls": len(rows),
		"restored": sum(1 for r in rows if r.workflow_state in RESTORED_STATES),
		"open": sum(1 for r in rows if r.workflow_state not in RESTORED_STATES),
		"in_sla": sum(1 for r in rows if r.evision_sla == "In"),
		"out_sla": sum(1 for r in rows if r.evision_sla == "Out"),
		"avg_mttr_seconds": round(sum(mttrs) / len(mttrs)) if mttrs else 0,
		"hours": {**hours, "total": round(sum(hours.values()), 2)},
		"other_teams": sorted(other.values(), key=lambda o: o["team"]),
		"other_team_calls": sum(o["calls"] for o in other.values()),
		"other_team_field_hours": round(sum(o["field_hours"] for o in other.values()), 2),
		"recent": calls[: cint(30)],
	}
