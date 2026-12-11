// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Employee Roster (Desk page /app/employee-roster). Created 2026-12-11.
//
// How this file works
//   A month calendar: employees down the side, days across the top (employee_roster.get_roster).
//   Each cell shows the employee's day as HRMS sees it: WO (weekly off), H (company holiday),
//   L (approved leave), the attendance letter (P / A / HD ...), a lock when a salary slip covers it.
//   HR (HR Manager / HR User / System Manager):
//     - click a cell: weekly off on / off (employee_roster.set_off). Holidays, leave and locked
//       days cannot be clicked; the reason is shown instead;
//     - click an employee's name: "same day every week" for this month (set_month_weekday);
//     - "Weekly Off Rotation": the rotation tool (weekly_off_roster.create_weekly_off_roster) for
//       many employees and weeks, with a preview.
//   Every change is saved in the employee's own Holiday List, which HRMS attendance, leave and
//   payroll read; a past day made off has its Absent attendance cancelled (see weekly_off_roster.py).
//   Colours use Frappe CSS variables, so light and dark themes work.
//
// Change log
//   2026-12-11  Created.
// ---------------------------------------------------------------------------------------------

frappe.pages["employee-roster"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Employee Roster"), single_column: true });
	new EmployeeRoster(page);
};

const ER_API = "emp_tracking.emp_tracking.page.employee_roster.employee_roster.";
const ER_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

class EmployeeRoster {
	constructor(page) {
		this.page = page;
		this.month = moment().startOf("month");
		this.esc = frappe.utils.escape_html;
		this.make_toolbar();
		this.$body = $(`<div class="er-wrap"></div>`).appendTo(page.main);
		this.add_style();
		this.load();
	}

	make_toolbar() {
		const p = this.page;
		p.add_inner_button(__("Weekly Off Rotation"), () => this.rotation_dialog());
		p.set_secondary_action(__("Refresh"), () => this.load());
		this.f = {
			prev: p.add_field({ fieldtype: "Button", fieldname: "prev", label: "‹", click: () => this.shift(-1) }),
			month: p.add_field({ fieldtype: "Data", fieldname: "month_label", read_only: 1 }),
			next: p.add_field({ fieldtype: "Button", fieldname: "next", label: "›", click: () => this.shift(1) }),
			company: p.add_field({ fieldtype: "Link", fieldname: "company", options: "Company", label: __("Company"),
				default: frappe.defaults.get_user_default("Company"), change: () => this.load() }),
			department: p.add_field({ fieldtype: "Link", fieldname: "department", options: "Department",
				label: __("Department"), change: () => this.load() }),
			branch: p.add_field({ fieldtype: "Link", fieldname: "branch", options: "Branch", label: __("Work Location"),
				change: () => this.load() }),
			search: p.add_field({ fieldtype: "Data", fieldname: "search", label: __("Search employee"),
				change: () => this.load() }),
		};
	}

	shift(n) {
		this.month = this.month.clone().add(n, "months");
		this.load();
	}

	load() {
		this.f.month.set_value(this.month.format("MMMM YYYY"));
		frappe.call({
			method: ER_API + "get_roster",
			args: {
				month: this.month.format("YYYY-MM"),
				company: this.f.company.get_value(),
				department: this.f.department.get_value(),
				branch: this.f.branch.get_value(),
				search: this.f.search.get_value(),
			},
			freeze: true,
			callback: (r) => this.render(r.message || { days: [], employees: [] }),
		});
	}

	render(data) {
		this.data = data;
		const today = frappe.datetime.get_today();
		const head = data.days
			.map((d) => {
				const m = moment(d);
				const cls = [m.isoWeekday() === 7 ? "er-sun" : "", d === today ? "er-today" : ""].join(" ");
				return `<th class="${cls}"><div>${m.date()}</div><div class="er-wd">${m.format("dd")}</div></th>`;
			})
			.join("");
		const rows = data.employees.map((e) => this.row_html(e)).join("");
		const note = data.can_edit
			? __("Click a day to set or remove a weekly off. Click a name for the same day every week.")
			: __("View only: only HR Manager or HR User can change weekly offs.");
		this.$body.html(`
			<div class="er-legend">
				<span class="er-chip er-wo">WO</span> ${__("Weekly off")}
				<span class="er-chip er-h">H</span> ${__("Holiday")}
				<span class="er-chip er-l">L</span> ${__("Leave")}
				<span class="er-chip er-lock">🔒</span> ${__("Salary slip made (locked)")}
				<span class="text-muted">· P / A / HD = ${__("attendance")}</span>
				<span class="text-muted er-note">${this.esc(note)}</span>
			</div>
			${data.truncated ? `<div class="text-warning small">${__("Only the first 500 employees are shown; use the filters.")}</div>` : ""}
			<div class="er-scroll">
				<table class="er-table">
					<thead><tr><th class="er-name">${__("Employee")}</th>${head}<th>${__("WO")}</th></tr></thead>
					<tbody>${rows || `<tr><td class="text-muted" colspan="${data.days.length + 2}">${__("No employees")}</td></tr>`}</tbody>
				</table>
			</div>`);

		this.$body.find("td.er-cell").on("click", (ev) => this.on_cell($(ev.currentTarget)));
		this.$body.find("td.er-name").on("click", (ev) => this.month_dialog($(ev.currentTarget).data("employee")));
	}

	row_html(e) {
		const cells = this.data.days.map((d) => this.cell_html(e.employee, d, e.cells[d] || {})).join("");
		return `<tr data-employee="${this.esc(e.employee)}">
			<td class="er-name" data-employee="${this.esc(e.employee)}" title="${this.esc(e.designation || "")}">
				<div class="er-ename">${this.esc(e.employee_name || e.employee)}</div>
				<div class="er-sub">${this.esc(e.employee)}${e.department ? " · " + this.esc(e.department) : ""}</div>
			</td>${cells}<td class="er-count">${e.wo_count}</td></tr>`;
	}

	cell_html(emp, d, c) {
		const cls = ["er-cell"];
		let main = "";
		if (c.out) cls.push("er-out");
		if (c.leave) { cls.push("er-l"); main = "L"; }
		else if (c.h) { cls.push("er-h"); main = "H"; }
		else if (c.wo) { cls.push("er-wo"); main = "WO"; }
		if (c.lock) cls.push("er-locked");
		if (d === frappe.datetime.get_today()) cls.push("er-today");
		const att = c.att && main !== "L" ? `<div class="er-att er-att-${this.esc(c.att)}">${this.esc(c.att)}</div>` : "";
		const tip = [c.leave ? __("Leave: {0}", [c.leave]) : "", c.lock ? __("Salary slip made") : ""].filter(Boolean).join(" · ");
		return `<td class="${cls.join(" ")}" data-employee="${this.esc(emp)}" data-day="${d}" title="${this.esc(tip)}">
			<div class="er-main">${main}${c.lock ? "🔒" : ""}</div>${att}</td>`;
	}

	on_cell($td) {
		if (!this.data.can_edit) return;
		const emp = $td.data("employee");
		const day = $td.data("day");
		const row = this.data.employees.find((e) => e.employee === emp);
		const c = (row && row.cells[day]) || {};
		const reason = c.out ? __("Not employed on this day")
			: c.lock ? __("Salary slip already made for this day")
			: c.leave ? __("On leave ({0}); change the leave instead", [c.leave])
			: c.h ? __("Company holiday") : "";
		if (reason) {
			frappe.show_alert({ message: reason, indicator: "orange" });
			return;
		}
		const off = c.wo ? 0 : 1;
		const go = () =>
			frappe.call({
				method: ER_API + "set_off",
				args: { employee: emp, day, off },
				callback: (r) => {
					if (!r.message) return;
					this.update_cells(emp, r.message.cells);
					if (r.message.message) frappe.show_alert({ message: r.message.message, indicator: "blue" });
				},
			});
		// a past day made off cancels its Absent attendance: ask first
		if (off && day < frappe.datetime.get_today() && c.att === "A") {
			frappe.confirm(__("{0} was marked Absent on {1}. Make it a weekly off and cancel that Absent attendance?",
				[this.esc(row.employee_name), frappe.datetime.str_to_user(day)]), go);
		} else {
			go();
		}
	}

	update_cells(emp, cells) {
		const row = this.data.employees.find((e) => e.employee === emp);
		if (!row) return;
		Object.entries(cells).forEach(([d, c]) => {
			row.cells[d] = c;
			const $td = this.$body.find(`td.er-cell[data-employee="${CSS.escape(emp)}"][data-day="${d}"]`);
			const $new = $(this.cell_html(emp, d, c));
			$new.on("click", (ev) => this.on_cell($(ev.currentTarget)));
			$td.replaceWith($new);
		});
		row.wo_count = this.data.days.filter((d) => (row.cells[d] || {}).wo).length;
		this.$body.find(`tr[data-employee="${CSS.escape(emp)}"] td.er-count`).text(row.wo_count);
	}

	month_dialog(emp) {
		if (!this.data.can_edit) return;
		const row = this.data.employees.find((e) => e.employee === emp);
		const d = new frappe.ui.Dialog({
			title: __("{0}: weekly off for {1}", [row.employee_name, this.month.format("MMMM YYYY")]),
			fields: [
				{ fieldname: "weekday", fieldtype: "Select", label: __("Same day every week"),
					options: [""].concat(ER_DAYS).join("\n"),
					description: __("Replaces this month's weekly offs. Empty = no weekly off this month.") },
			],
			primary_action_label: __("Apply"),
			primary_action: (v) => {
				frappe.call({
					method: ER_API + "set_month_weekday",
					args: { employee: emp, month: this.month.format("YYYY-MM"), weekday: v.weekday || "" },
					freeze: true,
					callback: (r) => {
						if (!r.message) return;
						this.update_cells(emp, r.message.cells);
						d.hide();
						if (r.message.skipped.length) {
							frappe.msgprint({ title: __("Not changed"), message: r.message.skipped.map((s) => this.esc(s)).join("<br>") });
						}
					},
				});
			},
		});
		d.show();
	}

	rotation_dialog() {
		const d = new frappe.ui.Dialog({
			title: __("Weekly Off Rotation"),
			size: "large",
			fields: [
				{ fieldname: "employees", label: __("Employees"), fieldtype: "MultiSelectList", reqd: 1,
					get_data: (txt) => frappe.db.get_link_options("Employee", txt, { status: "Active" }) },
				{ fieldtype: "Column Break" },
				{ fieldname: "start_date", label: __("Start Date"), fieldtype: "Date", reqd: 1,
					default: moment().add((8 - moment().isoWeekday()) % 7, "days").format("YYYY-MM-DD"),
					description: __("Each week runs 7 days from this date.") },
				{ fieldname: "weeks", label: __("Number of Weeks"), fieldtype: "Int", reqd: 1, default: 4 },
				{ fieldname: "stagger", label: __("Different day for each employee"), fieldtype: "Check", default: 1,
					description: __("Employee 1 starts at row 1 of the rotation, employee 2 at row 2, and so on.") },
				{ fieldtype: "Section Break", label: __("Weekly Off Rotation") },
				{ fieldname: "rotation", fieldtype: "Table", in_place_edit: true, data: [],
					description: __("Week 1 gets row 1, week 2 row 2, and so on, then it starts again. Each week ends up with exactly this one weekly off."),
					fields: [{ fieldname: "off_day", label: __("Weekly Off Day"), fieldtype: "Select",
						options: ER_DAYS.join("\n"), in_list_view: 1, reqd: 1 }] },
				{ fieldtype: "Section Break" },
				{ fieldname: "preview", fieldtype: "HTML" },
			],
			primary_action_label: __("Apply"),
			primary_action: () => run(false),
			secondary_action_label: __("Preview"),
			secondary_action: () => run(true),
		});
		const esc = this.esc;
		const run = (dry_run) => {
			const v = d.get_values();
			if (!v) return;
			const days = (v.rotation || []).map((r) => r.off_day).filter(Boolean);
			if (!days.length) return frappe.msgprint(__("Add at least one weekly off day to the rotation."));
			frappe.call({
				method: "emp_tracking.weekly_off_roster.create_weekly_off_roster",
				args: { employees: v.employees, off_days: days, start_date: v.start_date, weeks: v.weeks,
					stagger: v.stagger ? 1 : 0, dry_run: dry_run ? 1 : 0 },
				freeze: true,
				callback: (r) => {
					const res = r.message;
					if (!res) return;
					const colour = { "To Set": "blue", Set: "green", Skipped: "gray", Failed: "red" };
					const rows = res.rows.map((x) => `<tr>
						<td>${esc(x.employee_name || x.employee)}</td><td>${x.week}</td>
						<td>${frappe.datetime.str_to_user(x.start_date)} – ${frappe.datetime.str_to_user(x.end_date)}</td>
						<td>${esc(__(x.off_day))} ${frappe.datetime.str_to_user(x.off_date)}</td>
						<td><span class="indicator-pill ${colour[x.status] || "gray"}">${esc(__(x.status))}</span>
							<div class="small">${esc(x.message || "")}</div></td></tr>`).join("");
					const warn = (res.warnings || []).map((w) => `<div class="alert alert-warning small">${esc(w)}</div>`).join("");
					d.fields_dict.preview.$wrapper.html(`
						<p class="text-muted">${dry_run ? __("Preview only, nothing changed yet.")
							: __("{0} weeks set, {1} skipped, {2} failed.", [res.created, res.skipped, res.failed])}</p>${warn}
						<div style="max-height: 340px; overflow: auto;"><table class="table table-bordered table-sm">
						<thead><tr><th>${__("Employee")}</th><th>${__("Week")}</th><th>${__("Dates")}</th>
						<th>${__("Weekly Off")}</th><th>${__("Status")}</th></tr></thead><tbody>${rows}</tbody></table></div>`);
					if (!dry_run) this.load();
				},
			});
		};
		d.show();
	}

	add_style() {
		if (document.getElementById("er-style")) return;
		$(`<style id="er-style">
			.er-wrap { padding: 8px 0; }
			.er-legend { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 8px; font-size: 12px; }
			.er-legend .er-note { margin-left: auto; }
			.er-chip { display: inline-block; min-width: 26px; text-align: center; border-radius: 4px; padding: 0 4px; font-weight: 600; }
			.er-scroll { overflow: auto; max-height: calc(100vh - 230px); border: 1px solid var(--border-color); border-radius: 6px; }
			.er-table { border-collapse: separate; border-spacing: 0; font-size: 12px; }
			.er-table th, .er-table td { border-bottom: 1px solid var(--border-color); border-right: 1px solid var(--border-color);
				text-align: center; padding: 2px; min-width: 34px; height: 34px; background: var(--card-bg); }
			.er-table thead th { position: sticky; top: 0; z-index: 2; background: var(--subtle-fg); font-weight: 600; }
			.er-table .er-wd { font-size: 10px; color: var(--text-muted); font-weight: 400; }
			.er-table th.er-sun { color: var(--red-600); }
			.er-table .er-name { position: sticky; left: 0; z-index: 1; text-align: left; min-width: 210px; max-width: 240px;
				padding: 2px 8px; cursor: pointer; }
			.er-table thead .er-name { z-index: 3; cursor: default; }
			.er-ename { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
			.er-sub { font-size: 10px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
			.er-cell { cursor: pointer; }
			.er-cell:hover { outline: 2px solid var(--primary); outline-offset: -2px; }
			.er-main { font-weight: 700; line-height: 1.1; }
			.er-att { font-size: 10px; color: var(--text-muted); }
			.er-att-A { color: var(--red-600); font-weight: 600; }
			.er-wo { background: var(--blue-100) !important; color: var(--blue-700); }
			.er-h { background: var(--yellow-100) !important; color: var(--yellow-800); }
			.er-l { background: var(--purple-100) !important; color: var(--purple-700); }
			.er-lock { background: var(--gray-200); }
			.er-locked { opacity: .75; cursor: not-allowed; }
			.er-out { background: var(--gray-100) !important; color: var(--gray-400); cursor: not-allowed; }
			.er-table .er-today { box-shadow: inset 0 0 0 2px var(--primary); }
			.er-count { font-weight: 600; }
		</style>`).appendTo(document.head);
	}
}
