// ---------------------------------------------------------------------------------------------
// Employee Checkin list: "Mark Present" for the selected checkins. Created 2026-12-10.
//
// User's request (2026-12-10): approve attendance and mark it Present from Employee Checkin; the
// user chose the button on both the form and the list.
//
// How this file works
//   Added through doctype_list_js in hooks.py. Frappe runs it after HRMS's own
//   employee_checkin_list.js, so HRMS's onload (Fetch Shifts, Check In / Out) is kept and
//   "Mark Present" is added to the Actions menu (top right, shown when checkins are selected).
//   Every selected employee-day becomes Present through
//   emp_tracking.checkin_attendance.mark_present (roles checked again on the server).
//   Checked against HRMS 16.53.0 (listview_settings["Employee Checkin"].onload).
//
//   2026-12-11: one row per employee per day. checkin_merge.py puts the day's Check Out and Hours
//   Worked on its first IN ("Day Entry"); the list shows only those rows unless the user clicks
//   "Show All Punches" (remembered in this browser). "One Row Per Day" switches back.
//
// Change log
//   2026-12-10  Created.
//   2026-12-11  One row per day (check in + check out + hours worked), "Show All Punches" toggle
//               (user: "merge in and out into one entry in Employee Checkin, no report").
// ---------------------------------------------------------------------------------------------

(function () {
	const DT = "Employee Checkin";
	const APPROVER_ROLES = ["HR Manager", "HR User", "System Manager"];  // = checkin_attendance.APPROVER_ROLES

	const settings = (frappe.listview_settings[DT] = frappe.listview_settings[DT] || {});
	const hrms_onload = settings.onload;

	settings.onload = function (list_view) {
		if (hrms_onload) hrms_onload(list_view);
		setup_day_rows(list_view);
		if (!APPROVER_ROLES.some((r) => frappe.user.has_role(r))) return;
		list_view.page.add_actions_menu_item(__("Mark Present"), () => {
			const names = list_view.get_checked_items(true);
			if (!names.length) {
				frappe.msgprint(__("Select the checkins first."));
				return;
			}
			frappe.confirm(
				__("Mark the employees of the {0} selected checkins Present for those days? An Absent or Half Day attendance of a day will be replaced.", [names.length]),
				() => mark(names, list_view)
			);
		}, false);
	};

	// 2026-12-11: one row per day. The "Day Entry = 1" filter is added on every list load unless the
	// user chose "Show All Punches"; other saved list filters are left as they are.
	const DAY_FIELD = "custom_day_entry";
	const ALL_KEY = "emp_tracking_checkin_all_punches";

	function setup_day_rows(list_view) {
		if (!frappe.meta.has_field(DT, DAY_FIELD)) return;  // fields not created yet (before migrate)
		const show_all = () => localStorage.getItem(ALL_KEY) === "1";
		const button = () =>
			list_view.page.add_inner_button(show_all() ? __("One Row Per Day") : __("Show All Punches"), toggle);

		function toggle() {
			list_view.page.remove_inner_button(show_all() ? __("One Row Per Day") : __("Show All Punches"));
			if (show_all()) {
				localStorage.removeItem(ALL_KEY);
				list_view.filter_area.add([[DT, DAY_FIELD, "=", 1]]);
			} else {
				localStorage.setItem(ALL_KEY, "1");
				list_view.filter_area.remove(DAY_FIELD);
			}
			button();
		}

		// add() skips a filter that is already there and reloads the list with it
		if (!show_all()) list_view.filter_area.add([[DT, DAY_FIELD, "=", 1]]);
		button();
	}

	// Same call and result message as the form (employee_checkin.js); kept here because that file
	// loads only with the form.
	function mark(names, list_view) {
		frappe.call({
			method: "emp_tracking.checkin_attendance.mark_present",
			args: { checkins: names },
			freeze: true,
			freeze_message: __("Marking attendance ..."),
		}).then((r) => {
			const esc = frappe.utils.escape_html;
			const results = r.message || [];
			const ok = results.filter((x) => x.ok);
			const bad = results.filter((x) => !x.ok);
			let html = `<p>${__("{0} employee-days Present.", [ok.length])}</p>`;
			if (bad.length) {
				html += `<p class="text-danger">${__("Not done:")}</p><ul style="padding-left:18px">` +
					bad.map((x) => `<li>${esc(x.employee_name || x.employee)} · ${frappe.datetime.str_to_user(x.date)}: ${esc(x.message || "")}</li>`).join("") +
					"</ul>";
			}
			frappe.msgprint({ title: __("Attendance"), message: html, indicator: bad.length ? "orange" : "green" });
			list_view.clear_checked_items();
			list_view.refresh();
		});
	}
})();
