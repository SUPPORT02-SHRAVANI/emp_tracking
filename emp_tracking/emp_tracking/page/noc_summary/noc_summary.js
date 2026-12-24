// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// NOC Summary (Desk page /app/noc-summary). Created 2026-11-28 (user: "put all these dashboards
// in one, with tabs").
//
// How this file works (2026-11-30: rebuilt as one interactive dashboard)
//   User: "make one nice interactive dashboard plus summary; NOC Major Outage Closure is the main
//   summary, with team available and who closed it, in both cut and unique cut summary, and
//   filters like day-wise or anything the user selects; the user says what the dashboard and the
//   summary show". One call (noc_reports.summary_board) gives everything:
//     - Filters: quick ranges, From / To, Team, Team Area, Operator, Complaint type, Day / Night
//       calls, Count in (Unique cuts / SRs), Show per (Day / Week / Month / Whole range), one row
//       per team or all teams together, busiest days only (the Major Outage view), own fibre
//       faults only, own teams only. Changing one reloads the board.
//     - Tiles and charts (daily trend, per team, SLA split).
//     - The summary table: Major Outage figures per period and team, who closed, splicers on the
//       new SRs, team available (members present from Attendance, idle ones), busiest-day rank.
//       Click a header to sort; click a row to see its cuts / SRs with their complaints; "Open in
//       list" opens those complaints in the Complaint list.
//     - "Customize": each user picks which tiles, charts and columns show and the filters the page
//       opens with; saved for that user on the server (noc_reports.save_board_view).
//   The separate NOC reports still exist (menu "Other reports") for their full tables.
//
// Change log
//   2026-11-28  Created: one tab per NOC report, showing its tiles and chart.
//   2026-11-30  Rebuilt as one interactive dashboard + summary (see above).
//   2026-12-03  Closing time (TAT) columns < 1 day / 1 day / 2 days / 3+ days / Still open, a
//               "Closed in under 1 day" tile and a "Closing time (TAT)" chart split In / Out of SLA
//               (user: "add TAT buckets to NOC Summary"), so the SLA / TAT Summary is not needed on
//               the menu. Saved views without them get them once (NS_ADDED).
//   2026-12-03  Table look (user's screenshot: "make visuals better"): compact one-line rows (SLA
//               bar and figures side by side, people chips on one line, first 2 + "+N"), "–"
//               instead of the repeated "nothing closed", quiet rows (nothing received or closed,
//               only carried-forward pending) dimmed so the busy days stand out, and the month
//               row sticks under the column header instead of sliding behind it.
//   2026-12-03  "Open in new tab" button group: every NOC report in a new browser tab with the
//               page's filters in the URL (user: "give option for all summary to open in new tab").
//   2026-12-03  Nothing cut short (user: "dont want ... anywhere, pura dikhna chahiye"): people chips
//               show full names, every one of them (no "Sanket K.", no "+N"), tiles and chart legends
//               wrap instead of ending in "...".
//   2026-12-03  Rows in two alternating light colours (user: "alternative light colors, just 2");
//               the count starts again under each month row, so every month opens the same way.
//   2026-12-03  "Open in new tab" button on the summary table's title bar: this page in a new tab
//               with every filter in the URL (user's screenshot); the page reads filters from its
//               URL when it opens (url_filters), before the user's saved view.
//   2026-12-03  Row details: a "Name" column (Society / Building, else link name) after the cut / SR.
//   2026-12-03  "Open in new tab" opens the summary table only (view=table: tiles and charts hidden,
//               "Show dashboard" brings them back), user: "summary report khulna chahiye na ki dashboard".
//   2026-12-03  Day / Night calls column group (new, closed, SLA %, MTTR per shift) and a "Day / Night
//               calls" tile, so NOC Performance (Day / Night) is not needed as a separate report.
//   2026-12-03  Column lines (user: "columns ko lines do"): a light line between columns, a darker one
//               where a column group starts (Unique cuts, SLA, Closing time, Day / Night, People).
//   2026-12-15  "MTTR Out of SLA" column (SLA group) and tile: average received -> closed hours of
//               the items closed Out of SLA (user: "in NOC summary, add MTTR for closed complaints
//               which are out of SLA"). Saved views get both once (NS_ADDED "out_mttr").
//   2026-12-15  "Pending aging" column (after Pending) and tile: average age of what is pending at the
//               end of the row / range, oldest on hover / under the tile (user: "and for pending
//               complaints also, show aging time"). Ages from a day on read "3d 4h" (ns_age).
//   2026-12-16  MTTR, MTTR Out of SLA, Day / Night MTTR and Pending aging read HH:MM:SS everywhere:
//               tiles, table, footer and the CSV download (user: "SLA format should be HH:MM:SS").
//               The server sends the hours with 4 decimals now (noc_reports.HOURS_PRECISION).
//   2026-12-16  "Download Excel" (button on the table's title bar and in the menu; user: "also give export
//               excel option for noc summary dashboard"): Summary sheet = the filters, then the table as
//               shown (chosen columns, sort) with its Total row; Details sheet = every unique cut / SR
//               of each row with its complaints. Built by noc_reports.export_summary_xlsx.
//   2026-12-19  Team Area filter picks from the new Team Area master (Area 1-6 moved out of Area).
// ---------------------------------------------------------------------------------------------

const NS_METHOD = "emp_tracking.noc_reports.";

// 2026-12-15: hours as an age. 2026-12-16: as HH:MM:SS (hours go past 24, e.g. "52:10:00"), replacing
// "5.2 h" / "3d 4h"; used for every MTTR and aging value on the page.
function ns_age(h) {
	if (h == null) return "–";
	const s = Math.max(0, Math.round(h * 3600));
	const pad = (n) => String(n).padStart(2, "0");
	return `${pad(Math.floor(s / 3600))}:${pad(Math.floor((s % 3600) / 60))}:${pad(s % 60)}`;
}
// 2026-12-16: columns holding hours, shown (and downloaded) as HH:MM:SS
const NS_HOUR_COLS = new Set(["mttr", "out_mttr", "pending_aging", "day_mttr", "night_mttr"]);

// [key, label, shown by default]: tiles, charts and table columns the user can switch on / off
const NS_TILES = [
	["new", __("New"), 1], ["opening", __("Opening"), 1], ["closed", __("Closed"), 1], ["pending", __("Pending"), 1],
	["sla_pct", __("In SLA %"), 1], ["mttr", __("Avg MTTR"), 1], ["out_mttr", __("MTTR Out of SLA"), 1],  // 2026-12-15
	["pending_aging", __("Pending aging"), 1],  // 2026-12-15
	["out_sla", __("Out of SLA"), 0], ["srs", __("SRs received"), 0],
	["busiest", __("Busiest day"), 1], ["team_present", __("Team present (last day)"), 1], ["top_closer", __("Top closer"), 1],
	["tat_fast", __("Closed in under 1 day"), 1], ["shifts", __("Day / Night calls"), 1],
];
const NS_CHARTS = [
	["trend", __("Daily trend: new / closed / pending"), 1], ["teams", __("Per team: new / closed"), 1], ["sla", __("SLA split"), 1],
	["tat", __("Closing time (TAT)"), 1],
];
// 2026-12-03: TAT buckets as sent by noc_reports.summary_board (tat_0 .. tat_3 = TAT_BUCKETS)
const NS_TAT = [["tat_0", __("< 1 day")], ["tat_1", __("1 day")], ["tat_2", __("2 days")], ["tat_3", __("3+ days")]];
// tiles / charts / columns added after users could save a view: [version key, tiles, charts, columns].
// A saved view that has not seen a key gets its items switched on once.
const NS_ADDED = [["tat", ["tat_fast"], ["tat"], ["tat_0", "tat_1", "tat_2", "tat_3", "tat_open"]],
	["shift", ["shifts"], [], ["day_new", "night_new", "day_sla", "night_sla"]],
	["out_mttr", ["out_mttr"], [], ["out_mttr"]],  // 2026-12-15
	["pending_aging", ["pending_aging"], [], ["pending_aging"]]];  // 2026-12-15
// 2026-12-03: day / night columns: [key, label, shown by default]
const NS_SHIFT_COLS = [["day_new", __("Day new"), 1], ["night_new", __("Night new"), 1], ["day_closed", __("Day closed"), 0],
	["night_closed", __("Night closed"), 0], ["day_sla", __("Day SLA %"), 1], ["night_sla", __("Night SLA %"), 1],
	["day_mttr", __("Day MTTR"), 0], ["night_mttr", __("Night MTTR"), 0]];  // 2026-12-16: HH:MM:SS, no "(h)"
// 2026-11-30: same columns and order as the Major Outage Closure report (user's screenshot: "these
// rows should show"), then the extra ones
const NS_COLUMNS = [
	["team", __("Team"), 1], ["rank", __("Rank"), 1], ["period", __("Busiest day / period"), 1], ["new", __("New"), 1],
	["opening", __("Opening"), 1], ["total", __("Total"), 1], ["closed", __("Closed"), 1], ["pending", __("Pending"), 1],
	// 2026-12-15: average aging of the Pending at the end of the row (oldest on hover)
	["pending_aging", __("Pending aging"), 1],
	// 2026-11-30 (look): "sla" = In / Out of SLA as one bar; In SLA and Out of SLA alone are optional
	["sla", __("In / Out of SLA"), 1], ["in_sla", __("In SLA"), 0], ["out_sla", __("Out of SLA"), 0],
	// 2026-12-15: average MTTR of the complaints / cuts closed Out of SLA in the row
	["out_mttr", __("MTTR Out of SLA"), 1],  // 2026-12-16: HH:MM:SS, no "(h)"
	// 2026-12-03: closing time (TAT) of the items closed in the row, and those still open
	...NS_TAT.map(([k, l]) => [k, l, 1]), ["tat_open", __("Still open"), 1],
	...NS_SHIFT_COLS,  // 2026-12-03
	["closed_by", __("Closed by"), 1],
	["splicers", __("Splicers on new SRs"), 1], ["splicers2", __("2nd splicers"), 1], ["working", __("Working"), 1],
	["present", __("Team present"), 1], ["sla_pct", __("SLA %"), 0], ["mttr", __("MTTR"), 0],
	["members", __("Members"), 0], ["present_names", __("Who was present"), 0], ["idle_names", __("Present, no complaint"), 0],
];
// header groups above the column names (2026-11-30); "unit" = Unique cuts / SRs
const NS_GROUPS = {
	new: "unit", opening: "unit", total: "unit", closed: "unit", pending: "unit", pending_aging: "unit",
	sla: "SLA", in_sla: "SLA", out_sla: "SLA", out_mttr: "SLA", sla_pct: "SLA", mttr: "SLA",
	tat_0: "TAT", tat_1: "TAT", tat_2: "TAT", tat_3: "TAT", tat_open: "TAT",
	...Object.fromEntries(NS_SHIFT_COLS.map(([k]) => [k, "Shift"])),
	closed_by: "People", splicers: "People", splicers2: "People", working: "People", present: "People",
	members: "People", present_names: "People", idle_names: "People",
};
const NS_PEOPLE_COLS = new Set(["closed_by", "splicers", "splicers2", "present_names", "idle_names"]);
const NS_REPORTS = ["NOC Major Outage Closure", "NOC Pending Summary", "NOC Cut Team Summary", "NOC Unique Cut Summary",
	"NOC Unique Cut Master", "NOC SLA TAT Summary", "NOC Performance", "NOC Team Availability", "Field Staff Location Hours"];
const NS_TEXT_COLS = new Set(["period", "team", "sla", "closed_by", "splicers", "splicers2", "present_names", "idle_names"]);

const NS_STYLE = `<style>
	.nsb { --nsb-r: 12px; }
	.nsb .bar { display:flex; flex-wrap:wrap; gap:10px 12px; align-items:flex-end; padding:12px 14px; border:1px solid var(--border-color);
		border-radius:var(--nsb-r); background:var(--card-bg, var(--fg-color)); margin-bottom:10px; }
	.nsb .bar .frappe-control { margin:0; min-width:130px; max-width:190px; }
	.nsb .bar .frappe-control .control-label { font-size:11px; margin-bottom:2px; }
	.nsb .bar .frappe-control[data-fieldtype=Check] { min-width:0; }
	.nsb .quick { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px; align-items:center; }
	.nsb .quick button { border:1px solid var(--border-color); background:var(--card-bg, var(--fg-color)); border-radius:999px; padding:3px 12px; font-size:12px; }
	.nsb .quick button.on { background:var(--text-color); color:var(--bg-color, #fff); border-color:var(--text-color); }
	.nsb .quick .sp { flex:1; }
	.nsb .tiles { display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:10px; margin-bottom:12px; }
	.nsb .tile { border:1px solid var(--border-color); border-radius:var(--nsb-r); padding:12px 14px; background:var(--card-bg, var(--fg-color)); min-width:0; }
	.nsb .tile .l { font-size:12px; color:var(--text-muted); overflow-wrap:anywhere; }
	.nsb .tile .v { margin-top:4px; font-size:22px; font-weight:600; line-height:1.2; overflow-wrap:anywhere; }
	.nsb .tile .s { font-size:11px; color:var(--text-muted); margin-top:2px; overflow-wrap:anywhere; }
	.nsb .v.blue { color:var(--blue-600, #2563eb); } .nsb .v.green { color:var(--green-600, #16a34a); }
	.nsb .v.red { color:var(--red-600, #dc2626); } .nsb .v.orange { color:var(--orange-600, #ea580c); }
	.nsb .charts { display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:10px; margin-bottom:12px; }
	.nsb .card { border:1px solid var(--border-color); border-radius:var(--nsb-r); background:var(--card-bg, var(--fg-color)); padding:10px 12px; min-width:0; }
	.nsb .card h6 { margin:0 0 6px; font-size:13px; font-weight:600; }
	.nsb .tbl-head { display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; margin-bottom:6px; }
	.nsb .tbl-head h6 { margin:0; }
	.nsb.table-only .tiles, .nsb.table-only .charts { display:none !important; }
	.nsb .ns-dash { display:none; } .nsb.table-only .ns-dash { display:inline-block; }
	/* 2026-11-30: summary table look (user: "this is not looking good") */
	.nsb .tbl-wrap { overflow:auto; max-height:72vh; margin:0 -12px -10px; }
	.nsb table.sum { width:100%; border-collapse:separate; border-spacing:0; font-size:13px; font-variant-numeric:tabular-nums; }
	.nsb table.sum thead th { position:sticky; background:var(--card-bg, var(--fg-color)); z-index:2; text-align:left; white-space:nowrap; user-select:none; }
	.nsb table.sum thead tr.grp th { top:0; height:26px; padding:6px 10px 0; font-size:10.5px; font-weight:600; letter-spacing:.06em;
		text-transform:uppercase; color:var(--text-muted); cursor:default; }
	.nsb table.sum thead tr.grp th.g span { display:block; border-bottom:2px solid var(--border-color); padding-bottom:4px; }
	.nsb table.sum thead tr.grp th.g-unit span { border-color:#fb923c; } .nsb table.sum thead tr.grp th.g-SLA span { border-color:#4ade80; }
	.nsb table.sum thead tr.grp th.g-People span { border-color:#818cf8; }
	.nsb table.sum thead tr.grp th.g-TAT span { border-color:#38bdf8; }
	.nsb table.sum thead tr.grp th.g-Shift span { border-color:#a78bfa; }
	.nsb table.sum thead tr.cols th { top:26px; padding:6px 10px 8px; font-size:12px; font-weight:600; color:var(--text-color);
		border-bottom:1px solid var(--border-color); cursor:pointer; }
	.nsb table.sum thead tr.cols th:hover { color:var(--blue-600, #2563eb); }
	.nsb table.sum th.num, .nsb table.sum td.num { text-align:right; }
	.nsb table.sum td { padding:7px 10px; border-bottom:1px solid var(--border-color); vertical-align:middle; white-space:nowrap; }
	.nsb table.sum td.txt { min-width:90px; }
	/* 2026-12-03: column lines; .gb = first column of a group (darker line) */
	.nsb table.sum tr.cols th + th, .nsb table.sum tr.ns-row td + td, .nsb table.sum tfoot td + td { border-left:1px solid var(--border-color); }
	.nsb table.sum th.gb, .nsb table.sum td.gb { border-left:1px solid var(--gray-400, #c0c4cc) !important; }
	/* 2026-12-03: a day with nothing received or closed (only carried pending) is dimmed */
	.nsb table.sum tr.quiet td { color:var(--text-muted); }
	.nsb table.sum tr.quiet .hot { color:#f87171; font-weight:500; }
	.nsb table.sum tr.quiet .dt { opacity:.75; }
	/* 2026-12-03: two alternating light row colours (white / light blue; soft shades in dark mode) */
	.nsb { --nsb-row-a:#ffffff; --nsb-row-b:#f1f6fe; --nsb-row-hover:#e3edfc; }
	[data-theme="dark"] .nsb { --nsb-row-a:transparent; --nsb-row-b:rgba(255,255,255,.045); --nsb-row-hover:rgba(255,255,255,.09); }
	.nsb table.sum tr.ns-row td { background:var(--nsb-row-a); }
	.nsb table.sum tr.ns-row.alt td { background:var(--nsb-row-b); }
	.nsb table.sum tr.ns-row { cursor:pointer; } .nsb table.sum tr.ns-row:hover td { background:var(--nsb-row-hover); }
	.nsb table.sum tr.open td, .nsb table.sum tr.ns-row.open td { background:var(--subtle-fg); border-bottom-color:transparent; }
	.nsb table.sum tr.ns-month td { cursor:pointer; padding:10px 12px 8px; border-bottom:1px solid var(--border-color);
		position:sticky; top:var(--nsb-head, 60px); z-index:1; background:var(--card-bg, var(--fg-color)); }
	.nsb table.sum tr.ns-month .mn { font-size:14px; font-weight:700; margin-right:10px; }
	.nsb table.sum tr.ns-month .arr { display:inline-block; width:14px; color:var(--text-muted); }
	.nsb .pill { display:inline-block; border-radius:999px; padding:1px 9px; font-size:11.5px; margin-right:6px; background:var(--subtle-fg); color:var(--text-muted); }
	.nsb .pill b { color:var(--text-color); font-weight:600; }
	.nsb table.sum tr.ns-row td:first-child { padding-left:28px; }
	.nsb table.sum tfoot td { font-weight:600; position:sticky; bottom:0; background:var(--card-bg, var(--fg-color)); border-top:2px solid var(--border-color); border-bottom:0; }
	.nsb .tm { display:inline-flex; align-items:center; gap:8px; font-weight:600; white-space:nowrap; }
	.nsb .tm i { width:10px; height:10px; border-radius:3px; flex:none; }
	.nsb .dt { white-space:nowrap; } .nsb .dt small { color:var(--text-muted); margin-right:4px; display:inline-block; width:28px; }
	.nsb .z { color:var(--gray-400, #c4c4c4); } .nsb .hot { color:var(--red-600, #dc2626); font-weight:600; } .nsb .strong { font-weight:600; }
	.nsb .rk { display:inline-flex; align-items:center; justify-content:center; min-width:26px; height:22px; border-radius:6px; font-size:11.5px; font-weight:700;
		background:var(--subtle-fg); color:var(--text-muted); }
	.nsb .rk.r1 { background:#fee2e2; color:#b91c1c; } .nsb .rk.r2 { background:#ffedd5; color:#c2410c; }
	.nsb .slw { display:flex; align-items:center; gap:8px; }
	.nsb .slab { display:flex; width:64px; height:6px; border-radius:4px; overflow:hidden; background:var(--subtle-fg); flex:none; }
	.nsb .slab i { display:block; height:100%; } .nsb .slab .g { background:#22c55e; } .nsb .slab .r { background:#ef4444; }
	.nsb .sll { font-size:11.5px; color:var(--text-muted); white-space:nowrap; }
	.nsb .sll b.g { color:#15803d; } .nsb .sll b.r { color:#b91c1c; }
	.nsb .ppl { display:flex; flex-wrap:wrap; gap:4px; max-width:460px; }
	.nsb .pc { display:inline-flex; align-items:center; gap:5px; border:1px solid var(--border-color); border-radius:999px; padding:1px 3px 1px 9px;
		font-size:12px; white-space:nowrap; background:var(--card-bg, var(--fg-color)); }
	.nsb .pc .n { min-width:18px; height:18px; border-radius:999px; background:var(--subtle-fg); font-size:11px; font-weight:600;
		display:inline-flex; align-items:center; justify-content:center; padding:0 4px; }
	.nsb .pc.nr { border-style:dashed; color:var(--text-muted); font-style:italic; }
	.nsb .prs b { font-weight:600; } .nsb .prs span { color:var(--text-muted); }
	.nsb .chip { display:inline-block; border-radius:999px; padding:0 7px; font-size:11px; font-weight:600; }
	.nsb .chip.top { background:var(--red-100, #fee2e2); color:var(--red-700, #b91c1c); }
	.nsb .chip.in { background:var(--green-100, #dcfce7); color:var(--green-700, #15803d); }
	.nsb .chip.out { background:var(--red-100, #fee2e2); color:var(--red-700, #b91c1c); }
	.nsb .chip.open { background:var(--orange-100, #ffedd5); color:var(--orange-700, #c2410c); }
	.nsb .drill { padding:8px 4px 10px; }
	.nsb .drill table { width:100%; font-size:12px; } .nsb .drill td, .nsb .drill th { padding:4px 6px; border-bottom:1px dashed var(--border-color); }
	.nsb .empty { border:1px dashed var(--border-color); border-radius:var(--nsb-r); padding:22px; text-align:center; color:var(--text-muted); }
	.nsb .sub { color:var(--text-muted); font-size:12px; margin:-4px 0 10px; }
</style>`;

frappe.pages["noc-summary"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("NOC Summary"), single_column: true });
	wrapper.ns = new NocSummaryBoard(page);
};

class NocSummaryBoard {
	constructor(page) {
		this.page = page;
		this.sort = null;
		$(NS_STYLE + `<div class="nsb">
			<div class="quick"></div>
			<div class="bar"></div>
			<div class="sub"></div>
			<div class="tiles"></div>
			<div class="charts"></div>
			<div class="card"><div class="tbl-head"><h6 class="tbl-title"></h6>
				<span><button class="btn btn-xs btn-default ns-dash">${__("Show dashboard")}</button>
				<button class="btn btn-xs btn-default ns-xlsx" title="${__("Download this summary, as shown, as an Excel file")}">⬇ ${__("Download Excel")}</button>
				<button class="btn btn-xs btn-default ns-newtab" title="${__("Open this summary, with the same filters, in a new browser tab")}">↗ ${__("Open in new tab")}</button></span></div>
				<div class="tbl-wrap"></div></div>
		</div>`).appendTo(page.main);
		this.$ = (s) => $(page.main).find(s);
		// 2026-12-03: filters given in the URL (a summary opened in a new tab, see open_in_new_tab);
		// Frappe's router puts the URL's query string in route_options. Only this page's keys count.
		const ro = frappe.route_options || {};
		this.url_filters = {};
		["view", "range", "from_date", "to_date", "team", "team_area", "operator", "complaint_type", "shift", "unit", "period",
			"by_team", "busiest_only", "own_fiber_only", "own_teams_only"].forEach((k) => { if (ro[k] !== undefined) this.url_filters[k] = ro[k]; });
		frappe.route_options = null;
		this.$(".ns-newtab").on("click", () => this.open_in_new_tab());
		// 2026-12-03: opened from "Open in new tab": the summary table only, until "Show dashboard"
		if (this.url_filters.view === "table") this.$(".nsb").addClass("table-only");
		this.$(".ns-dash").on("click", () => this.$(".nsb").removeClass("table-only"));
		page.set_primary_action(__("Refresh"), () => this.load(), "refresh");
		page.set_secondary_action(__("Customize"), () => this.customize());
		NS_REPORTS.forEach((r) => page.add_menu_item(__(r), () => this.open_report(r)));
		// 2026-12-03: the same reports in a new browser tab
		NS_REPORTS.forEach((r) => page.add_inner_button(__(r), () => this.open_report(r, true), __("Open in new tab")));
		page.add_menu_item(__("Download summary (Excel)"), () => this.download_excel());  // 2026-12-16
		this.$(".ns-xlsx").on("click", () => this.download_excel());
		page.add_menu_item(__("Download summary (CSV)"), () => this.download());
		this.init();
	}

	async init() {
		// Operator / Complaint type choices from the Complaint form, so they follow its options
		await frappe.model.with_doctype("Complaint Information");
		const opts = (f) => ["", ...((frappe.meta.get_docfield("Complaint Information", f) || {}).options || "").split("\n").filter(Boolean)].join("\n");
		const saved = (await frappe.xcall(NS_METHOD + "get_board_view").catch(() => null)) || {};
		this.view = Object.assign(this.default_view(), saved);
		// 2026-12-03: a view saved before an item was added shows the new items once (NS_ADDED);
		// after that the user's own choice in Customize counts
		const seen = saved.seen || [];
		NS_ADDED.forEach(([key, tiles, charts, cols]) => {
			if (!saved.columns || seen.includes(key)) return;
			const add = (list, items) => list.concat(items.filter((k) => !list.includes(k)));
			this.view.tiles = add(this.view.tiles || [], tiles);
			this.view.charts = add(this.view.charts || [], charts);
			this.view.columns = add(this.view.columns || [], cols);
		});
		this.view.seen = NS_ADDED.map(([key]) => key);
		this.make_quick();
		const $bar = this.$(".bar");
		const control = (df) => {
			const c = frappe.ui.form.make_control({ parent: $bar, df: Object.assign({}, df, { change: () => this.changed() }), render_input: true });
			c.refresh();
			return c;
		};
		this.f = {
			from_date: control({ fieldname: "from_date", fieldtype: "Date", label: __("From") }),
			to_date: control({ fieldname: "to_date", fieldtype: "Date", label: __("To") }),
			team: control({ fieldname: "team", fieldtype: "Link", options: "Maintenance Team", label: __("Team") }),
			team_area: control({ fieldname: "team_area", fieldtype: "Link", options: "Team Area", label: __("Team Area") }),
			operator: control({ fieldname: "operator", fieldtype: "Select", options: opts("operatorcustomer"), label: __("Operator") }),
			complaint_type: control({ fieldname: "complaint_type", fieldtype: "Select", options: opts("complaint_type"), label: __("Complaint type") }),
			shift: control({ fieldname: "shift", fieldtype: "Select", options: "\nDay\nNight", label: __("Calls (day / night)") }),
			unit: control({ fieldname: "unit", fieldtype: "Select", options: "Unique cuts\nSRs", label: __("Count in") }),
			period: control({ fieldname: "period", fieldtype: "Select", options: "Day\nWeek\nMonth\nWhole range", label: __("Show per") }),
			by_team: control({ fieldname: "by_team", fieldtype: "Check", label: __("One row per team") }),
			busiest_only: control({ fieldname: "busiest_only", fieldtype: "Check", label: __("Busiest days only") }),
			own_fiber_only: control({ fieldname: "own_fiber_only", fieldtype: "Check", label: __("Own fibre faults only") }),
			own_teams_only: control({ fieldname: "own_teams_only", fieldtype: "Check", label: __("Own teams only") }),
		};
		this.quiet = true;
		const v = this.view.filters || {};
		Object.entries(this.f).forEach(([k, c]) => { if (v[k] !== undefined) c.set_value(v[k]); });
		this.set_range(v.range || "this_month", true);
		// 2026-12-03: the URL's filters win over the saved view (a quick range, else the dates)
		const u = this.url_filters || {};
		if (Object.keys(u).length) {
			if (u.range) this.set_range(u.range, true);
			Object.entries(this.f).forEach(([k, c]) => {
				if (u[k] === undefined || (u.range && ["from_date", "to_date"].includes(k))) return;
				c.set_value(c.df.fieldtype === "Check" ? cint(u[k]) : u[k]);
			});
			if (!u.range && (u.from_date || u.to_date)) {
				this.range = null;
				this.$(".quick button").removeClass("on");
			}
		}
		this.quiet = false;
		this.load();
	}

	// Date: 2026-12-03
	// This summary in a new browser tab with every filter (and the quick range, if one is on) in the
	// URL; the new tab reads them back in the constructor (url_filters)
	open_in_new_tab() {
		if (!this.f) return;
		const q = new URLSearchParams();
		q.set("view", "table");  // 2026-12-03: the new tab shows the summary table, not the dashboard
		if (this.range) q.set("range", this.range);
		Object.entries(this.f).forEach(([k, c]) => {
			const v = c.get_value();
			if (c.df.fieldtype === "Check") q.set(k, v ? 1 : 0);  // 0 too, so an unticked box stays unticked
			else if (v !== "" && v != null) q.set(k, v);
		});
		window.open(`/app/noc-summary?${q}`, "_blank", "noopener");
	}

	default_view() {
		const on = (list) => list.filter((x) => x[2]).map((x) => x[0]);
		return {
			tiles: on(NS_TILES), charts: on(NS_CHARTS), columns: on(NS_COLUMNS), seen: NS_ADDED.map(([key]) => key),
			// 2026-11-30: opens as Major Outage Closure (each team's busiest days, per day, in cuts)
			filters: { unit: "Unique cuts", period: "Day", by_team: 1, busiest_only: 1, own_fiber_only: 1, own_teams_only: 1, range: "this_month" },
		};
	}

	// quick date ranges above the filters
	make_quick() {
		const ranges = [["today", __("Today")], ["yesterday", __("Yesterday")], ["this_week", __("This week")],
			["this_month", __("This month")], ["last_month", __("Last month")], ["last_90", __("Last 90 days")]];
		this.$(".quick").html(ranges.map(([k, l]) => `<button data-k="${k}">${l}</button>`).join("") + `<span class="sp"></span>`);
		this.$(".quick button").on("click", (e) => this.set_range($(e.currentTarget).attr("data-k")));
	}

	set_range(key, silent) {
		const dt = frappe.datetime, today = dt.get_today();
		const r = {
			today: [today, today], yesterday: [dt.add_days(today, -1), dt.add_days(today, -1)],
			this_week: [dt.week_start ? dt.week_start() : dt.add_days(today, -((moment(today).isoWeekday() + 6) % 7)), today],
			this_month: [dt.month_start(), today],
			last_month: [dt.add_months(dt.month_start(), -1), dt.add_days(dt.month_start(), -1)],
			last_90: [dt.add_days(today, -89), today],
		}[key];
		if (!r) return;
		this.range = key;
		const was = this.quiet;
		this.quiet = true;
		this.f.from_date.set_value(r[0]);
		this.f.to_date.set_value(r[1]);
		this.quiet = was;
		this.$(".quick button").removeClass("on").filter(`[data-k=${key}]`).addClass("on");
		if (!silent) this.load();
	}

	changed() {
		if (this.quiet) return;
		// a date typed by hand is no longer one of the quick ranges
		const d = [this.f.from_date.get_value(), this.f.to_date.get_value()].join();
		if (this.range && this.range_dates !== d) { this.range = null; this.$(".quick button").removeClass("on"); }
		clearTimeout(this.timer);
		this.timer = setTimeout(() => this.load(), 350);
	}

	filters() {
		const v = {};
		["from_date", "to_date", "team", "team_area", "operator", "complaint_type", "shift", "own_fiber_only", "own_teams_only"].forEach((k) => {
			const x = this.f[k].get_value();
			if (x !== "" && x != null) v[k] = x;
		});
		return v;
	}

	async load() {
		if (!this.f) return;
		this.range_dates = [this.f.from_date.get_value(), this.f.to_date.get_value()].join();
		const ask = (this.ask = (this.ask || 0) + 1);
		this.$(".tbl-wrap").html(`<div class="empty">${__("Loading...")}</div>`);
		let d;
		try {
			d = await frappe.xcall(NS_METHOD + "summary_board", {
				filters: this.filters(), unit: this.f.unit.get_value() || "Unique cuts", period: this.f.period.get_value() || "Day",
				by_team: this.f.by_team.get_value() ? 1 : 0, busiest_only: this.f.busiest_only.get_value() ? 1 : 0,
			});
		} catch (e) {
			this.$(".tbl-wrap").html(`<div class="empty">${__("The summary could not be loaded with these filters.")}</div>`);
			return;
		}
		if (ask !== this.ask) return; // a newer load is on its way
		this.data = d;
		this.open_row = null;
		this.render();
	}

	render() {
		const d = this.data;
		const unit = d.unit === "SRs" ? __("SRs") : __("unique cuts");
		this.$(".sub").text(__("{0} to {1} · counted in {2} · per {3}{4}", [frappe.datetime.str_to_user(d.from_date),
			frappe.datetime.str_to_user(d.to_date), unit, __(d.period).toLowerCase(),
			this.f.busiest_only.get_value() ? " · " + __("only each team's {0} busiest days of the month", [d.top_days]) : ""]));
		this.render_tiles(d);
		this.render_charts(d);
		this.render_table();
	}

	render_tiles(d) {
		const t = d.tiles, esc = frappe.utils.escape_html;
		const def = {
			new: [t.new, "orange", __("received in the range")], opening: [t.opening, "blue", __("pending at the start")],
			closed: [t.closed, "green", ""], pending: [t.pending, t.pending ? "red" : "green", __("at the end of the range")],
			sla_pct: [t.sla_pct == null ? "–" : t.sla_pct + " %", t.sla_pct >= 80 ? "green" : "red", __("closed within {0} h", [t.sla_hours])],
			mttr: [ns_age(t.mttr), "blue", __("received to closed")],  // 2026-12-16: HH:MM:SS
			// 2026-12-15: MTTR of what was closed Out of SLA only
			out_mttr: [ns_age(t.out_mttr), "red", t.out_sla ? __("{0} closed out of SLA", [t.out_sla]) : __("nothing closed out of SLA")],
			// 2026-12-15: average age of what is pending at the end of the range, and the oldest
			pending_aging: [ns_age(t.pending_aging), t.pending_aged ? "red" : "green",
				t.pending_aged ? __("{0} pending · oldest {1}", [t.pending_aged, ns_age(t.pending_oldest)]) : __("nothing pending")],
			out_sla: [t.out_sla, "red", ""], srs: [t.srs, "blue", __("complaints")],
			busiest: [t.busiest ? frappe.datetime.str_to_user(t.busiest.date) : "–", "red", t.busiest ? `${t.busiest.team} · ${t.busiest.new}` : ""],
			team_present: [t.members ? `${t.present_last_day} / ${t.members}` : "–", "blue", t.members ? __("members present (Attendance)") : __("no team members set")],
			// 2026-12-03: share of the closed items closed in under a day (TAT bucket "Within 1 Day")
			tat_fast: (() => {
				const done = (t.tat || []).reduce((s, x) => s + x[0] + x[1], 0), fast = t.tat && t.tat.length ? t.tat[0][0] + t.tat[0][1] : 0;
				if (!done) return ["–", "blue", __("nothing closed")];
				const pct = Math.round((fast / done) * 1000) / 10;
				return [pct + " %", pct >= 80 ? "green" : "red", __("{0} of {1} closed", [fast, done])];
			})(),
			// 2026-12-03: day and night calls received, with each shift's In SLA % as the line below
			shifts: (() => {
				const sh = t.shifts || {}, D = sh.Day || [0, 0, 0], N = sh.Night || [0, 0, 0];
				const pct = (x) => (x[1] + x[2] ? Math.round((x[1] / (x[1] + x[2])) * 1000) / 10 + " %" : "–");
				return [`${D[0]} / ${N[0]}`, "blue", __("day / night · In SLA {0} / {1}", [pct(D), pct(N)])];
			})(),
			top_closer: [t.top_closer ? frappe.utils.to_title_case(t.top_closer[0].toLowerCase()) : "–", "green", t.top_closer ? __("{0} closed", [t.top_closer[1]]) : ""],
		};
		this.$(".tiles").html(NS_TILES.filter(([k]) => this.view.tiles.includes(k)).map(([k, label]) => {
			const [v, colour, sub] = def[k];
			return `<div class="tile"><div class="l">${esc(label)}</div><div class="v ${colour}" title="${esc(String(v))}">${esc(String(v))}</div>
				${sub ? `<div class="s" title="${esc(sub)}">${esc(sub)}</div>` : ""}</div>`;
		}).join("")).toggle(!!this.view.tiles.length);
	}

	render_charts(d) {
		const $c = this.$(".charts").empty();
		const show = (k) => this.view.charts.includes(k);
		const card = (title) => $(`<div class="card"><h6>${frappe.utils.escape_html(title)}</h6><div class="ch"></div></div>`).appendTo($c).find(".ch")[0];
		const chart = (el, opts) => { try { new frappe.Chart(el, Object.assign({ height: 220, truncateLegends: 0 }, opts)); } catch (e) { $(el).closest(".card").remove(); } };
		const whole = { xIsSeries: 1, xAxisMode: "tick", numberFormatter: (v) => String(Math.round(v)) };
		if (show("trend") && d.daily.length) {
			chart(card(__("Daily trend")), { type: "line", colors: ["#f97316", "#22c55e", "#ef4444"], axisOptions: whole,
				lineOptions: { regionFill: 0, hideDots: d.daily.length > 31 ? 1 : 0 },
				data: { labels: d.daily.map((x) => frappe.datetime.str_to_user(x.date).slice(0, 5)), datasets: [
					{ name: __("New"), values: d.daily.map((x) => x.new) }, { name: __("Closed"), values: d.daily.map((x) => x.closed) },
					{ name: __("Pending"), values: d.daily.map((x) => x.pending) }] } });
		}
		if (show("teams") && d.teams.length) {
			// HTML bars, so every team name stays readable (the chart cut them to "T ...");
			// clicking a team filters the page to it
			const esc = frappe.utils.escape_html;
			const max = Math.max(1, ...d.teams.map((x) => Math.max(x.new, x.closed)));
			const bar = (v, c) => `<div style="display:flex;align-items:center;gap:6px;height:12px"><div style="height:9px;border-radius:3px;background:${c};width:${(v / max) * 100}%;min-width:2px"></div><small>${v}</small></div>`;
			$(card(__("Per team"))).html(`<div style="display:grid;grid-template-columns:auto 1fr;gap:8px 10px;align-items:center;margin-top:6px">
				${d.teams.map((x) => `<a class="ns-team" data-team="${esc(x.team)}" title="${__("Show only this team")}" style="font-size:12px;white-space:nowrap">${esc(x.team)}</a>
					<div>${bar(x.new, "#f97316")}${bar(x.closed, "#22c55e")}</div>`).join("")}
				</div><div style="font-size:11px;margin-top:8px" class="text-muted"><span style="color:#f97316">■</span> ${__("New")} &nbsp; <span style="color:#22c55e">■</span> ${__("Closed")}</div>`);
			$c.find(".ns-team").on("click", (e) => this.f.team.set_value($(e.currentTarget).attr("data-team")));
		}
		if (show("sla") && (d.tiles.in_sla || d.tiles.out_sla || d.tiles.pending)) {
			chart(card(__("SLA split")), { type: "donut", colors: ["#22c55e", "#ef4444", "#f59e0b"],
				data: { labels: [__("In SLA"), __("Out of SLA"), __("Pending")], datasets: [{ values: [d.tiles.in_sla, d.tiles.out_sla, d.tiles.pending] }] } });
		}
		// 2026-12-03: closing time (TAT) buckets, In / Out of SLA stacked, plus what is still open
		const tat = d.tiles.tat || [];
		if (show("tat") && (tat.some((x) => x[0] || x[1]) || d.tiles.tat_open)) {
			chart(card(__("Closing time (TAT)")), { type: "bar", colors: ["#22c55e", "#ef4444", "#f59e0b"],
				barOptions: { stacked: 1, spaceRatio: 0.4 }, axisOptions: { numberFormatter: (v) => String(Math.round(v)) },
				data: { labels: NS_TAT.map(([, l]) => l).concat([__("Still open")]), datasets: [
					{ name: __("In SLA"), values: tat.map((x) => x[0]).concat([0]) },
					{ name: __("Out of SLA"), values: tat.map((x) => x[1]).concat([0]) },
					{ name: __("Still open"), values: tat.map(() => 0).concat([d.tiles.tat_open || 0]) }] } });
		}
		$c.toggle(!!$c.children().length);
	}

	columns() {
		return NS_COLUMNS.filter(([k]) => this.view.columns.includes(k)).filter(([k]) => k !== "team" || this.f.by_team.get_value());
	}

	// "NAME (3), OTHER NAME (1)" or "NAME, OTHER NAME" -> [[Name, 3], [Other Name, 1]]
	people(text) {
		const out = [];
		String(text || "").replace(/([^,(]+?)\s*(?:\((\d+)\))?\s*(?:,|$)/g, (m, name, n) => {
			name = name.trim();
			if (name) out.push([frappe.utils.to_title_case(name.toLowerCase()), n ? +n : null]);
			return "";
		});
		return out;
	}

	// 2026-11-30 (look): people as chips "Rohan T. (7)" - first name and initial, full name on hover;
	// 2026-12-03: every person with the full name (was first name + initial, first 2, then "+N")
	chips(text, empty) {
		const esc = frappe.utils.escape_html;
		const list = this.people(text);
		if (!list.length) return empty || `<span class="z">–</span>`;
		const chip = ([name, n]) => name.toLowerCase() === "not recorded"
			? `<span class="pc nr" title="${__("Closed with no splicer recorded")}">${__("Not recorded")}${n ? `<span class="n">${n}</span>` : ""}</span>`
			: `<span class="pc" title="${esc(name)}${n ? ` · ${n}` : ""}">${esc(name)}${n ? `<span class="n">${n}</span>` : ""}</span>`;
		return `<div class="ppl">${list.map(chip).join("")}</div>`;
	}

	cell(r, k) {
		const esc = frappe.utils.escape_html;
		const zero = (v, cls) => (!v ? `<span class="z">–</span>` : cls ? `<span class="${cls}">${v}</span>` : String(v));
		if (k === "team") {
			const colour = (this.data.team_colours || {})[r.team] || "var(--gray-400, #9ca3af)";
			return `<span class="tm"><i style="background:${esc(colour)}"></i>${esc(frappe.utils.to_title_case(String(r.team || "").toLowerCase()))}</span>`;
		}
		if (k === "period") {
			const p = this.data.period;
			if (p === "Day") return `<span class="dt"><small>${esc(moment(r.first).format("ddd"))}</small>${esc(moment(r.first).format("DD MMM YYYY"))}</span>`;
			if (p === "Month") return `<span class="dt">${esc(moment(r.period).format("MMM YYYY"))}</span>`;
			return `<span class="dt">${esc(moment(r.first).format("DD MMM"))} – ${esc(moment(r.last).format("DD MMM YYYY"))}</span>`;
		}
		if (k === "rank") return r.rank ? `<span class="rk ${r.busiest && r.rank <= 2 ? "r" + r.rank : ""}">#${r.rank}</span>` : `<span class="z">–</span>`;
		if (k === "new" || k === "total") return zero(r[k], "strong");
		if (k === "pending" || k === "tat_3" || k === "tat_open") return zero(r[k], "hot");
		if (k === "sla") {
			const done = (r.in_sla || 0) + (r.out_sla || 0);
			if (!done) return `<span class="z" title="${__("nothing closed")}">–</span>`;
			return `<div class="slw"><div class="slab"><i class="g" style="width:${(r.in_sla / done) * 100}%"></i><i class="r" style="width:${(r.out_sla / done) * 100}%"></i></div>
				<div class="sll"><b class="g">${r.in_sla}</b> ${__("in")} · <b class="r">${r.out_sla}</b> ${__("out")} · ${r.sla_pct}%</div></div>`;
		}
		if (k === "sla_pct") return r.sla_pct == null ? `<span class="z">–</span>` : `<span class="chip ${r.sla_pct >= 80 ? "in" : "out"}">${r.sla_pct}%</span>`;
		// 2026-12-16: MTTR as HH:MM:SS
		if (k === "mttr") return r.mttr == null ? `<span class="z">–</span>` : ns_age(r.mttr);
		if (k === "out_mttr") return r.out_mttr == null ? `<span class="z">–</span>` : `<span class="hot">${ns_age(r.out_mttr)}</span>`;  // 2026-12-15
		// 2026-12-15: average age of the row's Pending; the oldest on hover
		if (k === "pending_aging") return r.pending_aging == null ? `<span class="z">–</span>`
			: `<span class="hot" title="${__("Oldest pending: {0}", [ns_age(r.pending_oldest)])}">${ns_age(r.pending_aging)}</span>`;
		// 2026-12-03: day / night SLA % and MTTR
		if (k === "day_sla" || k === "night_sla") return r[k] == null ? `<span class="z">–</span>` : `<span class="chip ${r[k] >= 80 ? "in" : "out"}">${r[k]}%</span>`;
		if (k === "day_mttr" || k === "night_mttr") return r[k] == null ? `<span class="z">–</span>` : ns_age(r[k]);
		if (k === "present") {
			if (!r.members) return `<span class="z">–</span>`;
			return `<span class="prs"><b class="${r.present ? "" : "z"}">${r.present}</b><span> / ${r.members}</span></span>` +
				(r.present_splicers ? `<div class="sll">${r.present_splicers} ${__("splicers")}</div>` : "");
		}
		if (k === "closed_by") return this.chips(r.closed_by, `<span class="z" title="${__("nothing closed")}">–</span>`);
		if (NS_PEOPLE_COLS.has(k)) return this.chips(r[k]);
		if (typeof r[k] === "number") return zero(r[k]);
		return r[k] == null ? "" : esc(String(r[k]));
	}

	// the cell as plain text, for the CSV download
	plain(r, k) {
		if (k === "sla") return `${r.in_sla || 0} in / ${r.out_sla || 0} out`;
		if (k === "present") return r.members ? `${r.present} / ${r.members}` : "";
		if (k === "team" || NS_PEOPLE_COLS.has(k)) return frappe.utils.to_title_case(String(r[k] || "").toLowerCase());
		if (k === "period") return this.data.period === "Day" ? r.first : `${r.first} - ${r.last}`;
		if (NS_HOUR_COLS.has(k)) return r[k] == null ? "" : ns_age(r[k]);  // 2026-12-16: HH:MM:SS in the CSV too
		return r[k] == null ? "" : String(r[k]);
	}

	render_table() {
		const d = this.data, esc = frappe.utils.escape_html;
		const unit = d.unit === "SRs" ? __("SRs") : __("unique cuts");
		this.$(".tbl-title").text(__("Summary ({0}) · click a row for its {0}", [unit]));
		if (!d.rows.length) {
			this.$(".tbl-wrap").html(`<div class="empty">${__("Nothing was received, closed or pending for these filters.")}</div>`);
			return;
		}
		const cols = this.columns();
		let rows = d.rows.slice();
		if (this.sort) {
			const [col, dir] = this.sort;
			const k = col === "sla" ? "sla_pct" : col; // the SLA bar sorts by its %
			rows.sort((a, b) => {
				const x = a[k], y = b[k];
				const c = typeof x === "number" || typeof y === "number" ? (x ?? -1) - (y ?? -1) : String(x || "").localeCompare(String(y || ""));
				return dir * c;
			});
		}
		// 2026-11-30: rows under a bold month row (as in Major Outage Closure) when not sorted by a
		// column and shown per day / week; in a month: team, then rank (busiest days) or date
		const month = (r) => r.first.slice(0, 7);
		const grouped = !this.sort && ["Day", "Week"].includes(d.period);
		if (grouped) {
			const busiest = this.f.busiest_only.get_value();
			rows.sort((a, b) => month(a).localeCompare(month(b)) ||
				(busiest ? String(a.team).localeCompare(String(b.team)) || (a.rank || 99) - (b.rank || 99)
					: a.first.localeCompare(b.first) || String(a.team).localeCompare(String(b.team))));
		}
		this.shown = rows;
		const sum = (k) => d.rows.reduce((s, r) => s + (r[k] || 0), 0);
		const foot = { new: sum("new"), closed: sum("closed"), in_sla: sum("in_sla"), out_sla: sum("out_sla"),
			opening: d.tiles.opening, pending: d.tiles.pending, sla_pct: d.tiles.sla_pct == null ? "–" : d.tiles.sla_pct + "%",
			mttr: ns_age(d.tiles.mttr) };  // 2026-12-16: HH:MM:SS
		["tat_0", "tat_1", "tat_2", "tat_3", "tat_open", "day_new", "night_new", "day_closed", "night_closed"].forEach((k) => (foot[k] = sum(k)));  // 2026-12-03
		const num = (k) => !NS_TEXT_COLS.has(k);
		// 2026-12-03: "gb" on the first column of each header group (darker column line)
		const gb = (k, i) => (i > 0 && (NS_GROUPS[k] || "") !== (NS_GROUPS[cols[i - 1][0]] || "") ? " gb" : "");
		const arrow = (k) => (this.sort && this.sort[0] === k ? (this.sort[1] > 0 ? " ▲" : " ▼") : "");
		// 2026-11-30 (look): group labels above the column names (Cuts / SLA / People)
		const groups = [];
		cols.forEach(([k]) => {
			const g = NS_GROUPS[k] || "";
			if (groups.length && groups[groups.length - 1][0] === g) groups[groups.length - 1][1]++;
			else groups.push([g, 1]);
		});
		const glabel = (g) => (g === "unit" ? (d.unit === "SRs" ? __("SRs") : __("Unique cuts"))
			: g === "TAT" ? __("Closing time (TAT)")
			: g === "Shift" ? __("Day / Night calls (day {0}–{1} h)", (d.tiles.day_hours || []).map((h) => String(h).padStart(2, "0")))
			: g ? __(g) : "");
		const pill = (n, l) => `<span class="pill"><b>${n}</b> ${l}</span>`;
		// footer: totals, the SLA bar of all rows
		const tot = Object.assign({}, d.tiles, { new: foot.new, closed: foot.closed, in_sla: foot.in_sla, out_sla: foot.out_sla, sla_pct: d.tiles.sla_pct });
		Object.assign(tot, { tat_0: foot.tat_0, tat_1: foot.tat_1, tat_2: foot.tat_2, tat_3: foot.tat_3, tat_open: foot.tat_open,
			day_new: foot.day_new, night_new: foot.night_new, day_closed: foot.day_closed, night_closed: foot.night_closed });
		// 2026-12-03: whole-range day / night In SLA % in the footer
		const shp = (x) => (x && x[1] + x[2] ? Math.round((x[1] / (x[1] + x[2])) * 1000) / 10 : null);
		tot.day_sla = shp((d.tiles.shifts || {}).Day); tot.night_sla = shp((d.tiles.shifts || {}).Night);
		this.tot = tot; this.foot = foot;  // 2026-12-16: the Total row of the Excel download
		// 2026-12-15: footer Out-of-SLA MTTR = the whole range's (tile), not an average of the rows
		const footCell = (k) => (["sla", "new", "closed", "opening", "pending", "pending_aging", "in_sla", "out_sla", "out_mttr", "tat_0", "tat_1", "tat_2", "tat_3", "tat_open",
			"day_new", "night_new", "day_closed", "night_closed", "day_sla", "night_sla"].includes(k) ? this.cell(tot, k)
			: k === "sla_pct" || k === "mttr" ? (foot[k] ?? "") : "");
		this.$(".tbl-wrap").html(`<table class="sum"><thead>
			<tr class="grp">${groups.map(([g, n]) => `<th colspan="${n}" class="${g ? "g g-" + g : ""}"><span>${esc(glabel(g))}</span></th>`).join("")}</tr>
			<tr class="cols">${cols.map(([k, l], j) => `<th data-k="${k}" class="${num(k) ? "num" : ""}${gb(k, j)}">${esc(l)}${arrow(k)}</th>`).join("")}</tr></thead>
			<tbody>${(() => { let n = 0; return rows.map((r, i) => {
				let head = "";
				if (grouped && (i === 0 || month(rows[i - 1]) !== month(r))) {
					const mine = rows.filter((x) => month(x) === month(r));
					const sum2 = (k) => mine.reduce((s, x) => s + (x[k] || 0), 0);
					n = 0;  // 2026-12-03: alternating colours start again under each month
					head = `<tr class="ns-month" data-m="${month(r)}"><td colspan="${cols.length}"><span class="arr">▾</span><span class="mn">${esc(moment(r.first).format("MMMM YYYY"))}</span>
						${pill(mine.length, __("rows"))}${pill(sum2("new"), __("new"))}${pill(sum2("closed"), __("closed"))}</td></tr>`;
				}
				const quiet = !r.new && !r.closed ? " quiet" : "";  // 2026-12-03: only carried-forward pending
				const alt = n++ % 2 ? " alt" : "";  // 2026-12-03: every other row in the second colour
				return head + `<tr class="ns-row${quiet}${alt}" data-i="${i}" data-m="${month(r)}">${cols.map(([k], j) => `<td class="${num(k) ? "num" : "txt"}${gb(k, j)}">${this.cell(r, k)}</td>`).join("")}</tr>`;
			}).join(""); })()}</tbody>
			<tfoot><tr>${cols.map(([k], i) => `<td class="${num(k) ? "num" : "txt"}${gb(k, i)}">${i === 0 ? __("Total") : footCell(k)}</td>`).join("")}</tr></tfoot></table>`);
		// 2026-12-03: the month row sticks right under the two header rows, whatever their height
		const $t = this.$("table.sum");
		$t[0].style.setProperty("--nsb-head", $t.find("thead").outerHeight() + "px");
		this.$("table.sum thead tr.cols th").on("click", (e) => {
			const k = $(e.currentTarget).attr("data-k");
			this.sort = this.sort && this.sort[0] === k ? (this.sort[1] > 0 ? [k, -1] : null) : [k, 1];
			this.render_table();
		});
		this.$("table.sum tr.ns-row").on("click", (e) => this.drill($(e.currentTarget)));
		// a month row folds / unfolds its rows
		this.$("table.sum tr.ns-month").on("click", (e) => {
			const $m = $(e.currentTarget), m = $m.attr("data-m"), fold = !$m.hasClass("folded");
			$m.toggleClass("folded", fold).find(".arr").text(fold ? "▸" : "▾");
			this.$(`table.sum tr.ns-row[data-m="${m}"]`).toggle(!fold);
			if (fold) this.$("table.sum tr.drill-row").remove();
		});
	}

	// a row's cuts / SRs: received or closed in that row, with SLA, who closed and the complaints
	drill($tr) {
		const i = +$tr.attr("data-i");
		const had = $tr.hasClass("open");
		this.$("table.sum tr.drill-row").remove();
		this.$("table.sum tr.ns-row").removeClass("open");
		if (had) return;
		const r = this.shown[i], esc = frappe.utils.escape_html, cuts = this.data.unit !== "SRs";
		const when = (s) => (s ? frappe.datetime.str_to_user(s) : "");
		const body = r.items.map((x) => `<tr><td><b>${esc(x.id)}</b>${cuts && x.count > 1 ? ` <small class="text-muted">(${x.count} SRs)</small>` : ""}</td>
			<td>${x.name ? esc(x.name) : `<span class="text-muted">–</span>`}</td>
			<td>${esc(when(x.received))}</td><td>${esc(when(x.closed))}</td>
			<td><span class="chip ${x.sla === "IN" ? "in" : x.sla === "OUT" ? "out" : "open"}">${esc(x.sla)}</span></td>
			<td>${!x.closed ? "" : x.closer && x.closer !== "OTHER" ? esc(frappe.utils.to_title_case(x.closer.toLowerCase())) : `<span class="text-muted">${__("Not recorded")}</span>`}</td>
			<td>${x.complaints.map((c) => `<a href="/app/complaint-information/${encodeURIComponent(c)}">${esc(c)}</a>`).join(", ")}</td></tr>`).join("");
		const $row = $(`<tr class="drill-row"><td colspan="${this.columns().length}"><div class="drill">
			<div style="display:flex;gap:12px;align-items:center;margin-bottom:6px">
				<b>${__("{0} {1} received or closed here", [r.items.length + (r.more_items || 0), cuts ? __("cuts") : __("SRs")])}</b>
				<button class="btn btn-xs btn-default" data-list>${__("Open in list")}</button></div>
			${r.items.length ? `<table><thead><tr><th>${cuts ? __("Unique cut") : __("SR")}</th><th>${__("Name")}</th><th>${__("Received")}</th><th>${__("Closed")}</th>
				<th>${__("SLA")}</th><th>${__("Closed by")}</th><th>${__("Complaints")}</th></tr></thead><tbody>${body}</tbody></table>`
				: `<div class="text-muted">${__("Only carried-forward pending items in this row.")}</div>`}
			${r.more_items ? `<div class="text-muted" style="margin-top:4px">${__("{0} more not listed; use Open in list.", [r.more_items])}</div>` : ""}
		</div></td></tr>`);
		$row.find("[data-list]").on("click", () => {
			const names = [...new Set(r.items.flatMap((x) => x.complaints))];
			frappe.route_options = { name: ["in", names] };
			frappe.set_route("List", "Complaint Information");
		});
		$tr.addClass("open").after($row);
	}

	// Date: 2026-12-03
	// Opens a NOC report with this page's filters: here (route_options) or in a new browser tab, where
	// Frappe's router reads the filters from the URL's query string (set_route_options_from_url)
	open_report(name, new_tab) {
		const f = this.filters();
		if (!new_tab) {
			frappe.route_options = f;
			frappe.set_route("query-report", name);
			return;
		}
		const q = new URLSearchParams();
		Object.entries(f).forEach(([k, v]) => q.set(k, v));
		window.open(`/app/query-report/${encodeURIComponent(name)}?${q}`, "_blank", "noopener");
	}

	// Customize: which tiles, charts and columns show, and the filters the page opens with
	customize() {
		const pick = (list, on) => list.map(([k, l]) => ({ label: l, value: k, checked: on.includes(k) }));
		const d = new frappe.ui.Dialog({
			title: __("Customize NOC Summary"),
			size: "large",
			fields: [
				{ fieldtype: "HTML", options: `<p class="text-muted">${__("Choose what this page shows for you. Saved for your user only.")}</p>` },
				{ fieldtype: "MultiCheck", fieldname: "tiles", label: __("Tiles"), columns: 3, options: pick(NS_TILES, this.view.tiles) },
				{ fieldtype: "MultiCheck", fieldname: "charts", label: __("Charts"), columns: 3, options: pick(NS_CHARTS, this.view.charts) },
				{ fieldtype: "MultiCheck", fieldname: "columns", label: __("Summary columns"), columns: 3, options: pick(NS_COLUMNS, this.view.columns) },
				{ fieldtype: "Check", fieldname: "keep_filters", label: __("Also open with the filters set now (range, team, count in, show per ...)"), default: 1 },
			],
			primary_action_label: __("Save"),
			primary_action: async (v) => {
				this.view.tiles = v.tiles;
				this.view.charts = v.charts;
				this.view.columns = v.columns;
				if (v.keep_filters) {
					const f = {};
					Object.entries(this.f).forEach(([k, c]) => { if (!["from_date", "to_date"].includes(k)) f[k] = c.get_value(); });
					f.range = this.range || "this_month";
					this.view.filters = f;
				}
				await frappe.xcall(NS_METHOD + "save_board_view", { view: this.view });
				d.hide();
				frappe.show_alert({ message: __("Saved for you"), indicator: "green" });
				if (this.data) this.render();
			},
			secondary_action_label: __("Reset to default"),
			secondary_action: async () => {
				this.view = this.default_view();
				await frappe.xcall(NS_METHOD + "save_board_view", { view: {} });
				d.hide();
				if (this.data) this.render();
			},
		});
		d.show();
	}

	// the summary table as shown (columns and sort), as CSV
	download() {
		if (!this.shown) return;
		const cols = this.columns();
		const rows = [cols.map(([, l]) => l)].concat(this.shown.map((r) => cols.map(([k]) => this.plain(r, k))));
		frappe.tools.downloadify(rows, null, "NOC Summary");
	}

	// Date: 2026-12-16
	// The summary as an Excel file (user: "also give export excel option for noc summary dashboard"). The
	// page sends what is on screen; noc_reports.export_summary_xlsx writes the workbook.
	download_excel() {
		if (!this.shown || !this.shown.length) {
			frappe.msgprint(__("Nothing to download: no rows for these filters."));
			return;
		}
		const d = this.data, cuts = d.unit !== "SRs";
		const cols = this.columns();
		// a number stays a number (sums / filters in Excel); hours, SLA split, people and periods as text
		const value = (r, k) => (typeof r[k] === "number" && !NS_HOUR_COLS.has(k) && k !== "sla" ? r[k] : this.plain(r, k));
		const summary = [cols.map(([, l]) => l)].concat(this.shown.map((r) => cols.map(([k]) => value(r, k))));

		// Total row: the same figures as the table's footer
		const T = ["sla", "new", "closed", "opening", "pending", "pending_aging", "in_sla", "out_sla", "out_mttr", "tat_0", "tat_1", "tat_2",
			"tat_3", "tat_open", "day_new", "night_new", "day_closed", "night_closed", "day_sla", "night_sla"];
		const total = cols.map(([k], i) => (T.includes(k) && this.tot ? value(this.tot, k)
			: (k === "sla_pct" || k === "mttr") && this.foot ? this.foot[k] ?? "" : i === 0 ? __("Total") : ""));

		// filters as shown in the bar (label: value), checks as Yes / No
		const header = Object.values(this.f).map((c) => {
			const v = c.get_value();
			return [c.df.label, c.df.fieldtype === "Check" ? (cint(v) ? __("Yes") : __("No")) : v ? (c.df.fieldtype === "Date" ? frappe.datetime.str_to_user(v) : v) : __("All")];
		});

		// one line per unique cut / SR in each row (the drill-down), with its period and team
		const when = (s) => (s ? frappe.datetime.str_to_user(s) : "");
		const details = [[__("Period"), __("Team"), cuts ? __("Unique cut") : __("SR"), ...(cuts ? [__("SRs in cut")] : []), __("Name"), __("Received"),
			__("Closed"), __("SLA"), __("Closed by"), __("Complaints")]];
		let more = 0;
		this.shown.forEach((r) => {
			more += r.more_items || 0;
			(r.items || []).forEach((x) => details.push([this.plain(r, "period"), this.plain(r, "team"), x.id, ...(cuts ? [x.count || 1] : []), x.name || "",
				when(x.received), when(x.closed), x.sla || "", !x.closed ? "" : x.closer && x.closer !== "OTHER" ? frappe.utils.to_title_case(x.closer.toLowerCase()) : __("Not recorded"),
				(x.complaints || []).join(", ")]));
		});
		// rows list a limited number of items each (the rest is "N more" in the table too)
		if (more) header.push([__("Note"), __("{0} more items are not listed in Details; open those rows in the Complaint list.", [more])]);

		open_url_post("/api/method/" + NS_METHOD + "export_summary_xlsx", {
			data: JSON.stringify({ title: __("NOC Summary ({0})", [cuts ? __("Unique cuts") : __("SRs")]), header, summary, total, details }),
		});
	}
}
