// Copyright (c) 2026, Softworld and contributors
// ---------------------------------------------------------------------------------------------
// Permission Settings. Created 2026-12-30.
// User: "here add permission settings" (OverHead Project > Settings, next to OH Settings); chosen: an E / V
// editor. The grid of the user's sheet NOC_and_OH_Fields.xlsx on screen: one row per work order / complaint
// field (in form order, grouped by tab), one column per sheet column (Project Manager, Area Manager, ...).
// A cell is E (may edit), V (may only view) or – (not shown to that role); clicking it goes E -> V -> – -> E.
// "Save" stores the grid (field_edit_rules.save_permission_grid) and the forms follow it at once; "Back to
// sheet" drops the saved grid. Project Head / FTTH Manager change the work order grid, NOC Manager the
// complaint grid, System Manager both (the server checks it again).
// Change log
//   2026-12-30  "Mobile app" view (user: "in OH and NOC settings also add what to be shown on app and to whom";
//               chosen: an App view on this page). Rows: what the app shows on a work order / complaint; columns:
//               Splicer, Assistant Splicer, Area Manager; a cell is ✓ (shown) or – (hidden). Saved by
//               app_visibility.save_app_grid; the switch at the top picks "Desk fields" or "Mobile app".
// ---------------------------------------------------------------------------------------------

const PS_METHOD = "emp_tracking.field_edit_rules";
const PS_NEXT = { e: "v", v: "", "": "e" };
const PS_TEXT = { e: "E", v: "V", "": "–" };
// 2026-12-30: the "Mobile app" view's server methods (get / save / reset, same shape as the desk grid's)
const PS_MODES = {
	desk: { get: `${PS_METHOD}.get_permission_grid`, save: `${PS_METHOD}.save_permission_grid`,
		reset: `${PS_METHOD}.reset_permission_grid` },
	app: { get: "emp_tracking.app_visibility.get_app_grid", save: "emp_tracking.app_visibility.save_app_grid",
		reset: "emp_tracking.app_visibility.reset_app_grid" },
};

frappe.pages["permission-settings"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Permission Settings"), single_column: true });
	wrapper.permission_settings = new PermissionSettings(page);
};

class PermissionSettings {
	constructor(page) {
		this.page = page;
		this.data = null;
		this.dirty = false;
		this.mode = "desk";  // 2026-12-30: "desk" (E / V / – per field) or "app" (what the mobile app shows)
		this.$body = $(`<div class="ps-wrap">
			<div class="ps-top">
				<div class="ps-modes"></div>
				<div class="ps-forms"></div>
				<input type="search" class="form-control input-sm ps-search" placeholder="${__("Search field or tab")}">
			</div>
			<div class="ps-legend ps-legend-desk text-muted">
				<span class="ps-cell ps-e">E</span> ${__("may edit")}
				<span class="ps-cell ps-v">V</span> ${__("may only view")}
				<span class="ps-cell ps-n">–</span> ${__("not shown to that role")}
				<span class="ps-note">${__("Click a cell to change it, then Save. System Manager always sees and edits everything.")}</span>
			</div>
			<div class="ps-legend ps-legend-app text-muted" style="display:none">
				<span class="ps-cell ps-e">✓</span> ${__("shown in the mobile app")}
				<span class="ps-cell ps-n">–</span> ${__("not shown to that person")}
				<span class="ps-note">${__("Click a cell to change it, then Save. The app follows it the next time the list is loaded.")}</span>
			</div>
			<div class="ps-status"></div>
			<div class="ps-table-wrap"></div>
		</div>`).appendTo(page.body);
		this.page.set_primary_action(__("Save"), () => this.save(), "save");
		this.page.set_secondary_action(__("Back to sheet"), () => this.reset());
		this.$body.find(".ps-search").on("input", () => this.filter());
		// leaving with unsaved changes asks first (Frappe's own route change)
		frappe.router.on("change", () => {
			if (this.dirty && frappe.get_route()[0] !== "permission-settings") {
				frappe.show_alert({ message: __("Permission Settings: changes not saved"), indicator: "orange" });
			}
		});
		this.load();
	}

	async load(doctype) {
		this.data = await frappe.xcall(PS_MODES[this.mode].get, { doctype: doctype || null });
		this.dirty = false;
		this.render();
	}

	// Date: 2026-12-30
	// "Desk fields" / "Mobile app" switch; the form (work order / complaint) stays the same.
	switch_mode(mode) {
		const go = () => {
			this.mode = mode;
			this.load(this.data && this.data.doctype);
		};
		if (this.dirty) frappe.confirm(__("Your changes are not saved. Switch anyway?"), go);
		else go();
	}

	render() {
		const d = this.data;
		const esc = frappe.utils.escape_html;
		// 2026-12-30: mode switch and its legend
		const $modes = this.$body.find(".ps-modes").empty();
		[["desk", __("Desk fields")], ["app", __("Mobile app")]].forEach(([m, label]) => {
			$(`<button class="btn btn-xs ${m === this.mode ? "btn-dark" : "btn-default"}">${esc(label)}</button>`)
				.on("click", () => m !== this.mode && this.switch_mode(m)).appendTo($modes);
		});
		this.$body.find(".ps-legend-desk").toggle(this.mode === "desk");
		this.$body.find(".ps-legend-app").toggle(this.mode === "app");
		this.page.set_secondary_action(this.mode === "app" ? __("Back to default") : __("Back to sheet"), () => this.reset());
		if (this.mode === "app") {
			this.render_app(d, esc);
			return;
		}
		// form switcher, only when the user may change both grids
		const $forms = this.$body.find(".ps-forms").empty();
		if (d.doctypes.length > 1) {
			d.doctypes.forEach((dt) => {
				$(`<button class="btn btn-xs ${dt === d.doctype ? "btn-primary" : "btn-default"}">${esc(__(dt))}</button>`)
					.on("click", () => this.switch_to(dt)).appendTo($forms);
			});
		} else {
			$forms.html(`<b>${esc(__(d.doctype))}</b>`);
		}
		this.$body.find(".ps-status").html(d.customised
			? `<span class="indicator-pill orange">${__("Changed on this site (not the sheet's rules)")}</span>`
			: `<span class="indicator-pill green">${__("As in the sheet")}</span>`);

		let html = `<table class="ps-table"><thead><tr><th class="ps-field">${__("Field")}</th>`;
		d.columns.forEach((c) => { html += `<th>${esc(c)}</th>`; });
		html += "</tr></thead><tbody>";
		let tab = null;
		d.rows.forEach((row, i) => {
			if (row.tab !== tab) {
				tab = row.tab;
				html += `<tr class="ps-tab" data-tab="${esc(tab.toLowerCase())}"><td colspan="${d.columns.length + 1}">${esc(tab)}</td></tr>`;
			}
			html += `<tr class="ps-row" data-i="${i}" data-search="${esc((row.label + " " + row.fieldname + " " + row.tab + " " + row.section).toLowerCase())}">
				<td class="ps-field"><div>${esc(row.label)}</div><div class="text-muted small">${esc(row.section || "")}</div></td>`;
			d.columns.forEach((c) => {
				const v = row.cells[c] || "";
				html += `<td><button class="ps-cell ps-${v || "n"}" data-col="${esc(c)}">${PS_TEXT[v]}</button></td>`;
			});
			html += "</tr>";
		});
		html += "</tbody></table>";
		const $wrap = this.$body.find(".ps-table-wrap").html(html);
		$wrap.find(".ps-cell").on("click", (e) => {
			const $btn = $(e.currentTarget);
			const row = d.rows[$btn.closest("tr").data("i")];
			const col = $btn.attr("data-col");
			const v = PS_NEXT[row.cells[col] || ""];
			row.cells[col] = v;
			$btn.text(PS_TEXT[v]).removeClass("ps-e ps-v ps-n").addClass(`ps-${v || "n"}`);
			this.dirty = true;
		});
		this.filter();
	}

	// Date: 2026-12-30
	// The form switcher and status line, shared by both views.
	render_header(d, esc) {
		const $forms = this.$body.find(".ps-forms").empty();
		if (d.doctypes.length > 1) {
			d.doctypes.forEach((dt) => {
				$(`<button class="btn btn-xs ${dt === d.doctype ? "btn-primary" : "btn-default"}">${esc(__(dt))}</button>`)
					.on("click", () => this.switch_to(dt)).appendTo($forms);
			});
		} else {
			$forms.html(`<b>${esc(__(d.doctype))}</b>`);
		}
		this.$body.find(".ps-status").html(d.customised
			? `<span class="indicator-pill orange">${__("Changed on this site")}</span>`
			: `<span class="indicator-pill green">${this.mode === "app" ? __("As the app showed before") : __("As in the sheet")}</span>`);
	}

	// Date: 2026-12-30
	// "Mobile app" view: one row per thing the app shows, ✓ / – per person.
	render_app(d, esc) {
		this.render_header(d, esc);
		let html = `<table class="ps-table"><thead><tr><th class="ps-field">${__("In the app")}</th>`;
		d.columns.forEach((c) => { html += `<th>${esc(__(c))}</th>`; });
		html += "</tr></thead><tbody>";
		d.rows.forEach((row, i) => {
			html += `<tr class="ps-row" data-i="${i}" data-search="${esc((row.label + " " + row.key).toLowerCase())}">
				<td class="ps-field">${esc(row.label)}</td>`;
			d.columns.forEach((c) => {
				const on = !!row.cells[c];
				html += `<td><button class="ps-cell ${on ? "ps-e" : "ps-n"}" data-col="${esc(c)}">${on ? "✓" : "–"}</button></td>`;
			});
			html += "</tr>";
		});
		html += "</tbody></table>";
		const $wrap = this.$body.find(".ps-table-wrap").html(html);
		$wrap.find(".ps-cell").on("click", (e) => {
			const $btn = $(e.currentTarget);
			const row = d.rows[$btn.closest("tr").data("i")];
			const col = $btn.attr("data-col");
			row.cells[col] = row.cells[col] ? 0 : 1;
			$btn.text(row.cells[col] ? "✓" : "–").toggleClass("ps-e", !!row.cells[col]).toggleClass("ps-n", !row.cells[col]);
			this.dirty = true;
		});
		this.filter();
	}

	filter() {
		const q = (this.$body.find(".ps-search").val() || "").trim().toLowerCase();
		const $rows = this.$body.find("tr.ps-row");
		$rows.each((_i, tr) => $(tr).toggle(!q || tr.dataset.search.includes(q)));
		// a tab heading shows while one of its rows does
		this.$body.find("tr.ps-tab").each((_i, tr) => {
			const $next = $(tr).nextUntil("tr.ps-tab", "tr.ps-row");
			$(tr).toggle($next.filter((_j, r) => r.style.display !== "none").length > 0);
		});
	}

	switch_to(doctype) {
		if (this.dirty) {
			frappe.confirm(__("Your changes are not saved. Switch anyway?"), () => this.load(doctype));
		} else {
			this.load(doctype);
		}
	}

	async save() {
		const cells = {};
		// 2026-12-30: app rows are named by key, desk rows by fieldname
		this.data.rows.forEach((r) => { cells[r.key || r.fieldname] = r.cells; });
		this.data = await frappe.xcall(PS_MODES[this.mode].save, { doctype: this.data.doctype, cells },
			"POST", { freeze: true, freeze_message: __("Saving...") });
		this.dirty = false;
		this.render();
		frappe.show_alert({ message: this.mode === "app"
			? __("Saved. The app shows it the next time the list is loaded.")
			: __("Saved. Users see it when they open or reload the form."), indicator: "green" });
	}

	reset() {
		const question = this.mode === "app"
			? __("Go back to what the app showed before for {0}? Every change made here for this form is removed.", [__(this.data.doctype)])
			: __("Go back to the sheet's rules for {0}? Every change made here for this form is removed.", [__(this.data.doctype)]);
		frappe.confirm(question, async () => {
			this.data = await frappe.xcall(PS_MODES[this.mode].reset, { doctype: this.data.doctype },
				"POST", { freeze: true });
			this.dirty = false;
			this.render();
			frappe.show_alert({ message: __("Back to the sheet's rules"), indicator: "green" });
		});
	}
}
