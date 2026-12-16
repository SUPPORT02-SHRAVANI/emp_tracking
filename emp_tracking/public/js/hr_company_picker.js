// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// HR company picker. Created 2026-12-11.
//
// User's request (2026-12-11): on the desk home, after clicking the "Frappe HR" tile, ask which
// company (RKBG IPTECH, RKBG INFRATECH or RKBG AUTOTECH) to work in.
//
// How it works
//   - A click listener in the capture phase on the document sees the click on the "Frappe HR"
//     desktop tile (<a class="desktop-icon" data-id="Frappe HR">, Frappe's desktop_icons_item.html)
//     before Frappe's own handler, stops it and shows a dialog with one button per company that
//     has Active employees the user can see (User Permissions apply). The current one is highlighted.
//   - The choice is saved with Frappe's own Session Defaults API (set_session_default_values ->
//     user default "company"), the same thing as Navbar > Session Defaults. New HR / payroll
//     documents, report filters and the Employee Roster then start with that company.
//   - The tile is then clicked again with a one-time flag, so Frappe opens HR exactly as before.
//   - Soft company filter on HR / payroll lists (user chose "option 1 soft filter", 2026-12-11):
//     every list of an HRMS-module doctype (and Employee) that has a "company" field opens with
//     Company = the chosen company. It is a normal list filter: the user can remove it with its ✕.
//     How: hooks.py adds public/js/hr_company_filter.js to those doctypes' list JS (doctype_list_js);
//     it calls emp_tracking_hr_company.wrap_loaded(), which chains each such doctype's
//     listview_settings.onload (HRMS's own onload still runs first). Choosing another company in
//     the dialog also updates the lists already open in this browser tab.
//   No Frappe or HRMS file is changed; only our app_include_js and doctype_list_js add this.
//
// Change log
//   2026-12-11  Created.
//   2026-12-11  Companies shown as icon tiles like the desk home modules (logo or short name on a
//               coloured square), instead of plain buttons (user's request).
//   2026-12-11  Soft company filter on HR / payroll lists (wrap_loaded, apply_company).
// ---------------------------------------------------------------------------------------------

(function () {
	const TILE = 'a.desktop-icon[data-id="Frappe HR"]';
	const SET_DEFAULTS = "frappe.core.doctype.session_default_settings.session_default_settings.set_session_default_values";
	let pass_through = false; // true while we re-click the tile after a company was chosen

	// ---- soft company filter on HR / payroll lists -------------------------------------------
	// HRMS modules (Module Def app_name = hrms) plus Employee (ERPNext "Setup" module).
	const HR_MODULES = new Set(["HR", "Payroll", "Leaves", "Shift and Attendance", "Expenses", "Recruitment",
		"Performance", "Tenure", "Tax and Benefits", "HR Setup"]);

	function is_hr_list(doctype) {
		const meta = locals.DocType && locals.DocType[doctype];
		if (!meta || meta.istable || meta.issingle) return false;
		if (doctype !== "Employee" && !HR_MODULES.has(meta.module)) return false;
		const df = frappe.meta.get_docfield(doctype, "company");
		return !!(df && df.fieldtype === "Link" && df.options === "Company");
	}

	// Set the list's Company filter to the chosen company (replacing another company filter).
	function apply_company(list_view) {
		const company = frappe.defaults.get_user_default("Company");
		if (!company || !list_view || !list_view.filter_area || !is_hr_list(list_view.doctype)) return;
		// Company shown as a standard filter field at the top of the list (e.g. Employee)
		const field = list_view.page && list_view.page.fields_dict && list_view.page.fields_dict.company;
		if (field) {
			if (field.get_value() !== company) field.set_value(company);
			return;
		}
		const current = list_view.filter_area.get().filter((f) => f[1] === "company");
		if (current.length === 1 && current[0][2] === "=" && current[0][3] === company) return;
		const old = current.length && list_view.filter_area.filter_list.get_filter("company");
		if (old) old.remove();
		list_view.filter_area.add([[list_view.doctype, "company", "=", company]]);
	}

	// Chain listview_settings.onload of one doctype (once per settings object).
	function wrap(doctype) {
		const settings = (frappe.listview_settings[doctype] = frappe.listview_settings[doctype] || {});
		if (settings.__emp_tracking_company) return;
		settings.__emp_tracking_company = true;
		const previous = settings.onload;
		settings.onload = function (list_view) {
			if (previous) previous.apply(this, arguments);
			apply_company(list_view);
		};
	}

	// Called from hr_company_filter.js (each HR doctype's list JS) after the doctype is loaded.
	function wrap_loaded() {
		Object.keys(locals.DocType || {}).forEach((dt) => is_hr_list(dt) && wrap(dt));
	}

	// After a new company is chosen: update the HR lists already built in this tab.
	function refresh_open_lists() {
		Object.values(frappe.views.list_view || {}).forEach((lv) => {
			if (lv && lv.filter_area && lv.doctype) apply_company(lv);
		});
	}

	window.emp_tracking_hr_company = { wrap_loaded, apply_company };

	document.addEventListener(
		"click",
		(event) => {
			const tile = event.target.closest && event.target.closest(TILE);
			if (!tile) return;
			// desk edit mode (arranging icons): leave Frappe alone
			if ($(".desktop-wrapper").attr("data-mode") === "Edit") return;
			if (pass_through) {
				pass_through = false;
				return;
			}
			event.preventDefault();
			event.stopImmediatePropagation();
			pick_company(tile);
		},
		true
	);

	// Companies that have Active employees the user can see (so an empty demo company such as
	// SWSPL is not offered). frappe.client.get_list respects User Permissions.
	function hr_companies() {
		return frappe
			.xcall("frappe.client.get_list", { doctype: "Employee", fields: ["company"],
				filters: { status: "Active" }, group_by: "company", order_by: "company asc", limit_page_length: 50 })
			.then((rows) => rows.filter((r) => r.company).map((r) => ({ name: r.company })));
	}

	// Tile colours, in the style of the desk home module icons (one per company, in name order).
	const COLOURS = ["#3b63e0", "#e2611d", "#2fb37f", "#8a4fd8", "#d63f6b", "#0f9bb5"];

	// Short text on a tile: the company name without a shared first word ("RKBG IPTECH" -> "IP"),
	// so the three RKBG companies read AU / IN / IP instead of the same "R".
	function initials(name, all) {
		const words = name.split(/\s+/);
		const shared = all.every((c) => c.name.split(/\s+/)[0] === words[0]);
		const word = (shared && words.length > 1 ? words[1] : words[0]) || name;
		return word.slice(0, 2).toUpperCase();
	}

	// Company logos (Company.company_logo) are shown on the tile only when a company has its own;
	// a logo shared by several companies (e.g. one group logo) would make the tiles look the same.
	function with_logos(companies) {
		return frappe.db
			.get_list("Company", { fields: ["name", "company_logo"], filters: { name: ["in", companies.map((c) => c.name)] } })
			.then((rows) => {
				const logo = Object.fromEntries(rows.map((r) => [r.name, r.company_logo]));
				const uses = {};
				rows.forEach((r) => r.company_logo && (uses[r.company_logo] = (uses[r.company_logo] || 0) + 1));
				return companies.map((c) => ({ ...c, logo: uses[logo[c.name]] === 1 ? logo[c.name] : null }));
			})
			.catch(() => companies);
	}

	function pick_company(tile) {
		hr_companies().then(with_logos).then((companies) => {
			// one company only (or none visible): nothing to ask
			if (companies.length < 2) return open_tile(tile);
			const current = frappe.defaults.get_user_default("Company");
			const esc = frappe.utils.escape_html;
			const d = new frappe.ui.Dialog({ title: __("Which company?"), fields: [{ fieldname: "list", fieldtype: "HTML" }] });
			// a grid of icon tiles like the desk home: rounded coloured square + name under it
			const tiles = companies
				.map((c, i) => {
					const is_current = c.name === current;
					const face = c.logo
						? `<img src="${esc(c.logo)}" alt="" style="width: 100%; height: 100%; object-fit: contain; border-radius: 14px; background: #fff;">`
						: esc(initials(c.name, companies));
					return `<a href="#" class="er-co-tile" data-company="${esc(c.name)}">
						<div class="er-co-icon" style="background: ${COLOURS[i % COLOURS.length]};">${face}
							${is_current ? `<span class="er-co-tick">✓</span>` : ""}</div>
						<div class="er-co-name">${esc(c.name)}</div>
						${is_current ? `<div class="er-co-current">${__("current")}</div>` : ""}</a>`;
				})
				.join("");
			d.fields_dict.list.$wrapper.html(`
				<style>
					.er-co-grid { display: flex; flex-wrap: wrap; justify-content: center; gap: 28px; padding: 12px 4px 8px; }
					.er-co-tile { width: 110px; text-align: center; text-decoration: none !important; color: var(--text-color); }
					.er-co-icon { position: relative; width: 64px; height: 64px; margin: 0 auto 8px; border-radius: 16px;
						display: flex; align-items: center; justify-content: center; color: #fff; font-size: 22px;
						font-weight: 700; letter-spacing: .5px; transition: transform .12s, box-shadow .12s; }
					.er-co-tile:hover .er-co-icon { transform: translateY(-2px); box-shadow: 0 6px 14px rgba(0,0,0,.15); }
					.er-co-name { font-size: 13px; font-weight: 600; line-height: 1.25; }
					.er-co-current { font-size: 11px; color: var(--text-muted); }
					.er-co-tick { position: absolute; right: -6px; top: -6px; width: 22px; height: 22px; border-radius: 50%;
						background: var(--green-500, #2fb37f); color: #fff; font-size: 13px; line-height: 22px;
						border: 2px solid var(--modal-bg, #fff); }
				</style>
				<div class="er-co-grid">${tiles}</div>`);
			d.fields_dict.list.$wrapper.on("click", "a[data-company]", (e) => {
				e.preventDefault();
				const company = e.currentTarget.dataset.company;
				d.hide();
				set_company(company).then(() => open_tile(tile));
			});
			d.show();
		});
	}

	// Save the company as the user's (session) default: Frappe's Session Defaults API.
	function set_company(company) {
		return frappe
			.call({ method: SET_DEFAULTS, args: { default_values: { company } } })
			.then(() => {
				frappe.defaults.set_user_default_local("company", company);
				refresh_open_lists();
				frappe.show_alert({ message: __("Company: {0}", [company]), indicator: "green" });
			});
	}

	function open_tile(tile) {
		pass_through = true;
		tile.click();
	}
})();
