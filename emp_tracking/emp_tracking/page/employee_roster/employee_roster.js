// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Employee Roster (Desk page /app/employee-roster). Created 2026-12-11.
//
// How this file works
//   A month calendar: employees down the side, days across the top (employee_roster.get_roster).
//   Each cell shows the employee's day as HRMS sees it: WO (weekly off), H (company holiday),
//   L (approved leave), the attendance letter (P / A / HD ...), a lock when a salary slip covers it.
//   A mode bar at the top decides what a click on a cell does:
//     - Info (default, and the only mode for users who cannot edit): a dialog with the day's
//       weekly off / holiday, shift, leave, attendance, checkins and salary slip (get_day_info);
//     - Weekly Off: weekly off on / off (set_off). Holidays, leave and locked days are refused with
//       the reason. Saved in the employee's own Holiday List, which HRMS attendance, leave and
//       payroll read; a past day made off has its Absent attendance cancelled (weekly_off_roster.py);
//     - Leave: one-day approved Leave Application of the chosen Leave Type (set_leave); clicking a
//       leave day cancels a one-day leave (cancel_leave). Both ask first;
//     - Shift: the chosen Shift Type for that day (set_shift); the cell shows the shift code.
//   HR (HR Manager / HR User / System Manager) also has:
//     - click an employee's name: "same day every week" for this month (set_month_weekday);
//     - "Weekly Off Rotation": the rotation tool (weekly_off_roster.create_weekly_off_roster) for
//       many employees and weeks, with a preview.
//   Colours use Frappe CSS variables, so light and dark themes work.
//
// Change log
//   2026-12-11  Created.
//   2026-12-11  Mode bar (Info / Weekly Off / Leave / Shift), Info dialog on click, shift codes.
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
		this.mode = "info";
		this.make_toolbar();
		this.$modes = $(`<div class="er-modes"></div>`).appendTo(page.main);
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

	// The bar above the calendar: what a click on a cell does. Built once, after the first load
	// (it needs can_edit); the Leave Type / Shift Type pickers show only in their own mode.
	make_mode_bar() {
		if (this.mode_bar_made) return;
		this.mode_bar_made = true;
		const modes = [["info", __("Info")]];
		if (this.data.can_edit) {
			modes.push(["wo", __("Weekly Off")], ["leave", __("Leave")], ["shift", __("Shift")]);
		}
		const $btns = $(`<div class="btn-group er-mode-btns" role="group"></div>`).appendTo(this.$modes);
		modes.forEach(([key, label]) => {
			$(`<button type="button" class="btn btn-default btn-sm" data-mode="${key}">${label}</button>`)
				.appendTo($btns)
				.on("click", () => this.set_mode(key));
		});
		const ctl = (df, cls) => {
			const $w = $(`<div class="er-mode-field ${cls}"></div>`).appendTo(this.$modes);
			const c = frappe.ui.form.make_control({ df, parent: $w, render_input: true });
			c.refresh();
			return c;
		};
		this.c = {
			leave_type: ctl({ fieldtype: "Link", fieldname: "er_leave_type", options: "Leave Type",
				placeholder: __("Leave Type") }, "er-for-leave"),
			half_day: ctl({ fieldtype: "Check", fieldname: "er_half_day", label: __("Half Day") }, "er-for-leave"),
			shift_type: ctl({ fieldtype: "Link", fieldname: "er_shift_type", options: "Shift Type",
				placeholder: __("Shift Type") }, "er-for-shift"),
		};
		this.$hint = $(`<span class="text-muted small er-mode-hint"></span>`).appendTo(this.$modes);
		this.set_mode(this.mode, true);
	}

	set_mode(mode, first) {
		this.mode = mode;
		this.$modes.find("button[data-mode]").each((i, b) =>
			$(b).toggleClass("btn-primary", b.dataset.mode === mode).toggleClass("btn-default", b.dataset.mode !== mode));
		this.$modes.find(".er-for-leave").toggle(mode === "leave");
		this.$modes.find(".er-for-shift").toggle(mode === "shift");
		const hint = {
			info: __("Click a day to see its details."),
			wo: __("Click a day to set or remove a weekly off. Click a name for the same day every week."),
			leave: __("Pick a Leave Type, then click a day to add a one-day approved leave. Click a leave day to cancel it."),
			shift: __("Pick a Shift Type, then click a day to give that shift for that day."),
		}[mode];
		this.$hint.text(hint);
		// the shift codes are shown in Shift mode only, so redraw the cells
		if (!first && this.data) this.render(this.data);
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
		this.make_mode_bar();
		const rows = data.employees.map((e) => this.row_html(e)).join("");
		const note = data.can_edit ? "" : __("View only: only HR Manager or HR User can make changes.");
		// in Shift mode the second line of a cell is the shift code: explain the codes
		const codes = this.mode === "shift"
			? Object.entries(data.shift_codes || {}).map(([code, st]) =>
				`<span class="er-chip er-s">${this.esc(code)}</span> ${this.esc(st)}`).join(" ")
			: `<span class="text-muted">· P / A / HD = ${__("attendance")}</span>`;
		this.$body.html(`
			<div class="er-legend">
				<span class="er-chip er-wo">WO</span> ${__("Weekly off")}
				<span class="er-chip er-h">H</span> ${__("Holiday")}
				<span class="er-chip er-l">L</span> ${__("Leave")}
				<span class="er-chip er-lock">🔒</span> ${__("Salary slip made (locked)")}
				${codes}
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
		// second line: the shift code in Shift mode, else the attendance letter
		const att = this.mode === "shift"
			? (c.s ? `<div class="er-att er-s-code">${this.esc(c.s)}</div>` : "")
			: c.att && main !== "L" ? `<div class="er-att er-att-${this.esc(c.att)}">${this.esc(c.att)}</div>` : "";
		const shift_name = c.s && this.data.shift_codes ? this.data.shift_codes[c.s] : "";
		const tip = [c.leave ? __("Leave: {0}", [c.leave]) : "", shift_name ? __("Shift: {0}", [shift_name]) : "",
			c.lock ? __("Salary slip made") : ""].filter(Boolean).join(" · ");
		return `<td class="${cls.join(" ")}" data-employee="${this.esc(emp)}" data-day="${d}" title="${this.esc(tip)}">
			<div class="er-main">${main}${c.lock ? "🔒" : ""}</div>${att}</td>`;
	}

	// A click on a cell: what happens depends on the mode chosen in the bar at the top.
	on_cell($td) {
		const emp = $td.data("employee");
		const day = $td.data("day");
		const row = this.data.employees.find((e) => e.employee === emp);
		const c = (row && row.cells[day]) || {};
		if (this.mode === "info" || !this.data.can_edit) return this.info_dialog(emp, day);
		if (this.mode === "leave") return this.on_leave(row, day, c);
		if (this.mode === "shift") return this.on_shift(row, day, c);
		this.on_weekly_off(row, day, c);
	}

	// server answer of a change: redraw the cells it returns and show its message
	call_change(method, args) {
		frappe.call({
			method: ER_API + method,
			args,
			freeze: true,
			callback: (r) => {
				if (!r.message) return;
				this.update_cells(args.employee, r.message.cells);
				if (r.message.message) frappe.show_alert({ message: r.message.message, indicator: "green" });
			},
		});
	}

	// days that cannot change in any mode (the server refuses them too)
	closed_reason(c) {
		return c.out ? __("Not employed on this day") : c.lock ? __("Salary slip already made for this day") : "";
	}

	on_leave(row, day, c) {
		const reason = this.closed_reason(c);
		if (reason) return frappe.show_alert({ message: reason, indicator: "orange" });
		const emp = row.employee;
		const when = frappe.datetime.str_to_user(day);
		if (c.leave) {
			frappe.confirm(__("Cancel {0} of {1} on {2}?", [this.esc(c.leave), this.esc(row.employee_name), when]),
				() => this.call_change("cancel_leave", { employee: emp, day }));
			return;
		}
		if (c.wo || c.h) {
			return frappe.show_alert({ message: __("Weekly off or holiday: leave is not needed"), indicator: "orange" });
		}
		const leave_type = this.c.leave_type.get_value();
		if (!leave_type) {
			frappe.show_alert({ message: __("Pick a Leave Type at the top first"), indicator: "orange" });
			this.c.leave_type.$input.focus();
			return;
		}
		const half = this.c.half_day.get_value() ? 1 : 0;
		frappe.confirm(__("Add {0}{1} for {2} on {3}? It is approved straight away.",
			[this.esc(leave_type), half ? " (" + __("Half Day") + ")" : "", this.esc(row.employee_name), when]),
			() => this.call_change("set_leave", { employee: emp, day, leave_type, half_day: half }));
	}

	on_shift(row, day, c) {
		const reason = this.closed_reason(c);
		if (reason) return frappe.show_alert({ message: reason, indicator: "orange" });
		const shift_type = this.c.shift_type.get_value();
		if (!shift_type) {
			frappe.show_alert({ message: __("Pick a Shift Type at the top first"), indicator: "orange" });
			this.c.shift_type.$input.focus();
			return;
		}
		this.call_change("set_shift", { employee: row.employee, day, shift_type });
	}

	info_dialog(emp, day) {
		frappe.call({
			method: ER_API + "get_day_info",
			args: { employee: emp, day },
			callback: (r) => {
				const i = r.message;
				if (!i) return;
				const esc = this.esc;
				const link = (dt, name, label) =>
					`<a href="/app/${frappe.router.slug(dt)}/${encodeURIComponent(name)}" target="_blank">${esc(label || name)}</a>`;
				const time = (t) => (t ? moment(t).format("HH:mm") : "");
				const rows = [];
				const add = (label, html) => rows.push(`<tr><th>${label}</th><td>${html || `<span class="text-muted">—</span>`}</td></tr>`);

				add(__("Day off"), i.holiday
					? `${esc(__(i.holiday))}${i.holiday_description ? " · " + esc(i.holiday_description) : ""}` +
						(i.holiday_list ? ` <span class="text-muted small">(${link("Holiday List", i.holiday_list)})</span>` : "")
					: __("Working day"));
				add(__("Shift"), i.shift
					? esc(i.shift.shift_type) + " " + (i.shift.assignment
						? `<span class="text-muted small">(${link("Shift Assignment", i.shift.assignment)}: ` +
							`${frappe.datetime.str_to_user(i.shift.start_date)} – ${i.shift.end_date ? frappe.datetime.str_to_user(i.shift.end_date) : __("open")})</span>`
						: `<span class="text-muted small">(${__("Default Shift")})</span>`)
					: "");
				add(__("Leave"), (i.leaves || []).map((l) =>
					`${link("Leave Application", l.name, l.leave_type)} · ${esc(__(l.status))}` +
					`${l.docstatus === 0 ? " (" + __("Draft") + ")" : ""}` +
					` <span class="text-muted small">${frappe.datetime.str_to_user(l.from_date)} – ${frappe.datetime.str_to_user(l.to_date)}` +
					`${l.half_day ? ", " + __("Half Day") : ""}</span>`).join("<br>"));
				add(__("Attendance"), (i.attendance || []).map((a) =>
					`${link("Attendance", a.name, __(a.status))}${a.docstatus === 0 ? " (" + __("Draft") + ")" : ""}` +
					`${a.in_time ? " · " + __("In") + " " + time(a.in_time) : ""}${a.out_time ? " · " + __("Out") + " " + time(a.out_time) : ""}` +
					`${a.working_hours ? " · " + esc(String(Math.round(a.working_hours * 100) / 100)) + " h" : ""}` +
					`${a.late_entry ? " · " + __("Late") : ""}${a.early_exit ? " · " + __("Early exit") : ""}`).join("<br>"));
				add(__("Checkins"), (i.checkins || []).map((ck) =>
					link("Employee Checkin", ck.name, `${time(ck.time)} ${ck.log_type || ""}`)).join(", "));
				add(__("Salary Slip"), i.salary_slip ? link("Salary Slip", i.salary_slip) + " 🔒" : "");

				const d = new frappe.ui.Dialog({
					title: `${i.employee_name} · ${__(i.weekday)} ${frappe.datetime.str_to_user(i.day)}`,
					fields: [{ fieldname: "info", fieldtype: "HTML" }],
				});
				d.fields_dict.info.$wrapper.html(`
					<div class="text-muted small" style="margin-bottom: 8px;">${esc(i.employee)}${i.department ? " · " + esc(i.department) : ""}${i.designation ? " · " + esc(i.designation) : ""}</div>
					<table class="table table-sm table-bordered er-info"><tbody>${rows.join("")}</tbody></table>
					${i.can_edit ? `<div class="text-muted small">${__("To change this day, pick Weekly Off, Leave or Shift in the bar at the top, then click the day.")}</div>` : ""}`);
				d.show();
			},
		});
	}

	on_weekly_off(row, day, c) {
		const emp = row.employee;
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
			.er-modes { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; padding: 8px 0 2px; }
			.er-mode-field { width: 200px; }
			.er-mode-field .form-group { margin-bottom: 0; }
			.er-mode-field .frappe-control[data-fieldtype="Check"] .checkbox { margin: 0; }
			.er-for-leave:has(.frappe-control[data-fieldtype="Check"]) { width: auto; }
			.er-s, .er-s-code { color: var(--green-700); font-weight: 600; }
			.er-s { background: var(--green-100); }
			.er-info th { width: 110px; font-weight: 600; background: var(--subtle-fg); }
		</style>`).appendTo(document.head);
	}
}
