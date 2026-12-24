// Copyright (c) 2026, Softworld and contributors
// For license information, please see license.txt
//
// FTTH Work Status form (master of the work order's "Work Status / Issue"), created 2026-12-23.
// The values the status rules use (Completed, WIP, Yet to Start, Cancelled) cannot be disabled or put
// on hold (checked on save in ftth_work_status.py); here those two ticks are simply locked for them.

const FTTH_SYSTEM_STATUSES = ["Completed", "WIP", "Yet to Start", "Cancelled"];

frappe.ui.form.on("FTTH Work Status", {
	refresh(frm) {
		const system = !frm.is_new() && FTTH_SYSTEM_STATUSES.includes(frm.doc.name);
		frm.set_df_property("enabled", "read_only", system ? 1 : 0);
		frm.set_df_property("on_hold", "read_only", system ? 1 : 0);
		if (system) {
			frm.set_intro(__("Used by the work order status rules: it stays enabled and does not put work on hold."), "blue");
		}
	},
});
