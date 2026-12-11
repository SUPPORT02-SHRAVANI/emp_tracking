# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Created 2026-12-02: work orders saved before the B End lookup existed have a B End but no
# B End Lat, Long (user's screenshot: "Vitthal Seva Sadan-Plan ODF" with 0 / 0). Fill them once,
# with the same lookup a save now does (ftth_work_order.b_end_location: KMZ pin / encloser pin,
# FTTH Master Data, other work orders; ODF words ignored). A pin already chosen gives its own
# coordinates. Only empty values are filled; rows are written directly, so 'modified', the stage
# notifications and the rest of the work order are not touched.

import frappe

from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import b_end_location
from emp_tracking.ftth.logic import parse_lat_long


def execute():
	frappe.reload_doc("ftth", "doctype", "ftth_work_order")
	rows = frappe.db.sql("""
		select name, gis, b_end_point, coalesce(nullif(new_b_end, ''), b_end) as b_end
		from `tabFTTH Work Order`
		where (b_end_lat_long is null or b_end_lat_long = '')
			and (coalesce(nullif(new_b_end, ''), b_end) != '' or ifnull(b_end_point, '') != '')""", as_dict=True)
	filled = 0
	for r in rows:
		values = {}
		if r.b_end_point:
			ll = frappe.db.get_value("KMZ Point", r.b_end_point, ["latitude", "longitude"])
			if ll and ll[0] and ll[1]:
				values["b_end_lat_long"] = f"{ll[0]:.7f}, {ll[1]:.7f}"
		if not values and r.b_end:
			found = b_end_location(r.b_end, r.gis, r.name)
			if found:
				values["b_end_lat_long"] = found["lat_long"]
				if found.get("point") and not r.b_end_point:
					values["b_end_point"] = found["point"]
		if not values:
			continue
		values["b_end_latitude"], values["b_end_longitude"] = parse_lat_long(values["b_end_lat_long"])
		frappe.db.set_value("FTTH Work Order", r.name, values, update_modified=False)
		filled += 1
	print(f"B End Lat, Long filled on {filled} of {len(rows)} work orders")
