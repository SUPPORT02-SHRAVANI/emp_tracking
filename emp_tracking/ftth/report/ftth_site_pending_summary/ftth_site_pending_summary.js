// Copyright (c) 2026, Softworld and contributors
// For license information, please see license.txt
//
// FTTH Site Pending Summary (created 2026-12-02): open sites per process step and aging band.
// "Show sites" lists the sites (oldest first), optionally for one "Pending At" bucket.
// 2026-12-19: Vendor filter (was "IBD Team") picks from the renamed "OH Vendor" master.

frappe.query_reports["FTTH Site Pending Summary"] = {
	filters: [
		{ fieldname: "from_date", label: __("WO Received From"), fieldtype: "Date" },
		{ fieldname: "to_date", label: __("WO Received To"), fieldtype: "Date" },
		{ fieldname: "gis", label: __("GIS"), fieldtype: "Link", options: "GIS Node" },
		{ fieldname: "area", label: __("Area"), fieldtype: "Data" },
		{ fieldname: "ibd_team", label: __("Vendor"), fieldtype: "Link", options: "OH Vendor" },
		{ fieldname: "segment", label: __("Segment"), fieldtype: "Select", options: "\nB2C\nB2B" },
		{ fieldname: "show_sites", label: __("Show sites"), fieldtype: "Check" },
		{
			fieldname: "bucket",
			label: __("Pending At"),
			fieldtype: "Select",
			depends_on: "show_sites",
			// Same names and order as logic.BUCKETS
			options: [
				"",
				"YTS - Yet to Start",
				"ROW Application Pending",
				"WIP - Work in Progress",
				"Survey Pending",
				"On Hold - Other Issue",
				"KMZ Pending",
				"AT / HOTO & Billing Pending",
			].join("\n"),
		},
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (!data) return value;
		if (data.bold) value = `<b>${value}</b>`;
		// Sites older than 180 days stand out (the old 180-day target)
		const old_band = ["band_181_365", "band_365_plus"].includes(column.fieldname) && data[column.fieldname] > 0;
		if (old_band || (column.fieldname === "aging" && data.aging > 180)) {
			value = `<span style="color:var(--red-600)">${value}</span>`;
		}
		return value;
	},
};
