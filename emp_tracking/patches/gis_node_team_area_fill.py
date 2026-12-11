# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: give a Team Area (and its Area Manager) to the GIS Nodes still without one. Created 2026-12-10.
#
# User: "assign team area to the 235 nodes". patches/evision_team_areas.py (2026-11-27) placed nodes
# by their own pin, their Network Links and the master data team; these were left over. Each node
# here is placed by the first signal it has (position first, as on the ground):
#   1. its KMZ Points (any pin with this GIS) inside a team boundary (most of them);
#   2. else its FTTH Work Orders' End positions inside a team boundary;
#   3. else its locality (GIS Node "Area") whose Area record has a Team Area;
#   4. else the team boundary nearest to its points, if within NEAREST_KM.
# Nodes with none of these stay without a Team Area (printed). The node gets that team area's
# Area Manager and number; then open work orders follow their node (wo_area_manager_from_node).
# plan() is the dry run; execute() applies it. Safe to run again (only empty Team Areas are filled).
# ---------------------------------------------------------------------------------------------

import math
from collections import Counter

import frappe

from emp_tracking.emp_tracking.doctype.area.area import point_in_ring, team_area_boundaries

NEAREST_KM = 5


def _num(v):
	try:
		v = float(v)
	except (TypeError, ValueError):
		return None
	return v or None


def _km_to_ring(lat, lon, ring):
	"""Shortest distance (km) from a point to a boundary's edges (flat approximation, fine at city size)."""
	kx, ky = 111.32 * math.cos(math.radians(lat)), 110.57
	best = None
	for (alat, alon), (blat, blon) in zip(ring, ring[1:] + ring[:1]):
		ax, ay = (alon - lon) * kx, (alat - lat) * ky
		bx, by = (blon - lon) * kx, (blat - lat) * ky
		dx, dy = bx - ax, by - ay
		t = 0 if not (dx or dy) else max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))
		d = math.hypot(ax + t * dx, ay + t * dy)
		best = d if best is None else min(best, d)
	return best


def plan():
	"""{node: (team area, reason)} for the nodes without a Team Area, and the list left unplaced."""
	rings = team_area_boundaries()

	def inside(lat, lon):
		return next((name for name, ring in rings if point_in_ring(lat, lon, ring)), None)

	by_id = dict(frappe.db.sql("select name, team_area from tabArea where coalesce(team_area, '') != ''"))
	by_name = {(k or "").lower(): v for k, v in frappe.db.sql(
		"select area_name, team_area from tabArea where coalesce(team_area, '') != ''")}
	result, left = {}, []
	for node in frappe.get_all("GIS Node", filters={"team_area": ["is", "not set"]}, fields=["name", "area"]):
		pins = [(_num(p.latitude), _num(p.longitude)) for p in frappe.db.sql(
			"select latitude, longitude from `tabKMZ Point` where gis = %s", node.name, as_dict=True)]
		wos = [(_num(p.latitude), _num(p.longitude)) for p in frappe.db.sql(
			"select latitude, longitude from `tabFTTH Work Order` where gis = %s", node.name, as_dict=True)]
		pins = [p for p in pins if p[0] and p[1]]
		wos = [p for p in wos if p[0] and p[1]]
		found = None
		for points, reason in ((pins, "KMZ pins"), (wos, "work order positions")):
			votes = Counter(a for a in (inside(*p) for p in points) if a)
			if votes:
				found = (votes.most_common(1)[0][0], reason)
				break
		if not found and node.area:
			team = by_id.get(node.area) or by_name.get(node.area.strip().lower())
			if team:
				found = (team, f"locality {node.area}")
		if not found and (pins or wos):
			lat = sum(p[0] for p in pins + wos) / len(pins + wos)
			lon = sum(p[1] for p in pins + wos) / len(pins + wos)
			near = min(((_km_to_ring(lat, lon, ring), name) for name, ring in rings), default=(None, None))
			if near[0] is not None and near[0] <= NEAREST_KM:
				found = (near[1], f"nearest boundary {near[0]:.1f} km")
		if found:
			result[node.name] = found
		else:
			left.append((node.name, node.area))
	return result, left


def execute():
	result, left = plan()
	managers = {name: frappe.db.get_value("Area", name, "field_manager")
		for name in {team for team, _ in result.values()}}
	phones = {m: frappe.db.get_value("Field Staff", m, "contact_no") for m in managers.values() if m}
	for node, (team, _reason) in result.items():
		manager = managers.get(team)
		frappe.db.set_value("GIS Node", node, {"team_area": team, "area_manager": manager,
			"area_manager_no": phones.get(manager)}, update_modified=False)
	# open work orders of these nodes follow their node's Area Manager
	from emp_tracking.patches.wo_area_manager_from_node import execute as refresh_work_orders
	refresh_work_orders()
	print(f"GIS Node team areas: {len(result)} placed {dict(Counter(r.split(' ')[0] for _, r in result.values()))}; "
		f"{len(left)} left without: {', '.join(n for n, _ in left)}")
