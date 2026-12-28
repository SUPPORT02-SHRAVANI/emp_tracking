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
#               (user: crews -> TEAM 1-6 -> Area Manager -> Amol / Shyam). Used by operations_api
#               (the mobile app's Areas tab) to show each manager only their areas.
#   2026-12-19  Area Code series (user: "have series in area code"): a new Area with no code or a
#               made-up "NOC-<NAME>" code gets its Series No (ARE-00182 ...) as Area Code
#               (before_insert, is_made_up_code); pincodes are kept. create_locality sends no code.
#   2026-12-19  Area 1-6 moved to their own master, Team Area (user: "make Area 1 to 6 different
#               master"; patch move_team_areas). Area is now only localities, a plain list (no
#               tree: get_tree_children and area_tree.js removed), each with its Team Area (Link to
#               Team Area). The team-area helpers below read Team Area; their names stay, so callers
#               (complaints, links, nodes, maps, the mobile app) did not change.
#   2026-12-19  Area Code is always the Series No (user: "make all series, move pincode to new
#               field"): new field Pincode; Area Code read only and set from the Series No on insert
#               and on save. A pincode typed as the code (6 digits, e.g. from an old caller) goes to
#               Pincode. Patch area_code_pincode moves the stored pincodes. is_made_up_code removed
#               (every code is the series now); MADE_UP_CODE_PREFIX stays for patch area_code_series.
#   2026-12-26  area_managers(): with no "Area Manager (Login)" on the area, the manager's login is the
#               Field Staff's Employee's User ID (staff_login) before the old full-name match. On the
#               main site Area Managers saw no assigned complaints and got no notifications: their
#               logins are linked through Employee and the full names differ ("Amar Belapurkar" vs
#               "Amar Rajendra Belapurkar").
#   2026-12-26  login_of_manager(): the login of the Area Manager picked on a complaint (Complaint
#               Information sets Area Manager (Login) from it; complaint_push notifies that person).
#   2026-12-28  team_of_manager(): the EVision team of the Area Manager picked on a complaint (Amar ->
#               Area 6 -> TEAM 6), so the complaint form fills Team from the manager.
# ---------------------------------------------------------------------------------------------

import difflib
import json
import math
import re

import frappe
from frappe import _
from frappe.model.document import Document

# 2026-12-19: Area 1-6 are records of this master (was Area ticked "RKBG Team Area")
TEAM_AREA = "Team Area"
CACHE_KEY = "emp_tracking:team_area_boundaries"
# 2026-12-10: the manager fields a locality takes from its team area
MANAGER_FIELDS = ["field_manager", "field_manager_no", "area_manager"]
# 2026-12-19: Area Codes made up from the name ("NOC-YEWALEWADI", NOC import / complaint form / GIS Node
# form) were replaced by the Area's Series No (patch area_code_series); used only by that patch now
MADE_UP_CODE_PREFIX = "NOC-"
# 2026-12-19: an Indian postal pincode (Area.pincode)
PINCODE_RE = re.compile(r"\d{6}")


# 2026-12-12: words that end a building's name, never a locality (locality_from_text)
BUILDING_WORDS = {"HEIGHTS", "HEIGHT", "TOWER", "TOWERS", "APARTMENT", "APARTMENTS", "APT", "SOCIETY", "SOC",
	"COMPLEX", "RESIDENCY", "RESIDENCE", "ENCLAVE", "HOMES", "VILLA", "VILLAS", "BUILDING", "BLDG", "WING",
	"PHASE", "PLAZA", "CHS", "CHSL", "SANKUL", "ARCADE", "MALL"}


# Date: 2026-12-10
def push_manager_to_localities(team_area):
	"""Copy a team area's Area Manager to all localities under it (also used by patch
	area_manager_from_team_area). Direct update: only these three fields change.
	2026-12-19: the team area is a Team Area record."""
	row = frappe.db.get_value(TEAM_AREA, team_area, MANAGER_FIELDS, as_dict=True)
	if not row:
		return 0
	names = frappe.get_all("Area", filters={"team_area": team_area}, pluck="name")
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


# 2026-11-28: was a tree (team areas as groups, localities under them). 2026-12-19: a plain list of
# localities; the team areas are the Team Area master
class Area(Document):
	# Date: 2026-12-19
	def before_insert(self):
		"""Area Code = Series No (user: "make all series, move pincode to new field"). The Series No
		(ARE-00182 ...) is given here first so master_series.set_series_no (doc event, runs after this)
		keeps it. A pincode sent as the code goes to Pincode."""
		code = (self.area_code or "").strip()
		if PINCODE_RE.fullmatch(code) and not self.pincode:
			self.pincode = code
		if not self.series_no:
			from emp_tracking.master_series import next_series_no

			self.series_no = next_series_no("Area")
		self.area_code = self.series_no

	# Date: 2026-11-27 (2026-12-19: localities only; team-area checks moved to Team Area)
	def validate(self):
		# 2026-12-19: Area Code always follows the Series No; Pincode is 6 digits when given
		if self.series_no:
			self.area_code = self.series_no
		self.pincode = (self.pincode or "").strip() or None
		if self.pincode and not PINCODE_RE.fullmatch(self.pincode):
			frappe.throw(_("Pincode must be 6 digits, e.g. 411014."))
		self.set_manager_from_team_area()  # 2026-12-10

	# Date: 2026-12-10
	def set_manager_from_team_area(self):
		"""A locality in a team area has that team area's Area Manager (Field Staff, number, login)."""
		if not self.team_area:
			return
		row = frappe.db.get_value(TEAM_AREA, self.team_area, MANAGER_FIELDS, as_dict=True)
		if row:
			self.update(row)


# Date: 2026-11-28
@frappe.whitelist(methods=["POST"])
def add_to_team_area(team_area, areas):
	"""Puts localities that are in no team area yet under a team area (user: "add row, only from
	the areas not assigned anywhere"). Each Area is saved, so the tree follows. Complaints in those
	localities that have no team area yet get this one and its Area Manager."""
	frappe.has_permission("Area", "write", throw=True)
	areas = frappe.parse_json(areas) if isinstance(areas, str) else areas
	if not frappe.db.exists(TEAM_AREA, team_area):  # 2026-12-19: Team Area master
		frappe.throw(_("{0} is not one of the team areas (Area 1-6).").format(team_area))
	staff, user = area_managers(team_area)
	added = []
	for name in areas or []:
		row = frappe.db.get_value("Area", name, ["team_area"], as_dict=True)
		if not row or row.team_area:
			continue  # unknown, or already in a team area: never moved from here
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
	"""[(area name, ring)] of the active team areas, cached until a Team Area is saved."""
	rows = frappe.cache.get_value(CACHE_KEY)
	if rows is None:
		rows = []
		for a in frappe.get_all(TEAM_AREA, filters={"status": "Active", "boundary": ["is", "set"]},
				fields=["name", "boundary"], order_by="name asc"):
			try:
				rows.append((a.name, json.loads(a.boundary)))
			except ValueError:
				continue
		frappe.cache.set_value(CACHE_KEY, rows)
	return rows


# Date: 2026-11-27
def area_managers(area):
	"""(Field Staff, User or None) of a team area (or a locality). The User is the area's own Area
	Manager login, else an enabled User whose full name is the Field Staff's name (the managers have
	no logins yet). 2026-12-19: a team area is read from Team Area, a locality from Area."""
	if not area:
		return None, None
	fields = ["field_manager", "area_manager"]
	row = (frappe.db.get_value(TEAM_AREA, area, fields, as_dict=True)
		or frappe.db.get_value("Area", area, fields, as_dict=True) or {})
	staff, user = row.get("field_manager"), row.get("area_manager")
	if staff and not user:
		# 2026-12-26: the Field Staff's Employee's login first (how Create User links them)
		user = staff_login(staff)
	if staff and not user:
		name = frappe.db.get_value("Field Staff", staff, "staff_name") or staff
		user = frappe.db.get_value("User", {"full_name": name, "enabled": 1}, "name")
	return staff, user


# Date: 2026-12-26
def staff_login(staff):
	"""Enabled User ID of a Field Staff's Employee, or None."""
	employee = frappe.db.get_value("Field Staff", staff, "employee") if staff else None
	user = frappe.db.get_value("Employee", employee, "user_id") if employee else None
	return user if user and frappe.db.get_value("User", user, "enabled") else None


# Date: 2026-12-26
def login_of_manager(staff):
	"""Login of an Area Manager picked on a complaint (Field Staff), or None: the "Area Manager (Login)"
	of a Team Area this person manages, else their Employee's User ID, else the one enabled User with
	the same full name (user: "no need to select login when selected area manager")."""
	if not staff:
		return None
	user = frappe.db.get_value(TEAM_AREA, {"field_manager": staff, "area_manager": ["is", "set"]}, "area_manager")
	if user:
		return user
	user = staff_login(staff)
	if user:
		return user
	name = frappe.db.get_value("Field Staff", staff, "staff_name") or staff
	users = frappe.get_all("User", filters={"full_name": name, "enabled": 1}, pluck="name")
	return users[0] if len(users) == 1 else None


# Date: 2026-12-26
@frappe.whitelist()
def manager_login(staff):
	"""For the Complaint form: the login of the Area Manager just picked (shown before saving)."""
	frappe.has_permission("Complaint Information", "read", throw=True)
	return login_of_manager(staff)


# Date: 2026-12-28
@frappe.whitelist()
def team_of_manager(staff):
	"""For the Complaint form: the active EVision (RKBG) Maintenance Team working the team area this
	Field Staff manages (Team Area > Area Manager), e.g. Amar Belapurkar -> Area 6 -> TEAM 6. User:
	"amar is area manager of team 6 then automatically team 6 should be selected". None when the person
	manages no team area, or several with more than one team (NOC then picks the team)."""
	frappe.has_permission("Complaint Information", "read", throw=True)
	if not staff:
		return None
	areas = frappe.get_all(TEAM_AREA, filters={"field_manager": staff}, pluck="name")
	if not areas:
		return None
	teams = frappe.get_all("Maintenance Team",
		filters={"area": ["in", areas], "team_type": "RKBG", "status": "Active"}, pluck="name")
	return teams[0] if len(teams) == 1 else None


def team_area_of(area):
	"""The team area of an Area: itself when it is one, else the locality's Team Area.
	2026-12-19: "itself" = a Team Area record of that name."""
	if not area:
		return None
	if frappe.db.exists(TEAM_AREA, area):
		return area
	return frappe.db.get_value("Area", area, "team_area")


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
	# localities only (2026-12-19: every Area is one; Area 1-6 are the Team Area master)
	localities = frappe.get_all("Area", pluck="name")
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
	themselves, so anyone who can create complaints may add a locality this way. 2026-12-19: its
	Area Code is its Series No (Area.before_insert; was "NOC-<NAME>"). An Area that already exists
	is returned as it is."""
	frappe.has_permission("Complaint Information", "create", throw=True)
	name = re.sub(r"\s+", " ", (name or "")).strip().title()
	if not re.search(r"[A-Za-z]", name):
		frappe.throw(_("Please give the locality's name."))
	existing = frappe.db.get_value("Area", {"area_name": name}, "name")
	if existing:
		return existing
	team_area = frappe.db.get_value("GIS Node", (node or "").strip().upper(), "team_area") if node else None
	# 2026-12-19: no area_code: Area.before_insert gives the Series No
	doc = frappe.get_doc({"doctype": "Area", "area_name": name, "status": "Active", "team_area": team_area})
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
