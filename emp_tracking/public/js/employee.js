// employee.js — Employee form: company-wise Employee Code
// Created: 2026-11-20
// Shows the next Employee Code (IPT-0001, AUT-0001, INF-0001 ...) as soon as a company is picked on a
// new Employee. It is only a preview: the server (emp_tracking.overrides.employee.before_insert) gives
// the final number on save, so two people adding employees at once never get the same code.
// Change log:
//   2026-11-20  Created.
//   2026-12-26  "Create Login" button: a login named by the employee code, no e-mail needed
//               (emp_tracking.employee_login; user: "create user using emp code and not email id").
//   2026-12-26  Named "Create User" and put in place of ERPNext's "Create User" (which needs an e-mail).
//   2026-12-26  ERPNext's "Create User" is no longer added at all (its refresh is wrapped): removing it
//               afterwards left its entry in the form's menu, which merges entries by name, so the user
//               still got the e-mail pop-up.
//   2026-12-26  Pop-up ticks the roles of the employee's Designation (user: "in roles select as per their
//               designation").
//   2026-12-26  Login name filled with first.last.iptech from the employee's name (was the code).
//   2027-01-02  Pop-up no longer mentions the placeholder e-mail (user: nobody should see e-mail when making a user).
//   2027-01-02  "Reset Password" button for an employee who has a login (HR and System Manager).

// Date: 2026-12-26
// ERPNext's Employee refresh adds a "Create User" button that asks for an e-mail. Its refresh handlers are
// registered before this file runs (doctype_js comes after the doctype's own script), so each one is
// wrapped: while it runs, add_custom_button skips a top-level "Create User"; everything else it does
// (date-of-birth limit, other buttons) is unchanged. Ours is added in our own refresh below.
(function () {
	const handlers = ((frappe.ui.form.handlers || {})["Employee"] || {}).refresh || [];
	for (let i = 0; i < handlers.length; i++) {
		const original = handlers[i];
		if (original.__emp_tracking_wrapped) continue;
		const wrapped = function (frm) {
			const add = frm.add_custom_button;
			frm.add_custom_button = function (label, fn, group) {
				if (!group && (label === "Create User" || label === __("Create User"))) return null;
				return add.apply(this, arguments);
			};
			try {
				return original.apply(this, arguments);
			} finally {
				frm.add_custom_button = add;
			}
		};
		wrapped.__emp_tracking_wrapped = true;
		handlers[i] = wrapped;
	}
})();

frappe.ui.form.on("Employee", {
	company(frm) {
		emp_tracking_set_code_preview(frm);
	},
	onload(frm) {
		emp_tracking_set_code_preview(frm);
	},
	// 2026-12-26: Create User by employee code for a saved employee without a login, for System Manager /
	// HR. It replaces ERPNext's own "Create User" button, which always asks for an e-mail (user: "it is
	// compulsory asking email which i dont want to use, i want to use username"). ERPNext's own button is
	// kept out by the wrapper above.
	refresh(frm) {
		if (frm.is_new()) return;
		if (!frappe.user.has_role(["System Manager", "HR Manager", "HR User"])) return;
		// 2027-01-02: an employee who already has a login gets "Reset Password" in its place
		if (frm.doc.user_id) {
			frm.add_custom_button(__("Reset Password"), () => emp_tracking_password_dialog(frm));
			return;
		}
		frm.add_custom_button(__("Create User"), () => emp_tracking_login_dialog(frm));
	},
});

// Date: 2026-12-26
// Pop-up: login name (filled with the Employee Code), password typed twice, roles ticked. The server
// (employee_login.create_employee_login) makes the User with the code as Username and a placeholder
// e-mail <code>@<site>, and links it to the employee.
async function emp_tracking_login_dialog(frm) {
	const API = "emp_tracking.employee_login.";
	const info = await frappe.xcall(API + "login_defaults", { employee: frm.doc.name });
	// 2026-12-26: the roles of the employee's Designation are ticked (employee_login.DESIGNATION_ROLES)
	const role_fields = info.roles.map((role, i) => ({
		fieldtype: "Check", fieldname: `role_${i}`, label: __(role),
		default: (info.suggested || []).includes(role) ? 1 : 0,
	}));
	// roles in three columns
	const per_col = Math.ceil(role_fields.length / 3);
	const roles_layout = [];
	role_fields.forEach((f, i) => {
		if (i && i % per_col === 0) roles_layout.push({ fieldtype: "Column Break" });
		roles_layout.push(f);
	});

	const d = new frappe.ui.Dialog({
		title: __("Create User for {0}", [frm.doc.employee_name]),
		fields: [
			{
				// 2026-12-26: filled with first.last.iptech (employee_login.name_login); the code also works
				fieldtype: "Data", fieldname: "login", label: __("Login name"), reqd: 1,
				default: info.login,
				// 2027-01-02: no mention of the placeholder e-mail any more (user: "dont show create user email")
				description: __("The person signs in with this name (or type the employee code {0} here).", [info.code]),
			},
			{ fieldtype: "Password", fieldname: "password", label: __("Password"), reqd: 1 },
			{ fieldtype: "Password", fieldname: "confirm", label: __("Password again"), reqd: 1 },
			{
				fieldtype: "Section Break", label: __("Roles"),
				description: info.designation
					? (info.suggested || []).length
						? __("Ticked from the designation {0}; change if needed.", [info.designation])
						: __("No roles set for the designation {0}; tick them here.", [info.designation])
					: __("The employee has no designation; tick the roles here."),
			},
			...roles_layout,
		],
		primary_action_label: __("Create User"),
		primary_action(values) {
			if (values.password !== values.confirm) {
				frappe.msgprint(__("The two passwords are not the same."));
				return;
			}
			const roles = info.roles.filter((role, i) => values[`role_${i}`]);
			frappe
				.xcall(API + "create_employee_login", {
					employee: frm.doc.name, login: values.login, password: values.password, roles,
				})
				.then((r) => {
					d.hide();
					frappe.show_alert({ message: __("Login {0} created", [r.login]), indicator: "green" });
					frm.reload_doc();
				});
		},
	});
	d.show();
}

// Date: 2027-01-02
// Pop-up: new password typed twice. The server (employee_login.reset_employee_password) decides whose
// password may be changed; it is asked first, so a refusal comes before anything is typed.
async function emp_tracking_password_dialog(frm) {
	const API = "emp_tracking.employee_login.";
	// a refusal is already shown by Frappe as a message
	const info = await frappe.xcall(API + "reset_password_info", { employee: frm.doc.name }).catch(() => null);
	if (!info) return;
	const d = new frappe.ui.Dialog({
		title: __("Reset Password for {0}", [frm.doc.employee_name]),
		fields: [
			{ fieldtype: "Data", fieldname: "login", label: __("Login name"), read_only: 1, default: info.login },
			{ fieldtype: "Password", fieldname: "password", label: __("New password"), reqd: 1 },
			{
				fieldtype: "Password", fieldname: "confirm", label: __("New password again"), reqd: 1,
				description: __("The person is signed out everywhere and signs in again with the new password."),
			},
		],
		primary_action_label: __("Reset Password"),
		primary_action(values) {
			if (values.password !== values.confirm) {
				frappe.msgprint(__("The two passwords are not the same."));
				return;
			}
			frappe
				.xcall(API + "reset_employee_password", { employee: frm.doc.name, password: values.password })
				.then((r) => {
					d.hide();
					frappe.show_alert({ message: __("Password of {0} changed", [r.login]), indicator: "green" });
					frm.reload_doc();
				});
		},
	});
	d.show();
}

function emp_tracking_set_code_preview(frm) {
	if (!frm.is_new() || !frm.fields_dict.custom_employee_code) return;
	const current = frm.doc.custom_employee_code || "";
	// Replace only an empty or automatic-looking code (e.g. IPT-0003 when the company changes);
	// a code the user typed in another format is left as it is.
	if (current && !/^[A-Z]+-\d+$/.test(current)) return;
	if (!frm.doc.company) return;
	frappe.call({
		method: "emp_tracking.overrides.employee.get_next_employee_code",
		args: { company: frm.doc.company },
		callback(r) {
			if (r.message) frm.set_value("custom_employee_code", r.message);
		},
	});
}
