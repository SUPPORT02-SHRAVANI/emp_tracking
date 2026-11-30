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
// ---------------------------------------------------------------------------------------------

const NS_METHOD = "emp_tracking.noc_reports.";

// [key, label, shown by default]: tiles, charts and table columns the user can switch on / off
const NS_TILES = [
	["new", __("New"), 1], ["opening", __("Opening"), 1], ["closed", __("Closed"), 1], ["pending", __("Pending"), 1],
	["sla_pct", __("In SLA %"), 1], ["mttr", __("Avg MTTR"), 1], ["out_sla", __("Out of SLA"), 0], ["srs", __("SRs received"), 0],
	["busiest", __("Busiest day"), 1], ["team_present", __("Team present (last day)"), 1], ["top_closer", __("Top closer"), 1],
];
const NS_CHARTS = [
	["trend", __("Daily trend: new / closed / pending"), 1], ["teams", __("Per team: new / closed"), 1], ["sla", __("SLA split"), 1],
];
// 2026-11-30: same columns and order as the Major Outage Closure report (user's screenshot: "these
// rows should show"), then the extra ones
const NS_COLUMNS = [
	["team", __("Team"), 1], ["rank", __("Rank"), 1], ["period", __("Busiest day / period"), 1], ["new", __("New"), 1],
	["opening", __("Opening"), 1], ["total", __("Total"), 1], ["closed", __("Closed"), 1], ["pending", __("Pending"), 1],
	// 2026-11-30 (look): "sla" = In / Out of SLA as one bar; In SLA and Out of SLA alone are optional
	["sla", __("In / Out of SLA"), 1], ["in_sla", __("In SLA"), 0], ["out_sla", __("Out of SLA"), 0], ["closed_by", __("Closed by"), 1],
	["splicers", __("Splicers on new SRs"), 1], ["splicers2", __("2nd splicers"), 1], ["working", __("Working"), 1],
	["present", __("Team present"), 1], ["sla_pct", __("SLA %"), 0], ["mttr", __("MTTR (h)"), 0],
	["members", __("Members"), 0], ["present_names", __("Who was present"), 0], ["idle_names", __("Present, no complaint"), 0],
];
// header groups above the column names (2026-11-30); "unit" = Unique cuts / SRs
const NS_GROUPS = {
	new: "unit", opening: "unit", total: "unit", closed: "unit", pending: "unit",
	sla: "SLA", in_sla: "SLA", out_sla: "SLA", sla_pct: "SLA", mttr: "SLA",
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
	.nsb .tile .l { font-size:12px; color:var(--text-muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
	.nsb .tile .v { margin-top:4px; font-size:22px; font-weight:600; line-height:1.2; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
	.nsb .tile .s { font-size:11px; color:var(--text-muted); margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
	.nsb .v.blue { color:var(--blue-600, #2563eb); } .nsb .v.green { color:var(--green-600, #16a34a); }
	.nsb .v.red { color:var(--red-600, #dc2626); } .nsb .v.orange { color:var(--orange-600, #ea580c); }
	.nsb .charts { display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:10px; margin-bottom:12px; }
	.nsb .card { border:1px solid var(--border-color); border-radius:var(--nsb-r); background:var(--card-bg, var(--fg-color)); padding:10px 12px; min-width:0; }
	.nsb .card h6 { margin:0 0 6px; font-size:13px; font-weight:600; }
	/* 2026-11-30: summary table look (user: "this is not looking good") */
	.nsb .tbl-wrap { overflow:auto; max-height:72vh; margin:0 -12px -10px; }
	.nsb table.sum { width:100%; border-collapse:separate; border-spacing:0; font-size:13px; font-variant-numeric:tabular-nums; }
	.nsb table.sum thead th { position:sticky; background:var(--card-bg, var(--fg-color)); z-index:2; text-align:left; white-space:nowrap; user-select:none; }
	.nsb table.sum thead tr.grp th { top:0; height:26px; padding:6px 10px 0; font-size:10.5px; font-weight:600; letter-spacing:.06em;
		text-transform:uppercase; color:var(--text-muted); cursor:default; }
	.nsb table.sum thead tr.grp th.g span { display:block; border-bottom:2px solid var(--border-color); padding-bottom:4px; }
	.nsb table.sum thead tr.grp th.g-unit span { border-color:#fb923c; } .nsb table.sum thead tr.grp th.g-SLA span { border-color:#4ade80; }
	.nsb table.sum thead tr.grp th.g-People span { border-color:#818cf8; }
	.nsb table.sum thead tr.cols th { top:26px; padding:6px 10px 8px; font-size:12px; font-weight:600; color:var(--text-color);
		border-bottom:1px solid var(--border-color); cursor:pointer; }
	.nsb table.sum thead tr.cols th:hover { color:var(--blue-600, #2563eb); }
	.nsb table.sum th.num, .nsb table.sum td.num { text-align:right; }
	.nsb table.sum td { padding:10px 10px; border-bottom:1px solid var(--border-color); vertical-align:middle; }
	.nsb table.sum td.txt { min-width:120px; }
	.nsb table.sum tr.ns-row { cursor:pointer; } .nsb table.sum tr.ns-row:hover td { background:var(--subtle-fg); }
	.nsb table.sum tr.open td { background:var(--subtle-fg); border-bottom-color:transparent; }
	.nsb table.sum tr.ns-month td { cursor:pointer; padding:14px 12px 8px; border-bottom:1px solid var(--border-color); }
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
	.nsb .slab { display:flex; width:110px; height:7px; border-radius:4px; overflow:hidden; background:var(--subtle-fg); }
	.nsb .slab i { display:block; height:100%; } .nsb .slab .g { background:#22c55e; } .nsb .slab .r { background:#ef4444; }
	.nsb .sll { font-size:11.5px; color:var(--text-muted); margin-top:4px; white-space:nowrap; }
	.nsb .sll b.g { color:#15803d; } .nsb .sll b.r { color:#b91c1c; }
	.nsb .ppl { display:flex; flex-wrap:wrap; gap:4px; min-width:220px; max-width:300px; }
	.nsb .pc { display:inline-flex; align-items:center; gap:5px; border:1px solid var(--border-color); border-radius:999px; padding:1px 3px 1px 9px;
		font-size:12px; white-space:nowrap; background:var(--card-bg, var(--fg-color)); }
	.nsb .pc .n { min-width:18px; height:18px; border-radius:999px; background:var(--subtle-fg); font-size:11px; font-weight:600;
		display:inline-flex; align-items:center; justify-content:center; padding:0 4px; }
	.nsb .pc.nr { border-style:dashed; color:var(--text-muted); font-style:italic; }
	.nsb .pc.more { padding:1px 9px; color:var(--text-muted); }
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
			<div class="card"><h6 class="tbl-title"></h6><div class="tbl-wrap"></div></div>
		</div>`).appendTo(page.main);
		this.$ = (s) => $(page.main).find(s);
		page.set_primary_action(__("Refresh"), () => this.load(), "refresh");
		page.set_secondary_action(__("Customize"), () => this.customize());
		NS_REPORTS.forEach((r) => page.add_menu_item(__(r), () => {
			frappe.route_options = this.filters();
			frappe.set_route("query-report", r);
		}));
		page.add_menu_item(__("Download summary (CSV)"), () => this.download());
		this.init();
	}

	async init() {
		// Operator / Complaint type choices from the Complaint form, so they follow its options
		await frappe.model.with_doctype("Complaint Information");
		const opts = (f) => ["", ...((frappe.meta.get_docfield("Complaint Information", f) || {}).options || "").split("\n").filter(Boolean)].join("\n");
		this.view = Object.assign(this.default_view(), (await frappe.xcall(NS_METHOD + "get_board_view").catch(() => null)) || {});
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
			team_area: control({ fieldname: "team_area", fieldtype: "Link", options: "Area", label: __("Team Area"),
				get_query: () => ({ filters: { is_team_area: 1 } }) }),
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
		this.quiet = false;
		this.load();
	}

	default_view() {
		const on = (list) => list.filter((x) => x[2]).map((x) => x[0]);
		return {
			tiles: on(NS_TILES), charts: on(NS_CHARTS), columns: on(NS_COLUMNS),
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
			mttr: [t.mttr == null ? "–" : t.mttr + " h", "blue", __("received to closed")],
			out_sla: [t.out_sla, "red", ""], srs: [t.srs, "blue", __("complaints")],
			busiest: [t.busiest ? frappe.datetime.str_to_user(t.busiest.date) : "–", "red", t.busiest ? `${t.busiest.team} · ${t.busiest.new}` : ""],
			team_present: [t.members ? `${t.present_last_day} / ${t.members}` : "–", "blue", t.members ? __("members present (Attendance)") : __("no team members set")],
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
		const chart = (el, opts) => { try { new frappe.Chart(el, Object.assign({ height: 220, truncateLegends: 1 }, opts)); } catch (e) { $(el).closest(".card").remove(); } };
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
	// the first 3, then "+N" with the rest on hover
	chips(text, empty) {
		const esc = frappe.utils.escape_html;
		const list = this.people(text);
		if (!list.length) return empty || `<span class="z">–</span>`;
		const short = (name) => { const p = name.split(/\s+/); return p.length > 1 ? `${p[0]} ${p[p.length - 1][0]}.` : name; };
		const chip = ([name, n]) => name.toLowerCase() === "not recorded"
			? `<span class="pc nr" title="${__("Closed with no splicer recorded")}">${__("Not recorded")}${n ? `<span class="n">${n}</span>` : ""}</span>`
			: `<span class="pc" title="${esc(name)}${n ? ` · ${n}` : ""}">${esc(short(name))}${n ? `<span class="n">${n}</span>` : ""}</span>`;
		const rest = list.slice(3);
		return `<div class="ppl">${list.slice(0, 3).map(chip).join("")}${rest.length
			? `<span class="pc more" title="${esc(rest.map(([nm, n]) => (n ? `${nm} (${n})` : nm)).join(", "))}">+${rest.length}</span>` : ""}</div>`;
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
		if (k === "pending") return zero(r[k], "hot");
		if (k === "sla") {
			const done = (r.in_sla || 0) + (r.out_sla || 0);
			if (!done) return `<span class="z">${__("nothing closed")}</span>`;
			return `<div class="slab"><i class="g" style="width:${(r.in_sla / done) * 100}%"></i><i class="r" style="width:${(r.out_sla / done) * 100}%"></i></div>
				<div class="sll"><b class="g">${r.in_sla}</b> ${__("in")} · <b class="r">${r.out_sla}</b> ${__("out")} · ${r.sla_pct}%</div>`;
		}
		if (k === "sla_pct") return r.sla_pct == null ? `<span class="z">–</span>` : `<span class="chip ${r.sla_pct >= 80 ? "in" : "out"}">${r.sla_pct}%</span>`;
		if (k === "mttr") return r.mttr == null ? `<span class="z">–</span>` : `${r.mttr} h`;
		if (k === "present") {
			if (!r.members) return `<span class="z">–</span>`;
			return `<span class="prs"><b class="${r.present ? "" : "z"}">${r.present}</b><span> / ${r.members}</span></span>` +
				(r.present_splicers ? `<div class="sll">${r.present_splicers} ${__("splicers")}</div>` : "");
		}
		if (k === "closed_by") return this.chips(r.closed_by, `<span class="z">${__("nothing closed")}</span>`);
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
			mttr: d.tiles.mttr == null ? "–" : d.tiles.mttr };
		const num = (k) => !NS_TEXT_COLS.has(k);
		const arrow = (k) => (this.sort && this.sort[0] === k ? (this.sort[1] > 0 ? " ▲" : " ▼") : "");
		// 2026-11-30 (look): group labels above the column names (Cuts / SLA / People)
		const groups = [];
		cols.forEach(([k]) => {
			const g = NS_GROUPS[k] || "";
			if (groups.length && groups[groups.length - 1][0] === g) groups[groups.length - 1][1]++;
			else groups.push([g, 1]);
		});
		const glabel = (g) => (g === "unit" ? (d.unit === "SRs" ? __("SRs") : __("Unique cuts")) : g ? __(g) : "");
		const pill = (n, l) => `<span class="pill"><b>${n}</b> ${l}</span>`;
		// footer: totals, the SLA bar of all rows
		const tot = Object.assign({}, d.tiles, { new: foot.new, closed: foot.closed, in_sla: foot.in_sla, out_sla: foot.out_sla, sla_pct: d.tiles.sla_pct });
		const footCell = (k) => (["sla", "new", "closed", "opening", "pending", "in_sla", "out_sla"].includes(k) ? this.cell(tot, k)
			: k === "sla_pct" || k === "mttr" ? (foot[k] ?? "") : "");
		this.$(".tbl-wrap").html(`<table class="sum"><thead>
			<tr class="grp">${groups.map(([g, n]) => `<th colspan="${n}" class="${g ? "g g-" + g : ""}"><span>${esc(glabel(g))}</span></th>`).join("")}</tr>
			<tr class="cols">${cols.map(([k, l]) => `<th data-k="${k}" class="${num(k) ? "num" : ""}">${esc(l)}${arrow(k)}</th>`).join("")}</tr></thead>
			<tbody>${rows.map((r, i) => {
				let head = "";
				if (grouped && (i === 0 || month(rows[i - 1]) !== month(r))) {
					const mine = rows.filter((x) => month(x) === month(r));
					const sum2 = (k) => mine.reduce((s, x) => s + (x[k] || 0), 0);
					head = `<tr class="ns-month" data-m="${month(r)}"><td colspan="${cols.length}"><span class="arr">▾</span><span class="mn">${esc(moment(r.first).format("MMMM YYYY"))}</span>
						${pill(mine.length, __("rows"))}${pill(sum2("new"), __("new"))}${pill(sum2("closed"), __("closed"))}</td></tr>`;
				}
				return head + `<tr class="ns-row" data-i="${i}" data-m="${month(r)}">${cols.map(([k]) => `<td class="${num(k) ? "num" : "txt"}">${this.cell(r, k)}</td>`).join("")}</tr>`;
			}).join("")}</tbody>
			<tfoot><tr>${cols.map(([k], i) => `<td class="${num(k) ? "num" : "txt"}">${i === 0 ? __("Total") : footCell(k)}</td>`).join("")}</tr></tfoot></table>`);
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
			<td>${esc(when(x.received))}</td><td>${esc(when(x.closed))}</td>
			<td><span class="chip ${x.sla === "IN" ? "in" : x.sla === "OUT" ? "out" : "open"}">${esc(x.sla)}</span></td>
			<td>${!x.closed ? "" : x.closer && x.closer !== "OTHER" ? esc(frappe.utils.to_title_case(x.closer.toLowerCase())) : `<span class="text-muted">${__("Not recorded")}</span>`}</td>
			<td>${x.complaints.map((c) => `<a href="/app/complaint-information/${encodeURIComponent(c)}">${esc(c)}</a>`).join(", ")}</td></tr>`).join("");
		const $row = $(`<tr class="drill-row"><td colspan="${this.columns().length}"><div class="drill">
			<div style="display:flex;gap:12px;align-items:center;margin-bottom:6px">
				<b>${__("{0} {1} received or closed here", [r.items.length + (r.more_items || 0), cuts ? __("cuts") : __("SRs")])}</b>
				<button class="btn btn-xs btn-default" data-list>${__("Open in list")}</button></div>
			${r.items.length ? `<table><thead><tr><th>${cuts ? __("Unique cut") : __("SR")}</th><th>${__("Received")}</th><th>${__("Closed")}</th>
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
}
