# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): Areas whose Area Code was made up from the name ("NOC-YEWALEWADI", from
# the NOC import, the complaint form or the GIS Node form) get their own Series No (ARE-00175 ...) as
# Area Code (user: "have series in area code"; chose to replace only these, pincodes stay).
# An Area without a Series No yet gets the next one first. Written straight to the database, so the
# Areas' "modified" stays as it was; nothing links to Area Code, it is only shown.

import frappe

from emp_tracking.emp_tracking.doctype.area.area import MADE_UP_CODE_PREFIX
from emp_tracking.master_series import next_series_no


# Date: 2026-12-19
def execute():
	frappe.reload_doc("emp_tracking", "doctype", "area")
	rows = frappe.get_all("Area", filters={"area_code": ["like", MADE_UP_CODE_PREFIX + "%"]},
						  fields=["name", "series_no"])
	for row in rows:
		series = row.series_no or next_series_no("Area")
		frappe.db.set_value("Area", row.name, {"series_no": series, "area_code": series}, update_modified=False)
