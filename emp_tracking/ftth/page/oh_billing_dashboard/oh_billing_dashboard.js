// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Billing Dashboard (Desk page /app/oh-billing-dashboard, OverHead Project > FTTH). Created 2026-12-10.
//
// User's request (2026-12-10): "a separate dashboard for billing" in the OverHead Project.
//
// How this file works
//   Only the page's filters and table groupings are set here. The board itself (tiles, charts,
//   table, Export to Excel) is drawn by oh.board() in public/js/oh_tools.js with the figures from
//   emp_tracking.ftth.dashboards.billing_board: sites past RFS, AT / HOTO / billing pending,
//   invoiced, received, outstanding and overdue amounts. "Date on" picks which date From / To use.
//
// Change log
//   2026-12-10  Created.
// ---------------------------------------------------------------------------------------------

frappe.pages["oh-billing-dashboard"].on_page_load = function (wrapper) {
	oh.board(wrapper, {
		title: __("Billing Dashboard"),
		board: "billing",
		method: "emp_tracking.ftth.dashboards.billing_board",
		filters: [
			{
				fieldname: "date_field", label: __("Date on"), fieldtype: "Select", default: "rfs_date",
				options: [
					{ value: "rfs_date", label: __("RFS Date") },
					{ value: "invoice_date", label: __("Invoice Date") },
					{ value: "hoto_date", label: __("HOTO Date") },
					{ value: "po_date", label: __("PO Date") },
					{ value: "wo_received_date", label: __("WO Received Date") },
				],
			},
			{ fieldname: "from_date", label: __("From"), fieldtype: "Date" },
			{ fieldname: "to_date", label: __("To"), fieldtype: "Date" },
			{ fieldname: "gis", label: __("GIS"), fieldtype: "Link", options: "GIS Node" },
			{ fieldname: "ibd_team", label: __("IBD Team / Vendor"), fieldtype: "Link", options: "IBD Team" },
			{ fieldname: "billing_year", label: __("Billing Year"), fieldtype: "Data" },
		],
		group_options: [
			["gis", __("GIS")],
			["ibd_team", __("IBD Team / Vendor")],
			["billing_year", __("Billing Year")],
			["area_manager_user", __("Area Manager")],
			["area", __("Area")],
		],
		default_group: "gis",
	});
};
