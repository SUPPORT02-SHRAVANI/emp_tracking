// ---------------------------------------------------------------------------------------------
// EVision shared UI helpers (window.evision). Created 2026-11-02.
//
// How this file works
//   Loaded on every desk page through app_include_js in hooks.py (a plain file, no bench build).
//   It mostly defines helpers that run when a form script calls them; the one thing it does on load
//   (2026-12-17) is wrap the desk sidebar's nest_section_items (drop_empty_sidebar_sections). Styles are in
//   public/css/evision.css.
//
//   evision.stepper(frm, opts) draws a stage tracker at the top of a form's first tab: a row of
//   steps (done = green tick, current = blue, upcoming = grey) and a header with the current
//   stage, "step N of M" and who has to act now (highlighted when that is the viewing user).
//   It uses frm.dashboard.add_section(), whose "custom" sections Frappe clears on every refresh,
//   so calling it from refresh() never leaves duplicates. Used by:
//     - FTTH Work Order (public/js/ftth_work_order.js): the work order's Stage.
//     - Complaint Information (complaint_information.js): the OHP Maintenance Workflow state.
//   opts.hero adds a header above the steps (title, meta line, badges); opts.after adds notices
//   (evision.notice_html) under them.
//
//   evision.form_style(frm) puts the class "ev-form" on the form's wrapper, which turns on the
//   card layout in evision.css (section 5): each form section a rounded card on a quiet grey
//   page, cleaner tabs and labels. Only forms that call it are restyled.
//
// Change log
//   2026-11-02  Created: stepper().
//   2026-11-02  stepper() opts.hero (summary header); form_style().
//   2026-11-28  render_team_areas(): a team's area, manager and localities (Maintenance / Fiber Team forms);
//               "Add row" picks unassigned areas (add_team_areas).
//   2026-11-26  noc_scope_filters() and noc_formatter(): shared filters and cell colours of the
//               NOC reports.
//   2026-11-26  month_bands(): light band behind every other month on day-by-day charts.
//   2026-11-28  NOC reports open on their dashboard (tiles + chart); "See summary" shows the table
//               (noc_apply_table), user's request.
//   2026-11-28  NOC report dashboard look: tiles as equal cards in one row, chart in a card, table
//               footers hidden with the table (user: "fix summary ka dashboard").
//   2026-11-28  map_hover() / bind_hover(): map hover boxes from EVision Settings > Maps > Map hover.
//   2026-11-28  stepper(): removes its earlier copy first (two status bars after saving a new complaint).
//   2026-12-02  map_settings(): the NOC map side panel rows under their own heading, apart from hover.
//   2026-11-30  map_settings_button() / map_settings(): ⚙ on each map (top right) for its hover and index settings.
//   2026-11-26  noc_report_onload() / noc_report_after_render(): "Full screen" button and a
//               full-height table on the NOC reports.
//   2026-11-26  noc_fluid_table() (stretched "fluid" report tables) removed again: it squeezed
//               grouped (tree) tables into unreadable columns. Reports use wider columns instead.
//   2026-11-02  New look chosen by the user: header above a step card with a "Waiting on you" /
//               "Now with" status bar (replaces the "Current stage / Step N of M" head);
//               opts.after and notice_html() for warnings / actions; hero figure tiles dropped.
//   2026-12-03  noc_fit_columns(): NOC report columns widen to their longest value (and heading), so
//               no cell ends in "..."; tile labels / values wrap (user: "pura dikhna chahiye").
//   2026-12-03  noc_stripe_rows(): NOC report rows in two alternating light colours, like NOC Summary
//               (user: "add same in reports too").
//   2026-12-03  "↗ Open in new tab" button on every NOC report: the same report with the current
//               filters in a new browser tab (noc_report_new_tab).
//   2026-12-03  The new tab opens on the summary table, not the dashboard (user: "summary report khulna
//               chahiye na ki dashboard"): ev_summary=1 in the URL shows the table and hides the tiles /
//               chart until "Hide summary" is clicked.
//   2026-12-17  drop_empty_sidebar_sections(): a sidebar heading whose links the user may not open is
//               not drawn (NOC executives: NOC Reports, Performance & Teams, Settings).
//   2026-12-19  drop_denied_sidebar_links(): Billing Dashboard not in a Project Head's sidebar, even with
//               FTTH Manager too (SIDEBAR_DENIED; server rule ftth/dashboards.billing_denied).
//   2026-12-19  render_team_areas / add_team_areas read the new Team Area master (Area 1-6 moved out of
//               Area); every Area is a locality now. The "Open Areas tree" button opens the Areas list
//               of that team area (Area is no longer a tree).
//   2026-12-26  tint_list_rows(): list rows tinted by status (FTTH Work Order and Complaint Information lists).
//   2026-12-26  pending_first(): pending complaints / work orders sorted to the top of their lists.
// ---------------------------------------------------------------------------------------------

frappe.provide("evision");

// Date: 2026-11-02
// Small inline icons (lucide "check" / "x"); inline so they do not depend on the desk icon sprite.
evision.ICON_CHECK =
	'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>';
evision.ICON_X =
	'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>';
// 2026-11-02: lucide "hand", "clock", "triangle-alert" and "link" for the status bar and notices
evision.ICON_HAND =
	'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 11V6a2 2 0 0 0-4 0v1M14 10V4a2 2 0 0 0-4 0v2M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/></svg>';
evision.ICON_CLOCK =
	'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>';
evision.ICON_WARN =
	'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4M12 17h.01"/></svg>';
evision.ICON_LINK =
	'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>';

// Date: 2026-11-02
// Draws the stage tracker on a form.
//   opts.steps    [{key, label, owner}]  in order; owner is the role (or team) that acts there
//   opts.current  key of the step the record is at (null when stopped before any step)
//   opts.state    "active" (default) | "finished" (every step done) | "stopped" (Cancelled /
//                 Rejected); opts.state_label replaces the stage name in the status bar
//   opts.owner    who acts now (defaults to the current step's owner); opts.roles are the roles
//                 that count as "you" (defaults to [owner])
//   opts.hero     optional header above the card: { title, meta: [text], badges: [{label, color}] }
//   opts.after    optional HTML placed under the card (evision.notice_html: warnings, actions)
// Layout (2026-11-02, the look the user chose): header, then a card with the step circles (done =
// dark tick, current = ringed with its owner under it, upcoming = grey number) and a status bar
// under them: "Waiting on you: <stage>" (amber) when the viewer's role acts, else "Now with ...".
// Returns the section body (jQuery) so callers can bind clicks inside opts.after.
// Does nothing on a new record or when the form has no dashboard (guarded for future Frappe).
evision.stepper = function (frm, opts) {
	if (!frm || frm.is_new() || !frm.dashboard || !frm.dashboard.add_section) return;
	const esc = frappe.utils.escape_html;
	const steps = opts.steps || [];
	const state = opts.state || "active";
	let at = steps.findIndex((s) => s.key === opts.current);
	if (state === "finished") at = steps.length;

	const items = steps
		.map((s, i) => {
			const cls = i < at ? "done" : i === at ? "current" : "";
			const mark = i < at ? evision.ICON_CHECK : i === at && state === "stopped" ? evision.ICON_X : i + 1;
			const who = i === at && state === "active" && s.owner ? `<span class="who">${esc(__(s.owner))}</span>` : "";
			return `<li class="ev-step ${cls}" title="${esc(s.title || s.label)}${s.owner ? " · " + esc(__(s.owner)) : ""}">
				<span class="mark">${mark}</span><span class="name">${esc(__(s.label))}</span>${who}</li>`;
		})
		.join("");

	const now = steps[at];
	const stage = opts.state_label || (now ? now.label : state === "finished" ? __("Completed") : "");
	const owner = opts.owner !== undefined ? opts.owner : now && now.owner;
	const roles = opts.roles || (owner ? [owner] : []);
	const mine = state === "active" && owner && roles.length && frappe.user.has_role(roles);

	// Status bar under the steps
	let bar = "";
	if (state === "stopped") {
		bar = `<div class="ev-now stopped">${evision.ICON_X}<span>${esc(__(stage))}</span></div>`;
	} else if (state === "finished") {
		bar = `<div class="ev-now finished">${evision.ICON_CHECK}<span>${esc(__(stage))}</span></div>`;
	} else if (now) {
		const with_owner = owner ? __("Now with {0}", [esc(__(owner))]) + ": " : "";
		bar = mine
			? `<div class="ev-now mine">${evision.ICON_HAND}<span>${__("Waiting on you")}: <b>${esc(__(stage))}</b></span></div>`
			: `<div class="ev-now">${evision.ICON_CLOCK}<span>${with_owner}${esc(__(stage))}</span></div>`;
	}

	const html = `<div class="ev-track">
		${opts.hero ? evision.hero_html(opts.hero) : ""}
		<div class="ev-stepper ${state}">
			<ol class="ev-steps">${items}</ol>
			${bar}
		</div>
		${opts.after || ""}
	</div>`;
	// 2026-11-28: drop the tracker drawn by an earlier refresh. After a new record's first save
	// Frappe refreshes the form without clearing its custom sections, so two status bars showed.
	if (frm.dashboard.parent) frm.dashboard.parent.find(".ev-stepper-section").remove();
	const $body = frm.dashboard.add_section(html);
	// The section is a collapsible card; the tracker draws its own frame, so drop the extra padding.
	if ($body && $body.closest) $body.closest(".form-dashboard-section").addClass("ev-stepper-section");
	return $body;
};

// Date: 2026-11-02
// A notice box under the tracker: { icon: "warn" | "link", title, text, action: {label, id} }.
// The action is a button with data-ev-action="<id>"; the caller binds its click.
evision.notice_html = function (n) {
	const esc = frappe.utils.escape_html;
	const icon = n.icon === "link" ? evision.ICON_LINK : evision.ICON_WARN;
	const title = n.title ? `<div class="t">${esc(n.title)}</div>` : "";
	const button = n.action
		? `<button class="btn btn-default btn-sm" data-ev-action="${esc(n.action.id)}">${esc(n.action.label)}</button>`
		: "";
	return `<div class="ev-notice ${esc(n.icon || "warn")}">
		<span class="ic">${icon}</span>
		<div class="tx">${title}<div class="d">${esc(n.text || "")}</div></div>
		${button}
	</div>`;
};

// Date: 2026-11-02
// Header above the tracker: title, a meta line (IDs, place, date) and coloured badges on the
// right. Values are escaped; empty ones are skipped.
evision.hero_html = function (hero) {
	const esc = frappe.utils.escape_html;
	const has = (v) => v !== null && v !== undefined && v !== "";
	const meta = (hero.meta || []).filter(has).map((m) => `<span>${esc(String(m))}</span>`).join("");
	const badges = (hero.badges || [])
		.filter((b) => b && has(b.label))
		.map((b) => `<span class="ev-badge ${esc(b.color || "gray")}">${esc(__(b.label))}</span>`)
		.join("");
	return `<div class="ev-hero">
		<div class="ev-hero-title">
			<div class="t">${esc(hero.title || "")}</div>
			${meta ? `<div class="m">${meta}</div>` : ""}
		</div>
		${badges ? `<div class="ev-hero-badges">${badges}</div>` : ""}
	</div>`;
};

// Date: 2026-11-02
// Turns on the card layout for this form (evision.css section 5). frm.wrapper is the form
// page's element (checked on Frappe 16.33); guarded so a future change only skips the styling.
evision.form_style = function (frm) {
	if (frm && frm.wrapper && frm.wrapper.classList) frm.wrapper.classList.add("ev-form");
	else if (frm && frm.wrapper && frm.wrapper.addClass) frm.wrapper.addClass("ev-form");
};

// Date: 2026-12-26
// List rows tinted by status (user: "for closed project and noc complaint show ... with coloured row",
// chosen: colour by status). colour_of(doc) gives a colour name (green, blue, orange, yellow, red,
// purple, cyan, pink, gray; violet = purple, teal = cyan) or nothing for a plain row. The row gets a
// light background and a stripe on the left in that colour, from Frappe's own colour variables, so the
// dark theme follows (styles: evision.css section 7). Call from listview_settings.refresh, which runs
// after every list render.
evision.tint_list_rows = function (listview, colour_of) {
	try {
		const by_name = {};
		(listview.data || []).forEach((d) => (by_name[d.name] = d));
		listview.$result.find(".list-row-container .list-row").each(function () {
			const name = $(this).find(".list-row-checkbox").attr("data-name");
			const doc = by_name[name];
			let colour = doc ? colour_of(doc) : null;
			// names Frappe has no surface colour for (Complaint List Colours offers "Light Blue")
			colour = { violet: "purple", teal: "cyan", grey: "gray", "light-blue": "blue" }[colour] || colour;
			this.classList.toggle("ev-tint", !!colour);
			if (colour) {
				this.style.setProperty("--ev-tint-bg", `var(--surface-${colour}-1)`);
				this.style.setProperty("--ev-tint-edge", `var(--${colour}-500)`);
			} else {
				this.style.removeProperty("--ev-tint-bg");
				this.style.removeProperty("--ev-tint-edge");
			}
		});
	} catch (e) {
		console.error("List row colours failed", e);  // the list itself still shows
	}
};

// Date: 2026-12-26
// Pending records first (user: "whichever complain or wo is pending keep it up in list"). Puts the
// hidden "is_pending" Check (list_pending.py, set on every save) in front of the sort chosen in the
// list, so open records come first and the chosen sort orders each group. Call from
// listview_settings.onload, which runs before the first fetch.
evision.pending_first = function (listview) {
	if (listview.__ev_pending_first || !frappe.meta.has_field(listview.doctype, "is_pending")) return;
	listview.__ev_pending_first = true;
	const get_args = listview.get_args;
	listview.get_args = function () {
		const args = get_args.apply(this, arguments);
		const col = "`tab" + this.doctype + "`.`is_pending` desc";
		if (args.order_by && !args.order_by.includes("`is_pending`")) args.order_by = `${col}, ${args.order_by}`;
		return args;
	};
};

// Date: 2026-11-26
// Shared look of the five NOC reports (report/noc_*): the scope filters every report has, and a
// cell formatter that colours by meaning only. Green = In SLA, red = Out SLA, amber = pending,
// zero counts fade to "–" so the numbers that matter stand out; group rows (tree view) are bold.
evision.noc_scope_filters = function () {
	return [
		{
			fieldname: "own_fiber_only", label: __("Own fibre faults only"), fieldtype: "Check", default: 1,
			description: __("RFO Own Fiber Issue, no terminations: the NOC sheet's scope"),
		},
		{
			fieldname: "own_teams_only", label: __("Own teams only"), fieldtype: "Check", default: 1,
			description: __("Leave out vendors"),
		},
	];
};

evision.noc_formatter = function (value, row, column, data, default_formatter) {
	var html = default_formatter(value, row, column, data);
	if (!data || !column) return html;
	var f = column.fieldname;
	var raw = data[f];
	var wrap = (cls, inner) => '<div class="' + cls + '">' + (inner == null ? html : inner) + "</div>";
	var right = (text) => '<div style="text-align:right">' + text + "</div>";

	if (column.fieldtype === "Int" && raw === 0) return wrap("ev-r-zero", right("–"));
	if (f === "sla" && raw) {
		var tone = raw === "OUT" ? "bad" : raw === "IN" ? "ok" : "warn";
		return '<span class="ev-r-chip ev-r-chip-' + tone + '">' + frappe.utils.escape_html(raw) + "</span>";
	}
	// 2026-11-26: any "..._pct" SLA column (NOC Performance has day_pct / night_pct / all_pct)
	if ((f === "sla_pct" || /_pct$/.test(f)) && raw != null) html = wrap(raw >= 80 ? "ev-r-ok ev-r-strong" : "ev-r-bad ev-r-strong");
	else if (f === "in_sla" || /_in$/.test(f)) html = wrap("ev-r-ok");
	else if (f === "out_sla" || /_out$/.test(f)) html = wrap("ev-r-bad");
	else if ((f === "closing" || f === "open") && raw > 0) html = wrap("ev-r-warn ev-r-strong");
	if (data.is_group) html = wrap("ev-r-group");
	return html;
};

// Date: 2026-11-26
// Light background band behind every other month of a day-by-day Frappe chart, with the month's
// name at its top, so a range over several months reads month by month (user's request). Frappe
// Charts has no x-bands, so they are drawn into the chart's own SVG: chart.state.xAxis.positions
// are the days' x centres inside chart.drawArea, chart.height is the plot height. `dates` are the
// ISO dates of the chart's labels, in order. Does nothing for a single month. A resize redraws the
// whole SVG, so a MutationObserver puts the bands back each time.
evision.month_bands = function (chart, dates) {
	if (!chart || !dates || !dates.length) return;
	var months = dates.map((d) => String(d).slice(0, 7));
	if (new Set(months).size < 2) return;
	var NS = "http://www.w3.org/2000/svg";

	var draw = function () {
		var area = chart.drawArea;
		var st = chart.state;
		if (!area || !st || !st.xAxis || !st.xAxis.positions || area.querySelector(".ev-month-bands")) return;
		var pos = st.xAxis.positions;
		var w = st.unitWidth || 0;
		var g = document.createElementNS(NS, "g");
		g.setAttribute("class", "ev-month-bands");
		var start = 0;
		var n = 0;
		for (var i = 1; i <= months.length; i++) {
			if (i < months.length && months[i] === months[start]) continue;
			var x0 = pos[start] - w / 2;
			var x1 = pos[i - 1] + w / 2;
			if (n % 2 === 0) {
				var rect = document.createElementNS(NS, "rect");
				rect.setAttribute("class", "ev-band");
				rect.setAttribute("x", x0);
				rect.setAttribute("y", 0);
				rect.setAttribute("width", Math.max(x1 - x0, 0));
				rect.setAttribute("height", chart.height);
				g.appendChild(rect);
			}
			var label = document.createElementNS(NS, "text");
			label.setAttribute("class", "ev-band-label");
			label.setAttribute("x", x0 + 6);
			label.setAttribute("y", 12);
			label.textContent = moment(dates[start]).format(x1 - x0 > 70 ? "MMMM YYYY" : "MMM");
			g.appendChild(label);
			start = i;
			n++;
		}
		area.insertBefore(g, area.firstChild); // behind the bars and lines
	};

	draw();
	var box = chart.parent || (chart.svg && chart.svg.parentNode);
	if (box && window.MutationObserver) {
		if (box._evBands) box._evBands.disconnect(); // one observer per chart box
		box._evBands = new MutationObserver(() => draw());
		box._evBands.observe(box, { childList: true, subtree: true });
	}
};

// NOC reports: bands on the report's chart, from the ISO dates the report sends as chart.dates
evision.noc_report_month_bands = function () {
	var qr = frappe.query_report;
	if (qr && qr.chart && qr.raw_data && qr.raw_data.chart) evision.month_bands(qr.chart, qr.raw_data.chart.dates);
};

// Date: 2026-11-26
// NOC reports, "full screen" (user's request). Frappe uses one report page for every report, so
// nothing here changes the page for other reports:
//   onload: a "Full screen" button that shows the report page alone on the whole screen
//           (browser Fullscreen API; Esc or the button again leaves it).
//   after_datatable_render: this report's table fills the screen height (Frappe's default box is
//           shorter and left empty space below), and the month bands on its chart.
// 2026-11-28 (user: "first show dashboard, then a button on top to see the summary"): a NOC report
// opens on its dashboard (tiles + chart) with the table hidden; "See summary" shows the table and
// scrolls to it, "Hide summary" hides it again. Remembered per report while the browser tab is open.
// Date: 2026-11-28
// A team's area block, shared by the Maintenance Team and Fiber Team forms: the team area (Area
// 1-6) with its manager and phone, and its localities as chips that open the Area. area_field =
// the form's Link to Area; html_field = the HTML field to draw in.
evision.render_team_areas = async function (frm, area_field, html_field) {
	var field = frm.get_field(html_field);
	if (!field) return;
	var $w = field.$wrapper;
	var esc = frappe.utils.escape_html;
	var area = frm.doc[area_field];
	if (!area) {
		$w.html("");
		return;
	}
	// 2026-12-19: the team area is a Team Area record (was Area with "RKBG Team Area" ticked)
	var res = await Promise.all([
		frappe.db.get_value("Team Area", area, ["name", "field_manager", "field_manager_no"]),
		frappe.db.get_list("Area", { filters: { team_area: area }, fields: ["name", "area_code", "status"], order_by: "name asc", limit: 500 }),
	]);
	var t = res[0].message || {};
	var places = res[1];
	if (!t.name) {
		$w.html('<p class="text-muted small">' + __("{0} is a locality, not one of the team areas (Area 1-6).", [esc(area)]) + "</p>");
		return;
	}
	// 2026-11-28 (user: "put the area list in this format", the Members table): a table like a
	// Frappe child table, one row per area: No., Area, Area Code, Status, open icon
	var rows = places.map((p, i) => {
		var href = "/app/area/" + encodeURIComponent(p.name);
		var status = p.status === "Inactive"
			? '<span class="indicator-pill gray">' + __("Inactive") + "</span>"
			: '<span class="indicator-pill green">' + __("Active") + "</span>";
		return `<tr><td class="no">${i + 1}</td><td><a class="tm-name" href="${href}">${esc(p.name)}</a></td>
			<td class="text-muted">${esc(p.area_code || "")}</td><td>${status}</td>
			<td class="edit"><a href="${href}" title="${__("Open")}">${frappe.utils.icon("edit", "xs")}</a></td></tr>`;
	}).join("");
	$w.html(`<style>
			.tm-areas-head { display:flex; justify-content:space-between; align-items:center; gap:12px; margin-bottom:10px; }
			.tm-areas-head .text-muted { font-size:var(--text-sm); }
			.tm-grid { border:1px solid var(--border-color); border-radius:var(--border-radius-md, 8px); overflow:hidden; }
			.tm-grid table { width:100%; border-collapse:collapse; font-size:var(--text-sm); }
			.tm-grid th { background:var(--subtle-fg, var(--control-bg)); color:var(--text-muted); font-weight:400;
				text-align:left; padding:8px 10px; border-bottom:1px solid var(--border-color); }
			.tm-grid td { padding:9px 10px; border-bottom:1px solid var(--border-color); }
			.tm-grid tr:last-child td { border-bottom:0; }
			.tm-grid td + td, .tm-grid th + th { border-left:1px solid var(--border-color); }
			.tm-grid .no { width:56px; text-align:center; color:var(--text-muted); }
			.tm-grid .edit { width:44px; text-align:center; }
			.tm-grid .tm-name { font-weight:600; color:var(--text-color); }
		</style>
		<div class="tm-areas-head">
			<div><b>${esc(area)}</b> · ${__("{0} areas", [places.length])}
				<span class="text-muted">· ${__("Area Manager")}: ${esc(t.field_manager || __("not set"))}${t.field_manager_no ? " (" + esc(t.field_manager_no) + ")" : ""}</span></div>
			<a class="btn btn-xs btn-default" href="/app/area?team_area=${encodeURIComponent(area)}">${__("Open Areas list")}</a>
		</div>
		${places.length ? `<div class="tm-grid"><table>
				<thead><tr><th class="no">${__("No.")}</th><th>${__("Area")}</th><th>${__("Area Code")}</th><th>${__("Status")}</th><th class="edit"></th></tr></thead>
				<tbody>${rows}</tbody></table></div>`
			: '<p class="text-muted small">' + __("No areas under {0} yet.", [esc(area)]) + "</p>"}
		<button class="btn btn-xs btn-secondary tm-add" style="margin-top:10px">${__("Add row")}</button>`);
	// 2026-11-28 (user: "add row, only from areas not assigned anywhere"): pick localities that are
	// in no team area yet; they are put under this team area (area.add_to_team_area)
	$w.find(".tm-add").on("click", () => evision.add_team_areas(frm, area, area_field, html_field));
};

// Date: 2026-11-28
evision.add_team_areas = function (frm, area, area_field, html_field) {
	var free = { team_area: ["is", "not set"] };  // 2026-12-19: every Area is a locality
	var d = new frappe.ui.Dialog({
		title: __("Add areas to {0}", [area]),
		fields: [
			{ fieldtype: "HTML", fieldname: "help",
				options: '<p class="text-muted small">' + __("Only areas that are not in any team area yet are listed.") + "</p>" },
			{ fieldtype: "MultiSelectList", fieldname: "areas", label: __("Areas"), reqd: 1,
				get_data: (txt) => frappe.db.get_list("Area", {
					filters: Object.assign({}, free, txt ? { name: ["like", "%" + txt + "%"] } : {}),
					fields: ["name as value", "area_code as description"], order_by: "name asc", limit: 50,
				}) },
		],
		primary_action_label: __("Add"),
		primary_action: async (values) => {
			var added = await frappe.xcall("emp_tracking.emp_tracking.doctype.area.area.add_to_team_area",
				{ team_area: area, areas: values.areas || [] });
			d.hide();
			frappe.show_alert({ message: __("{0} areas added to {1}", [added.length, area]), indicator: "green" });
			evision.render_team_areas(frm, area_field, html_field);
		},
	});
	d.show();
};

// Date: 2026-11-28
// A map point's hover box from EVision Settings > Maps > Map hover (user: "settings for what is
// visible on hover"). cfg = {point: [[field key, label], ...]} (map_hover() in evision_settings.py),
// values = {field key: text}. The first ticked detail with a value is the bold heading, the others
// "Label: value" lines; empty values are skipped. No settings for the point (not loaded / old
// server) = fallback(); every detail unticked = "" (the caller binds no tooltip then).
evision.map_hover = function (cfg, point, values, fallback) {
	const rows = cfg && cfg[point];
	if (!Array.isArray(rows)) return fallback ? fallback() : "";
	const esc = frappe.utils.escape_html;
	const parts = [];
	rows.forEach(([key, label]) => {
		const v = values[key];
		if (v === undefined || v === null || v === "" || v === false) return;
		const text = v === true ? __("Yes") : String(v);
		parts.push(parts.length ? `${esc(label)}: ${esc(text)}` : `<b>${esc(text)}</b>`);
	});
	return parts.join("<br>");
};

// binds the hover box to a Leaflet layer only when it has something to show
evision.bind_hover = function (layer, html, options) {
	if (html) layer.bindTooltip(html, options);
	return layer;
};

// Date: 2026-11-30
// "List Settings" for NOC Head on the NOC Helpdesk lists (user: "NOC Head should add / remove /
// rearrange list fields"). Frappe shows that menu item to System Manager only; here it is added
// for NOC Head and opens Frappe's own List Settings dialog (columns: add, remove, drag to reorder).
// Saving needs write on List View Settings (patch noc_head_permissions). Filters are Frappe's own.
evision.NOC_LISTS = ["Complaint Information", "Area", "GIS Node", "Site", "Network Link", "Maintenance Team",
	"Maintenance Vendor", "Field Staff"];
evision.add_list_settings = function () {
	const lv = window.cur_list;
	if (!lv || !lv.page || lv.__ev_list_settings || !evision.NOC_LISTS.includes(lv.doctype)) return;
	if (frappe.user.has_role("System Manager") || !frappe.user.has_role("NOC Head") || !lv.show_list_settings) return;
	lv.__ev_list_settings = true;
	lv.page.add_menu_item(__("List Settings"), () => lv.show_list_settings());
};
if (frappe.router && frappe.router.on) {
	// the list is built a moment after the route changes: try a few times
	frappe.router.on("change", () => [400, 1500, 3500].forEach((ms) => setTimeout(evision.add_list_settings, ms)));
}

// Date: 2026-11-30
// A ⚙ button in the map's top-right corner (user: "give the map settings on the map too, top
// right") for users who may edit EVision Settings. It opens evision.map_settings(); after a save
// on_saved() redraws the map with the new settings.
evision.map_settings_button = function (map, map_name, on_saved) {
	const can = (frappe.boot.user && frappe.boot.user.can_write) || [];
	if (!window.L || !map || !(frappe.user.has_role("System Manager") || can.includes("EVision Settings"))) return null;
	const Ctl = L.Control.extend({
		options: { position: "topright" },
		onAdd: () => {
			const el = L.DomUtil.create("div", "leaflet-bar ev-map-gear");
			el.innerHTML = `<a href="#" role="button" title="${__("Map settings: hover details and index")}"
				style="display:flex;align-items:center;justify-content:center;width:34px;height:34px;font-size:17px;background:var(--card-bg, #fff);color:var(--text-color, #333)">⚙</a>`;
			L.DomEvent.disableClickPropagation(el);
			L.DomEvent.on(el.firstChild, "click", (e) => { L.DomEvent.preventDefault(e); evision.map_settings(map_name, on_saved); });
			return el;
		},
	});
	return new Ctl().addTo(map);
};

// The map's settings dialog: per kind of point, which details its hover box shows (tick), their
// label and order (↑ ↓); for the NOC / KMZ map also the Index: corner, open / folded, and each
// row's tick, label and colour. Saved to EVision Settings (save_map_settings).
evision.map_settings = async function (map_name, on_saved) {
	const M = "emp_tracking.emp_tracking.doctype.evision_settings.evision_settings.";
	const esc = frappe.utils.escape_html;
	const s = await frappe.xcall(M + "get_map_settings", { map_name });
	const points = [];
	s.hover.forEach((h) => {
		let p = points.find((x) => x.key === h.point_key);
		if (!p) points.push((p = { key: h.point_key, name: h.point, rows: [] }));
		p.rows.push(h);
	});
	const hrow = (h) => `<div class="evms-r" data-p="${esc(h.point_key)}" data-f="${esc(h.field_key)}">
		<input type="checkbox" ${h.show ? "checked" : ""}>
		<input type="text" class="form-control input-xs" value="${esc(h.label)}" placeholder="${esc(h.default_label)}">
		<small class="text-muted">${esc(h.default_label)}</small>
		<span class="evms-mv"><button class="btn btn-xs btn-default" data-mv="-1" title="${__("Up")}">↑</button><button class="btn btn-xs btn-default" data-mv="1" title="${__("Down")}">↓</button></span></div>`;
	const irow = (i) => `<div class="evms-i" data-k="${esc(i.row_key)}">
		<input type="checkbox" ${i.show ? "checked" : ""}>
		<input type="text" class="form-control input-xs" value="${esc(i.label)}" placeholder="${esc(i.default_label)}">
		${i.colour || i.default_colour ? `<input type="color" value="${esc(i.colour || i.default_colour)}" title="${__("Colour")}">` : `<span></span>`}</div>`;
	// 2026-12-02: the side panel ("panel" point) is shown under its own heading, apart from hover
	const hover_points = points.filter((p) => p.key !== "panel");
	const panel_points = points.filter((p) => p.key === "panel");
	const point_block = (p, open) => `<details ${open ? "open" : ""}><summary>${esc(p.name)} <small class="text-muted">· ${__("{0} shown", [p.rows.filter((r) => r.show).length])}</small></summary>
		<div class="body" data-point="${esc(p.key)}">${p.rows.map(hrow).join("")}</div></details>`;
	const select = (name, value, opts) => `<select class="form-control input-xs" data-s="${name}">${opts.map((o) =>
		`<option value="${esc(o)}" ${o === value ? "selected" : ""}>${esc(__(o))}</option>`).join("")}</select>`;
	const html = `<style>
			.evms h6 { margin:14px 0 6px; font-weight:600; } .evms details { border:1px solid var(--border-color); border-radius:8px; margin-bottom:8px; }
			.evms summary { padding:8px 12px; cursor:pointer; font-weight:600; } .evms .body { padding:4px 12px 10px; }
			.evms .evms-r, .evms .evms-i { display:grid; grid-template-columns:22px 1fr 150px 64px; gap:8px; align-items:center; padding:3px 0; }
			.evms .evms-i { grid-template-columns:22px 1fr 44px; } .evms input[type=color] { width:40px; height:26px; padding:0; border:0; background:none; }
			.evms .evms-mv { display:flex; gap:2px; } .evms .row2 { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:8px; }
			.evms .hint { font-size:12px; color:var(--text-muted); margin-bottom:8px; }
		</style><div class="evms">
		<h6>${__("What a point shows on hover")}</h6>
		<div class="hint">${__("Tick the details to show. The first ticked one is the bold heading. ↑ ↓ change the order; an empty label goes back to the field name.")}</div>
		${hover_points.map((p, n) => point_block(p, n === 0)).join("")}
		${panel_points.length ? `<h6>${__("Side panel (when a complaint is clicked)")}</h6>
			<div class="hint">${__("Tick the rows the panel beside the map shows. ↑ ↓ change the order; an empty label goes back to the field name.")}</div>
			${panel_points.map((p) => point_block(p, true)).join("")}` : ""}
		${s.has_index ? `<h6>${__("Map index (legend)")}</h6>
			<div class="row2"><label>${__("Position")}${select("position", s.position, ["Bottom right", "Bottom left", "Top right", "Top left", "Hidden"])}</label>
			<label>${__("Starts")}${select("start", s.start, ["Open", "Folded"])}</label></div>
			<details><summary>${__("Index rows")} <small class="text-muted">· ${s.index.filter((i) => i.show).length} / ${s.index.length}</small></summary>
			<div class="body">${s.index.map(irow).join("")}</div></details>` : ""}
	</div>`;
	const d = new frappe.ui.Dialog({
		title: __("{0} settings", [__(map_name)]),
		size: "large",
		fields: [{ fieldtype: "HTML", fieldname: "body", options: html }],
		primary_action_label: s.can_edit ? __("Save") : __("Close"),
		primary_action: async () => {
			if (!s.can_edit) return d.hide();
			const $b = d.$wrapper;
			const hover = $b.find(".evms-r").map((i, el) => ({
				point_key: el.dataset.p, field_key: el.dataset.f,
				show: $(el).find("input[type=checkbox]").prop("checked") ? 1 : 0, label: $(el).find("input[type=text]").val(),
			})).get();
			const index = $b.find(".evms-i").map((i, el) => {
				const colour = $(el).find("input[type=color]");
				const row = s.index.find((x) => x.row_key === el.dataset.k) || {};
				const value = colour.length ? colour.val() : "";
				return { row_key: el.dataset.k, show: $(el).find("input[type=checkbox]").prop("checked") ? 1 : 0,
					label: $(el).find("input[type=text]").val(),
					// an untouched default colour is not saved as a colour of its own
					colour: value && value.toLowerCase() !== (row.default_colour || "").toLowerCase() ? value : (row.colour && value ? value : "") };
			}).get();
			await frappe.xcall(M + "save_map_settings", { map_name, hover, index,
				position: $b.find("[data-s=position]").val(), start: $b.find("[data-s=start]").val() });
			d.hide();
			frappe.show_alert({ message: __("Map settings saved"), indicator: "green" });
			if (on_saved) on_saved({ position: $b.find("[data-s=position]").val(), old_position: s.position });
		},
	});
	// ↑ ↓ move a hover detail inside its point
	d.$wrapper.on("click", "[data-mv]", (e) => {
		e.preventDefault();
		const $r = $(e.currentTarget).closest(".evms-r");
		if (+e.currentTarget.dataset.mv < 0) $r.prev(".evms-r").before($r);
		else $r.next(".evms-r").after($r);
	});
	if (!s.can_edit) d.$wrapper.find("input, select, [data-mv]").prop("disabled", true);
	d.show();
};

evision.noc_table_shown = {};
evision.noc_reports = new Set();
// 2026-12-03: the URL as the page was opened; the report page later rewrites the query string with
// its filters, which drops ev_summary (see noc_report_new_tab)
evision.__boot_params = new URLSearchParams(window.location.search);

evision.noc_apply_table = function (report) {
	if (!report || !report.$report) return;
	var shown = !!evision.noc_table_shown[report.report_name];
	// a class, not .hide(): Frappe calls $report.show() again after after_datatable_render
	if (!document.getElementById("ev-noc-hidden-style")) {
		// 2026-11-28 (user: "fix summary ka dashboard"): NOC report pages only (.ev-noc-report):
		// tiles as one row of equal cards that fill the width (no orphan tile on a second row),
		// the chart in a matching card, and the table's footers hidden while the table is.
		$(`<style id="ev-noc-hidden-style">
			.report-wrapper.ev-noc-hidden { display: none !important; }
			.ev-noc-report.ev-noc-table-hidden .report-footer,
			.ev-noc-report.ev-noc-table-hidden .tree-footer { display: none !important; }
			.ev-noc-report .report-summary { display: grid !important; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
				gap: 12px; padding: 4px 0 0; margin: 4px 15px 16px; height: auto !important; border: 0; background: none; box-shadow: none; }
			.ev-noc-report .report-summary .summary-separator { display: none; }
			.ev-noc-report .report-summary .summary-item { margin: 0; padding: 14px 16px; text-align: left; min-width: 0;
				height: auto !important; min-height: 84px; justify-content: flex-start !important;
				border: 1px solid var(--border-color); border-radius: 12px; background: var(--card-bg, var(--fg-color)); }
			.ev-noc-report .report-summary .summary-label { display: block; flex-shrink: 0; height: auto; font-size: var(--text-sm);
				color: var(--text-muted); white-space: normal; overflow-wrap: anywhere; }
			.ev-noc-report .report-summary .summary-value { margin-top: 6px; font-size: 22px; font-weight: 600; line-height: 1.2;
				white-space: normal; overflow-wrap: anywhere; }
			/* 2026-12-03: alternating rows (white / light blue, as on NOC Summary); ev-alt from noc_stripe_rows() */
			.ev-noc-report .dt-scrollable .dt-row.ev-alt .dt-cell { background-color: #f1f6fe; }
			[data-theme="dark"] .ev-noc-report .dt-scrollable .dt-row.ev-alt .dt-cell { background-color: color-mix(in srgb, var(--fg-color) 94%, #ffffff); }
			.ev-noc-report .dt-scrollable .dt-row:hover .dt-cell { background-color: #e3edfc; }
			[data-theme="dark"] .ev-noc-report .dt-scrollable .dt-row:hover .dt-cell { background-color: color-mix(in srgb, var(--fg-color) 88%, #ffffff); }
			/* 2026-12-03: opened from "Open in new tab": only the summary table */
			.ev-noc-report.ev-noc-summary-only .report-summary, .ev-noc-report.ev-noc-summary-only .chart-wrapper { display: none !important; }
			.ev-noc-report .chart-wrapper { border: 1px solid var(--border-color); border-radius: 12px; padding: 12px 8px 4px;
				margin: 0 15px 16px; background: var(--card-bg, var(--fg-color)); }
		</style>`).appendTo("head");
	}
	report.$report.toggleClass("ev-noc-hidden", !shown);
	report.page.wrapper.addClass("ev-noc-report").toggleClass("ev-noc-table-hidden", !shown);
	if (report.__ev_table_btn) {
		report.__ev_table_btn.text(shown ? __("Hide summary") : __("See summary"));
		report.__ev_table_btn.toggleClass("btn-primary", !shown).toggleClass("btn-default", shown);
	}
};

// Date: 2026-12-03
// Opens the report in a new browser tab with its current filter values in the URL; Frappe's router
// turns the query string into route_options there, which set the report's filters.
evision.noc_report_new_tab = function (report) {
	var values = (report.get_filter_values && report.get_filter_values()) || {};
	var q = new URLSearchParams();
	Object.keys(values).forEach(function (k) {
		var v = values[k];
		if (v === undefined || v === null || v === "") return;
		q.set(k, Array.isArray(v) ? JSON.stringify(v) : v);
	});
	q.set("ev_summary", 1);  // 2026-12-03: open on the summary table (read in noc_report_onload)
	var qs = q.toString();
	window.open("/app/query-report/" + encodeURIComponent(report.report_name) + (qs ? "?" + qs : ""), "_blank", "noopener");
};

evision.noc_report_onload = function (report) {
	evision.noc_reports.add(report.report_name);
	// 2026-12-03: opened by "Open in new tab": the summary table only (once, for the first report)
	if (evision.__boot_params.get("ev_summary") === "1" && !evision.__ev_summary_used) {
		evision.__ev_summary_used = true;
		evision.noc_table_shown[report.report_name] = true;
		report.page.wrapper.addClass("ev-noc-summary-only");
	}
	report.__ev_table_btn = report.page.add_inner_button(__("See summary"), () => {
		report.page.wrapper.removeClass("ev-noc-summary-only");  // the dashboard comes back with the button
		evision.noc_table_shown[report.report_name] = !evision.noc_table_shown[report.report_name];
		evision.noc_apply_table(report);
		if (evision.noc_table_shown[report.report_name]) {
			// the table was hidden while the report drew, so let it size itself now
			window.dispatchEvent(new Event("resize"));
			setTimeout(() => report.$report[0].scrollIntoView({ behavior: "smooth", block: "start" }), 50);
		}
	});
	// 2026-12-03: the same report, with its current filters, in a new browser tab
	report.page.add_inner_button("↗ " + __("Open in new tab"), () => evision.noc_report_new_tab(report));
	report.page.add_inner_button(__("Full screen"), () => {
		var el = report.page.wrapper[0];
		if (document.fullscreenElement) document.exitFullscreen();
		else if (el.requestFullscreen) el.requestFullscreen().catch(() => frappe.show_alert(__("Full screen is blocked in this browser")));
	});
	evision.noc_apply_table(report);
	// Frappe reuses one report page: another (non-NOC) report always gets its table back
	if (!evision.__noc_route_hook) {
		evision.__noc_route_hook = true;
		frappe.router.on("change", () => setTimeout(() => {
			var qr = frappe.query_report;
			if (qr && qr.$report && !evision.noc_reports.has(qr.report_name)) {
				qr.$report.removeClass("ev-noc-hidden");
				qr.page.wrapper.removeClass("ev-noc-report ev-noc-table-hidden ev-noc-summary-only");
			}
		}, 300));
	}
};

// Date: 2026-12-03
// Frappe's report table cuts any text wider than its column with "..." (frappe-datatable CSS). Each
// column is widened to its longest cell (as the report shows it, after the formatter) and its
// heading, the way the table's own double-click on a column edge does, so everything shows in full.
// Columns are only made wider, never narrower; the user can still drag them.
evision.noc_fit_columns = function (datatable) {
	var dm = datatable && datatable.datamanager, cm = datatable && datatable.columnmanager;
	if (!dm || !cm || !datatable.cellmanager || !datatable.bodyScrollable) return;
	var sample = datatable.bodyScrollable.querySelector(".dt-cell__content");
	if (!sample) return;
	var css = getComputedStyle(sample);
	var ctx = (evision.__fit_canvas = evision.__fit_canvas || document.createElement("canvas")).getContext("2d");
	var measure = function (text, bold) {
		ctx.font = (bold ? "600 " : "") + css.fontSize + " " + css.fontFamily;
		return ctx.measureText(text).width;
	};
	var pad = ["paddingLeft", "paddingRight", "borderLeftWidth", "borderRightWidth"].reduce((s, k) => s + (parseFloat(css[k]) || 0), 0);
	var rows = dm.getRows() || [];
	var div = document.createElement("div");
	var changed = false;
	dm.getColumns().forEach(function (col) {
		if (!col || String(col.id || "").startsWith("_")) return;  // row number / checkbox columns
		// the longest few raw values, shown through the cell formatter (colours, chips, dates)
		var cells = rows.map((r) => r[col.colIndex]).filter((c) => c && c.content != null && c.content !== "")
			.sort((a, b) => String(b.content).length - String(a.content).length).slice(0, 5);
		var widest = measure(String(col.content || col.name || ""), true) + 34;  // heading + sort / menu icon
		cells.forEach(function (cell) {
			div.innerHTML = datatable.cellmanager.getCellHTML(cell);
			var c = div.querySelector(".dt-cell__content");
			var text = (c ? c.textContent : String(cell.content)).trim();
			// tree reports: the first column also holds the indent and the fold arrow
			var meta = (rows[cell.rowIndex] || {}).meta || {};
			var tree = col.colIndex === 1 || col.colIndex === datatable.options.treeColumnIndex ? 28 + (meta.indent || 0) * 20 : 0;
			widest = Math.max(widest, measure(text) + tree);
		});
		var want = Math.ceil(widest + pad + 8);
		if (want > (col.width || 0)) {
			dm.updateColumn(col.colIndex, { width: want });
			cm.setColumnHeaderWidth(col.colIndex);
			cm.setColumnWidth(col.colIndex);
			changed = true;
		}
	});
	if (changed && datatable.style) {
		datatable.style.refreshStickyColumns && datatable.style.refreshStickyColumns();
		datatable.style.setBodyStyle && datatable.style.setBodyStyle();
	}
};

// Date: 2026-12-03
// Every other row of a NOC report gets the class "ev-alt" (light blue, CSS in noc_apply_table).
// frappe-datatable draws only the rows on screen (HyperList) and redraws them while scrolling, and a
// folded tree hides rows, so CSS :nth-child would flicker and drift. Instead each row's place in
// the rows being shown (sorted / filtered / folded order) is noted whenever the table renders them
// (bodyRenderer.renderRows), and the row's HTML (rowmanager.getRowHTML) gets the class from it.
evision.noc_stripe_rows = function (datatable) {
	var br = datatable && datatable.bodyRenderer, rm = datatable && datatable.rowmanager, dm = datatable && datatable.datamanager;
	if (!br || !rm || !dm || typeof br.renderRows !== "function" || typeof rm.getRowHTML !== "function") return;
	if (!datatable.__ev_striped) {
		datatable.__ev_striped = true;
		var render_rows = br.renderRows;
		br.renderRows = function (rows) {
			var shown = new Set((rows || []).map((r) => r.meta && r.meta.rowIndex));
			var order = (dm.rowViewOrder || []).filter((i) => shown.has(i));
			br.__ev_place = new Map(order.map((rowIndex, place) => [rowIndex, place]));
			return render_rows.apply(this, arguments);
		};
		var row_html = rm.getRowHTML;
		rm.getRowHTML = function (row, props) {
			var html = row_html.apply(this, arguments);
			var place = props && !props.isHeader && !props.isFilter && br.__ev_place ? br.__ev_place.get(props.rowIndex) : undefined;
			return place % 2 === 1 ? html.replace('class="dt-row ', 'class="dt-row ev-alt ') : html;
		};
	}
	// the rows already on screen were drawn before the wrap: draw the same rows once more
	if (br.visibleRows && br.visibleRows.length) br.renderRows(br.visibleRows);
};

evision.noc_report_after_render = function (datatable) {
	if (datatable && datatable.bodyScrollable) {
		datatable.bodyScrollable.style.height = "calc(100vh - 150px)";
	}
	// 2026-12-03: no "..." in the table (any failure leaves Frappe's widths as they were)
	try { evision.noc_fit_columns(datatable); } catch (e) { console.warn("noc_fit_columns", e); }
	// 2026-12-03: alternating row colours (a failure leaves the plain table)
	try { evision.noc_stripe_rows(datatable); } catch (e) { console.warn("noc_stripe_rows", e); }
	evision.noc_apply_table(frappe.query_report);
	// Frappe's report page replaces a chart's axisOptions with its own (query_report.js
	// get_chart_options), so the report's own ones (xIsSeries: show every n-th date label instead
	// of squeezing all into "0..") are merged back and the chart drawn once more.
	var qr = frappe.query_report;
	// own key "ev_axis": Frappe overwrites axisOptions on the very object the report sent
	var own = qr && qr.raw_data && qr.raw_data.chart && qr.raw_data.chart.ev_axis;
	if (own && qr.chart_options && !qr.chart_options._ev_axis) {
		var extra = Object.assign({}, own);
		// 2026-11-26: "integer": counts on the y axis as whole numbers (not "100.00")
		if (extra.integer) {
			delete extra.integer;
			extra.numberFormatter = (v) => String(Math.round(v));
		}
		qr.chart_options.axisOptions = Object.assign({}, qr.chart_options.axisOptions, extra);
		qr.chart_options._ev_axis = 1;
		qr.render_chart(qr.chart_options);
	}
	evision.noc_report_month_bands();
};

// Date: 2026-12-17
// Sidebar headings with nothing under them are not drawn. Frappe's server drops the links a user
// may not open (a NOC executive: NOC Reports, Performance & Teams, Settings; emp_tracking/
// noc_access.py) but keeps their Section Break, and the desk draws it as an empty heading.
// A heading is empty when the next row (spacers skipped) is another heading or the end of the
// list. Runs inside Frappe's own nest_section_items, before it groups the rows; skipped when a
// Frappe version no longer has that method.
evision.drop_empty_sidebar_sections = function (items) {
	if (!Array.isArray(items)) return items;
	return items.filter((item, i) => {
		if (item.type !== "Section Break") return true;
		for (let j = i + 1; j < items.length; j++) {
			if (items[j].type === "Spacer") continue;
			return items[j].type !== "Section Break";
		}
		return false;
	});
};
// Date: 2026-12-19
// Sidebar links a role must not see even when another of its roles opens the screen. Frappe's page
// roles can only grant, so a Project Head who is also FTTH Manager would still get the Billing
// Dashboard (user: "In project head, remove billing dashboard"). Same rule as the server's
// ftth/dashboards.billing_denied(); System Managers keep everything.
evision.SIDEBAR_DENIED = [{ role: "Project Head", link_type: "Page", link_to: "oh-billing-dashboard" }];
evision.drop_denied_sidebar_links = function (items) {
	if (!Array.isArray(items) || frappe.user.has_role("System Manager")) return items;
	const denied = evision.SIDEBAR_DENIED.filter((d) => frappe.user.has_role(d.role));
	if (!denied.length) return items;
	return items.filter((item) => !denied.some((d) => item.link_type === d.link_type && item.link_to === d.link_to));
};
if (frappe.ui && frappe.ui.Sidebar && frappe.ui.Sidebar.prototype.nest_section_items) {
	const ev_nest_section_items = frappe.ui.Sidebar.prototype.nest_section_items;
	frappe.ui.Sidebar.prototype.nest_section_items = function () {
		// 2026-12-19: denied links first, so a heading left empty by them is dropped too
		this.sidebar_items = evision.drop_denied_sidebar_links(this.sidebar_items);
		this.sidebar_items = evision.drop_empty_sidebar_sections(this.sidebar_items);
		return ev_nest_section_items.apply(this, arguments);
	};
}
