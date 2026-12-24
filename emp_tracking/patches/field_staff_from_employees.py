# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# One-time patch (2026-12-19): every Employee whose Designation is Splicer / Assistant to the Splicer
# gets its linked Field Staff (field_staff_sync.sync_all), so the work order's Splicer / Assistant
# Splicer drop-downs, which now list only those (user: "it should take employee only whose designation
# is splicer"), are complete from the start. Later changes follow on each Employee save (hooks.py).

from emp_tracking.field_staff_sync import sync_all


# Date: 2026-12-19
def execute():
	sync_all()
