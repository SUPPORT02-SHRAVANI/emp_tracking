// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt
// NOC Pending Summary: filters (created 2026-11-26). Defaults follow the NOC workbook's scope:
// own teams only, own fibre faults only. "Team wise" = the workbook's TEAM WISE PENDING SUMMARY tab,
// shown as a tree (day totals, teams under each day, collapsed at first).
// 2026-11-26: shared scope filters and cell colours from evision.js (noc_scope_filters / noc_formatter).
// 2026-11-30: "Range" quick pick (Today ... This year, All time; sets From / To) and "Show per"
// Day / Week / Month / Year / All (user: "filters month, year, day, week and all; better view").

// Date: 2026-11-30
// From / To for a "Range" choice; "All time" starts at the first complaint on the site
async function nps_range(range) {
	const dt = frappe.datetime, today = dt.get_today();
	const monday = dt.add_days(today, -((moment(today).isoWeekday() + 6) % 7));
	const ranges = {
		"Today": [today, today],
		"Yesterday": [dt.add_days(today, -1), dt.add_days(today, -1)],
		"This week": [monday, today],
		"This month": [dt.month_start(), today],
		"Last month": [dt.add_months(dt.month_start(), -1), dt.add_days(dt.month_start(), -1)],
		"Last 3 months": [dt.add_months(dt.month_start(), -2), today],
		"This year": [moment(today).startOf("year").format("YYYY-MM-DD"), today],
	};
	if (range === "All time") {
		const first = await frappe.db.get_list("Complaint Information", { fields: ["complaint_date_and_time"],
			filters: [["complaint_date_and_time", "is", "set"]], order_by: "complaint_date_and_time asc", limit: 1 });
		return [first.length ? String(first[0].complaint_date_and_time).slice(0, 10) : today, today];
	}
	return ranges[range];
}

frappe.query_reports["NOC Pending Summary"] = {
	filters: [
		{
			fieldname: "range", label: __("Range"), fieldtype: "Select", default: "This month",
			options: [
				{ value: "Custom", label: __("Custom dates") }, { value: "Today", label: __("Today") },
				{ value: "Yesterday", label: __("Yesterday") }, { value: "This week", label: __("This week") },
				{ value: "This month", label: __("This month") }, { value: "Last month", label: __("Last month") },
				{ value: "Last 3 months", label: __("Last 3 months") }, { value: "This year", label: __("This year") },
				{ value: "All time", label: __("All time") },
			],
			on_change: async () => {
				const r = await nps_range(frappe.query_report.get_filter_value("range"));
				if (!r) return;
				// both dates together, so the report runs once
				frappe.query_report.set_filter_value({ from_date: r[0], to_date: r[1] });
			},
		},
		{ fieldname: "from_date", label: __("From"), fieldtype: "Date", default: frappe.datetime.month_start(), reqd: 1 },
		{ fieldname: "to_date", label: __("To"), fieldtype: "Date", default: frappe.datetime.get_today(), reqd: 1 },
		{
			fieldname: "period", label: __("Show per"), fieldtype: "Select", default: "Day",
			options: [
				{ value: "Day", label: __("Day") }, { value: "Week", label: __("Week") }, { value: "Month", label: __("Month") },
				{ value: "Year", label: __("Year") }, { value: "Whole range", label: __("All (one row)") },
			],
		},
		{ fieldname: "team", label: __("Team"), fieldtype: "Link", options: "Maintenance Team" },
		{ fieldname: "team_wise", label: __("Team wise"), fieldtype: "Check", default: 0 },
	].concat(evision.noc_scope_filters()),
	formatter: evision.noc_formatter,
	initial_depth: 0,
	// 2026-11-26: full screen button, full-height table, light band behind every other month
	onload: (report) => evision.noc_report_onload(report),
	after_datatable_render: (dt) => evision.noc_report_after_render(dt),
};
