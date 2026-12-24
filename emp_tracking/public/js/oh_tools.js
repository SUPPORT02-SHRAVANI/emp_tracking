// ---------------------------------------------------------------------------------------------
// OverHead Project desk tools (window.oh). Created 2026-12-10.
//
// User's request (2026-12-10): "in the OverHead project make a sites dashboard (new, pending ...)
// and a separate billing dashboard; on every report / data give an 'Export in Excel' option on top;
// and where an image can be uploaded, give a 'Paste image' option".
//
// How this file works
//   Loaded on every desk page through app_include_js in hooks.py (a plain file, no bench build).
//
//   1. oh.board(wrapper, cfg): the renderer of the Sites and Billing dashboards
//      (ftth/page/oh_sites_dashboard, ftth/page/oh_billing_dashboard). The page's filters sit in the
//      page header; one server call (cfg.method, see emp_tracking/ftth/dashboards.py) returns the
//      tiles, charts and the grouped table. A tile, a chart chip or a table number opens the FTTH
//      Work Order list with exactly those sites. "Export to Excel" (top right) downloads the same
//      figures plus one row per site (dashboards.export_board).
//
//   2. "Export to Excel" button on top of the OverHead lists and reports (oh_watch_routes):
//      - List / Report view of an OverHead doctype (module FTTH, or one of OH_EXTRA_DOCTYPES):
//        "Export to Excel" > "Columns on screen" / "All fields". Both use Frappe's own
//        frappe.desk.reportview.export_query with the list's current filters and sort, so Frappe's
//        export permission and row permissions apply. Shown only to users who may export.
//      - Query / Script reports of module FTTH (or on an OverHead doctype): the button opens the
//        report's own Export dialog (Excel / CSV).
//
//   3. "Paste Image" in every upload dialog (Attach / Attach Image fields, form attachments):
//      - a "Paste Image" button among the upload sources (Frappe's FileUploader.UploadOptions
//        extension point) that reads an image copied to the clipboard;
//      - Ctrl+V while the upload dialog is open adds a copied image (or screenshot) directly.
//      The image is then uploaded like any picked file. frappe.ui.FileUploader is extended (a
//      subclass), not edited, so Frappe updates keep working.
//
// Change log
//   2026-12-10  Created: oh.board(), Export to Excel on OverHead lists / reports, Paste Image.
//   2026-12-10  Dashboards redesigned (user: "too much, make it look beautiful"): 4 hero cards with
//               progress bars, one strip of small figures, a stacked status bar, labelled bar lists
//               instead of charts with cut-off labels, all-zero table columns hidden; count text
//               no longer shows raw HTML (oh.fmt uses format_number).
//   2026-12-19  Drill-down boxes (render_drill) in place of the big cards when the server sends
//               "drill" (Sites Dashboard: Total / Pending / Completed / RFS and their breakdowns).
// ---------------------------------------------------------------------------------------------

frappe.provide("oh");

// Doctypes outside module FTTH that are on the OverHead Project menu (Master Data, Network,
// Fiber Store), so their lists also get "Export to Excel".
const OH_MODULES = new Set(["FTTH"]);
const OH_EXTRA_DOCTYPES = new Set([
	"Area", "GIS Node", "Site", "Network Link", "Maintenance Team", "Maintenance Vendor",
	"KMZ Upload", "Stock Entry",
]);

oh.is_overhead_doctype = function (doctype) {
	if (!doctype) return false;
	if (OH_EXTRA_DOCTYPES.has(doctype)) return true;
	const meta = frappe.get_meta(doctype);
	return Boolean(meta && OH_MODULES.has(meta.module));
};

// =============================================================================================
// 1. Dashboards
// =============================================================================================

const OH_BOARD_STYLE = `<style id="oh-board-style">
	.ohb { --ohb-r: 14px; --ohb-card: var(--card-bg, var(--fg-color, #fff)); --ohb-line: var(--border-color, #e5e7eb);
		--ohb-muted: var(--text-muted, #6b7280); --ohb-shadow: 0 1px 2px rgba(16,24,40,.04), 0 1px 3px rgba(16,24,40,.06);
		padding-bottom: 32px; }
	.ohb .tone-blue { --tone:#2563eb; } .ohb .tone-green { --tone:#16a34a; } .ohb .tone-orange { --tone:#d97706; }
	.ohb .tone-red { --tone:#dc2626; } .ohb .tone-none { --tone:#64748b; }

	/* toolbar: quick ranges + count */
	.ohb .toolbar { display:flex; flex-wrap:wrap; align-items:center; gap:10px; margin:6px 0 16px; }
	.ohb .seg { display:inline-flex; padding:3px; gap:2px; border-radius:10px; background:var(--control-bg, rgba(0,0,0,.04)); }
	.ohb .seg button { border:0; background:transparent; border-radius:8px; padding:5px 12px; font-size:12.5px;
		color:var(--ohb-muted); font-weight:500; transition:background .15s, color .15s; }
	.ohb .seg button:hover { color:var(--text-color); }
	.ohb .seg button.on { background:var(--ohb-card); color:var(--text-color); box-shadow:var(--ohb-shadow); }
	.ohb .toolbar .note { margin-left:auto; font-size:12.5px; color:var(--ohb-muted); }
	.ohb .toolbar .note b { color:var(--text-color); font-weight:600; }

	.ohb .card { border:1px solid var(--ohb-line); border-radius:var(--ohb-r); background:var(--ohb-card);
		box-shadow:var(--ohb-shadow); padding:16px 18px; min-width:0; }
	.ohb .card h6 { margin:0 0 14px; font-size:13.5px; font-weight:600; color:var(--text-color); }
	.ohb .card h6 small { font-weight:400; color:var(--ohb-muted); margin-left:6px; font-size:12px; }

	/* hero cards */
	.ohb .hero { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:14px; margin-bottom:14px; }
	.ohb .hcard { position:relative; overflow:hidden; padding:18px 20px 16px;
		background:linear-gradient(135deg, color-mix(in srgb, var(--tone) 9%, var(--ohb-card)) 0%, var(--ohb-card) 55%); }
	.ohb .hcard::before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:var(--tone); }
	.ohb .hcard .hl { font-size:12.5px; font-weight:500; color:var(--ohb-muted); display:flex; align-items:center; gap:6px; }
	.ohb .hcard .hv { font-size:30px; font-weight:700; line-height:1.15; margin-top:6px; color:var(--text-color);
		letter-spacing:-.5px; font-variant-numeric:tabular-nums; overflow-wrap:anywhere; }
	.ohb .hcard .hs { font-size:12px; color:var(--ohb-muted); margin-top:4px; min-height:16px; }
	.ohb .hcard .track { height:6px; border-radius:6px; background:color-mix(in srgb, var(--tone) 14%, transparent); margin-top:12px; overflow:hidden; }
	.ohb .hcard .track i { display:block; height:100%; border-radius:6px; background:var(--tone); transition:width .5s ease; }
	.ohb .link { cursor:pointer; transition:transform .15s, box-shadow .15s, border-color .15s; }
	.ohb .hcard.link:hover { transform:translateY(-2px); box-shadow:0 6px 16px rgba(16,24,40,.08); border-color:color-mix(in srgb, var(--tone) 40%, var(--ohb-line)); }
	.ohb .hcard .go { position:absolute; right:16px; top:16px; opacity:0; color:var(--tone); transition:opacity .15s; font-size:14px; }
	.ohb .hcard.link:hover .go { opacity:1; }
	/* 2026-12-19: drill-down path above the boxes (render_drill) */
	.ohb .drill-path { grid-column:1 / -1; display:flex; flex-wrap:wrap; align-items:center; gap:6px; font-size:13px; color:var(--ohb-muted); }
	.ohb .drill-path a { cursor:pointer; color:var(--primary, #2563eb); }
	.ohb .drill-path a:hover { text-decoration:underline; }
	.ohb .drill-path b { color:var(--text-color); font-weight:600; }
	.ohb .drill-path .open-list { margin-left:auto; font-size:12.5px; }

	/* small figures */
	.ohb .minis { display:grid; grid-template-columns:repeat(auto-fit, minmax(150px,1fr)); padding:0; margin-bottom:14px; }
	.ohb .mini { padding:12px 18px; border-left:1px solid var(--ohb-line); min-width:0; }
	.ohb .mini:first-child { border-left:0; }
	.ohb .mini.link:hover { background:color-mix(in srgb, var(--tone) 6%, transparent); }
	.ohb .mini .ml { font-size:11.5px; color:var(--ohb-muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
	.ohb .mini .mv { font-size:19px; font-weight:650; color:var(--tone); margin-top:2px; font-variant-numeric:tabular-nums; }
	.ohb .mini .ms { font-size:11px; color:var(--ohb-muted); }
	.ohb .mini.tone-none .mv { color:var(--text-color); }

	/* chart cards */
	.ohb .charts { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:14px; margin-bottom:14px; }
	.ohb .charts .wide { grid-column:1 / -1; }
	.ohb .empty { color:var(--ohb-muted); font-size:12.5px; padding:28px 0; text-align:center; }

	/* stacked status bar */
	.ohb .stack { display:flex; height:16px; border-radius:8px; overflow:hidden; gap:2px; background:var(--ohb-line); }
	.ohb .stack span { display:block; height:100%; min-width:3px; transition:filter .15s; }
	.ohb .stack span.link:hover { filter:brightness(.9); }
	.ohb .legend { display:flex; flex-wrap:wrap; gap:6px 10px; margin-top:14px; }
	.ohb .legend .li { display:flex; align-items:center; gap:8px; padding:6px 12px; border-radius:10px;
		border:1px solid var(--ohb-line); font-size:12.5px; color:var(--text-color); background:transparent; }
	.ohb .legend .li.link:hover { border-color:var(--ohb-muted); }
	.ohb .legend .dot { width:10px; height:10px; border-radius:3px; flex:none; }
	.ohb .legend .li b { font-weight:650; font-variant-numeric:tabular-nums; }
	.ohb .legend .li em { font-style:normal; color:var(--ohb-muted); font-size:11.5px; }

	/* horizontal bars */
	.ohb .hbars { display:flex; flex-direction:column; gap:4px; }
	.ohb .hrow { display:grid; grid-template-columns:minmax(110px, 38%) 1fr auto; align-items:center; gap:12px;
		padding:6px 8px; margin:0 -8px; border-radius:8px; }
	.ohb .hrow.link:hover { background:var(--control-bg, rgba(0,0,0,.04)); }
	.ohb .hrow .hn { font-size:12.5px; color:var(--text-color); line-height:1.3; }
	.ohb .hrow .ht { height:10px; border-radius:5px; background:var(--control-bg, rgba(0,0,0,.05)); overflow:hidden; }
	.ohb .hrow .ht i { display:block; height:100%; border-radius:5px; transition:width .5s ease; }
	.ohb .hrow .hv { font-size:13px; font-weight:650; text-align:right; min-width:64px; font-variant-numeric:tabular-nums; }
	.ohb .hrow .hv em { font-style:normal; font-weight:400; color:var(--ohb-muted); font-size:11.5px; margin-left:4px; }
	.ohb .hrow.zero .hn, .ohb .hrow.zero .hv { color:var(--ohb-muted); font-weight:400; }

	/* table */
	.ohb .tbl-head { display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; margin-bottom:12px; }
	.ohb .tbl-head h6 { margin:0; }
	.ohb .tbl-head .per { display:flex; align-items:center; gap:8px; font-size:12px; color:var(--ohb-muted); margin:0; }
	.ohb .tbl-head select { width:auto; height:30px; font-size:12.5px; padding:2px 28px 2px 10px; border-radius:8px; }
	.ohb .tbl-wrap { overflow:auto; max-height:70vh; margin:0 -18px -16px; border-top:1px solid var(--ohb-line); }
	.ohb table.sum { width:100%; border-collapse:separate; border-spacing:0; font-size:13px; font-variant-numeric:tabular-nums; }
	.ohb table.sum th { position:sticky; top:0; z-index:1; background:var(--subtle-fg, var(--ohb-card)); white-space:nowrap;
		font-size:11px; font-weight:600; text-transform:uppercase; letter-spacing:.4px; color:var(--ohb-muted);
		padding:10px 14px; border-bottom:1px solid var(--ohb-line); text-align:right; }
	.ohb table.sum td { padding:9px 14px; border-bottom:1px solid var(--ohb-line); text-align:right; white-space:nowrap; }
	.ohb table.sum th.t, .ohb table.sum td.t { text-align:left; white-space:normal; min-width:150px; padding-left:18px; }
	.ohb table.sum td.t { font-weight:500; }
	.ohb table.sum tbody tr:hover td { background:var(--control-bg, rgba(0,0,0,.03)); }
	.ohb table.sum tfoot td { position:sticky; bottom:0; background:var(--ohb-card); font-weight:700; border-top:1px solid var(--ohb-line); border-bottom:0; }
	.ohb table.sum a.n { color:inherit; text-decoration:none; }
	.ohb table.sum a.n:hover { color:var(--primary, #2563eb); text-decoration:underline; }
	.ohb table.sum .zero { color:var(--text-light, #c0c4cc); }

	.ohb.loading .hero, .ohb.loading .minis, .ohb.loading .charts, .ohb.loading .table-card { opacity:.45; transition:opacity .2s; }
	@media (max-width: 1100px) { .ohb .hero { grid-template-columns:repeat(2, minmax(0,1fr)); } }
	@media (max-width: 760px) {
		.ohb .charts { grid-template-columns:1fr; }
		.ohb .hcard .hv { font-size:24px; }
		.ohb .mini { border-left:0; border-top:1px solid var(--ohb-line); }
		.ohb .toolbar .note { margin-left:0; }
	}
</style>`;

// Number or rupee amount as shown on the board (plain text: frappe.format() wraps numbers in a <div>).
oh.fmt = function (value, money) {
	if (money) return format_currency(value || 0, "INR", 0);
	return format_number(value || 0, null, 0);
};

// Opens the FTTH Work Order list with these filters ({field: value | [operator, value]}).
oh.open_sites = function (filters) {
	frappe.route_options = Object.assign({}, filters || {});
	frappe.set_route("List", "FTTH Work Order");
};

// Quick date ranges: [key, label, () => [from, to]]
const OH_RANGES = [
	["all", __("All time"), () => [null, null]],
	["month", __("This month"), () => [frappe.datetime.month_start(), frappe.datetime.get_today()]],
	["3m", __("Last 3 months"), () => [frappe.datetime.add_months(frappe.datetime.get_today(), -3), frappe.datetime.get_today()]],
	["fy", __("This financial year"), () => {
		const t = frappe.datetime.str_to_obj(frappe.datetime.get_today());
		const y = t.getMonth() >= 3 ? t.getFullYear() : t.getFullYear() - 1;  // FY starts 1 April
		return [`${y}-04-01`, frappe.datetime.get_today()];
	}],
];

// Draw order of the chart cards: status bar, side-by-side bar lists, then the month chart.
const OH_CHART_ORDER = { stack: 0, hbar: 1, donut: 1, bar: 2 };

/**
 * Draws a dashboard page.
 * cfg: {title, method, board ("sites" | "billing"), filters: [page field definitions],
 *       group_options: [[value, label]], default_group}
 * The server sends tiles (tier "hero" = big card, "mini" = small figure) and charts typed
 * "stack" (one stacked bar + legend), "hbar" (labelled horizontal bars) or "bar" (frappe.Chart).
 */
oh.board = function (wrapper, cfg) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: cfg.title, single_column: true });
	if (!document.getElementById("oh-board-style")) $("head").append(OH_BOARD_STYLE);
	const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));

	const $board = $(`<div class="ohb">
		<div class="toolbar"><div class="seg"></div><span class="note"></span></div>
		<div class="hero"></div>
		<div class="card minis"></div>
		<div class="charts"></div>
		<div class="card table-card">
			<div class="tbl-head"><h6></h6><label class="per">${__("Group by")}
				<select class="form-control group-by"></select></label></div>
			<div class="tbl-wrap"></div>
		</div>
	</div>`).appendTo(page.main);

	// 2026-12-19: drill_path = keys of the drill-down boxes opened (render_drill)
	const state = { group_by: cfg.default_group || "gis", range: "all", data: null, drill_path: [] };
	const fields = {};
	let timer = null, loading = 0;

	// Filters in the page header; changing one reloads the board (debounced: Link fields fire twice).
	(cfg.filters || []).forEach((df) => {
		fields[df.fieldname] = page.add_field(Object.assign({}, df, { change: () => reload() }));
	});

	// Quick date ranges set From / To.
	const $seg = $board.find(".seg");
	OH_RANGES.forEach(([key, label, get]) => {
		$(`<button type="button" data-key="${key}">${label}</button>`).appendTo($seg).on("click", () => {
			const [from, to] = get();
			state.range = key;
			fields.from_date && fields.from_date.set_value(from || "");
			fields.to_date && fields.to_date.set_value(to || "");
			mark_range();
			reload();
		});
	});
	const mark_range = () => $seg.find("button").each((_i, b) => $(b).toggleClass("on", $(b).data("key") === state.range));
	mark_range();

	const $group = $board.find(".group-by");
	(cfg.group_options || []).forEach(([v, l]) => $group.append(`<option value="${v}">${esc(l)}</option>`));
	$group.val(state.group_by).on("change", () => { state.group_by = $group.val(); reload(); });

	page.set_primary_action(__("Export to Excel"), () => {
		open_url_post(frappe.request.url, {
			cmd: "emp_tracking.ftth.dashboards.export_board",
			board: cfg.board,
			filters: JSON.stringify(values()),
		});
	});
	page.set_secondary_action(__("Refresh"), () => load());
	page.add_menu_item(__("Open Work Orders"), () => oh.open_sites({}));
	if (cfg.board === "sites") {
		page.add_menu_item(__("FTTH Site Pending Summary"), () => frappe.set_route("query-report", "FTTH Site Pending Summary"));
	}

	function values() {
		const v = { group_by: state.group_by };
		Object.keys(fields).forEach((k) => {
			const val = fields[k].get_value();
			if (val) v[k] = val;
		});
		return v;
	}

	function reload() {
		clearTimeout(timer);
		timer = setTimeout(load, 300);
	}

	function load() {
		const call = ++loading;
		$board.addClass("loading");
		frappe.call({ method: cfg.method, args: { filters: values() } })
			.then((r) => {
				if (call !== loading) return;  // an older answer arriving after a newer request
				state.data = r.message || {};
				render(state.data);
			})
			.always(() => call === loading && $board.removeClass("loading"));
	}

	function render(data) {
		$board.find(".toolbar .note").html(__("{0} sites in these filters", [`<b>${esc(oh.fmt(data.count))}</b>`]));
		render_tiles(data.tiles || []);
		if (data.drill) render_drill(data.drill);  // 2026-12-19: Sites Dashboard boxes
		render_charts(data.charts || []);
		render_table(data.table || {});
	}

	// A tile, bar or legend item opens its sites: list filters or another route.
	function make_link($el, target) {
		if (!target || (!target.filters && !target.route)) return;
		$el.addClass("link").attr("title", __("Click to see these sites"))
			.on("click", () => (target.filters ? oh.open_sites(target.filters) : frappe.set_route(...target.route)));
	}

	function render_tiles(tiles) {
		const $hero = $board.find(".hero").empty();
		const $minis = $board.find(".minis").empty();
		tiles.forEach((t) => {
			const tone = `tone-${t.color || "none"}`;
			if (t.tier === "hero") {
				const $t = $(`<div class="card hcard ${tone}">
					<div class="hl">${esc(t.label)}</div>
					<div class="hv">${esc(oh.fmt(t.value, t.money))}</div>
					<div class="hs">${esc(t.sub || "")}</div>
					${t.pct != null ? `<div class="track"><i style="width:${Math.min(100, Math.max(0, t.pct))}%"></i></div>` : ""}
					<span class="go">&rarr;</span>
				</div>`).appendTo($hero);
				make_link($t, t);
			} else {
				const $t = $(`<div class="mini ${tone}">
					<div class="ml" title="${esc(t.label)}">${esc(t.label)}</div>
					<div class="mv">${esc(oh.fmt(t.value, t.money))}</div>
					${t.sub ? `<div class="ms">${esc(t.sub)}</div>` : ""}
				</div>`).appendTo($minis);
				make_link($t, t);
			}
		});
		$hero.toggle(Boolean($hero.children().length));
		$minis.toggle(Boolean($minis.children().length));
	}

	// Date: 2026-12-19
	// Drill-down boxes in place of the big cards (Sites Dashboard; server: dashboards.build_drill).
	// A box with a next level opens it in place (Pending > Issue sites > A End issue ...); a box
	// without one opens its sites in the Work Order list. The path above the boxes goes back up, and
	// "Open these sites" lists the sites of the level being shown. The path is kept on reload (filters
	// changed) as long as those boxes still exist.
	function render_drill(top) {
		const $hero = $board.find(".hero").empty().show();
		const trail = [];
		let level = top;
		for (const key of state.drill_path || []) {
			const node = level.find((n) => n.key === key);
			if (!node || !node.children) break;
			trail.push(node);
			level = node.children;
		}
		state.drill_path = trail.map((n) => n.key);

		const $path = $(`<div class="drill-path"></div>`).appendTo($hero);
		const crumb = (label, depth) => $(`<a class="crumb">${esc(label)}</a>`).on("click", () => {
			state.drill_path = state.drill_path.slice(0, depth);
			render_drill(top);
		});
		$path.append(crumb(__("All sites"), 0));
		trail.forEach((n, i) => {
			$path.append(`<span class="sep">&rsaquo;</span>`);
			$path.append(i === trail.length - 1 ? $(`<b>${esc(n.label)}</b>`) : crumb(n.label, i + 1));
		});
		if (trail.length) {
			const here = trail[trail.length - 1];
			$(`<a class="open-list">${__("Open these sites")} &nearr;</a>`).appendTo($path)
				.on("click", () => oh.open_sites(here.filters));
		}

		level.forEach((n) => {
			const tone = `tone-${n.color || "none"}`;
			const $t = $(`<div class="card hcard link ${tone}">
				<div class="hl">${esc(n.label)}</div>
				<div class="hv">${esc(oh.fmt(n.value))}</div>
				<div class="hs">${esc(n.sub || "")}</div>
				${n.pct != null ? `<div class="track"><i style="width:${Math.min(100, Math.max(0, n.pct))}%"></i></div>` : ""}
				<span class="go">${n.children ? "&#9662;" : "&rarr;"}</span>
			</div>`).appendTo($hero);
			if (n.children) {
				$t.attr("title", __("Click to see the breakdown"));
				$t.on("click", () => {
					state.drill_path = [...state.drill_path, n.key];
					render_drill(top);
				});
			} else {
				$t.attr("title", __("Click to see these sites"));
				$t.on("click", () => oh.open_sites(n.filters));
			}
		});
	}

	function render_charts(charts) {
		const $charts = $board.find(".charts").empty();
		const sorted = charts.slice().sort((a, b) => (OH_CHART_ORDER[a.type] ?? 1) - (OH_CHART_ORDER[b.type] ?? 1));
		sorted.forEach((c) => {
			const wide = c.type === "stack" || c.type === "bar";
			const $card = $(`<div class="card ${wide ? "wide" : ""}"><h6>${esc(c.title)}</h6><div class="ch"></div></div>`)
				.appendTo($charts);
			const $ch = $card.find(".ch");
			const values = ((c.datasets || [])[0] || {}).values || [];
			const total = (c.datasets || []).reduce((s, d) => s + d.values.reduce((a, b) => a + (b || 0), 0), 0);
			if (!c.labels || !c.labels.length || !total) {
				$ch.html(`<div class="empty">${__("Nothing to show for these filters")}</div>`);
				return;
			}
			// Where a bar / item leads to (list filters or a route), by index
			const target = (i) => (c.filters ? { filters: c.filters[i] } : c.routes ? { route: c.routes[i] } : null);

			if (c.type === "stack") {
				const $bar = $(`<div class="stack"></div>`).appendTo($ch);
				const $legend = $(`<div class="legend"></div>`).appendTo($ch);
				c.labels.forEach((label, i) => {
					const n = values[i] || 0;
					if (!n) return;
					const color = (c.colors || [])[i] || "#94a3b8";
					const pct = Math.round((100 * n) / total);
					const $seg = $(`<span style="flex:${n};background:${color}" title="${esc(label)}: ${esc(oh.fmt(n))} (${pct}%)"></span>`).appendTo($bar);
					const $li = $(`<button type="button" class="li"><span class="dot" style="background:${color}"></span>
						${esc(label)} <b>${esc(oh.fmt(n))}</b><em>${pct}%</em></button>`).appendTo($legend);
					make_link($seg, target(i));
					make_link($li, target(i));
				});
				return;
			}

			if (c.type === "hbar" || c.type === "donut") {
				const max = Math.max(...values.map((v) => v || 0), 1);
				const $list = $(`<div class="hbars"></div>`).appendTo($ch);
				c.labels.forEach((label, i) => {
					const n = values[i] || 0;
					const pct = Math.round((100 * n) / total);
					const $row = $(`<div class="hrow ${n ? "" : "zero"}">
						<div class="hn">${esc(label)}</div>
						<div class="ht"><i style="width:${(100 * n) / max}%;background:${c.color || "#6366f1"}"></i></div>
						<div class="hv">${esc(oh.fmt(n))}${n && c.key !== "pipeline" ? `<em>${pct}%</em>` : ""}</div>
					</div>`).appendTo($list);
					if (n) make_link($row, target(i));
				});
				return;
			}

			// "bar": month-wise columns (two series) drawn by frappe.Chart
			new frappe.Chart($ch.get(0), {
				data: { labels: c.labels, datasets: c.datasets },
				type: "bar",
				height: 250,
				colors: ["#6366f1", "#34d399"],
				axisOptions: { xAxisMode: "tick", xIsSeries: 1, shortenYAxisNumbers: 1 },
				barOptions: { spaceRatio: 0.35 },
				tooltipOptions: { formatTooltipY: (v) => oh.fmt(v, cfg.board === "billing") },
			});
		});
	}

	function render_table(table) {
		$board.find(".tbl-head h6").text(table.title || "");
		const $wrap = $board.find(".tbl-wrap").empty();
		const rows = table.rows || [];
		const total = table.total || {};
		// Number columns that are 0 everywhere only add noise: leave them out (they stay in the Excel export).
		const cols = (table.columns || []).filter((c) => c.text || c.nolink || rows.some((r) => r[c.key]));
		if (!rows.length) {
			$wrap.html(`<div class="empty">${__("No sites for these filters")}</div>`);
			return;
		}
		const cell = (r, c, is_total) => {
			const v = r[c.key];
			if (c.text) return `<td class="t">${esc(v)}</td>`;
			if (v === null || v === undefined || v === "") return `<td class="zero">–</td>`;
			const shown = esc(oh.fmt(v, c.money));
			if (!v) return `<td class="zero">${shown}</td>`;
			if (is_total || c.nolink || !r._filters || !r._filters[c.key]) return `<td>${shown}</td>`;
			return `<td><a class="n" href="#" data-key="${c.key}">${shown}</a></td>`;
		};
		const $table = $(`<table class="sum">
			<thead><tr>${cols.map((c) => `<th class="${c.text ? "t" : ""}">${esc(c.label)}</th>`).join("")}</tr></thead>
			<tbody>${rows.map((r, i) => `<tr data-i="${i}">${cols.map((c) => cell(r, c)).join("")}</tr>`).join("")}</tbody>
			<tfoot><tr>${cols.map((c) => cell(total, c, true)).join("")}</tr></tfoot>
		</table>`).appendTo($wrap);
		$table.on("click", "a.n", function (e) {
			e.preventDefault();
			const r = rows[$(this).closest("tr").data("i")];
			oh.open_sites(r._filters[$(this).data("key")]);
		});
	}

	load();
	return { page, reload: load };
};

// =============================================================================================
// 2. "Export to Excel" on OverHead lists and reports
// =============================================================================================

// Internal list columns not worth exporting (assignments, likes, comment counts ...).
const OH_SKIP_FIELD = /`(_[a-z_]+|docstatus|idx)`$/;

oh.export_list = function (listview, all_fields) {
	const doctype = listview.doctype;
	const args = listview.get_args();
	let fields;
	if (all_fields) {
		// Every data field of the doctype the user may read (no tables / layout fields).
		const meta = frappe.get_meta(doctype);
		fields = ["name"].concat(
			meta.fields
				.filter((df) => !frappe.model.no_value_type.includes(df.fieldtype))
				.filter((df) => frappe.perm.has_perm(doctype, df.permlevel || 0, "read"))
				.map((df) => df.fieldname)
		).map((f) => `\`tab${doctype}\`.\`${f}\``);
	} else {
		fields = (args.fields || []).filter((f) => !OH_SKIP_FIELD.test(f));
	}
	Object.assign(args, {
		cmd: "frappe.desk.reportview.export_query",
		file_format_type: "Excel",
		title: __(doctype),
		fields: fields,
	});
	// All matching rows (not only the page on screen); empty values left out of the POST.
	["start", "page_length", "with_comment_count"].forEach((k) => delete args[k]);
	Object.keys(args).forEach((k) => (args[k] === null || args[k] === undefined) && delete args[k]);
	frappe.show_alert({ message: __("Preparing the Excel file ..."), indicator: "blue" });
	open_url_post(frappe.request.url, args);
};

// Adds the button to the open List / Report view. Returns true when done (or not needed).
function oh_add_list_export() {
	const route = frappe.get_route();
	if (!["List", "Report"].includes(route[0])) return true;
	const lv = window.cur_list;
	if (!lv || lv.doctype !== route[1] || !lv.page) return false;  // not ready yet
	if (!oh.is_overhead_doctype(lv.doctype) || !frappe.model.can_export(lv.doctype)) return true;
	const group = __("Export to Excel");
	// add_inner_button skips a label already in the group, so calling it again is harmless.
	lv.page.add_inner_button(__("Columns on screen"), () => oh.export_list(lv, false), group);
	lv.page.add_inner_button(__("All fields"), () => oh.export_list(lv, true), group);
	return true;
}

function oh_add_report_export() {
	const route = frappe.get_route();
	if (route[0] !== "query-report") return true;
	const qr = frappe.query_report;
	if (!qr || qr.report_name !== route[1] || !qr.report_doc || !qr.page) return false;
	const doc = qr.report_doc;
	if (!(OH_MODULES.has(doc.module) || oh.is_overhead_doctype(doc.ref_doctype))) return true;
	qr.page.add_inner_button(__("Export to Excel"), () => qr.export_report());
	return true;
}

// After each route change, waits (up to ~8 s) for the list / report to be ready, then adds the button.
function oh_watch_routes() {
	let tries = 0;
	const tick = () => {
		let done = true;
		try {
			done = oh_add_list_export() && oh_add_report_export();
		} catch (e) {
			console.warn("oh export button", e);  // never break the page over a convenience button
		}
		if (!done && ++tries < 32) setTimeout(tick, 250);
	};
	setTimeout(tick, 300);
}

// =============================================================================================
// 3. Paste Image in upload dialogs
// =============================================================================================

// Image files in a clipboard (paste event data or clipboard items), renamed so two pastes do not
// both upload as "image.png".
function oh_clipboard_images(clipboard_data) {
	const files = [];
	if (!clipboard_data) return files;
	Array.from(clipboard_data.items || []).forEach((item) => {
		if (item.kind === "file" && (item.type || "").startsWith("image/")) {
			const f = item.getAsFile();
			if (f) files.push(oh_named_image(f, item.type));
		}
	});
	return files;
}

function oh_named_image(blob, type) {
	const ext = ((type || "image/png").split("/")[1] || "png").replace("jpeg", "jpg");
	const stamp = frappe.datetime.now_datetime().replace(/[-: ]/g, "");
	return new File([blob], `pasted-image-${stamp}-${Math.floor(Math.random() * 1000)}.${ext}`, { type: type || "image/png" });
}

// The "Paste Image" source button (lucide clipboard-paste, drawn at 30px).
const OH_PASTE_ICON = `<g transform="scale(1.25)" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">
	<path d="M15 2H9a1 1 0 0 0-1 1v2c0 .6.4 1 1 1h6c.6 0 1-.4 1-1V3c0-.6-.4-1-1-1Z"/>
	<path d="M8 4H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2M16 4h2a2 2 0 0 1 2 2v2M11 14h10"/>
	<path d="m17 10 4 4-4 4"/></g>`;

const OH_PASTE_OPTION = {
	label: __("Paste Image"),
	icon: OH_PASTE_ICON,
	action: async ({ uploader }) => {
		const hint = __("Copy an image or take a screenshot, then press Ctrl+V while this window is open.");
		if (!navigator.clipboard || !navigator.clipboard.read) {
			frappe.msgprint(hint, __("Paste Image"));
			return;
		}
		try {
			const items = await navigator.clipboard.read();
			const files = [];
			for (const item of items) {
				const type = item.types.find((t) => t.startsWith("image/"));
				if (type) files.push(oh_named_image(await item.getType(type), type));
			}
			if (files.length) {
				uploader.add_files(files);
			} else {
				frappe.show_alert({ message: __("No image in the clipboard. {0}", [hint]), indicator: "orange" }, 6);
			}
		} catch (e) {
			// The browser refused clipboard access (permission denied, or http instead of https).
			frappe.show_alert({ message: hint, indicator: "orange" }, 6);
		}
	},
};

// Extends frappe.ui.FileUploader once: Ctrl+V adds a copied image to the open uploader.
function oh_setup_paste_image() {
	const Base = frappe.ui && frappe.ui.FileUploader;
	if (!Base) return false;
	if (Base.__oh_paste) return true;

	if (!(Base.UploadOptions || []).some((o) => o.label === OH_PASTE_OPTION.label)) {
		Base.UploadOptions = Base.UploadOptions || [];
		Base.UploadOptions.push(OH_PASTE_OPTION);
	}

	class OHFileUploader extends Base {
		constructor(opts = {}) {
			super(opts);
			const on_paste = (e) => {
				const files = oh_clipboard_images(e.clipboardData);
				if (!files.length || !this.uploader) return;  // text paste (e.g. a web link): leave it alone
				e.preventDefault();
				this.uploader.add_files(files);
			};
			if (this.dialog) {
				// The dialog is modal, so a paste anywhere on the page is meant for it.
				document.addEventListener("paste", on_paste);
				this.dialog.$wrapper.on("hidden.bs.modal", () => document.removeEventListener("paste", on_paste));
			} else if (this.wrapper && this.wrapper.addEventListener) {
				this.wrapper.addEventListener("paste", on_paste);
			}
		}
	}
	OHFileUploader.__oh_paste = true;
	frappe.ui.FileUploader = OHFileUploader;
	return true;
}

// =============================================================================================
// Start
// =============================================================================================

$(document).ready(() => {
	if (!oh_setup_paste_image()) {
		// The uploader class is defined by the desk bundle; try again once the desk is up.
		setTimeout(oh_setup_paste_image, 1500);
	}
	if (frappe.router && frappe.router.on) frappe.router.on("change", oh_watch_routes);
	$(document).on("page-change", oh_watch_routes);
	oh_watch_routes();
});
