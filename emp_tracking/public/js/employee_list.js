// employee_list.js — Employee list: create logins (no e-mail) for the selected employees
// Created: 2026-12-26 (user: "yes add bulk create for selected employees")
// Added through doctype_list_js in hooks.py; Frappe runs it after ERPNext's own employee_list.js, so it
// extends frappe.listview_settings["Employee"] (keeps its indicator and its onload).
// Actions > "Create Users": one first password and the roles for everyone selected; the server
// (emp_tracking.employee_login.create_employee_logins) makes one login each, Username = first.last.iptech
// (or the Employee Code / ID), placeholder e-mail, no mail sent. Employees that already have a login are
// skipped; the result lists who got which login and who was skipped and why.
// Change log:
//   2026-12-26  Created.
//   2026-12-26  "Give each employee the roles of their designation" (on by default); ticked roles are
//               extra for everyone; the result shows each login's roles.
//   2026-12-26  Login name first.last.iptech by default ("Ending" can be changed); code / ID still offered.
//               Menu item renamed "Create Users".

(function () {
	const API = "emp_tracking.employee_login.";
	const s = (frappe.listview_settings["Employee"] = frappe.listview_settings["Employee"] || {});
	const earlier_onload = s.onload;

	s.onload = function (listview) {
		if (earlier_onload) earlier_onload.apply(this, arguments);
		if (!frappe.user.has_role(["System Manager", "HR Manager", "HR User"])) return;
		listview.page.add_actions_menu_item(__("Create Users"), () => bulk_dialog(listview), false);
	};

	// Date: 2026-12-26
	async function bulk_dialog(listview) {
		const selected = listview.get_checked_items();
		if (!selected.length) {
			frappe.msgprint(__("Select the employees first."));
			return;
		}
		// roles on offer come from the same server list as the form's pop-up
		const info = await frappe.xcall(API + "login_defaults", { employee: selected[0].name });
		const per_col = Math.ceil(info.roles.length / 3);
		const role_fields = [];
		info.roles.forEach((role, i) => {
			if (i && i % per_col === 0) role_fields.push({ fieldtype: "Column Break" });
			role_fields.push({ fieldtype: "Check", fieldname: `role_${i}`, label: __(role) });
		});

		const d = new frappe.ui.Dialog({
			title: __("Create Users for {0} employees", [selected.length]),
			fields: [
				{
					// 2026-12-26: first.last.iptech by default (user: "username ... like name.lastname.iptech")
					fieldtype: "Select", fieldname: "use", label: __("Login name"), default: "name",
					options: [
						{ value: "name", label: __("first.last + ending (e.g. rahul.patil.iptech)") },
						{ value: "code", label: __("Employee Code (e.g. IPT-0080), else Employee ID") },
						{ value: "id", label: __("Employee ID (e.g. RKBG-MID-00080)") },
					],
				},
				{
					fieldtype: "Data", fieldname: "suffix", label: __("Ending"), default: "iptech",
					depends_on: "eval:doc.use=='name'",
					description: __("Brackets in a name are left out; the same name twice gets a number (rahul.patil2.iptech)."),
				},
				{
					fieldtype: "Password", fieldname: "password", label: __("First password (same for all)"), reqd: 1,
					description: __("Tell each person to change it after signing in (avatar > My Settings)."),
				},
				{ fieldtype: "Password", fieldname: "confirm", label: __("Password again"), reqd: 1 },
				// 2026-12-26: each employee's own designation decides most roles (user: "select as per their designation")
				{ fieldtype: "Section Break", label: __("Roles") },
				{
					fieldtype: "Check", fieldname: "by_designation", default: 1,
					label: __("Give each employee the roles of their designation"),
					description: __("e.g. Splicer: Maintenance Agent + Splicing Team; O&M Area Manager: Area Manager. Roles ticked below are added for everyone."),
				},
				{ fieldtype: "Section Break", label: __("Extra roles for all of them") },
				...role_fields,
				{
					fieldtype: "Section Break",
				},
				{
					fieldtype: "HTML", fieldname: "note",
					options: `<p class="text-muted small">${__("Employees that already have a login are skipped. No e-mail is sent; each login gets the placeholder address <code>&lt;code&gt;@{0}</code>.", [frappe.utils.escape_html(info.domain)])}</p>`,
				},
			],
			primary_action_label: __("Create Users"),
			primary_action(values) {
				if (values.password !== values.confirm) {
					frappe.msgprint(__("The two passwords are not the same."));
					return;
				}
				const roles = info.roles.filter((role, i) => values[`role_${i}`]);
				d.get_primary_btn().prop("disabled", true);
				frappe
					.call({
						method: API + "create_employee_logins",
						args: {
							employees: selected.map((r) => r.name), password: values.password, roles, use: values.use,
							by_designation: values.by_designation ? 1 : 0,
						suffix: values.suffix || "",
						},
						freeze: true,
						freeze_message: __("Creating logins..."),
					})
					.then((r) => {
						d.hide();
						show_result(r.message);
						listview.refresh();
					})
					.finally(() => d.get_primary_btn().prop("disabled", false));
			},
		});
		d.show();
	}

	// Date: 2026-12-26
	// Who got which login, who was skipped and why
	function show_result(r) {
		const esc = frappe.utils.escape_html;
		const rows = (list, cols) => list.map((x) => `<tr>${cols.map((c) => `<td>${esc(x[c] || "")}</td>`).join("")}</tr>`).join("");
		let html = `<p><b>${__("{0} logins created", [r.created.length])}</b></p>`;
		if (r.created.length) {
			html += `<table class="table table-sm table-bordered"><thead><tr><th>${__("Employee")}</th><th>${__("Name")}</th><th>${__("Login")}</th><th>${__("Roles")}</th></tr></thead>
				<tbody>${rows(r.created, ["employee", "name", "login", "roles"])}</tbody></table>`;
		}
		if (r.skipped.length) {
			html += `<p class="mt-3"><b>${__("{0} skipped", [r.skipped.length])}</b></p>
				<table class="table table-sm table-bordered"><thead><tr><th>${__("Employee")}</th><th>${__("Name")}</th><th>${__("Reason")}</th></tr></thead>
				<tbody>${rows(r.skipped, ["employee", "name", "reason"])}</tbody></table>`;
		}
		frappe.msgprint({ title: __("Create Users"), message: html, wide: true });
	}
})();
