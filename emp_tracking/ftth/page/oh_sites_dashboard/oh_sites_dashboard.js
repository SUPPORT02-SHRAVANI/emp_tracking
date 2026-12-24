// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Sites Dashboard (Desk page /app/oh-sites-dashboard, OverHead Project > FTTH). Created 2026-12-10.
//
// User's request (2026-12-10): "dashboard for sites: new, pending etc." in the OverHead Project.
//
// How this file works
//   Only the page's filters and table groupings are set here. The board itself (tiles, charts,
//   table, Export to Excel) is drawn by oh.board() in public/js/oh_tools.js with the figures from
//   emp_tracking.ftth.dashboards.sites_board. Every number opens the matching work orders.
//
// Change log
//   2026-12-10  Created.
//   2026-12-19  "IBD Team / Vendor" filter and grouping labelled "Vendor" (user's request).
//   2026-12-19  Vendor filter picks from "OH Vendor" (the IBD Team master was renamed).
// ---------------------------------------------------------------------------------------------

frappe.pages["oh-sites-dashboard"].on_page_load = function (wrapper) {
	oh.board(wrapper, {
		title: __("Sites Dashboard"),
		board: "sites",
		method: "emp_tracking.ftth.dashboards.sites_board",
		filters: [
			{ fieldname: "from_date", label: __("WO Received From"), fieldtype: "Date" },
			{ fieldname: "to_date", label: __("WO Received To"), fieldtype: "Date" },
			{ fieldname: "gis", label: __("GIS"), fieldtype: "Link", options: "GIS Node" },
			{ fieldname: "area", label: __("Area"), fieldtype: "Data" },
			{ fieldname: "ibd_team", label: __("Vendor"), fieldtype: "Link", options: "OH Vendor" },
			{ fieldname: "area_manager_user", label: __("Area Manager"), fieldtype: "Link", options: "User" },
		],
		group_options: [
			["gis", __("GIS")],
			["area", __("Area")],
			["ibd_team", __("Vendor")],
			["area_manager_user", __("Area Manager")],
		],
		default_group: "gis",
	});
};
