// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt
//
// Team Area form (created 2026-12-19, user: "make Area 1 to 6 different master"): Area 1-6 with
// their Area Manager. The "Areas" section lists the localities (Area) of this team area, with
// "Add row" for localities in no team area yet; drawn by the shared evision.render_team_areas
// (public/js/evision.js), as on the Maintenance Team and Fiber Team forms.
// Change log
//   2026-12-19  Created.

frappe.ui.form.on("Team Area", {
	refresh(frm) {
		if (frm.is_new()) return;
		evision.render_team_areas(frm, "name", "localities_html");
	},
});
