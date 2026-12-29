# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Report Maker Template: a report saved from the NOC / OH Report Maker page. Created 2026-12-28.
# No logic here: emp_tracking/report_maker.py reads and writes it (owner only, shared ones usable by
# everyone who may read their source).

from frappe.model.document import Document


class ReportMakerTemplate(Document):
	pass
