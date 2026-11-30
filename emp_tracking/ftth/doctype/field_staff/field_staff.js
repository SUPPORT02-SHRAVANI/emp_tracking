// Copyright (c) 2026, Softworld and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Field Staff form. Created 2026-11-30 (user: "field staff take from employee list").
// The Employee dropdown lists active employees; picking one fills Name and Contact No (the server
// does the same on save, field_staff.py).
// ---------------------------------------------------------------------------------------------

frappe.ui.form.on("Field Staff", {
	setup(frm) {
		frm.set_query("employee", () => ({ filters: { status: "Active" } }));
	},

	async employee(frm) {
		if (!frm.doc.employee) return;
		const e = await frappe.db.get_value("Employee", frm.doc.employee, ["employee_name", "cell_number"]);
		const v = (e && e.message) || {};
		if (frm.is_new() || !frm.doc.staff_name) frm.set_value("staff_name", v.employee_name);
		if (!frm.doc.contact_no && v.cell_number) frm.set_value("contact_no", v.cell_number);
	},
});
