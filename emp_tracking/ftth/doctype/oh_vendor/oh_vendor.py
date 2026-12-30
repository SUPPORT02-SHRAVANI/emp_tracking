# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# OH Vendor: the OverHead (FTTH) vendors named on work orders (FTTH Work Order "Vendor", FTTH Link).
# Change log
#   2026-10-24  Created as "IBD Team" (ftth/doctype/ibd_team).
#   2026-12-19  Renamed to "OH Vendor" (user: "rename IBD Team master to Vendor too"; chose "OH Vendor"
#               so it is not confused with the NOC "Vendors" list, Maintenance Vendor). The records,
#               their names and every link were kept (patch ftth/patches/rename_ibd_team).
#   2026-12-30  Team Area: the area (Area 1-6) the vendor works. Work orders' Team (Vendor) is the OH Vendor
#               mapped to the GIS Node's Team Area (user: "here vendor ke naam not fiber team"; chose OH Vendor).
#               on_update / after_delete re-fill saved work orders (ftth_work_order.refresh_vendor_team); this
#               was on Fiber Team until today.

from frappe.model.document import Document


class OHVendor(Document):
	# Date: 2026-12-30
	def on_update(self):
		"""Work orders of the old and the new Team Area show the right Team (Vendor) when the vendor's area or
		Active flag changes (an inactive vendor is not mapped)."""
		before = self.get_doc_before_save()
		if not before or before.team_area != self.team_area or before.is_active != self.is_active:
			self._refresh_work_orders({self.team_area, before.team_area if before else None})

	# Date: 2026-12-30
	def after_delete(self):
		self._refresh_work_orders({self.team_area})

	def _refresh_work_orders(self, team_areas):
		from emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order import refresh_vendor_team

		refresh_vendor_team({a for a in team_areas if a})
