# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# OH Vendor: the OverHead (FTTH) vendors named on work orders (FTTH Work Order "Vendor", FTTH Link).
# Change log
#   2026-10-24  Created as "IBD Team" (ftth/doctype/ibd_team).
#   2026-12-19  Renamed to "OH Vendor" (user: "rename IBD Team master to Vendor too"; chose "OH Vendor"
#               so it is not confused with the NOC "Vendors" list, Maintenance Vendor). The records,
#               their names and every link were kept (patch ftth/patches/rename_ibd_team).

from frappe.model.document import Document


class OHVendor(Document):
	pass
