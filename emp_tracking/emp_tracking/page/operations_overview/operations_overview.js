// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Operations Overview (Desk page /app/operations-overview). Created 2026-12-16.
//
// User's request: "a view for Amol and Shyam covering all their areas: complaints, SLA and crews
// free or busy". Data from operations_overview.get_overview (see that file for the rules).
//
// How this file works
//   - Bar: Operations Manager picker (only for NOC Head / Management / System Manager; a manager
//     sees their own areas without it), From / To dates with quick ranges. The dates change the
//     Received / Restored / SLA / MTTR figures; open complaints and crews are always "now".
//   - Tiles: totals of the areas shown (each complaint counted once).
//   - One card per area: Area Manager, teams, open (Out of SLA), received / restored, SLA bar,
//     MTTR, crews free / busy / without partner. Clicking a card narrows the two tables below to
//     that area; clicking it again shows all areas.
//   - Crews table (free / busy / without partner, what a busy crew works on) and open complaints
//     table (Out of SLA first, then the oldest), each complaint opening its form.
//   - Refreshes itself every 2 minutes while the page is open.
// ---------------------------------------------------------------------------------------------

const OO_METHOD = "emp_tracking.emp_tracking.page.operations_overview.operations_overview.get_overview";
const OO_REFRESH_MS = 2 * 60 * 1000;

// seconds -> HH:MM:SS (hours go past 24), as MTTR is shown elsewhere in the app
function oo_hms(s) {
	if (!s) return "–";
	s = Math.round(s);
	const p = (n) => String(n).padStart(2, "0");
	return `${p(Math.floor(s / 3600))}:${p(Math.floor((s % 3600) / 60))}:${p(s % 60)}`;
}

const OO_STYLE = `<style>
	.oo { --oo-r: 10px; padding-bottom: 30px; }
	.oo .bar { display:flex; flex-wrap:wrap; gap:10px; align-items:flex-end; margin-bottom:6px; }
	.oo .bar .frappe-control { margin:0; min-width:150px; }
	.oo .quick { display:flex; gap:6px; flex-wrap:wrap; margin-bottom:10px; }
	.oo .quick button.on { background:var(--primary); color:var(--white, #fff); border-color:var(--primary); }
	.oo .sub { color:var(--text-muted); font-size:12px; margin-bottom:12px; }
	.oo .tiles { display:grid; grid-template-columns:repeat(auto-fill, minmax(150px, 1fr)); gap:10px; margin-bottom:16px; }
	.oo .tile { background:var(--card-bg); border:1px solid var(--border-color); border-radius:var(--oo-r); padding:10px 12px; }
	.oo .tile .v { font-size:22px; font-weight:600; line-height:1.2; }
	.oo .tile .l { color:var(--text-muted); font-size:12px; }
	.oo .tile .s { font-size:11px; color:var(--text-muted); margin-top:2px; }
	.oo .red { color:var(--red-600, #c0392b); } .oo .green { color:var(--green-600, #2e7d32); } .oo .orange { color:var(--orange-600, #e67e22); }
	.oo .cards { display:grid; grid-template-columns:repeat(auto-fill, minmax(300px, 1fr)); gap:12px; margin-bottom:18px; }
	.oo .acard { background:var(--card-bg); border:1px solid var(--border-color); border-radius:var(--oo-r); padding:12px 14px; cursor:pointer; }
	.oo .acard:hover { border-color:var(--gray-500); }
	.oo .acard.on { border-color:var(--primary); box-shadow:0 0 0 1px var(--primary); }
	.oo .acard h5 { margin:0; font-size:15px; display:flex; justify-content:space-between; gap:8px; }
	.oo .acard .who { color:var(--text-muted); font-size:12px; margin:2px 0 10px; }
	.oo .acard .grid { display:grid; grid-template-columns:1fr 1fr 1fr; gap:6px 10px; font-size:12px; }
	.oo .acard .grid b { display:block; font-size:16px; }
	.oo .acard .grid span { color:var(--text-muted); }
	.oo .slabar { display:flex; height:8px; border-radius:4px; overflow:hidden; background:var(--gray-200); margin:10px 0 4px; }
	.oo .slabar i { display:block; } .oo .slabar .in { background:var(--green-500, #43a047); } .oo .slabar .out { background:var(--red-500, #e53935); }
	.oo .slatxt { font-size:11px; color:var(--text-muted); display:flex; justify-content:space-between; }
	.oo .crewline { display:flex; gap:6px; flex-wrap:wrap; margin-top:10px; }
	.oo .card2 { background:var(--card-bg); border:1px solid var(--border-color); border-radius:var(--oo-r); padding:12px 14px; margin-bottom:16px; }
	.oo .card2 h6 { margin:0 0 8px; font-size:13px; display:flex; justify-content:space-between; align-items:center; gap:8px; }
	.oo .tw { overflow-x:auto; }
	.oo table.t { width:100%; font-size:12px; border-collapse:collapse; }
	.oo table.t th { text-align:left; color:var(--text-muted); font-weight:500; padding:6px 8px; border-bottom:1px solid var(--border-color); white-space:nowrap; }
	.oo table.t td { padding:6px 8px; border-bottom:1px solid var(--border-color); vertical-align:top; }
	.oo table.t tr:nth-child(even) td { background:var(--subtle-fg, var(--gray-50)); }
	.oo table.t td.num { text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }
	.oo .empty { border:1px dashed var(--border-color); border-radius:var(--oo-r); padding:18px; text-align:center; color:var(--text-muted); }
</style>`;

frappe.pages["operations-overview"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Operations Overview"), single_column: true });
	wrapper.oo = new OperationsOverview(page);
};

// the page comes back into view: load fresh figures
frappe.pages["operations-overview"].on_page_show = function (wrapper) {
	if (wrapper.oo && wrapper.oo.data) wrapper.oo.load();
};

class OperationsOverview {
	constructor(page) {
		this.page = page;
		this.area = null;  // the area card picked (narrows the tables)
		$(OO_STYLE + `<div class="oo">
			<div class="quick"></div><div class="bar"></div><div class="sub"></div>
			<div class="tiles"></div><div class="cards"></div>
			<div class="card2"><h6><span class="crew-title"></span></h6><div class="tw crews"></div></div>
			<div class="card2"><h6><span class="open-title"></span></h6><div class="tw open"></div></div>
		</div>`).appendTo(page.main);
		this.$ = (s) => $(page.main).find(s);
		page.set_primary_action(__("Refresh"), () => this.load(), "refresh");
		this.make_bar();
		this.load();
		// every 2 minutes while this page is the one on screen
		this.timer = setInterval(() => { if (frappe.get_route_str() === "operations-overview" && !document.hidden) this.load(true); }, OO_REFRESH_MS);
	}

	make_bar() {
		const $bar = this.$(".bar");
		const control = (df) => {
			const c = frappe.ui.form.make_control({ parent: $bar, df: Object.assign({}, df, { change: () => !this.quiet && this.load() }), render_input: true });
			c.refresh();
			return c;
		};
		this.quiet = true;
		this.f = {
			// filled from the server's list of Operations Managers; hidden for a manager seeing their own areas
			manager: control({ fieldname: "manager", fieldtype: "Select", label: __("Operations Manager"), options: "" }),
			from_date: control({ fieldname: "from_date", fieldtype: "Date", label: __("From") }),
			to_date: control({ fieldname: "to_date", fieldtype: "Date", label: __("To") }),
		};
		$(this.f.manager.wrapper).hide();
		const today = frappe.datetime.get_today();
		const ranges = [
			["today", __("Today"), today, today],
			["yesterday", __("Yesterday"), frappe.datetime.add_days(today, -1), frappe.datetime.add_days(today, -1)],
			["this_month", __("This month"), frappe.datetime.month_start(), today],
			["last_month", __("Last month"), frappe.datetime.add_months(frappe.datetime.month_start(), -1), frappe.datetime.add_days(frappe.datetime.month_start(), -1)],
		];
		ranges.forEach(([key, label, from, to]) => {
			$(`<button class="btn btn-xs btn-default" data-r="${key}">${label}</button>`).appendTo(this.$(".quick")).on("click", (e) => {
				this.quiet = true;
				this.f.from_date.set_value(from);
				this.f.to_date.set_value(to).then(() => {
					this.quiet = false;
					this.$(".quick button").removeClass("on");
					$(e.currentTarget).addClass("on");
					this.load();
				});
			});
		});
		this.f.from_date.set_value(ranges[2][2]);
		this.f.to_date.set_value(ranges[2][3]).then(() => { this.quiet = false; });
		this.$(".quick [data-r=this_month]").addClass("on");
		// a date typed by hand: no quick range is "on" any more
		[this.f.from_date, this.f.to_date].forEach((c) => $(c.input).on("input", () => this.$(".quick button").removeClass("on")));
	}

	async load(silent) {
		const ask = (this.ask = (this.ask || 0) + 1);
		if (!silent) this.$(".sub").text(__("Loading..."));
		let d;
		try {
			d = await frappe.xcall(OO_METHOD, {
				manager: this.f.manager.get_value() || null,
				from_date: this.f.from_date.get_value(), to_date: this.f.to_date.get_value(),
			});
		} catch (e) {
			this.$(".sub").text(__("Could not load the overview."));
			return;
		}
		if (ask !== this.ask) return;  // an older answer arriving after a newer one
		this.data = d;
		if (this.area && !d.areas.some((a) => a.area === this.area)) this.area = null;
		this.render();
	}

	render() {
		const d = this.data, esc = frappe.utils.escape_html;
		// manager picker: "All areas" + every Operations Manager set on a team area
		if (d.can_pick) {
			const cur = this.f.manager.get_value() || "";
			const opts = [{ value: "", label: __("All areas") }].concat(d.managers.map((m) => ({ value: m.employee, label: `${m.name} (${m.areas.join(", ")})` })));
			this.f.manager.df.options = opts;
			this.f.manager.refresh();
			this.quiet = true;
			this.f.manager.set_value(cur).then(() => { this.quiet = false; });
			$(this.f.manager.wrapper).show();
		}
		const when = frappe.datetime.str_to_user;
		this.$(".sub").html(`<b>${esc(d.label)}</b> · ${d.areas.map((a) => esc(a.area)).join(", ") || __("no areas")} ·
			${__("figures from {0} to {1}", [when(d.from_date), when(d.to_date)])} · ${__("open complaints and crews: now")} ·
			${__("updated {0}", [moment(d.as_of).format("HH:mm")])}`);
		if (!d.areas.length) {
			this.$(".tiles, .cards").empty();
			this.$(".cards").html(`<div class="empty">${__("No team area has this Operations Manager. Set it on the team Area (Areas > Area 1-6 > Operations Manager).")}</div>`);
			this.$(".crews, .open").empty();
			return;
		}
		this.render_tiles();
		this.render_cards();
		this.render_tables();
	}

	render_tiles() {
		const t = this.data.totals;
		const tile = (v, l, s, cls) => `<div class="tile"><div class="v ${cls || ""}">${v}</div><div class="l">${l}</div>${s ? `<div class="s">${s}</div>` : ""}</div>`;
		this.$(".tiles").html([
			tile(t.open, __("Open complaints"), __("{0} to assign · {1} in work", [t.need_assign, t.wip])),
			tile(t.out_sla_open, __("Open, out of SLA"), __("older than {0} h", [this.data.sla_hours]), t.out_sla_open ? "red" : "green"),
			tile(t.received, __("Received"), __("in the dates")),
			tile(t.restored, __("Restored"), __("{0} in SLA · {1} out", [t.in_sla, t.out_sla])),
			tile(t.sla_pct == null ? "–" : t.sla_pct + "%", __("In SLA"), __("of restored"), t.sla_pct == null ? "" : t.sla_pct >= 90 ? "green" : t.sla_pct >= 75 ? "orange" : "red"),
			tile(oo_hms(t.mttr), __("Avg MTTR"), __("HH:MM:SS")),
			tile(t.crews_free, __("Crews free"), __("{0} people present of {1}", [t.present, t.members]), "green"),
			tile(t.crews_busy, __("Crews busy"), __("on a complaint now"), "orange"),
			tile(t.crews_single, __("Without partner"), __("splicer or assistant alone")),
		].join(""));
	}

	render_cards() {
		const esc = frappe.utils.escape_html;
		const html = this.data.areas.map((a) => {
			const done = a.in_sla + a.out_sla;
			const pin = done ? (a.in_sla * 100) / done : 0;
			return `<div class="acard ${this.area === a.area ? "on" : ""}" data-area="${esc(a.area)}">
				<h5><span>${esc(a.area)}</span><span class="text-muted" style="font-weight:400;font-size:12px">${esc(a.teams.join(", "))}</span></h5>
				<div class="who">${__("Area Manager")}: <b>${esc(a.area_manager || __("not set"))}</b>${a.area_manager_no ? ` · ${esc(a.area_manager_no)}` : ""}
					${a.operations_manager ? `<br>${__("Operations Manager")}: ${esc(a.operations_manager)}` : ""}</div>
				<div class="grid">
					<div><b>${a.open}</b><span>${__("open")}</span></div>
					<div><b class="${a.out_sla_open ? "red" : ""}">${a.out_sla_open}</b><span>${__("open, out of SLA")}</span></div>
					<div><b>${oo_hms(a.oldest)}</b><span>${__("oldest open")}</span></div>
					<div><b>${a.received}</b><span>${__("received")}</span></div>
					<div><b>${a.restored}</b><span>${__("restored")}</span></div>
					<div><b>${oo_hms(a.mttr)}</b><span>${__("avg MTTR")}</span></div>
				</div>
				<div class="slabar" title="${__("{0} in SLA, {1} out of SLA", [a.in_sla, a.out_sla])}"><i class="in" style="width:${pin}%"></i><i class="out" style="width:${done ? 100 - pin : 0}%"></i></div>
				<div class="slatxt"><span>${a.sla_pct == null ? __("nothing restored") : __("{0}% in SLA", [a.sla_pct])}</span><span>${__("{0} in · {1} out", [a.in_sla, a.out_sla])}</span></div>
				<div class="crewline">
					<span class="indicator-pill green">${__("{0} free", [a.crews_free])}</span>
					<span class="indicator-pill orange">${__("{0} busy", [a.crews_busy])}</span>
					<span class="indicator-pill gray">${__("{0} without partner", [a.crews_single])}</span>
					<span class="text-muted" style="font-size:11px;align-self:center">${__("{0}/{1} present", [a.present, a.members])}</span>
				</div>
			</div>`;
		}).join("");
		this.$(".cards").html(html);
		this.$(".acard").on("click", (e) => {
			const area = $(e.currentTarget).attr("data-area");
			this.area = this.area === area ? null : area;
			this.render_cards();
			this.render_tables();
		});
	}

	render_tables() {
		const d = this.data, esc = frappe.utils.escape_html;
		const link = (n) => `<a href="/app/complaint-information/${encodeURIComponent(n)}">${esc(n)}</a>`;
		const where = this.area ? ` · ${esc(this.area)} (${__("click the card again for all")})` : "";

		// crews: busy first within each team
		const crews = d.crews.filter((c) => !this.area || c.area === this.area);
		const pill = { free: ["green", __("Free")], busy: ["orange", __("Busy")], single: ["gray", __("Without partner")] };
		this.$(".crew-title").html(`${__("Crews today")} (${crews.length})${where}`);
		this.$(".crews").html(crews.length ? `<table class="t"><thead><tr><th>${__("Area")}</th><th>${__("Team")}</th><th>${__("Splicer")}</th>
			<th>${__("Assistant Splicer")}</th><th>${__("Status")}</th><th>${__("Working on")}</th><th>${__("Last location")}</th></tr></thead><tbody>
			${crews.map((c) => `<tr><td>${esc(c.area)}</td><td>${esc(c.team)}</td>
				<td>${c.splicer ? esc(c.splicer) : `<span class="text-muted">–</span>`}</td>
				<td>${c.assistant ? esc(c.assistant) : `<span class="text-muted">–</span>`}</td>
				<td><span class="indicator-pill ${(pill[c.status] || pill.single)[0]}">${(pill[c.status] || pill.single)[1]}</span></td>
				<td>${c.job ? `${link(c.job)}${c.job_site ? ` <span class="text-muted">${esc(c.job_site)}</span>` : ""}` : ""}</td>
				<td>${c.seen ? esc(moment(c.seen).format("HH:mm")) : `<span class="text-muted">${__("not today")}</span>`}</td></tr>`).join("")}
			</tbody></table>` : `<div class="empty">${__("No crew today: nobody of these teams is present or on a complaint.")}</div>`);

		// open complaints: Out of SLA first, then the oldest (server order)
		const open = d.open.filter((c) => !this.area || c.areas.includes(this.area));
		this.$(".open-title").html(`${__("Open complaints")} (${open.length}${d.open_more && !this.area ? ` + ${d.open_more}` : ""})${where}`);
		this.$(".open").html(open.length ? `<table class="t"><thead><tr><th>${__("Complaint")}</th><th>${__("Area")}</th><th>${__("Team")}</th>
			<th>${__("Building / link")}</th><th>${__("Operator")}</th><th>${__("Status")}</th><th>${__("Splicer")}</th><th>${__("Assistant Splicer")}</th>
			<th>${__("Received")}</th><th class="num">${__("Age")}</th><th>${__("SLA")}</th></tr></thead><tbody>
			${open.map((c) => `<tr><td>${link(c.name)}</td><td>${esc(c.areas.join(", "))}</td><td>${esc(c.team)}</td><td>${esc(c.site)}</td>
				<td>${esc(c.operator)}</td><td>${esc(c.state)}</td><td>${esc(c.splicer)}</td><td>${esc(c.rider)}</td>
				<td>${c.received ? esc(frappe.datetime.str_to_user(c.received)) : ""}</td><td class="num">${oo_hms(c.age)}</td>
				<td>${c.late ? `<span class="indicator-pill red">${__("Out")}</span>` : `<span class="indicator-pill green">${__("Within")}</span>`}</td></tr>`).join("")}
			</tbody></table>` : `<div class="empty">${__("No open complaints.")}</div>`);
	}
}
