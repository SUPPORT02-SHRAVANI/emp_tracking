# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Area: a locality (Baner, Warje ...) or, with "EVision Team Area" ticked, one of the six EVision
# team areas (Area 1-6) with its Area Manager (Field Staff) and its boundary from the team KMZ.
#
# Change log
#   2026-11-27  Team areas: boundary + Field Staff manager; team_area_at() finds the team area a
#               point lies in (used by Network Link and patches/evision_team_areas.py).
#   2026-11-27  area_managers() / team_area_of_node(): a complaint's Area Manager from its node's
#               team area (Complaint Information).
#   2026-11-27  A locality has a Team Area (team_area_of), so a complaint with no node still gets
#               the manager of its locality's team area.
#   2026-11-28  Area is a tree (NestedSet, parent_area = Team Area): Areas opens as Area 1-6 with their
#               localities under them (area_tree.js, patch area_tree).
#   2026-11-28  add_to_team_area(): add unassigned localities to a team area from a team's form.
#   2026-12-10  A locality's Area Manager (Field Staff, number, login) is its Team Area's manager
#               (user: "remove area 1 to 6 and merge area manager according to other areas"):
#               set on save (set_manager_from_team_area); a team area's new manager is copied to its
#               localities (push_manager_to_localities). Area 1-6 are hidden from the list instead of
#               deleted (area_list.js), as GIS Nodes, Network Links and teams still use them.
#   2026-12-12  locality_from_text() / create_locality(): a complaint's Area is the locality named
#               at the end of the operator message's society line ("SIDDHARTH HEIGHTS WANWADI" ->
#               Wanowarie). Unknown names offer close spellings or a new Area (user's request).
#   2026-12-12  other_team_area_near() / metres_to_ring(): a complaint near another team area's
#               boundary gets that area as its 2nd Team Area (both Area Managers are notified).
#   2026-12-14  create_locality(): a new Area gets a Master Data Reminder, so the Complaint form shows
#               a floating "fill its details" reminder with a link to the Area (user's request).
#   2026-12-16  Team areas get an Operations Manager (Employee): the manager over the Area Manager
#               (user: crews -> TEAM 1-6 -> Area Manager -> Amol / Shyam). Used by the Operations
#               Overview page (page/operations_overview) to show each manager only their areas.
# ---------------------------------------------------------------------------------------------

import difflib
import json
import math
import re

import frappe
from frappe import _
from frappe.utils.nestedset import NestedSet

CACHE_KEY = "emp_tracking:team_area_boundaries"
# 2026-12-10: the manager fields a locality takes from its team area
MANAGER_FIELDS = ["field_manager", "field_manager_no", "area_manager"]
# 2026-12-12: words that end a building's name, never a locality (locality_from_text)
BUILDING_WORDS = {"HEIGHTS", "HEIGHT", "TOWER", "TOWERS", "APARTMENT", "APARTMENTS", "APT", "SOCIETY", "SOC",
	"COMPLEX", "RESIDENCY", "RESIDENCE", "ENCLAVE", "HOMES", "VILLA", "VILLAS", "BUILDING", "BLDG", "WING",
	"PHASE", "PLAZA", "CHS", "CHSL", "SANKUL", "ARCADE", "MALL"}


# Date: 2026-12-10
def push_manager_to_localities(team_area):
	"""Copy a team area's Area Manager to all localities under it (also used by patch
	area_manager_from_team_area). Direct update: only these three fields change, the tree stays."""
	row = frappe.db.get_value("Area", team_area, MANAGER_FIELDS, as_dict=True)
	if not row:
		return 0
	names = frappe.get_all("Area", filters={"team_area": team_area, "is_team_area": 0}, pluck="name")
	for name in names:
		frappe.db.set_value("Area", name, row, update_modified=False)
	return len(names)


# 2026-11-28: kept here (was imported from KMZ Polygon), so Area and the NOC complaint flow do not
# depend on the OverHead KMZ code; KMZ Polygon imports it from here
def point_in_ring(lat, lon, ring):
	"""True when (lat, lon) is inside the [[lat, lon], ...] ring (ray casting)."""
	inside = False
	j = len(ring) - 1
	for i in range(len(ring)):
		yi, xi = ring[i]
		yj, xj = ring[j]
		if (xi > lon) != (xj > lon) and lat < (yj - yi) * (lon - xi) / (xj - xi) + yi:
			inside = not inside
		j = i
	return inside


# 2026-11-28: a tree (user: "only show Team 1 .. 6 and under teams the area names"): team areas
# are the groups, each locality sits under its Team Area; a locality with no team area yet is at
# the top until one is set
class Area(NestedSet):
	nsm_parent_field = "parent_area"

	# Date: 2026-11-27 (2026-11-28: tree place from the Team Area)
	def validate(self):
		if self.is_team_area:
			self.is_group, self.parent_area, self.team_area = 1, None, None
		else:
			self.is_group = 0
			self.parent_area = self.team_area or None
			self.set_manager_from_team_area()  # 2026-12-10
		if self.boundary:
			try:
				ring = json.loads(self.boundary)
			except ValueError:
				frappe.throw(frappe._("Boundary must be JSON: [[latitude, longitude], ...]"))
			if not isinstance(ring, list) or len(ring) < 3:
				frappe.throw(frappe._("Boundary needs at least 3 corners."))

	# Date: 2026-12-10
	def set_manager_from_team_area(self):
		"""A locality in a team area has that team area's Area Manager (Field Staff, number, login)."""
		if not self.team_area:
			return
		row = frappe.db.get_value("Area", self.team_area, MANAGER_FIELDS, as_dict=True)
		if row:
			self.update(row)

	def on_update(self):
		super().on_update()  # NestedSet keeps the tree (lft / rgt) in order
		# 2026-12-10: a team area's changed manager goes to every locality under it
		if self.is_team_area and any(self.has_value_changed(f) for f in MANAGER_FIELDS):
			push_manager_to_localities(self.name)

	def on_change(self):
		frappe.cache.delete_value(CACHE_KEY)


# Date: 2026-11-28
@frappe.whitelist()
def get_tree_children(doctype=None, parent=None, is_root=False, **kwargs):
	"""Areas tree: at the top only the team areas (Area 1-6, with their manager), under each its
	localities A-Z. Localities without a team area are not in the tree (the page links to them)."""
	frappe.has_permission("Area", "read", throw=True)
	if not parent or frappe.utils.cint(is_root) or parent == _("All Areas"):
		rows = frappe.get_all("Area", filters={"is_team_area": 1}, fields=["name", "field_manager"], order_by="name asc")
		counts = dict(frappe.db.sql("select parent_area, count(*) from `tabArea` where coalesce(parent_area, '') != '' group by parent_area"))
		return [{"value": r.name, "expandable": 1,
			"title": f"{r.name} · {r.field_manager or _('no manager')} · {_('{0} areas').format(counts.get(r.name, 0))}"}
			for r in rows]
	return [{"value": r.name, "expandable": 0, "title": r.name}
		for r in frappe.get_all("Area", filters={"parent_area": parent}, fields=["name"], order_by="name asc")]


# Date: 2026-11-28
@frappe.whitelist(methods=["POST"])
def add_to_team_area(team_area, areas):
	"""Puts localities that are in no team area yet under a team area (user: "add row, only from
	the areas not assigned anywhere"). Each Area is saved, so the tree follows. Complaints in those
	localities that have no team area yet get this one and its Area Manager."""
	frappe.has_permission("Area", "write", throw=True)
	areas = frappe.parse_json(areas) if isinstance(areas, str) else areas
	if not frappe.db.get_value("Area", team_area, "is_team_area"):
		frappe.throw(_("{0} is not one of the team areas (Area 1-6).").format(team_area))
	staff, user = area_managers(team_area)
	added = []
	for name in areas or []:
		row = frappe.db.get_value("Area", name, ["is_team_area", "team_area"], as_dict=True)
		if not row or row.is_team_area or row.team_area:
			continue  # a team area itself, or already in a team: never moved from here
		doc = frappe.get_doc("Area", name)
		doc.team_area = team_area
		doc.save()
		added.append(name)
	if added:
		frappe.db.sql("""update `tabComplaint Information` set team_area = %s,
			area_manager_staff = coalesce(nullif(area_manager_staff, ''), %s)
			where area in %s and coalesce(team_area, '') = ''""", (team_area, staff, tuple(added)))
	return added


def team_area_boundaries():
	"""[(area name, ring)] of the active team areas, cached until an Area is saved."""
	rows = frappe.cache.get_value(CACHE_KEY)
	if rows is None:
		rows = []
		for a in frappe.get_all("Area", filters={"is_team_area": 1, "status": "Active", "boundary": ["is", "set"]},
				fields=["name", "boundary"], order_by="name asc"):
			try:
				rows.append((a.name, json.loads(a.boundary)))
			except ValueError:
				continue
		frappe.cache.set_value(CACHE_KEY, rows)
	return rows


# Date: 2026-11-27
def area_managers(area):
	"""(Field Staff, User or None) of an Area. The User is the Area's own Area Manager login, else
	an enabled User whose full name is the Field Staff's name (the managers have no logins yet)."""
	if not area:
		return None, None
	row = frappe.db.get_value("Area", area, ["field_manager", "area_manager"], as_dict=True) or {}
	staff, user = row.get("field_manager"), row.get("area_manager")
	if staff and not user:
		name = frappe.db.get_value("Field Staff", staff, "staff_name") or staff
		user = frappe.db.get_value("User", {"full_name": name, "enabled": 1}, "name")
	return staff, user


def team_area_of(area):
	"""The team area of an Area: itself when it is one, else the locality's Team Area."""
	if not area:
		return None
	row = frappe.db.get_value("Area", area, ["is_team_area", "team_area"], as_dict=True)
	if not row:
		return None
	return area if row.is_team_area else row.team_area


@frappe.whitelist()
def team_area_of_node(node, area=None):
	"""Team area and its managers for the Complaint form: from the GIS Node's Team Area, else
	(from_node false) from the complaint's Area / locality."""
	team = frappe.db.get_value("GIS Node", (node or "").strip().upper(), "team_area") if node else None
	from_node = bool(team)
	team = team or team_area_of(area)
	staff, user = area_managers(team)
	# 2026-11-28: the EVisions team working that area, the complaint's default team (NOC flow check)
	crew = frappe.db.get_value("Maintenance Team", {"area": team, "team_type": "RKBG", "status": "Active"}, "name") if team else None
	return {"area": team, "staff": staff, "user": user, "from_node": from_node, "team": crew}


# Date: 2026-12-12
@frappe.whitelist()
def locality_from_text(text):
	"""The locality (Area) named at the end of a society line, for the Complaint form (user: "area
	should be picked from the last word, like Wanwadi").

	The last two words, then the last word, are looked up in the NOC import's spelling list (PLACES,
	e.g. WANWADI -> Wanowarie, KOREGAON PARK) and in the locality names. Returns {"area": name} on a
	match; otherwise {"area": None, "name": "Wanwadi", "suggestions": [close spellings]} so NOC can
	pick an existing Area (spelling mistake) or create a new one. One word only (no locality): None."""
	from emp_tracking.noc_complaint_import import PLACES

	words = [re.sub(r"[^A-Z0-9]", "", w) for w in re.split(r"[\s,/]+", (text or "").upper())]
	words = [w for w in words if re.search(r"[A-Z]", w)]
	if len(words) < 2:
		return None
	# localities only: Area 1-6 are team areas, never a complaint's locality
	localities = frappe.get_all("Area", filters={"is_team_area": 0}, pluck="name")
	by_key = {re.sub(r"[^A-Z0-9 ]", "", n.upper()).strip(): n for n in localities}
	for count in (2, 1):
		key = " ".join(words[-count:])
		if PLACES.get(key) in localities:
			return {"area": PLACES[key]}
		if key in by_key:
			return {"area": by_key[key]}
	word = words[-1]
	# a line that ends with the building itself ("... HEIGHTS", "... TOWER") names no locality
	if word in BUILDING_WORDS:
		return None
	close = difflib.get_close_matches(word, list(by_key), n=4, cutoff=0.6)
	return {"area": None, "name": word.title(), "suggestions": [by_key[c] for c in close]}


# Date: 2026-12-12
@frappe.whitelist(methods=["POST"])
def create_locality(name, node=None):
	"""Creates a new locality Area chosen on the Complaint form, placed under the node's team area
	when the node has one (so it gets that Area Manager). NOC users may not create Areas
	themselves, so anyone who can create complaints may add a locality this way (code "NOC-<NAME>"
	as in the NOC import). An Area that already exists is returned as it is."""
	frappe.has_permission("Complaint Information", "create", throw=True)
	name = re.sub(r"\s+", " ", (name or "")).strip().title()
	if not re.search(r"[A-Za-z]", name):
		frappe.throw(_("Please give the locality's name."))
	existing = frappe.db.get_value("Area", {"area_name": name}, "name")
	if existing:
		return existing
	team_area = frappe.db.get_value("GIS Node", (node or "").strip().upper(), "team_area") if node else None
	doc = frappe.get_doc({
		"doctype": "Area", "area_name": name, "status": "Active", "team_area": team_area,
		"area_code": "NOC-" + re.sub(r"[^A-Z0-9]+", "-", name.upper()).strip("-"),
	})
	doc.insert(ignore_permissions=True)
	# 2026-12-14: remind NOC (floating bar on the complaint) to fill the new Area's details
	frappe.get_doc({
		"doctype": "Master Data Reminder", "reference_doctype": "Area", "reference_name": doc.name,
		"created_from_doctype": "Complaint Information",
	}).insert(ignore_permissions=True)
	return doc.name


# Date: 2026-12-12
def metres_to_ring(lat, lon, ring):
	"""Shortest distance (metres) from a point to a boundary's edges. Flat approximation, fine at
	city size (same formula as patches/gis_node_team_area_fill.py)."""
	kx, ky = 111320 * math.cos(math.radians(lat)), 110570
	best = None
	for (alat, alon), (blat, blon) in zip(ring, ring[1:] + ring[:1]):
		ax, ay = (alon - lon) * kx, (alat - lat) * ky
		bx, by = (blon - lon) * kx, (blat - lat) * ky
		dx, dy = bx - ax, by - ay
		t = 0 if not (dx or dy) else max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
		d = math.hypot(ax + t * dx, ay + t * dy)
		best = d if best is None else min(best, d)
	return best


# Date: 2026-12-12
def other_team_area_near(lat, lon, own, max_m):
	"""(team area, metres) of the nearest team area other than `own` whose boundary is within
	max_m of the point (0 when the point lies inside it), else (None, None). Used to find a complaint
	that lies between two team areas (user: "both area managers should be notified")."""
	if not lat or not lon:
		return None, None
	best = (None, None)
	for name, ring in team_area_boundaries():
		if name == own or len(ring) < 3:
			continue
		d = 0 if point_in_ring(lat, lon, ring) else metres_to_ring(lat, lon, ring)
		if d is not None and d <= max_m and (best[1] is None or d < best[1]):
			best = (name, round(d))
	return best


# Date: 2026-11-27
def team_area_at(lat, lon):
	"""Name of the team area whose boundary holds (lat, lon), or None."""
	if not lat or not lon:
		return None
	for name, ring in team_area_boundaries():
		if point_in_ring(float(lat), float(lon), ring):
			return name
	return None
