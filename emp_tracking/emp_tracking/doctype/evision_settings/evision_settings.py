
# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# EVision Settings (single): business rules that used to be fixed in the code, so the client can
# change them without a developer (user's request 2026-11-27: "give settings for each thing so
# nothing is hard coded"). Read with setting("sla_hours"); an empty field falls back to DEFAULTS
# (the values the code used before). Saving also puts the office hours on the office Shift Type.
#
# Change log
#   2026-11-27  Created.
#   2026-11-28  Day / night call times shown as 12-hour IST ("8:00 AM"), user: "show indian timing".
#   2026-11-28  Editable formulas (FORMULAS, formula(), sla_pct()): SLA In, In SLA %, Pending now,
#               office Present-from / Absent-under hours, In field %; checked on save, field names
#               listed beside each (user: "give option to change formula and suggest field names").
#   2026-11-28  Map Index settings (MAP_INDEX, get_map_index): position, open / folded, and per row
#               show / label / colour for the KMZ Map and the NOC map (user: "add option to set index on map").
#   2026-11-28  Map hover settings (MAP_HOVER, map_hover, sync_hover_rows): per map point which
#               details its hover box shows, their labels and order (NOC Map, Team Map, KMZ Map).
#   2026-11-30  get_map_settings / save_map_settings: the same settings from a button on each map.
#   2026-12-02  NOC Map "Side panel (clicked complaint)": which rows the panel beside the map shows,
#               their order and labels (user: "settings ki yeh tab mein kya dikhega aur kya nahi").
#   2026-12-02  Side panel rows in their own table "map_panel_rows", apart from the hover rows
#               (user: "keep hover and side panel separate"); all_hover_rows / set_hover_rows.
#   2026-12-11  Office Attendance tab: missing punch reminders ("Remind to check in at", "Remind to
#               check out after (hours)"), sent by emp_tracking.punch_reminders every 15 minutes.
#   2026-12-12  "Between two areas" distance (second_area_distance_m): a complaint this close to another
#               team area's boundary notifies both Area Managers.
#   2026-12-16  "Complaint edit approver" (complaint_edit_approver, a User): the NOC head who allows NOC
#               executives to edit locked complaints (complaint_edit_request.py).
#   2026-12-19  NOC Map "Closed late" default grey #94a3b8 -> pink #be185d (user: "change the noc map
#               grey too"); saved rows still on the grey are moved by patch noc_map_no_grey.
#   2026-12-22  "Demo Area Manager" (demo_area_manager, a User): that Area Manager login sees every complaint
#               assigned to any Area Manager (area_manager_access.complaint_conditions); user: "in complaint if
#               assign to any area manager also show that in demo area manager".
#   2026-12-22  "Underground" tab (ug_site_url, ug_api_key, ug_api_secret; permlevel 1 = System Manager only):
#               where the Admin Dashboard reads the Underground figures when that app is on another site
#               (page/admin_dashboard/admin_dashboard.py ug_connection). Not read through setting().
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt

DEFAULTS = {
	"sla_hours": 4,
	"own_fiber_rfo": "Own Fiber Issue",
	"outage_days_per_month": 2,
	"day_start_hour": 8,
	"night_start_hour": 20,
	"office_full_day_hours": 9,
	"office_grace_minutes": 15,
	"location_radius_m": 200,
	"max_ping_gap_minutes": 15,
	"kmz_route_limit": 4000,
	"kmz_point_limit": 8000,
	"kmz_polygon_limit": 1500,
	"noc_map_limit": 5000,
	"noc_route_limit": 400,
	"unique_cut_days": 3,
	"second_area_distance_m": 500,  # 2026-12-12: complaint between two team areas
	"complaint_edit_approver": None,  # 2026-12-16: allows NOC executives' edits of locked complaints
	"demo_area_manager": None,  # 2026-12-22: Area Manager login that sees every manager's complaints
}
ZERO_ALLOWED = {"office_grace_minutes"}  # 0 = no grace; for the rest 0 = empty = default
HOUR_FIELDS = {"day_start_hour", "night_start_hour"}  # saved as "8:00 AM" (IST), read as hour 0-23


# Date: 2026-11-28
def to_hour(value):
	"""'8:00 AM' -> 8, '8:00 PM' -> 20, '12:00 AM' -> 0; a plain number ('8', 20) is taken as is."""
	text = str(value or "").strip().upper()
	if text.endswith(("AM", "PM")):
		hour = cint(text.split(":")[0]) % 12
		return hour + 12 if text.endswith("PM") else hour
	return cint(text)


def to_label(hour):
	"""20 -> '8:00 PM' (the Select's option)."""
	hour = cint(hour) % 24
	return f"{(hour % 12) or 12}:00 {'AM' if hour < 12 else 'PM'}"


# Date: 2026-11-27
def setting(field):
	"""The saved value, else the default. Numbers keep the default's type (int / float)."""
	default = DEFAULTS[field]
	try:
		value = frappe.get_cached_doc("EVision Settings").get(field)
	except Exception:
		# before the migrate that creates the doctype
		return default
	if field in HOUR_FIELDS:
		return to_hour(value) if value not in (None, "") else default
	# an empty number field is saved as 0, so 0 means "default", except where 0 is a real choice
	if value in (None, "") or (value == 0 and field not in ZERO_ALLOWED):
		return default
	if isinstance(default, float):
		return flt(value)
	if isinstance(default, int):
		return cint(value)
	return value


# ---- editable formulas (2026-11-28, user: "give option to change formula and suggest field names") --
# key -> (label, field names the formula may use, default formula, sample values used to check it)
FORMULAS = {
	"sla_in": ("SLA In when", ("restore_hours", "sla_hours"), "restore_hours <= sla_hours",
		{"restore_hours": 3.5, "sla_hours": 4}),
	"in_sla_pct": ("In SLA %", ("in_sla", "out_sla"), "in_sla / (in_sla + out_sla) * 100", {"in_sla": 3, "out_sla": 1}),
	"pending_now": ("Pending now", ("opening", "received", "closed"), "max(0, opening + received - closed)",
		{"opening": 2, "received": 5, "closed": 4}),
	"present_from_hours": ("Office: Present from (hours)", ("full_day_hours", "grace_minutes"),
		"full_day_hours - grace_minutes / 60", {"full_day_hours": 9, "grace_minutes": 15}),
	"absent_under_hours": ("Office: Absent under (hours)", ("full_day_hours", "grace_minutes"), "full_day_hours / 2",
		{"full_day_hours": 9, "grace_minutes": 15}),
	"in_field_pct": ("In field %", ("field_hours", "home_hours", "office_hours", "other_hours", "tracked_hours"),
		"field_hours / tracked_hours * 100",
		{"field_hours": 5, "home_hours": 1, "office_hours": 1, "other_hours": 1, "tracked_hours": 8}),
}
FUNCTIONS = {"max": max, "min": min, "round": round, "abs": abs}


def check_formula(key, expr):
	"""Raises with a plain message when the formula uses an unknown name or anything but simple
	maths; returns its result on the sample values."""
	import ast

	from frappe.utils.safe_exec import safe_eval

	label, names, _default, sample = FORMULAS[key]
	try:
		tree = ast.parse(expr, mode="eval")
	except SyntaxError:
		frappe.throw(_("{0}: the formula is not complete or has a typo: {1}").format(label, expr))
	allowed_nodes = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.IfExp, ast.Call, ast.Name,
		ast.Load, ast.Constant, ast.operator, ast.unaryop, ast.boolop, ast.cmpop)
	for node in ast.walk(tree):
		if not isinstance(node, allowed_nodes):
			frappe.throw(_("{0}: only numbers, field names, + - * / ( ), comparisons, and / or and max() min() round() abs() can be used.").format(label))
		if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS):
			frappe.throw(_("{0}: only max(), min(), round() and abs() can be called.").format(label))
		if isinstance(node, ast.Name) and node.id not in names and node.id not in FUNCTIONS:
			frappe.throw(_("{0}: '{1}' is not a field name. Use: {2}").format(label, node.id, ", ".join(names)))
	try:
		return safe_eval(expr, dict(FUNCTIONS), dict(sample))
	except ZeroDivisionError:
		return None
	except Exception as e:
		frappe.throw(_("{0}: the formula does not work: {1}").format(label, e))


def _compiled(expr):
	"""Frappe's restricted compile of a formula, once per text (reports run one formula per row)."""
	from frappe.utils.safe_exec import WHITELISTED_SAFE_EVAL_GLOBALS, _compile_code

	# keyed by the formula text only, so one cache serves every site in the process
	if expr not in _CODE:
		_CODE[expr] = _compile_code(expr, filename="<safe_eval>", mode="eval")
	return _CODE[expr], {"__builtins__": {}, **WHITELISTED_SAFE_EVAL_GLOBALS, **FUNCTIONS}


_CODE = {}  # formula text -> compiled code


# Date: 2026-11-28
def formula(key, **values):
	"""The formula's result for these values (the saved formula, else the default). Dividing by
	zero gives None (e.g. In SLA % with nothing closed); a formula that fails falls back to the default.
	Saved formulas were checked on save (check_formula): only field names, numbers and simple maths."""
	default = FORMULAS[key][2]
	try:
		rows = {r.formula_key: r.formula for r in frappe.get_cached_doc("EVision Settings").get("formula_table") or []}
	except Exception:
		rows = {}
	expr = (rows.get(key) or "").strip() or default
	for attempt in (expr, default):
		try:
			code, env = _compiled(attempt)
			return eval(code, env, dict(values))
		except ZeroDivisionError:
			return None
		except Exception:
			if attempt == default:
				raise
			frappe.log_error(title=f"EVision formula {key} failed, default used")
	return None


def sla_pct(in_sla, out_sla, digits=1):
	"""In SLA % through the editable formula, rounded; None when nothing was closed."""
	if not (in_sla or out_sla):
		return None
	value = formula("in_sla_pct", in_sla=in_sla, out_sla=out_sla)
	return None if value is None else round(flt(value), digits)


# ---- map Index (legend) rows (2026-11-28, user: "add option to set index on map") ------------
# (map, key, default label, default colour or None = the row has no colour of its own)
MAP_INDEX = [
	("KMZ Map", "pins", "Pins (click to hide)", None),
	("KMZ Map", "route_node", "Route, coloured by GIS Node", None),
	("KMZ Map", "route_none", "Route with no GIS Node (dashed)", "#c026d3"),
	("KMZ Map", "node_pin", "Node pin (labelled with GIS code)", None),
	("KMZ Map", "shapes", "Shape (area / DSA / cluster boundary)", None),
	("KMZ Map", "open_complaint", "Open complaint", None),
	("KMZ Map", "node_faults", "Node with open complaints", None),
	("KMZ Map", "down", "Down: site with an open complaint", "#dc2626"),
	("KMZ Map", "affected", "Affected: fed through a down site", "#f97316"),
	("NOC Map", "open", "Open complaint", "#d97706"),
	("NOC Map", "overdue", "Open over the SLA hours", "#dc2626"),
	("NOC Map", "closed_sla", "Closed within SLA", "#15803d"),
	("NOC Map", "closed_late", "Closed late", "#be185d"),  # pink (2026-12-19: was grey)
	("NOC Map", "ring", "Pulsing ring: still open", None),
	("NOC Map", "badge", "Badge: how long it has been open", None),
	("NOC Map", "own_route", "Fibre route to the complaint's building", "#2563eb"),
	("NOC Map", "other_route", "Other fibre routes of its node", "#7c3aed"),
	("NOC Map", "building", "Building (KMZ pin)", "#06b6d4"),
	("NOC Map", "own_building", "The complaint's building", "#2563eb"),
	("NOC Map", "encloser", "Encloser / JC", "#eab308"),
	("NOC Map", "hover", "Hover a building or violet route: its routes light up", None),
]


# Date: 2026-11-28
@frappe.whitelist()
def get_map_index(map_name):
	"""Index settings of one map for the page: position, open / folded, and per row key its
	label, colour (None = draw as before) and whether it is shown."""
	try:
		doc = frappe.get_cached_doc("EVision Settings")
	except Exception:
		doc = frappe._dict()
	prefix = "kmz" if map_name == "KMZ Map" else "noc"
	saved = {r.row_key: r for r in doc.get("map_index_rows") or [] if r.map_name == map_name}
	rows = {}
	for m, key, label, colour in MAP_INDEX:
		if m != map_name:
			continue
		r = saved.get(key)
		# "colour" only when changed from the default: otherwise the map keeps its own colour (KMZ Map
		# Settings, or the NOC theme colours that differ in dark mode)
		own = r.colour if r and r.colour and (r.colour or "").lower() != (colour or "").lower() else None
		rows[key] = {"label": _((r.label if r and r.label else label)), "colour": own, "show": cint(r.show) if r else 1}
	return {"position": doc.get(f"{prefix}_index_position") or ("Bottom right" if prefix == "kmz" else "Bottom left"),
		"start": doc.get(f"{prefix}_index_start") or "Open", "rows": rows, "hover": map_hover(map_name)}


# ---- map hover boxes (2026-11-28, user: "settings for what is visible on hover on any map point") ----
# (map, point key, point name, field key, field name, shown by default). The field keys are the
# names the map pages give each point's values (see the hover() calls in noc_dashboard.js,
# team_map.js and kmz_map.js); the defaults give the same hover boxes as before.
_HOVER_POINTS = {
	("NOC Map", "complaint", "Complaint pin"): [
		("name", "Complaint ID", 1), ("site", "Building / Society", 1), ("state", "Status", 0),
		("age", "Open for", 0), ("operator", "Operator", 0), ("linkid", "LINKID", 0),
		("link", "Link as reported", 0), ("type", "Complaint type", 0), ("priority", "Priority", 0),
		("area", "Area", 0), ("team", "Team", 0), ("vendor", "Vendor", 0), ("splicer", "Splicer", 0),
		("rider", "Rider", 0), ("received", "Received on", 0), ("closed", "Closed on", 0),
		("sla", "SLA", 0), ("mttr", "MTTR", 0), ("link_status", "Link status", 0),
		("code", "Complaint code", 0), ("cut", "Unique cut", 0), ("inc", "Incident number", 0),
		("place", "Location", 0), ("source", "Position taken from", 0)],
	# 2026-12-02: the panel beside the NOC map when a complaint is clicked (noc_dashboard.js
	# showComplaint); all shown by default, as before. "node_routes" is the node / fibre routes box.
	("NOC Map", "panel", "Side panel (clicked complaint)"): [
		("operator", "Operator", 1), ("received", "Received", 1), ("age", "Open for", 1), ("closed", "Restored", 1),
		("mttr", "MTTR", 1), ("link_status", "Link status", 1), ("priority", "Priority", 1), ("team", "Team", 1),
		("vendor", "Vendor", 1), ("splicer", "Splicer", 1), ("rider", "Rider", 1), ("area", "Area", 1),
		("site", "Site", 1), ("linkid", "LINKID", 1), ("link", "Link", 1), ("code", "Complaint code", 1),
		("cut", "Unique cut", 1), ("inc", "Airtel INC", 1), ("source", "Map position", 1),
		("node_routes", "Node and fibre routes box", 1)],
	("NOC Map", "route", "Fibre route"): [
		("title", "Route name", 1), ("length", "Length", 1), ("building", "Building", 1), ("name", "Route ID", 0)],
	("NOC Map", "building", "Building pin"): [
		("site_name", "Building", 1), ("site", "Site ID", 1), ("own", "This complaint's building", 1),
		("routes", "Fibre routes", 1)],
	("NOC Map", "encloser", "Encloser / JC pin"): [
		("title", "Pin name", 1), ("kind", "Type", 1), ("name", "Pin ID", 0)],
	("Team Map", "area", "Team area"): [
		("area", "Area", 1), ("team", "Team", 1), ("manager", "Area Manager", 1), ("manager_no", "Manager phone", 0),
		("splicers", "Splicers", 0), ("riders", "Riders", 0), ("places", "Localities", 0), ("links", "Links", 0),
		("open", "Open complaints", 0)],
	("Team Map", "link", "Network Link dot"): [
		("linkid", "LINKID", 1), ("team", "Team", 1), ("area_team", "Area's team", 0)],
	("Team Map", "node", "GIS Node"): [("code", "GIS Node", 1), ("team", "Team", 1)],
	("Team Map", "complaint", "Open complaint"): [
		("title", "Complaint", 1), ("name", "Complaint ID", 1), ("state", "Status", 1), ("team", "Team", 1),
		("area_team", "Area's team", 0)],
	("KMZ Map", "pin", "Pin"): [
		("title", "Pin name", 1), ("type", "Pin type", 0), ("gis", "GIS Node", 0), ("site", "Site", 0)],
	("KMZ Map", "route", "Route line"): [
		("title", "Route name", 0), ("gis", "GIS Node", 0), ("site", "Site", 0)],
	("KMZ Map", "shape", "Shape"): [("title", "Shape name", 1), ("gis", "GIS Node", 0)],
}
MAP_HOVER = [(m, pk, pn, fk, fn, show) for (m, pk, pn), fields in _HOVER_POINTS.items() for fk, fn, show in fields]
# 2026-12-02: the side panel's rows live in their own table (map_panel_rows), apart from the hover
# rows (user: "keep hover and side panel separate"); same row type and the same rules otherwise.
PANEL_POINT = "panel"


def all_hover_rows(doc):
	"""Hover and side-panel rows together (both tables), in table order."""
	return list(doc.get("map_hover_rows") or []) + list(doc.get("map_panel_rows") or [])


def set_hover_rows(doc, rows):
	"""Writes rows (dicts or rows) back, the side panel's to map_panel_rows and the rest to map_hover_rows."""
	keys = ("map_name", "point_key", "field_key", "point", "default_label", "show", "label")
	doc.set("map_hover_rows", [])
	doc.set("map_panel_rows", [])
	for r in rows:
		table = "map_panel_rows" if r.get("point_key") == PANEL_POINT else "map_hover_rows"
		doc.append(table, {k: r.get(k) for k in keys})


# Date: 2026-11-28
def map_hover(map_name):
	"""{point key: [[field key, label], ...]} of one map: the ticked hover details in the order of the
	settings table; a point missing from the saved table uses its defaults."""
	try:
		doc = frappe.get_cached_doc("EVision Settings")
	except Exception:
		doc = frappe._dict()
	known = {(pk, fk) for m, pk, _pn, fk, _fn, _s in MAP_HOVER if m == map_name}
	saved = [r for r in all_hover_rows(doc) if r.map_name == map_name and (r.point_key, r.field_key) in known]
	have = {(r.point_key, r.field_key) for r in saved}
	out = {}
	for r in saved:
		out.setdefault(r.point_key, [])
		if cint(r.show):
			out[r.point_key].append([r.field_key, _(r.label)])
	for m, pk, _pn, fk, fn, show in MAP_HOVER:
		if m == map_name and (pk, fk) not in have and show:
			out.setdefault(pk, []).append([fk, _(fn)])
	return out


# ---- the map's own settings button (2026-11-30, user: "give the map settings on the map too,
# top right") ---------------------------------------------------------------------------------
MAP_NAMES = ("NOC Map", "Team Map", "KMZ Map")


# Date: 2026-11-30
@frappe.whitelist()
def get_map_settings(map_name):
	"""One map's hover rows (in their order) and, for the NOC / KMZ map, its Index rows, corner and
	open / folded start, for the settings dialog on the map. Missing rows are filled in first."""
	if map_name not in MAP_NAMES:
		frappe.throw(_("Unknown map {0}").format(map_name))
	frappe.has_permission("EVision Settings", "read", throw=True)
	doc = frappe.get_single("EVision Settings")
	doc.sync_hover_rows()
	doc.sync_index_rows()
	prefix = "kmz" if map_name == "KMZ Map" else "noc"
	has_index = map_name != "Team Map"
	return {
		"can_edit": bool(frappe.has_permission("EVision Settings", "write")),
		# 2026-12-02: hover and side-panel rows come from their own tables; the dialog shows them apart
		"hover": [{"point_key": r.point_key, "point": _(r.point), "field_key": r.field_key, "label": r.label,
			"default_label": _(r.default_label), "show": cint(r.show)} for r in all_hover_rows(doc) if r.map_name == map_name],
		"has_index": has_index,
		"index": [{"row_key": r.row_key, "label": r.label, "default_label": _(r.default_label), "colour": r.colour or "",
			"default_colour": r.default_colour or "", "show": cint(r.show)} for r in doc.map_index_rows if r.map_name == map_name]
			if has_index else [],
		"position": doc.get(f"{prefix}_index_position") or ("Bottom right" if prefix == "kmz" else "Bottom left"),
		"start": doc.get(f"{prefix}_index_start") or "Open",
	}


# Date: 2026-11-30
@frappe.whitelist(methods=["POST"])
def save_map_settings(map_name, hover=None, index=None, position=None, start=None):
	"""Saves the dialog: hover rows of this map in the given order (Show, label), Index rows (Show,
	label, colour) and the Index corner / start. Other maps' rows are left as they are."""
	if map_name not in MAP_NAMES:
		frappe.throw(_("Unknown map {0}").format(map_name))
	frappe.has_permission("EVision Settings", "write", throw=True)
	hover, index = frappe.parse_json(hover or "[]"), frappe.parse_json(index or "[]")
	doc = frappe.get_single("EVision Settings")
	doc.sync_hover_rows()
	doc.sync_index_rows()

	mine = {(r.point_key, r.field_key): r for r in all_hover_rows(doc) if r.map_name == map_name}
	ordered = []
	for h in hover:
		r = mine.pop((h.get("point_key"), h.get("field_key")), None)
		if r:
			r.show, r.label = cint(h.get("show")), (h.get("label") or "").strip() or r.default_label
			ordered.append(r)
	ordered += list(mine.values())  # rows the dialog did not send keep their place at the end
	# 2026-12-02: written back to two tables (hover / side panel)
	set_hover_rows(doc, [r for r in all_hover_rows(doc) if r.map_name != map_name] + ordered)

	if map_name != "Team Map":
		given = {i.get("row_key"): i for i in index}
		for r in doc.map_index_rows:
			i = given.get(r.row_key) if r.map_name == map_name else None
			if i:
				r.show, r.label = cint(i.get("show")), (i.get("label") or "").strip() or r.default_label
				r.colour = (i.get("colour") or "").strip() or None
		prefix = "kmz" if map_name == "KMZ Map" else "noc"
		if position in ("Bottom right", "Bottom left", "Top right", "Top left", "Hidden"):
			doc.set(f"{prefix}_index_position", position)
		if start in ("Open", "Folded"):
			doc.set(f"{prefix}_index_start", start)
	doc.save()
	return True


class EVisionSettings(Document):
	# Date: 2026-11-28
	def sync_index_rows(self):
		"""One Index row per map line (added when missing, unknown ones dropped), in MAP_INDEX order;
		an empty label goes back to the default."""
		keys = {(m, k) for m, k, _l, _c in MAP_INDEX}
		have = {(r.map_name, r.row_key): r for r in self.get("map_index_rows") or [] if (r.map_name, r.row_key) in keys}
		rows = []
		for m, key, label, colour in MAP_INDEX:
			r = have.get((m, key))
			if not r:
				r = frappe._dict(map_name=m, row_key=key, show=1, label=label, colour=colour)
			r.default_label, r.default_colour = label, colour or ""
			r.label = (r.label or "").strip() or label
			rows.append(r)
		self.set("map_index_rows", [])
		for r in rows:
			self.append("map_index_rows", {k: r.get(k) for k in ("map_name", "row_key", "show", "label", "colour",
				"default_label", "default_colour")})

	# Date: 2026-11-28
	def sync_hover_rows(self):
		"""One hover row per map point detail (MAP_HOVER). Saved rows keep the user's order, Show and
		label; missing ones are added after the last row of their point; an empty label goes back
		to the default."""
		info = {(m, pk, fk): (pn, fn, show) for m, pk, pn, fk, fn, show in MAP_HOVER}
		# 2026-12-02: rows of both tables; side-panel rows end up in map_panel_rows (set_hover_rows)
		rows = [r for r in all_hover_rows(self) if (r.map_name, r.point_key, r.field_key) in info]
		have = {(r.map_name, r.point_key, r.field_key) for r in rows}
		for m, pk, pn, fk, fn, show in MAP_HOVER:
			if (m, pk, fk) in have:
				continue
			new = frappe._dict(map_name=m, point_key=pk, field_key=fk, show=show, label=fn)
			last = max((i for i, r in enumerate(rows) if (r.map_name, r.point_key) == (m, pk)), default=len(rows) - 1)
			rows.insert(last + 1, new)
		out = []
		for r in rows:
			pn, fn, _show = info[(r.map_name, r.point_key, r.field_key)]
			out.append({"map_name": r.map_name, "point_key": r.point_key, "field_key": r.field_key,
				"point": pn, "default_label": fn, "show": cint(r.show), "label": (r.label or "").strip() or fn})
		set_hover_rows(self, out)

	# Date: 2026-11-28
	def sync_formulas(self):
		"""One row per formula (added when missing), with its allowed names and default; an empty
		formula goes back to the default; each formula is checked on sample values."""
		# rows that are not one of FORMULAS (e.g. added by hand) are dropped
		self.set("formula_table", [r for r in self.get("formula_table") or [] if r.formula_key in FORMULAS])
		have = {r.formula_key: r for r in self.formula_table}
		for key, (label, names, default, _sample) in FORMULAS.items():
			row = have.get(key) or self.append("formula_table", {"formula_key": key})
			row.label, row.fields, row.default_formula = label, ", ".join(names), default
			row.formula = (row.formula or "").strip() or default
			check_formula(key, row.formula)

	# Date: 2026-11-27
	def validate(self):
		self.sync_formulas()
		self.sync_index_rows()
		self.sync_hover_rows()
		# 2026-11-28: the two call times are 12-hour IST labels; an old plain hour becomes its label
		for f in HOUR_FIELDS:
			if self.get(f) not in (None, ""):
				self.set(f, to_label(to_hour(self.get(f))))
		day, night = to_hour(self.day_start_hour or "8:00 AM"), to_hour(self.night_start_hour or "8:00 PM")
		if day >= night:
			frappe.throw(_("Day calls must start before night calls."))
		full = flt(self.office_full_day_hours or 9)
		if not 1 <= full <= 16:
			frappe.throw(_("Office full day must be between 1 and 16 hours."))
		if cint(self.office_grace_minutes) >= full * 60 / 2:
			frappe.throw(_("Grace must be less than half the full day."))
		# 2026-12-11: check-out reminder hours (0 / empty = off)
		if not 0 <= flt(self.checkout_reminder_hours) <= 24:
			frappe.throw(_("Remind to check out after (hours) must be between 0 and 24."))

	def on_update(self):
		self.apply_office_shift()

	def apply_office_shift(self):
		"""The office Shift Type's thresholds follow these settings: Present from full day less grace,
		Absent under half the full day (HRMS marks attendance with them)."""
		from emp_tracking.app_attendance import OFFICE_SHIFT

		if not frappe.db.exists("Shift Type", OFFICE_SHIFT):
			return
		full = flt(self.office_full_day_hours or DEFAULTS["office_full_day_hours"])
		grace = cint(self.office_grace_minutes if self.office_grace_minutes is not None else DEFAULTS["office_grace_minutes"])
		shift = frappe.get_doc("Shift Type", OFFICE_SHIFT)
		# 2026-11-28: through the editable formulas (this doc's own rows, as the cache may be old)
		rows = {r.formula_key: r.formula for r in self.formula_table}
		from frappe.utils.safe_exec import safe_eval

		values = {"full_day_hours": full, "grace_minutes": grace}
		present = flt(safe_eval(rows.get("present_from_hours") or FORMULAS["present_from_hours"][2], dict(FUNCTIONS), dict(values)))
		absent = flt(safe_eval(rows.get("absent_under_hours") or FORMULAS["absent_under_hours"][2], dict(FUNCTIONS), dict(values)))
		if not 0 < absent <= present <= 24:
			frappe.throw(_("Office: Absent-under ({0} h) must be above 0 and not more than Present-from ({1} h).").format(
				round(absent, 2), round(present, 2)))
		shift.working_hours_threshold_for_half_day = round(present, 2)
		shift.working_hours_threshold_for_absent = round(absent, 2)
		shift.save(ignore_permissions=True)
