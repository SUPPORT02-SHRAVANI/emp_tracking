# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Area Manager sees only their own team's people (created 2026-12-16, user: "limit area managers
# to their own team").
#
# Who is limited: a user with the Area Manager role and none of the broader roles below (HR, NOC
# Head, Management, System Manager). Everyone else is not affected.
#
# "Their own team": the Areas whose "Area Manager (Login)" (Area.area_manager) is the user give the
# team area(s) (Area.team_area, or the area itself when it is a team area, e.g. "Area 1"); the
# Maintenance Teams of those team areas (Maintenance Team.area) give the people: every member
# (Maintenance Team Member.employee) and the team leader. The manager's own Employee record counts
# too. A limited user with no area set sees nobody.
#
# Applied to the records the mobile app's manager tabs read through the manager's own login
# (Team / Approvals / Report), and to the desk lists of the same doctypes: Employee, Employee
# Checkin, Attendance, Location Ping, Shift Assignment, Employee Regularization Request, Employee
# Home Location and Leave Application (a leave addressed to the user as Leave Approver also shows,
# whatever the team). Registered in hooks.py: permission_query_conditions for lists / reports,
# has_permission for single records. Frappe's has_permission hooks can only deny, and a None answer
# counts as a denial, so users this does not apply to get True (same as ftth_access.py).
#
# Change history
#   2026-12-18  Complaint Information: a limited Area Manager sees only their own complaints (user:
#               "area manager demo wala should see only his complaints"). Their own = the complaint's
#               Area Manager (Login) (area_manager) is the user, or its 2nd Team Area (a complaint
#               between two areas, whose 2nd manager is also alerted) is one of the user's team areas.
#               New complaints they create are not limited. complaint_conditions / complaint_permission.
#   2026-12-18  Master Data (user: "also master data related to assigned complaint"; chosen: "lists
#               only" and "whole of his team area"): the Areas, GIS Nodes, Sites, Network Links, RKBG
#               Teams and Vendors lists, and opening one of those records, show only the user's team
#               areas: their own (Area.area_manager) plus the Team Area of every complaint assigned to
#               them (complaint.area_manager). RFO Types are not limited. Drop-downs (link search),
#               field fetches and frappe.db.get_value stay open, so a manager can still assign any team
#               or vendor and fill FTTH forms: the rule runs only for the desk list / report / export
#               requests in LIST_METHODS and the form-open request (FORM_OPEN_METHOD), told apart by
#               the request's method (frappe.form_dict.cmd). master_conditions / master_permission.
#   2026-12-19  Area 1-6 moved to the new Team Area master: the user's team areas are the Team Areas
#               whose Area Manager (Login) is the user, plus the Team Area of their localities; the
#               Team Areas list is limited the same way; Network Link's Area is always a team area.
#   2026-12-22  Demo Area Manager (user: "in complaint if assign to any area manager also show that in demo
#               area manager"): the login in EVision Settings > Demo Area Manager sees every complaint
#               that has an Area Manager (Login), whoever it is, as well as its own. Other Area Managers
#               are unchanged. Master Data lists are not widened. is_demo_manager.
#   2026-12-26  team_areas_of(): also the Team Areas whose Area Manager (Field Staff) is linked to the user
#               through Field Staff > Employee > User ID, when the area has no Area Manager (Login) (the
#               logins made by Create User are linked that way; same rule as area.area_managers).
#   2026-12-23  Master Data limits also cover the generic read APIs (security review: a limited user got
#               all 610 GIS Nodes through /api/resource or frappe.client.get_list while the desk list
#               showed none). Lists: LIST_METHODS + frappe.client.get_list / get_count + REST list
#               reads (/api/resource/<doctype>, /api/v2/document/<doctype>, /api/v2/doctype/<doctype>/count).
#               Single records: the form (FORM_OPEN_METHOD), frappe.client.get and REST reads of one
#               record. is_list_request / is_doc_request. Link search, link-and-fetch and get_value stay
#               open, as before, so drop-downs and fetches on forms keep working.
#   2026-12-28  Splicers (user chose "only their complaints"): a Maintenance Agent login with no wider role
#               (FIELD_WIDER_ROLES) sees and opens only the complaints it is on: Splicer, Assistant Splicer or
#               the 2nd ones is one of its Employee records. Master Data then follows (master_access). The
#               mobile app is not affected: it reads through its shared Mobile App API login.
#               is_field_limited, complaint_conditions, complaint_permission.
#   2026-12-28  LIST_METHODS + the Report Maker's preview / download, so its master data lists are limited
#               like the desk lists.

import frappe

ROLE = "Area Manager"
# Any of these roles means the user works with every employee, not one team.
BROADER_ROLES = {"System Manager", "Administrator", "HR Manager", "HR User", "NOC Head", "Management"}

# doctype -> the field holding the employee ("name" for Employee itself)
EMPLOYEE_FIELD = {
	"Employee": "name",
	"Employee Checkin": "employee",
	"Attendance": "employee",
	"Location Ping": "employee",
	"Shift Assignment": "employee",
	"Employee Regularization Request": "employee",
	"Employee Home Location": "employee",
	"Leave Application": "employee",
}


# Date: 2026-12-16
def is_limited(user):
	"""True for an Area Manager login without a broader role."""
	if user == "Administrator":
		return False
	roles = set(frappe.get_roles(user))
	return ROLE in roles and not roles & BROADER_ROLES


# Date: 2026-12-28
# Splicers / Assistant Splicers (user: "only their complaints"): a Maintenance Agent login sees only the complaints
# it is on. Any of these roles means the user works complaints more widely (an Area Manager has its own rule
# above; Mobile App API is the app's shared login, which reads for every field worker).
FIELD_ROLE = "Maintenance Agent"
FIELD_WIDER_ROLES = BROADER_ROLES | {ROLE, "NOC Manager", "Operations Manager", "Project Head", "Mobile App API"}
COMPLAINT_PEOPLE = ("splicer", "rider", "second_splicer", "second_rider")


def is_field_limited(user):
	"""True for a Maintenance Agent (splicer) login without a wider role."""
	if user == "Administrator":
		return False
	roles = set(frappe.get_roles(user))
	return FIELD_ROLE in roles and not roles & FIELD_WIDER_ROLES


def _own_employees(user):
	return frappe.get_all("Employee", filters={"user_id": user}, pluck="name")


# Date: 2026-12-22
def is_demo_manager(user):
	"""True for the login set in EVision Settings > Demo Area Manager (empty = nobody)."""
	from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

	return bool(user) and setting("demo_area_manager") == user


# Date: 2026-12-18 (moved out of team_employees so the complaint rule uses the same areas)
def team_areas_of(user):
	"""The user's team areas: each Team Area whose Area Manager (Login) is the user (e.g. "Area 1"),
	and the Team Area of each locality (Area) whose Area Manager (Login) is the user.
	2026-12-19: team areas are the Team Area master (was Area ticked "RKBG Team Area")."""
	own = frappe.get_all("Team Area", filters={"area_manager": user}, pluck="name")
	localities = frappe.get_all("Area", filters={"area_manager": user, "team_area": ["is", "set"]}, pluck="team_area")
	# 2026-12-26: no login on the Team Area, but its Field Staff manager's Employee is this user
	linked = frappe.db.sql_list("""
		select t.name from `tabTeam Area` t
		join `tabField Staff` fs on fs.name = t.field_manager
		join `tabEmployee` e on e.name = fs.employee
		where ifnull(t.area_manager, '') = '' and e.user_id = %s""", user)
	return sorted(set(own) | set(localities) | set(linked))


# Date: 2026-12-16
def team_employees(user):
	"""Employee IDs of the user's own team(s), worked out once per request (see the header)."""
	# frappe.local (Frappe 16) has no __dict__: use getattr / setattr for the per-request cache
	cache = getattr(frappe.local, "area_manager_team_cache", None)
	if cache is None:
		cache = {}
		frappe.local.area_manager_team_cache = cache
	if user in cache:
		return cache[user]
	areas = team_areas_of(user)
	ids = set()
	if areas:
		teams = frappe.get_all("Maintenance Team", filters={"area": ["in", areas]}, fields=["name", "team_leader"])
		ids |= {t.team_leader for t in teams if t.team_leader}
		if teams:
			ids |= set(frappe.get_all("Maintenance Team Member", filters={"parenttype": "Maintenance Team",
				"parent": ["in", [t.name for t in teams]]}, pluck="employee"))
	own = frappe.db.get_value("Employee", {"user_id": user}, "name")
	if own:
		ids.add(own)
	ids.discard(None)
	cache[user] = ids
	return ids


# Date: 2026-12-16
def _condition(doctype, user=None):
	"""SQL condition for lists / reports of `doctype`: only the team's employees ("" = no limit)."""
	user = user or frappe.session.user
	if not is_limited(user):
		return ""
	ids = team_employees(user)
	column = f"`tab{doctype}`.`{EMPLOYEE_FIELD[doctype]}`"
	cond = f"{column} in ({', '.join(frappe.db.escape(e) for e in sorted(ids))})" if ids else "1=0"
	if doctype == "Leave Application":
		# a leave sent to this user to approve shows even from outside the team
		cond = f"({cond} or `tabLeave Application`.`leave_approver` = {frappe.db.escape(user)})"
	return cond


# Date: 2026-12-16
def _allowed(doc, user=None):
	"""Single record: a limited user may open it only for an employee of their team."""
	user = user or frappe.session.user
	if not is_limited(user):
		return True
	if doc.doctype == "Leave Application" and doc.get("leave_approver") == user:
		return True
	employee = doc.name if doc.doctype == "Employee" else doc.get(EMPLOYEE_FIELD[doc.doctype])
	return bool(employee) and employee in team_employees(user)


# One function per doctype: Frappe calls permission_query_conditions hooks with the user only.
def employee_conditions(user=None):
	return _condition("Employee", user)


def employee_checkin_conditions(user=None):
	return _condition("Employee Checkin", user)


def attendance_conditions(user=None):
	return _condition("Attendance", user)


def location_ping_conditions(user=None):
	return _condition("Location Ping", user)


def shift_assignment_conditions(user=None):
	return _condition("Shift Assignment", user)


def regularization_conditions(user=None):
	return _condition("Employee Regularization Request", user)


def home_location_conditions(user=None):
	return _condition("Employee Home Location", user)


def leave_application_conditions(user=None):
	return _condition("Leave Application", user)


# Date: 2026-12-16
def has_permission(doc, ptype=None, user=None, debug=False):
	"""has_permission hook for every doctype in EMPLOYEE_FIELD."""
	return _allowed(doc, user)


# Date: 2026-12-18
def complaint_conditions(user=None, doctype=None):
	"""permission_query_conditions for Complaint Information: a limited Area Manager's lists, reports,
	NOC dashboards and NOC Summary (all read through frappe.get_list) show only their own complaints
	(see the header). Runs next to noc_access.complaint_conditions; Frappe joins the two with AND."""
	user = user or frappe.session.user
	table = "`tabComplaint Information`"
	if is_field_limited(user):
		# 2026-12-28: a splicer: the complaints they are on (Splicer, Assistant Splicer or the 2nd ones)
		mine = ", ".join(frappe.db.escape(e) for e in _own_employees(user))
		if not mine:
			return "1=0"
		return "(" + " or ".join(f"{table}.`{f}` in ({mine})" for f in COMPLAINT_PEOPLE) + ")"
	if not is_limited(user):
		return ""
	if is_demo_manager(user):
		# 2026-12-22: the demo login sees every complaint assigned to any Area Manager
		return f"(ifnull({table}.`area_manager`, '') != '' or {table}.`owner` = {frappe.db.escape(user)})"
	cond = f"{table}.`area_manager` = {frappe.db.escape(user)}"
	areas = team_areas_of(user)
	if areas:
		# a complaint between two areas: the 2nd area's manager gets the same alert, so it shows too
		cond += f" or {table}.`second_team_area` in ({', '.join(frappe.db.escape(a) for a in areas)})"
	return f"({cond})"


# Date: 2026-12-18
def complaint_permission(doc, ptype=None, user=None, debug=False):
	"""has_permission for one Complaint Information: a limited Area Manager may open it only when it is
	their own. A new, unsaved complaint passes, as the Area Manager role may create complaints."""
	user = user or frappe.session.user
	if not doc.get("creation"):
		return True
	if is_field_limited(user):  # 2026-12-28: a splicer opens only a complaint they are on
		mine = set(_own_employees(user))
		return any(doc.get(f) in mine for f in COMPLAINT_PEOPLE if doc.get(f))
	if not is_limited(user):
		return True
	if is_demo_manager(user):  # 2026-12-22: any complaint with an Area Manager, or one it created
		return bool(doc.get("area_manager")) or doc.get("owner") == user
	return doc.get("area_manager") == user or (
		bool(doc.get("second_team_area")) and doc.get("second_team_area") in team_areas_of(user)
	)


# ---------------------------------------------------------------------------------------------------
# Master Data (2026-12-18, see the header)

# Desk requests that show a list, report view, count, sidebar or export. Only these are limited:
# link search (frappe.desk.search.*), validate_link_and_fetch and frappe.client.get_value also read
# through the same permission query, and the user chose to keep drop-downs open.
LIST_METHODS = {
	"frappe.desk.reportview.get",
	"frappe.desk.reportview.get_list",
	"frappe.desk.reportview.get_count",
	"frappe.desk.reportview.get_sidebar_stats",
	"frappe.desk.reportview.get_stats",
	"frappe.desk.reportview.export_query",
	"frappe.desk.listview.get_group_by_count",
	# 2026-12-23: the generic list APIs, so the limit is not only on the desk screens
	"frappe.client.get_list",
	"frappe.client.get_count",
	# 2026-12-28: the Report Maker's preview and download read lists too (emp_tracking/report_maker.py)
	"emp_tracking.report_maker.preview",
	"emp_tracking.report_maker.download",
}
# Opening a record in the desk form
FORM_OPEN_METHOD = "frappe.desk.form.load.getdoc"
# 2026-12-23: whitelisted methods that read one whole record
DOC_METHODS = {FORM_OPEN_METHOD, "frappe.client.get"}


# Date: 2026-12-18
def _request_method():
	"""The whitelisted method of the current request ('' outside a request, e.g. a script or job)."""
	return (getattr(frappe.local, "form_dict", None) or {}).get("cmd") or ""


# Date: 2026-12-23
def _rest_read():
	"""'list' or 'doc' for a REST GET of a doctype's records, else ''. REST requests carry no cmd, so they
	are told apart by their path (frappe/api/v1.py and v2.py): /api/resource/<doctype>[/<name>],
	/api/v1/resource/..., /api/v2/document/<doctype>[/<name>] and /api/v2/doctype/<doctype>/count."""
	request = getattr(frappe.local, "request", None)
	if _request_method() or not request or getattr(request, "method", "") != "GET":
		return ""
	parts = [p for p in (getattr(request, "path", "") or "").split("/") if p]
	if parts[:2] == ["api", "resource"]:
		rest = parts[2:]
	elif parts[:3] in (["api", "v1", "resource"], ["api", "v2", "document"]):
		rest = parts[3:]
	elif parts[:3] == ["api", "v2", "doctype"] and parts[-1:] == ["count"]:
		return "list"
	else:
		return ""
	return "list" if len(rest) == 1 else ("doc" if rest else "")


# Date: 2026-12-23
def is_list_request():
	"""A request that lists records: desk list / report / export, frappe.client.get_list / get_count, or
	a REST list read. Link search, fetches and server code are not."""
	return _request_method() in LIST_METHODS or _rest_read() == "list"


# Date: 2026-12-23
def is_doc_request():
	"""A request that reads one whole record: the desk form, frappe.client.get or a REST read."""
	return _request_method() in DOC_METHODS or _rest_read() == "doc"


# Date: 2026-12-18
def master_areas(user):
	"""Team areas whose Master Data the user sees: their own (team_areas_of) plus the Team Area of each
	complaint assigned to them, so a manager NOC picks by hand (no Area of their own) still sees the
	data of that complaint's area. Cached per request."""
	cache = getattr(frappe.local, "area_manager_master_cache", None)
	if cache is None:
		cache = {}
		frappe.local.area_manager_master_cache = cache
	if user not in cache:
		areas = set(team_areas_of(user))
		areas |= set(frappe.get_all("Complaint Information", filters={"area_manager": user, "team_area": ["is", "set"]},
			pluck="team_area", distinct=True))
		cache[user] = sorted(a for a in areas if a)
	return cache[user]


# Date: 2026-12-18
def _master_sql(doctype, areas):
	"""SQL condition for one Master Data doctype, limited to `areas` (team areas). A locality counts
	through its Team Area (Area.team_area). 2026-12-19: Network Link.area is always a team area."""
	t = f"`tab{doctype}`"
	a = ", ".join(frappe.db.escape(x) for x in areas)
	teams = f"select `name` from `tabMaintenance Team` where `area` in ({a})"
	if doctype == "Team Area":
		return f"{t}.`name` in ({a})"
	if doctype == "Area":
		return f"{t}.`team_area` in ({a})"
	if doctype == "GIS Node":
		return f"{t}.`team_area` in ({a})"
	if doctype == "Site":
		return f"{t}.`node` in (select `name` from `tabGIS Node` where `team_area` in ({a}))"
	if doctype == "Network Link":
		return f"({t}.`area` in ({a}) or {t}.`maintenance_team` in ({teams}))"
	if doctype == "Maintenance Team":
		return f"{t}.`area` in ({a})"
	if doctype == "Maintenance Vendor":
		# vendors carry no area on the site data: the vendors named on this area's links or complaints
		return (f"({t}.`area` in ({a})"
			f" or {t}.`name` in (select `mapped_vendor` from `tabNetwork Link` where `area` in ({a}))"
			f" or {t}.`name` in (select `mapped_vendor` from `tabComplaint Information` where `team_area` in ({a})))")
	return ""


# Date: 2026-12-18
def master_conditions(user=None, doctype=None):
	"""permission_query_conditions for the Master Data doctypes (hooks.py): only in a desk list /
	report / export request (LIST_METHODS), a limited Area Manager sees only their team areas' rows."""
	user = user or frappe.session.user
	# 2026-12-23: is_list_request also covers the generic list APIs and REST
	if not doctype or not is_list_request() or not is_limited(user):
		return ""
	areas = master_areas(user)
	return _master_sql(doctype, areas) if areas else "1=0"


# Date: 2026-12-18
def master_permission(doc, ptype=None, user=None, debug=False):
	"""has_permission for the Master Data doctypes: opening one in the desk form (FORM_OPEN_METHOD) is
	refused to a limited Area Manager outside their team areas. Every other check passes."""
	user = user or frappe.session.user
	# 2026-12-23: is_doc_request also covers frappe.client.get and REST reads of one record
	if not is_doc_request() or not doc.get("creation") or not is_limited(user):
		return True
	areas = master_areas(user)
	if not areas:
		return False
	cond = _master_sql(doc.doctype, areas)
	return bool(frappe.db.sql(f"select 1 from `tab{doc.doctype}` where `name` = %s and {cond}", doc.name))
