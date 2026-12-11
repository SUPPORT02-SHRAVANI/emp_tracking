// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt
// Area list (created 2026-11-28, user: "clicking Areas opens the tree view"): the menu opens this
// list again (+ Add, filters); "Team view" opens the tree of Area 1-6 with their localities.
// 2026-12-10: Area 1-6 hidden from this list (user: "remove area 1 to 6"); filter "RKBG Team Area"
// = No is set on opening and can be removed. They stay as team areas (Team view, GIS Nodes, links),
// and each locality shows its team area's Area Manager.

frappe.listview_settings["Area"] = {
	add_fields: ["is_team_area", "team_area"],
	onload(listview) {
		listview.page.add_inner_button(__("Team view"), () => frappe.set_route("Tree", "Area"));
		if (!listview.filter_area.exists("is_team_area")) {
			listview.filter_area.add([["Area", "is_team_area", "=", 0]]);
		}
	},
};
