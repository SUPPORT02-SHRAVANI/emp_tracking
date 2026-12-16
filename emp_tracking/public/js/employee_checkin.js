// ---------------------------------------------------------------------------------------------
// Employee Checkin form: "Mark Present" button (top right). Created 2026-12-10.
//
// User's request (2026-12-10): "in Employee Checkin give a button on the top right corner to
// approve attendance and mark it as present".
//
// How this file works
//   Added through doctype_js in hooks.py (HRMS's own employee_checkin.js still runs). On a saved
//   checkin, HR Manager / HR User / System Manager see "Mark Present" in the form's top right. After
//   a confirm, emp_tracking.checkin_attendance.mark_present makes that employee's attendance for the
//   checkin's day Present (an Absent / Half Day attendance is replaced) and links the day's checkins.
//   The server checks the roles again. The list's "Mark Present" action is in
//   employee_checkin_list.js.
//
// Change log
//   2026-12-10  Created.
//   2026-12-15  "Mark Present" drops btn-default, so its white label no longer vanishes on hover.
// ---------------------------------------------------------------------------------------------

frappe.provide("emp_tracking.checkin");

// Same roles as checkin_attendance.APPROVER_ROLES (the server is the real check).
emp_tracking.checkin.APPROVER_ROLES = ["HR Manager", "HR User", "System Manager"];
emp_tracking.checkin.can_approve = () => emp_tracking.checkin.APPROVER_ROLES.some((r) => frappe.user.has_role(r));

// Calls the server and shows one line per employee-day; then runs `done`.
emp_tracking.checkin.mark_present = function (checkins, done) {
	frappe.call({
		method: "emp_tracking.checkin_attendance.mark_present",
		args: { checkins: checkins },
		freeze: true,
		freeze_message: __("Marking attendance ..."),
	}).then((r) => {
		const results = r.message || [];
		const esc = frappe.utils.escape_html;
		const words = {
			"marked present": __("marked Present"),
			"changed to present": __("changed to Present"),
			"draft submitted as present": __("draft approved as Present"),
			"already present": __("was already Present"),
		};
		const lines = results.map((x) => {
			const who = `${esc(x.employee_name || x.employee)} · ${frappe.datetime.str_to_user(x.date)}`;
			if (!x.ok) return `<li><span class="text-danger">✗</span> ${who}: ${esc(x.message || "")}</li>`;
			const link = x.attendance ? ` (<a href="/app/attendance/${encodeURIComponent(x.attendance)}">${esc(x.attendance)}</a>)` : "";
			return `<li><span class="text-success">✓</span> ${who}: ${words[x.outcome] || esc(x.outcome)}${link}</li>`;
		});
		frappe.msgprint({
			title: __("Attendance"),
			message: `<ul style="padding-left:18px;margin:0">${lines.join("")}</ul>`,
			indicator: results.every((x) => x.ok) ? "green" : "orange",
		});
		if (done) done(results);
	});
};

frappe.ui.form.on("Employee Checkin", {
	refresh(frm) {
		if (frm.is_new() || !emp_tracking.checkin.can_approve()) return;
		// A custom button without a group sits in the form's top right toolbar.
		frm.add_custom_button(__("Mark Present"), () => {
			const day = frappe.datetime.str_to_user((frm.doc.time || "").slice(0, 10));
			frappe.confirm(
				__("Mark {0} Present for {1}? An Absent or Half Day attendance of that day will be replaced.",
					[frappe.utils.escape_html(frm.doc.employee_name || frm.doc.employee), day]),
				() => emp_tracking.checkin.mark_present([frm.doc.name], () => frm.reload_doc())
			);
		}).removeClass("btn-default").addClass("btn-primary");
	},
});
