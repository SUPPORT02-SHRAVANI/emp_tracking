# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): Area 1-6 move from Area into their own master, Team Area (user: "make
# Area 1 to 6 different master"; chose a new master). Runs after the doctypes are migrated, so Team
# Area exists and the old Area columns (is_team_area, boundary, operations_manager ...) are still in
# the table (Frappe does not drop columns).
#
#   1. Every Area ticked "RKBG Team Area" and named "Area <n>" becomes a Team Area of the same name,
#      with its Area Manager, login, Operations Manager, boundary and status. The same names keep the
#      values already stored on GIS Nodes, complaints, teams and localities valid.
#      Another Area ticked by mistake (newsite.local: "shewalwadi") simply stays a locality.
#   2. Values that are not a team area are moved off the fields that now link to Team Area:
#        Network Link.area holding a locality -> that locality's Team Area; the locality goes to
#          Location when Location is empty (it is only text there);
#        Maintenance Team.area holding a locality -> its Team Area;
#        Area.team_area, GIS Node.team_area, Fiber Team.team_area, Complaint Team Area / 2nd Team Area
#          holding anything else -> cleared.
#   3. Complaint Information.area (the locality) holding "Area <n>" is cleared: the complaint keeps
#      that team area in Team Area.
#   4. The old Area 1-6 records are deleted from Area.
#   5. A Network Link left without a team area (its locality had none) gets its GIS Node's Team Area,
#      else the team area its position lies in, as a new link would (Network Link.validate).
# Steps 2-4 are written straight to the database (no "modified" change, no hooks), as earlier area
# patches did; the Team Areas are inserted normally (their save copies the manager to the localities,
# which already have it).

import re

import frappe

from emp_tracking.emp_tracking.doctype.area.area import CACHE_KEY, team_area_at

COPY_FIELDS = ("status", "field_manager", "field_manager_no", "area_manager", "operations_manager",
	"operations_manager_name", "boundary")
# (doctype, field) that link to Team Area now and hold no locality to move: cleared when not a team area
CLEAR_IF_NOT_TEAM = (("Area", "team_area"), ("GIS Node", "team_area"), ("Fiber Team", "team_area"),
	("Complaint Information", "team_area"), ("Complaint Information", "second_team_area"))


# Date: 2026-12-19
def execute():
	frappe.reload_doc("emp_tracking", "doctype", "team_area")
	if not frappe.db.has_column("Area", "is_team_area"):
		return  # a new site: Area never held team areas
	columns = ", ".join(f"`{f}`" for f in ("name",) + COPY_FIELDS if frappe.db.has_column("Area", f))
	old = frappe.db.sql(f"select {columns} from `tabArea` where is_team_area = 1", as_dict=True)
	teams = [r for r in old if re.fullmatch(r"Area \d+", r.name or "")]
	if teams:
		move(teams)
	fill_link_areas()


def move(teams):
	"""Steps 1-4 (see the header)."""
	names = [r.name for r in teams]

	# 1. the Team Area records
	for r in teams:
		if frappe.db.exists("Team Area", r.name):
			continue
		doc = frappe.new_doc("Team Area")
		doc.team_area_name = r.name
		doc.update({f: r.get(f) for f in COPY_FIELDS if r.get(f) is not None})
		doc.status = doc.status or "Active"
		# a saved manager / login that no longer exists must not stop the move
		doc.flags.ignore_links = True
		doc.insert(ignore_permissions=True)

	# 2. fields that now link to Team Area
	in_names = ", ".join(frappe.db.escape(n) for n in names)
	frappe.db.sql(f"""update `tabNetwork Link` l join `tabArea` a on a.name = l.area
		set l.location = if(coalesce(l.location, '') = '', a.name, l.location), l.area = a.team_area
		where l.area not in ({in_names})""")
	frappe.db.sql(f"""update `tabMaintenance Team` m join `tabArea` a on a.name = m.area
		set m.area = a.team_area where m.area not in ({in_names})""")
	for doctype, field in CLEAR_IF_NOT_TEAM:
		frappe.db.sql(f"""update `tab{doctype}` set `{field}` = null
			where coalesce(`{field}`, '') != '' and `{field}` not in ({in_names})""")
	# a Network Link / team whose value named neither a team area nor a locality
	for doctype in ("Network Link", "Maintenance Team"):
		frappe.db.sql(f"""update `tab{doctype}` set `area` = null
			where coalesce(`area`, '') != '' and `area` not in ({in_names})""")

	# 3. complaints whose locality was a team area
	frappe.db.sql(f"update `tabComplaint Information` set `area` = null where `area` in ({in_names})")

	# 4. the old records
	frappe.db.delete("Area", {"name": ["in", names]})
	frappe.cache.delete_value(CACHE_KEY)
	frappe.clear_cache(doctype="Area")


def fill_link_areas():
	"""Step 5: Network Links with no team area -> their node's Team Area, else by position."""
	node_team = dict(frappe.db.sql("select name, team_area from `tabGIS Node` where coalesce(team_area, '') != ''"))
	for l in frappe.get_all("Network Link", filters={"area": ["is", "not set"]},
			fields=["name", "node_id", "latitude", "longitude"]):
		team = node_team.get((l.node_id or "").strip().upper()) or team_area_at(l.latitude, l.longitude)
		if team:
			frappe.db.set_value("Network Link", l.name, "area", team, update_modified=False)
