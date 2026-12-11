# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-02: redraw the stored Route Map of every work order with logic.route_map_geojson,
# which now adds the planned route (B end -> A end line). Also brings in the B End pins filled by
# the fill_b_end_lat_long patch (maps are otherwise only redrawn on save). Rows are written
# directly, so 'modified' and the notifications are not touched.

import frappe

from emp_tracking.ftth.logic import line_from_geojson, route_map_geojson

FIELDS = ["name", "latitude", "longitude", "b_end_latitude", "b_end_longitude", "end_location", "final_b_end",
		  "b_end", "new_b_end", "kmz_route", "route_map"]


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	routes = {}
	changed = 0
	for d in frappe.get_all("FTTH Work Order", fields=FIELDS, limit_page_length=0):
		d.final_b_end = d.final_b_end or d.new_b_end or d.b_end
		coords = None
		if d.kmz_route:
			if d.kmz_route not in routes:
				routes[d.kmz_route] = line_from_geojson(frappe.db.get_value("KMZ Route", d.kmz_route, "location"))
			coords = routes[d.kmz_route]
		new_map = route_map_geojson(d, coords, d.kmz_route)
		if new_map != d.route_map:
			frappe.db.set_value("FTTH Work Order", d.name, "route_map", new_map, update_modified=False)
			changed += 1
	print(f"Route Map redrawn on {changed} work orders")
