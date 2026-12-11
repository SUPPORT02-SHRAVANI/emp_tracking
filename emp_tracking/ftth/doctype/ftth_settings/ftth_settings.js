// Copyright (c) 2026, Softworld and contributors
// For license information, please see license.txt
//
// FTTH Settings form (created 2026-12-10): shown as "OH Settings" (user: "move ftth settings into OH
// project and name as OH settings"). Only the title on screen changes; the doctype keeps its name,
// which the code, patches and imports use.

frappe.ui.form.on("FTTH Settings", {
	refresh(frm) {
		frm.page.set_title(__("OH Settings"));
	},
});
