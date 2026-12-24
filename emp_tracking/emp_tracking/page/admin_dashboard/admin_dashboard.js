// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Admin Dashboard (Desk page /app/admin-dashboard). Created 2026-12-22.
//
// User's request (2026-12-22): one Admin dashboard with the overall picture of the OverHead project,
// NOC and the Underground project.
//
// How this file works
//   One call (admin_dashboard.get_overview) returns the three sections (oh / noc / ug).
//   Top: period buttons and From / To dates, then one card per project (TABS) that is also its tab: the
//   card shows the project's headline figure and a short status line; clicking it opens that tab.
//   A tab shows, in groups:
//     Right now      four big figures, each with a bar of its share of the first one (the total)
//     In period      small figures for the chosen dates
//     Billing        money figures (only when the server sends them)
//     two panels     the "where" list (OH: pending sites; NOC: open per team area; UG: active per stage)
//                    and a ring (OH: sites completed; UG: trenching km; NOC: today's crews)
//   Clicking a figure opens the list with exactly those records (when the server sends a doctype).
//   Switching tabs redraws from the loaded data, no new call; the last tab is remembered in this browser
//   (localStorage "admin_dashboard_tab"). A section that failed or is not connected says so in its tab.
//   Kept simple on purpose: an earlier web overview was removed for being confusing (2026-12-16).
//
// Change log
//   2026-12-22  Created.
//   2026-12-22  Sections in tabs: OverHead Project / NOC / Underground (user: "give in tabs").
//   2026-12-22  From / To date pickers beside the period buttons (user: "give option to select date").
//   2026-12-22  UI redo (user: "make all dashboard ui better"): project cards as tabs with headline
//               figures, grouped figures (Right now / In period / Billing), share bars on the big
//               figures, % in the "where" lists, progress ring / crews panel, loading placeholders and
//               a proper "not connected" panel.
//   2026-12-22  Colour per tab (user: "give colour according to tabs"): OverHead blue, NOC violet (was
//               orange, the same as the warning figures), Underground teal.
//   2026-12-22  ...on the tab cards only (user: "for tabs, not for module"): each card always in its own
//               colour, the open one filled solid; the tab's content is no longer tinted (page accent
//               and tinted() removed).
//   2026-12-22  Company first (COMPANIES; user: "demo admin login ... 3 options IPtech, Infratech or
//               Autotech"): a picker with three cards; IPtech shows the OverHead + NOC tabs, Infratech the
//               Underground tab, Autotech "no dashboard yet". Kept for the browser session; "Change
//               company" (top right) shows the picker again. The Demo Admin role lands on this page.
//   2026-12-22  Areas tab for IPtech (user: "in dashboard consider these parameters too"): cable km,
//               sq km, teams, calls / SLA / reasons, workforce hours and leaves per team area; generic
//               s.strips and s.table (area_table) drawing.
// ---------------------------------------------------------------------------------------------

frappe.pages["admin-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Admin Dashboard"), single_column: true });

	// key in get_overview's answer, card / tab label, icon, colour, which big figure is the card's
	// headline, the "where" list title, and the right-hand panel
	const TABS = [
		{ key: "oh", label: __("OverHead Project"), icon: "radio-tower", tone: "blue", headline: 1,
			where: __("Where pending sites are"), panel: ring_panel },
		{ key: "noc", label: __("NOC"), icon: "monitor-cog", tone: "violet", headline: 0,
			where: __("Open complaints per team area"), panel: crews_panel },
		{ key: "ug", label: __("Underground Project"), icon: "layers", tone: "teal", headline: 1,
			where: __("Active sites per stage"), panel: ring_panel },
		// 2026-12-22: the user's maintenance parameters per team area (admin_dashboard.areas_section)
		{ key: "areas", label: __("Areas"), icon: "map", tone: "orange", headline: 0,
			where: __("Out of SLA calls by reason") },
	];
	// 2026-12-22: the company is picked first (user: "give 3 options IPtech, Infratech or Autotech and if
	// selected any then show its dashboard"). Which tabs each shows (user's choice, 2026-12-22): IPtech the
	// OverHead and NOC work, Infratech the Underground project, Autotech nothing yet.
	const COMPANIES = [
		{ key: "iptech", label: "RKBG IPTECH", short: "IPT", tone: "blue", tabs: ["oh", "noc", "areas"],
			sub: __("OverHead Project, NOC and Areas") },
		{ key: "infratech", label: "RKBG INFRATECH", short: "INF", tone: "teal", tabs: ["ug"],
			sub: __("Underground Project") },
		{ key: "autotech", label: "RKBG AUTOTECH", short: "AUT", tone: "violet", tabs: [],
			sub: __("No dashboard yet") },
	];
	const saved = localStorage.getItem("admin_dashboard_tab");
	// sessionStorage: kept while the browser tab is open, so each new login asks for the company again
	const saved_company = sessionStorage.getItem("admin_dashboard_company");
	const state = {
		period: "month",
		tab: TABS.some((t) => t.key === saved) ? saved : "oh",
		company: COMPANIES.find((c) => c.key === saved_company) || null,
		data: null,
	};
	const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
	// the tabs of the chosen company
	const visible_tabs = () => TABS.filter((t) => state.company && state.company.tabs.includes(t.key));

	const $root = $(`<div class="adm"></div>`).appendTo(page.main);
	if (!document.getElementById("adm-style")) $("head").append(ADM_STYLE);
	page.set_primary_action(__("Refresh"), () => load(1), "refresh");
	page.set_secondary_action(__("Change company"), () => show_picker(), "repeat");

	// The company picker: three big cards; shown until a company is chosen, and again from "Change company".
	// The choice is kept for this browser session only (sessionStorage "admin_dashboard_company").
	const $picker = $(`<div class="adm-picker">
		<h3>${__("Which company's dashboard?")}</h3>
		<p>${__("Pick a company to see its figures. You can change it any time from the top right.")}</p>
		<div class="pk-cards">${COMPANIES.map((c) => `<button class="pk tone-${c.tone}" data-c="${c.key}">
			<span class="pk-logo">${c.short}</span><span class="pk-name">${c.label}</span>
			<span class="pk-sub">${c.sub}</span></button>`).join("")}</div>
	</div>`).appendTo($root);
	$picker.on("click", ".pk", (e) => pick_company($(e.currentTarget).data("c")));

	function show_picker() {
		$picker.find(".pk").removeClass("on").filter(`[data-c="${(state.company || {}).key}"]`).addClass("on");
		$picker.show();
		$root.find(".adm-bar, .adm-cards, .adm-body").hide();
		page.set_title(__("Admin Dashboard"));
	}

	function pick_company(key) {
		state.company = COMPANIES.find((c) => c.key === key);
		sessionStorage.setItem("admin_dashboard_company", key);
		if (!state.company.tabs.includes(state.tab)) state.tab = state.company.tabs[0] || null;
		$picker.hide();
		$root.find(".adm-bar, .adm-cards, .adm-body").show();
		page.set_title(__("Admin Dashboard") + " · " + state.company.label);
		if (state.data) draw();
		else load(0);
	}

	const $bar = $(`<div class="adm-bar">
		<div class="seg">
			<button data-p="today">${__("Today")}</button>
			<button data-p="week">${__("This week")}</button>
			<button data-p="month">${__("This month")}</button>
		</div>
		<div class="dates">${frappe.utils.icon("calendar", "sm")}<span class="d-from"></span>
			<span class="sep">→</span><span class="d-to"></span></div>
		<div class="note"></div>
	</div>`).appendTo($root);
	const $cards = $(`<div class="adm-cards"></div>`).appendTo($root);
	const $body = $(`<div class="adm-body"></div>`).appendTo($root);

	$bar.on("click", ".seg button", (e) => {
		state.period = $(e.currentTarget).data("p");
		load(0);
	});
	$cards.on("click", ".pcard", (e) => {
		// placeholder cards (no data yet) have no tab key
		if (!state.data || !$(e.currentTarget).data("t")) return;
		state.tab = $(e.currentTarget).data("t");
		localStorage.setItem("admin_dashboard_tab", state.tab);
		draw();
	});

	// From / To date pickers. A period button fills them with its dates (filling_dates stops that from
	// counting as a change); picking a date loads that range.
	let filling_dates = false;
	const date_control = (cls, label) =>
		frappe.ui.form.make_control({
			parent: $bar.find(cls),
			df: { fieldtype: "Date", fieldname: cls.slice(3), placeholder: label, change: () => dates_changed() },
			render_input: true,
		});
	const from_ctrl = date_control(".d-from", __("From date"));
	const to_ctrl = date_control(".d-to", __("To date"));
	function dates_changed() {
		if (filling_dates) return;
		const from = from_ctrl.get_value();
		const to = to_ctrl.get_value();
		if (!from && !to) return;
		// same as the range on screen (e.g. the change event of fill_dates arriving late): nothing to load
		if (from === state.from_date && to === state.to_date) return;
		Object.assign(state, { period: "custom", from_date: from, to_date: to });
		load(0);
	}
	function fill_dates(from, to) {
		filling_dates = true;
		Promise.all([from_ctrl.set_value(from), to_ctrl.set_value(to)]).finally(() =>
			setTimeout(() => (filling_dates = false), 0)
		);
	}

	// refresh = 1 also skips the 5-minute cache of the Underground figures read from the UG site
	function load(refresh) {
		// no button is lit for picked dates (period "custom")
		$bar.find(".seg button").removeClass("on").filter(`[data-p="${state.period}"]`).addClass("on");
		$root.addClass("loading");
		if (!state.data) skeleton();
		const custom = state.period === "custom";
		frappe
			.xcall("emp_tracking.emp_tracking.page.admin_dashboard.admin_dashboard.get_overview", {
				period: state.period,
				refresh: refresh || 0,
				from_date: custom ? state.from_date || null : null,
				to_date: custom ? state.to_date || null : null,
			})
			.then((data) => {
				$bar.find(".note").html(
					`${frappe.utils.icon("clock", "xs")} ${__("Updated {0}", [esc(frappe.datetime.str_to_user(data.as_of).slice(0, -3))])}`
				);
				// the pickers always show the range the figures are for (the server fills a missing date)
				Object.assign(state, { from_date: data.from_date, to_date: data.to_date, data });
				fill_dates(data.from_date, data.to_date);
				draw();
			})
			.finally(() => $root.removeClass("loading"));
	}

	// Grey placeholders while the first answer is on its way
	function skeleton() {
		$cards.html(visible_tabs().map(() => `<div class="pcard sk"><i></i><i></i><i></i></div>`).join(""));
		$body.html(`<div class="adm-hero">${'<div class="card hcard sk"><i></i><i></i></div>'.repeat(4)}</div>
			<div class="card sk tall"><i></i><i></i><i></i></div>`);
	}

	function draw() {
		draw_cards();
		draw_tab();
	}

	// One card per project: headline figure + status line; it is also the tab button
	function draw_cards() {
		$cards.empty().attr("data-n", visible_tabs().length);
		for (const t of visible_tabs()) {
			const s = state.data[t.key] || {};
			const head = (s.tiles || [])[t.headline];
			let figure = "–";
			let line = "";
			if (s.error) line = `<span class="bad">${__("Could not load")}</span>`;
			else if (s.not_connected) line = `<span class="bad">${__("Not connected")}</span>`;
			else if (head) {
				figure = fmt(head);
				line = `${esc(head.label)}${status_line(t.key, s)}`;
			}
			$(`<div class="pcard tone-${t.tone} ${t.key === state.tab ? "on" : ""}" data-t="${t.key}">
				<div class="pc-top"><span class="chip">${frappe.utils.icon(t.icon, "md")}</span>
					<span class="pc-name">${t.label}</span></div>
				<div class="pc-val">${figure}</div>
				<div class="pc-line">${line}</div>
			</div>`).appendTo($cards);
		}
	}

	// The second half of a card's line: the figure that most needs attention
	function status_line(key, s) {
		const by = (label) => (s.tiles || []).find((x) => x.label === label);
		const pick = { oh: __("Completed sites"), noc: __("Out of SLA"), ug: __("Stage overdue"),
			areas: __("Teams available") }[key];
		const t = by(pick);
		if (!t) return "";
		return ` · <span class="tone-${t.tone}"><b>${fmt(t)}</b> ${esc(t.label.toLowerCase())}</span>`;
	}

	function draw_tab() {
		const t = visible_tabs().find((x) => x.key === state.tab);
		$body.empty();
		// a company without a dashboard yet (Autotech)
		if (!t) {
			return $(`<div class="adm-problem"><div class="pi">${frappe.utils.icon("chart-no-axes-column", "lg")}</div>
				<div class="pt">${__("No dashboard for {0} yet", [esc(state.company.label)])}</div>
				<div class="pd">${__("Its figures will show here once its project is set up.")}</div></div>`).appendTo($body);
		}
		const s = state.data[t.key] || {};
		const $head = $(`<div class="adm-head"><h4>${frappe.utils.icon(t.icon, "md")} ${t.label}</h4>
			<div class="links"></div></div>`).appendTo($body);
		for (const l of s.links || []) {
			$(`<a class="btn btn-default btn-xs">${esc(l.label)} ${frappe.utils.icon("arrow-up-right", "xs")}</a>`)
				.appendTo($head.find(".links"))
				.on("click", () => (l.url ? window.open(l.url, "_blank") : frappe.set_route(...l.route)));
		}
		if (s.error || s.not_connected) return problem(s);

		caption(__("Right now"));
		const $hero = $(`<div class="adm-hero"></div>`).appendTo($body);
		const tiles = s.tiles || [];
		const whole = typeof (tiles[0] || {}).value === "number" ? tiles[0].value : 0;
		tiles.forEach((x, i) => big(x, i ? whole : 0).appendTo($hero));

		if ((s.figures || []).length) {
			caption(__("In period"), `${frappe.datetime.str_to_user(state.data.from_date)} – ${frappe.datetime.str_to_user(state.data.to_date)}`);
			strip(s.figures);
		}
		if ((s.billing || []).length) {
			caption(__("Billing"));
			strip(s.billing, "money");
		}
		const $row = $(`<div class="adm-row"></div>`).appendTo($body);
		where(t.where, s.breakdown || []).appendTo($row);
		if (t.panel) t.panel(s, $row);
		if (s.source && s.source !== "this site") {
			$(`<div class="adm-src">${frappe.utils.icon("link", "xs")} ${__("Read from {0}", [esc(s.source)])}</div>`).appendTo($body);
		}
	}

	function caption(text, sub) {
		$(`<div class="adm-cap">${esc(text)}${sub ? ` <span>${esc(sub)}</span>` : ""}</div>`).appendTo($body);
	}

	function strip(items, cls) {
		const $m = $(`<div class="adm-minis card ${cls || ""}"></div>`).appendTo($body);
		items.forEach((x) => small(x).appendTo($m));
	}

	// A section that failed, or Underground without a connection
	function problem(s) {
		const $p = $(`<div class="adm-problem">
			<div class="pi">${frappe.utils.icon(s.error ? "triangle-alert" : "plug", "lg")}</div>
			<div class="pt">${s.error ? __("These figures could not be loaded") : __("Underground is not connected")}</div>
			<div class="pd">${
				s.error
					? esc(s.error)
					: __("The Underground app is not on this site. Enter the UG site's address and an API key in RKBG Settings > Underground to show its figures here.")
			}</div>
		</div>`).appendTo($body);
		if (s.not_connected && frappe.user.has_role("System Manager")) {
			$(`<button class="btn btn-primary btn-sm">${__("Open RKBG Settings")}</button>`)
				.appendTo($p)
				.on("click", () => frappe.set_route("Form", "EVision Settings"));
		}
	}

	// Ring of done / total (OH: sites completed; UG: trenching km)
	function ring_panel(s, $row) {
		const p = s.progress;
		if (!p) return;
		const pct = p.total ? Math.round((100 * p.done) / p.total) : 0;
		const num = (v) => `${format_number(v || 0, null, p.unit ? 1 : 0)}${p.unit ? " " + esc(p.unit) : ""}`;
		$(`<div class="card adm-side">
			<h6>${esc(p.label)}</h6>
			<div class="ring" style="--p:${pct}"><div><b>${pct}%</b><span>${__("done")}</span></div></div>
			<div class="legend">
				<div><i class="dot done"></i>${esc(p.done_label)}<b>${num(p.done)}</b></div>
				<div><i class="dot left"></i>${esc(p.left_label)}<b>${num(Math.max((p.total || 0) - (p.done || 0), 0))}</b></div>
				<div class="tot">${__("Total")}<b>${num(p.total)}</b></div>
			</div>
		</div>`).appendTo($row);
	}

	// NOC: today's crews as one stacked bar plus counts
	function crews_panel(s, $row) {
		const c = s.crews;
		const $c = $(`<div class="card adm-side"><h6>${__("Crews today")}</h6></div>`).appendTo($row);
		if (!c) return $c.append(`<div class="empty">${__("Could not be read.")}</div>`);
		const parts = [
			[__("Free"), c.free, "green"],
			[__("Busy on a complaint"), c.busy, "orange"],
			[__("Without a partner"), c.single, "none"],
		];
		const all = parts.reduce((n, x) => n + (x[1] || 0), 0);
		$c.append(
			`<div class="stack">${
				all ? parts.map(([l, v, tone]) => (v ? `<span class="tone-${tone}" style="flex:${v}" title="${esc(l)}: ${v}"></span>` : "")).join("") : "<span class='zero'></span>"
			}</div>`
		);
		const $l = $(`<div class="legend"></div>`).appendTo($c);
		parts.forEach(([label, value, tone]) =>
			$l.append(`<div><i class="dot tone-${tone}"></i>${label}<b>${value || 0}</b></div>`)
		);
		$l.append(`<div class="tot">${__("Members present")}<b>${c.present} / ${c.members}</b></div>`);
	}

	function fmt(t) {
		if (typeof t.value === "string") return esc(t.value);
		return t.money ? format_currency(t.value || 0, "INR", 0) : format_number(t.value || 0, null, 0);
	}

	function clickable($el, t) {
		if (!t.doctype) return $el;
		return $el.addClass("link").attr("title", __("Open the list")).on("click", () => {
			frappe.route_options = Object.assign({}, t.filters || {});
			frappe.set_route("List", t.doctype);
		});
	}

	// Big figure; `whole` > 0 draws a bar of its share of the section's first figure
	function big(t, whole) {
		const pct = whole && typeof t.value === "number" ? Math.min(100, Math.round((100 * t.value) / whole)) : null;
		return clickable(
			$(`<div class="card hcard tone-${t.tone || "none"}">
				<div class="hl">${esc(t.label)}${t.doctype ? `<span class="go">${frappe.utils.icon("arrow-up-right", "xs")}</span>` : ""}</div>
				<div class="hv">${fmt(t)}</div>
				<div class="hs">${esc(t.sub || "")}</div>
				${pct != null ? `<div class="track"><i style="width:${pct}%"></i></div>` : ""}
			</div>`),
			t
		);
	}

	function small(t) {
		return clickable(
			$(`<div class="mini tone-${t.tone || "none"}">
				<div class="ml">${esc(t.label)}</div>
				<div class="mv">${fmt(t)}</div>
				<div class="ms">${esc(t.sub || "")}</div>
			</div>`),
			t
		);
	}

	// One "where" list: label, a bar against the biggest value, the count and its share of all rows
	function where(title, rows) {
		const total = rows.reduce((n, r) => n + (r.value || 0), 0);
		const $w = $(`<div class="card adm-where"><h6>${esc(title)}${total ? ` <small>${format_number(total, null, 0)}</small>` : ""}</h6></div>`);
		if (!rows.length) return $w.append(`<div class="empty">${__("Nothing to show.")}</div>`);
		const max = Math.max(...rows.map((r) => r.value), 1);
		rows.forEach((r) =>
			clickable(
				$(`<div class="brow tone-${r.tone || "blue"}">
					<span class="bn">${esc(r.label)}${r.sub ? ` <em>${esc(r.sub)}</em>` : ""}</span>
					<span class="bt"><i style="width:${Math.round((100 * r.value) / max)}%"></i></span>
					<b>${format_number(r.value, null, 0)}</b>
					<span class="bp">${total ? Math.round((100 * r.value) / total) : 0}%</span>
				</div>`),
				r
			).appendTo($w)
		);
		return $w;
	}

	// a remembered company opens its dashboard straight away; otherwise the picker comes first
	if (state.company) pick_company(state.company.key);
	else show_picker();
};

// Styles use Frappe's CSS variables, so light and dark themes both work (same family as the OH dashboards).
const ADM_STYLE = `<style id="adm-style">
	.adm { --r:14px; --card:var(--card-bg, var(--fg-color, #fff)); --line:var(--border-color, #e5e7eb);
		--muted:var(--text-muted, #6b7280); --shadow:0 1px 2px rgba(16,24,40,.04), 0 1px 3px rgba(16,24,40,.06);
		padding-bottom:40px; }
	.adm .tone-blue { --tone:#2563eb; } .adm .tone-green { --tone:#16a34a; } .adm .tone-orange { --tone:#d97706; }
	.adm .tone-red { --tone:#dc2626; } .adm .tone-none { --tone:#64748b; }
	.adm .tone-violet { --tone:#7c3aed; } .adm .tone-teal { --tone:#0d9488; }
	/* 2026-12-22: tab cards in their own colour (user: "colour for tabs, not for module"): each card tinted
	   with a coloured top edge; the open card filled solid with white text */
	.adm .pcard[data-t] { border-color:color-mix(in srgb, var(--tone) 35%, var(--line)) !important; border-top:4px solid var(--tone) !important;
		background:linear-gradient(135deg, color-mix(in srgb, var(--tone) 12%, var(--card)) 0%, color-mix(in srgb, var(--tone) 4%, var(--card)) 100%) !important; }
	.adm .pcard[data-t] .pc-name { color:var(--tone); }
	.adm .pcard.on { background:linear-gradient(135deg, var(--tone) 0%, color-mix(in srgb, var(--tone) 80%, #000) 100%) !important;
		border-color:var(--tone) !important; color:#fff; box-shadow:0 8px 22px color-mix(in srgb, var(--tone) 35%, transparent) !important; }
	.adm .pcard.on .pc-name, .adm .pcard.on .pc-val, .adm .pcard.on .pc-line, .adm .pcard.on .pc-line * { color:#fff !important; }
	.adm .pcard.on .chip { background:rgba(255,255,255,.2); } .adm .pcard.on .chip svg { stroke:#fff; }
	.adm .pcard.on .pc-line .bad { background:rgba(255,255,255,.2); padding:1px 8px; border-radius:6px; }
	.adm.loading .adm-body, .adm.loading .adm-cards { opacity:.55; transition:opacity .2s; }

	/* toolbar */
	.adm-bar { display:flex; flex-wrap:wrap; align-items:center; gap:12px; margin:8px 0 16px; }
	.adm-bar .seg { display:inline-flex; padding:3px; gap:2px; border-radius:10px; background:var(--control-bg, rgba(0,0,0,.04)); }
	.adm-bar .seg button { border:0; background:transparent; border-radius:8px; padding:6px 14px; font-size:12.5px; color:var(--muted); font-weight:500; }
	.adm-bar .seg button:hover { color:var(--text-color); }
	.adm-bar .seg button.on { background:var(--card); color:var(--text-color); box-shadow:var(--shadow); }
	.adm-bar .dates { display:flex; align-items:center; gap:6px; color:var(--muted); }
	.adm-bar .dates .frappe-control { margin:0; width:132px; }
	.adm-bar .dates .control-label, .adm-bar .dates .help-box { display:none; }
	.adm-bar .dates input { height:30px; font-size:12.5px; }
	.adm-bar .note { margin-left:auto; font-size:12px; color:var(--muted); display:flex; align-items:center; gap:5px; }

	/* 2026-12-22: company picker */
	.adm-picker { max-width:900px; margin:40px auto; text-align:center; }
	.adm-picker h3 { font-size:22px; font-weight:700; margin:0 0 6px; }
	.adm-picker p { color:var(--muted); margin:0 0 26px; }
	.adm-picker .pk-cards { display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:18px; }
	.adm-picker .pk { display:flex; flex-direction:column; align-items:center; gap:8px; padding:28px 16px 24px; cursor:pointer;
		border-radius:18px; border:1px solid color-mix(in srgb, var(--tone) 30%, var(--line)); border-top:5px solid var(--tone);
		background:linear-gradient(160deg, color-mix(in srgb, var(--tone) 12%, var(--card)) 0%, var(--card) 70%);
		box-shadow:var(--shadow); transition:transform .15s, box-shadow .15s; }
	.adm-picker .pk:hover, .adm-picker .pk.on { transform:translateY(-3px);
		box-shadow:0 10px 26px color-mix(in srgb, var(--tone) 25%, transparent); }
	.adm-picker .pk-logo { width:64px; height:64px; border-radius:16px; display:grid; place-items:center; font-weight:800;
		font-size:18px; letter-spacing:.5px; color:#fff; background:var(--tone); }
	.adm-picker .pk-name { font-size:16px; font-weight:700; color:var(--text-color); }
	.adm-picker .pk-sub { font-size:12.5px; color:var(--muted); }
	@media (max-width: 760px) { .adm-picker .pk-cards { grid-template-columns:1fr; } }

	/* project cards = tabs */
	.adm-cards { display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); gap:14px; margin-bottom:22px; }
	.adm-cards[data-n="2"] { grid-template-columns:repeat(2, minmax(0,1fr)); }
	.adm-cards[data-n="1"] { grid-template-columns:minmax(0,420px); }
	.adm-cards[data-n="0"] { display:none; }
	.adm .pcard { position:relative; cursor:pointer; padding:16px 18px; border-radius:var(--r); border:1px solid var(--line);
		background:var(--card); box-shadow:var(--shadow); transition:transform .15s, box-shadow .15s, border-color .15s; }
	.adm .pcard:hover { transform:translateY(-2px); box-shadow:0 8px 20px rgba(16,24,40,.08); }
	.adm .pcard.on { border-color:var(--tone);
		background:linear-gradient(135deg, color-mix(in srgb, var(--tone) 10%, var(--card)) 0%, var(--card) 60%);
		box-shadow:0 0 0 3px color-mix(in srgb, var(--tone) 16%, transparent); }
	.adm .pc-top { display:flex; align-items:center; gap:10px; }
	.adm .chip { width:34px; height:34px; border-radius:10px; display:grid; place-items:center;
		background:color-mix(in srgb, var(--tone) 14%, transparent); color:var(--tone); }
	.adm .chip svg { stroke:var(--tone); }
	.adm .pc-name { font-weight:600; font-size:14px; }
	.adm .pc-val { font-size:30px; font-weight:700; margin-top:10px; letter-spacing:-.5px; font-variant-numeric:tabular-nums; }
	.adm .pc-line { font-size:12.5px; color:var(--muted); min-height:18px; }
	.adm .pc-line b { color:var(--tone); }
	.adm .pc-line span[class^="tone-"] { color:var(--muted); }
	.adm .pc-line .bad { color:#dc2626; font-weight:500; }

	/* tab body */
	.adm-head { display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; margin-bottom:6px; }
	.adm-head h4 { margin:0; font-size:17px; font-weight:650; display:flex; align-items:center; gap:8px; }
	.adm-head .links { display:flex; gap:8px; }
	.adm-head .links .btn { display:inline-flex; align-items:center; gap:4px; }
	.adm-cap { font-size:11px; font-weight:600; letter-spacing:.6px; text-transform:uppercase; color:var(--muted); margin:18px 0 8px; }
	.adm-cap span { text-transform:none; letter-spacing:0; font-weight:400; margin-left:6px; }
	.adm .card { border:1px solid var(--line); border-radius:var(--r); background:var(--card); padding:16px 18px; min-width:0; box-shadow:var(--shadow); }
	.adm .card h6 { margin:0 0 12px; font-size:13.5px; font-weight:600; }
	.adm .card h6 small { color:var(--muted); font-weight:400; margin-left:6px; }
	.adm-hero { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:14px; }
	.adm .hcard { position:relative; overflow:hidden; padding:16px 18px;
		background:linear-gradient(135deg, color-mix(in srgb, var(--tone) 9%, var(--card)) 0%, var(--card) 55%); }
	.adm .hcard::before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:var(--tone); }
	.adm .hcard .hl { font-size:12.5px; color:var(--muted); font-weight:500; display:flex; justify-content:space-between; }
	.adm .hcard .go { opacity:0; transition:opacity .15s; } .adm .hcard .go svg { stroke:var(--tone); }
	.adm .hcard.link:hover .go { opacity:1; }
	.adm .hcard .hv { font-size:28px; font-weight:700; margin-top:4px; letter-spacing:-.4px; font-variant-numeric:tabular-nums; }
	.adm .hcard .hs { font-size:12px; color:var(--muted); min-height:16px; }
	.adm .hcard .track { height:6px; border-radius:6px; margin-top:10px; overflow:hidden; background:color-mix(in srgb, var(--tone) 14%, transparent); }
	.adm .hcard .track i { display:block; height:100%; border-radius:6px; background:var(--tone); transition:width .6s ease; }
	.adm .link { cursor:pointer; }
	.adm .hcard.link:hover { border-color:color-mix(in srgb, var(--tone) 45%, var(--line)); transform:translateY(-1px); }
	.adm-minis { display:grid; grid-template-columns:repeat(auto-fit, minmax(160px,1fr)); padding:0 !important; overflow:hidden; }
	.adm-table { padding:0 !important; overflow-x:auto; margin-bottom:6px; }
	.adm-table table { width:100%; border-collapse:collapse; font-size:12.5px; }
	.adm-table th { background:var(--subtle-fg); color:var(--muted); font-weight:600; font-size:11.5px; padding:8px 10px; text-align:left; white-space:normal; min-width:80px; vertical-align:bottom; }
	.adm-table td { padding:7px 10px; border-top:1px solid var(--line); white-space:nowrap; }
	.adm-table .n { text-align:right; font-variant-numeric:tabular-nums; }
	.adm-table tr.tot td { font-weight:700; background:color-mix(in srgb, #d97706 7%, var(--card)); }
	.adm-minis.money { background:linear-gradient(90deg, color-mix(in srgb, #16a34a 5%, var(--card)), var(--card)); }
	.adm .mini { padding:12px 18px; border-left:1px solid var(--line); min-width:0; }
	.adm .mini:first-child { border-left:0; }
	.adm .mini.link:hover { background:color-mix(in srgb, var(--tone) 7%, transparent); }
	.adm .mini .ml { font-size:11.5px; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
	.adm .mini .mv { font-size:19px; font-weight:650; color:var(--tone); font-variant-numeric:tabular-nums; }
	.adm .mini.tone-none .mv { color:var(--text-color); }
	.adm .mini .ms { font-size:11px; color:var(--muted); }

	/* where list + side panel */
	.adm-row { display:grid; grid-template-columns:minmax(0,2fr) minmax(0,1fr); gap:14px; margin-top:18px; }
	.adm-row > .card:only-child { grid-column:1 / -1; }
	.adm-where .brow { display:grid; grid-template-columns:minmax(120px, 36%) 1fr 56px 40px; gap:12px; align-items:center;
		padding:6px 8px; margin:0 -8px; border-radius:8px; font-size:12.5px; }
	.adm-where .brow.link:hover { background:var(--control-bg, rgba(0,0,0,.04)); }
	.adm-where .brow em { font-style:normal; color:var(--muted); font-size:11.5px; }
	.adm-where .bt { height:10px; border-radius:5px; background:var(--control-bg, rgba(0,0,0,.05)); overflow:hidden; }
	.adm-where .bt i { display:block; height:100%; background:var(--tone); border-radius:5px; transition:width .6s ease; }
	.adm-where .brow b { text-align:right; font-variant-numeric:tabular-nums; }
	.adm-where .bp { text-align:right; color:var(--muted); font-size:11.5px; font-variant-numeric:tabular-nums; }
	.adm-side { display:flex; flex-direction:column; }
	.adm-side .ring { --p:0; width:150px; height:150px; border-radius:50%; margin:6px auto 16px; display:grid; place-items:center;
		background:conic-gradient(#16a34a calc(var(--p) * 1%), color-mix(in srgb, #d97706 22%, transparent) 0); }
	.adm-side .ring > div { width:112px; height:112px; border-radius:50%; background:var(--card); display:flex; flex-direction:column;
		align-items:center; justify-content:center; }
	.adm-side .ring b { font-size:26px; font-weight:700; } .adm-side .ring span { font-size:11.5px; color:var(--muted); }
	.adm-side .stack { display:flex; gap:3px; height:14px; border-radius:7px; overflow:hidden; margin:4px 0 14px; background:var(--line); }
	.adm-side .stack span { display:block; background:var(--tone); min-width:4px; } .adm-side .stack .zero { flex:1; background:var(--line); }
	.adm-side .legend > div { display:flex; align-items:center; gap:8px; padding:7px 0; border-bottom:1px solid var(--line); font-size:12.5px; }
	.adm-side .legend > div:last-child { border-bottom:0; }
	.adm-side .legend b { margin-left:auto; font-variant-numeric:tabular-nums; }
	.adm-side .legend .tot { color:var(--muted); }
	.adm-side .dot { width:10px; height:10px; border-radius:3px; flex:none; background:var(--tone); }
	.adm-side .dot.done { background:#16a34a; } .adm-side .dot.left { background:color-mix(in srgb, #d97706 45%, transparent); }

	/* states */
	.adm .empty { color:var(--muted); font-size:12.5px; padding:20px 0; text-align:center; }
	.adm-problem { margin-top:14px; padding:36px 20px; text-align:center; border:1px dashed var(--line); border-radius:var(--r); }
	.adm-problem .pi { color:var(--muted); margin-bottom:8px; }
	.adm-problem .pt { font-weight:600; font-size:15px; }
	.adm-problem .pd { color:var(--muted); font-size:13px; max-width:520px; margin:6px auto 14px; }
	.adm-src { margin-top:10px; font-size:11.5px; color:var(--muted); display:flex; align-items:center; gap:4px; }
	.adm .sk { cursor:default; }
	.adm .sk i { display:block; height:12px; border-radius:6px; margin:8px 0; width:60%;
		background:linear-gradient(90deg, var(--line) 25%, color-mix(in srgb, var(--line) 40%, transparent) 50%, var(--line) 75%);
		background-size:200% 100%; animation:adm-sh 1.2s infinite; }
	.adm .sk i:nth-child(2) { height:24px; width:40%; } .adm .sk.tall { margin-top:18px; height:180px; }
	@keyframes adm-sh { from { background-position:200% 0; } to { background-position:-200% 0; } }

	@media (max-width: 1100px) { .adm-hero { grid-template-columns:repeat(2, minmax(0,1fr)); } }
	@media (max-width: 900px) { .adm-cards { grid-template-columns:1fr; } .adm-row { grid-template-columns:1fr; }
		.adm-bar .note { margin-left:0; } }
</style>`;
