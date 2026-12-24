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
//   2026-12-19  Not for Project Head (user: "In project head, remove billing dashboard"), even when
//               another role (e.g. FTTH Manager) opens the page: a notice and the Sites Dashboard
//               instead. Server rule: dashboards.billing_denied(); System Managers keep it.
//   2026-12-19  "IBD Team / Vendor" filter and grouping labelled "Vendor" (user's request).
//   2026-12-19  Vendor filter picks from "OH Vendor" (the IBD Team master was renamed).
//   2026-12-19  Accounts only (user: "make billing dashboard accounts only too"): System Manager,
//               Accounts User, Accounts Manager (OH_BILLING_ROLES); page roles narrowed to the same.
// ---------------------------------------------------------------------------------------------

// Date: 2026-12-19
// Only Accounts get the Billing Dashboard (user: "make billing dashboard accounts only too"; was: not
// Project Head). Anyone else: on_page_load (once per session) draws nothing; on_page_show (every visit,
// the first one too) gives the notice and opens the Sites Dashboard instead.
// Same roles as dashboards.BILLING_ROLES and the page's own roles.
const OH_BILLING_ROLES = ["System Manager", "Accounts User", "Accounts Manager"];
function oh_billing_denied() {
	return !OH_BILLING_ROLES.some((role) => frappe.user.has_role(role));
}

frappe.pages["oh-billing-dashboard"].on_page_show = function () {
	if (!oh_billing_denied()) return;
	frappe.msgprint(__("The Billing Dashboard is for Accounts only."));
	frappe.set_route("oh-sites-dashboard");
};

frappe.pages["oh-billing-dashboard"].on_page_load = function (wrapper) {
	if (oh_billing_denied()) return;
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

			{ fieldname: "ibd_team", label: __("Vendor"), fieldtype: "Link", options: "OH Vendor" },
			{ fieldname: "billing_year", label: __("Billing Year"), fieldtype: "Data" },
		],
		group_options: [
			["gis", __("GIS")],
			["ibd_team", __("Vendor")],
			["billing_year", __("Billing Year")],
			["area_manager_user", __("Area Manager")],
			["area", __("Area")],
		],
		default_group: "gis",
	});
};
