# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Patch: each locality Area gets its Team Area's Area Manager. Created 2026-12-10.
#
# User: "remove area 1 to 6 and merge area manager according to other areas". Area 1-6 stay (as
# team areas, hidden from the Area list); their Area Manager (Field Staff, number, login) is copied
# to every locality whose Team Area they are. Localities with no Team Area are left as they are.
# Safe to run again. From now on Area.validate / on_update keep them in step.
# ---------------------------------------------------------------------------------------------

import frappe

from emp_tracking.emp_tracking.doctype.area.area import push_manager_to_localities


def execute():
	done = {t: push_manager_to_localities(t) for t in frappe.get_all("Area", filters={"is_team_area": 1}, pluck="name")}
	print(f"Area managers from team areas: {done}")
