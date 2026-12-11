# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Change log
#   2026-12-02  Search fields point_name, gis, latitude, longitude (kmz_point.json): pin dropdowns
#               (End / B End KMZ Pin) show the pin's GIS and Lat, Long under its name.

from frappe.model.document import Document

from emp_tracking.ftth.logic import norm


class KMZPoint(Document):
	def validate(self):
		if not self.dedupe_key:
			self.dedupe_key = f"{norm(self.point_name)}|{self.latitude or 0:.5f}|{self.longitude or 0:.5f}"[:255]
