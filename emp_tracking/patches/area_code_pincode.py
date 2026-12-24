# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): every Area's Area Code becomes its Series No (user: "make all series,
# move pincode to new field").
#   - A 6-digit code (pincode, e.g. 411028) moves to the new Pincode field when that is empty.
#   - Any other old code that is not the Series No (e.g. "A-swspl-001" on newsite.local) is kept as a
#     comment on the Area ("Old Area Code: ..."), so nothing is lost.
#   - An Area without a Series No gets the next one first.
# Written straight to the database, so the Areas' "modified" stays as it was.

import frappe

from emp_tracking.emp_tracking.doctype.area.area import PINCODE_RE
from emp_tracking.master_series import next_series_no


# Date: 2026-12-19
def execute():
	frappe.reload_doc("emp_tracking", "doctype", "area")
	for row in frappe.get_all("Area", fields=["name", "series_no", "area_code", "pincode"]):
		series = row.series_no or next_series_no("Area")
		code = (row.area_code or "").strip()
		values = {"series_no": series, "area_code": series}
		if code and code != series:
			if PINCODE_RE.fullmatch(code) and not row.pincode:
				values["pincode"] = code
			elif not PINCODE_RE.fullmatch(code):
				frappe.get_doc({"doctype": "Comment", "comment_type": "Comment", "reference_doctype": "Area",
					"reference_name": row.name, "content": f"Old Area Code: {code} (Area Code is the Series No since 2026-12-19)"}
				).insert(ignore_permissions=True)
		frappe.db.set_value("Area", row.name, values, update_modified=False)
