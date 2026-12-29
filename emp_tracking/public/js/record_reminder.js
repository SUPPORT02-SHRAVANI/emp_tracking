// Copyright (c) 2026, Softworld and contributors
// ---------------------------------------------------------------------------------------------
// "Set Reminder" on complaints and work orders. Created 2026-12-28.
// User: "something like this for creating a reminder"; chosen: a reminder on a record (remind me / remind
// someone on a date about this). The dialog saves a Record Reminder (emp_tracking/record_reminder.py); at that
// time the person gets a desk bell and a phone push. The form shows the pending reminders that concern the
// user, each with a Cancel link.
// ---------------------------------------------------------------------------------------------

(function () {
	const API = "emp_tracking.record_reminder.";

	// Date: 2026-12-28
	// Quick choices for the time; "Pick a time" shows the date-time field.
	function preset_time(choice) {
		const now = moment();
		if (choice === "1h") return now.add(1, "hours");
		if (choice === "3h") return now.add(3, "hours");
		if (choice === "tomorrow") return now.add(1, "days").hour(10).minute(0).second(0);
		// the coming Monday (a week ahead when today is Monday)
		if (choice === "monday") return now.add((8 - now.isoWeekday()) % 7 || 7, "days").hour(10).minute(0).second(0);
		return null;
	}

	function ask(frm) {
		const d = new frappe.ui.Dialog({
			title: __("Set Reminder on {0}", [frm.doc.name]),
			fields: [
				{ fieldtype: "Select", fieldname: "when", label: __("When"), reqd: 1, default: "tomorrow",
					options: [
						{ value: "1h", label: __("In 1 hour") },
						{ value: "3h", label: __("In 3 hours") },
						{ value: "tomorrow", label: __("Tomorrow 10:00 AM") },
						{ value: "monday", label: __("Next Monday 10:00 AM") },
						{ value: "custom", label: __("Pick a time") },
					] },
				{ fieldtype: "Datetime", fieldname: "remind_at", label: __("Remind At"),
					depends_on: "eval:doc.when=='custom'", mandatory_depends_on: "eval:doc.when=='custom'" },
				{ fieldtype: "Link", fieldname: "for_user", label: __("Remind"), options: "User",
					default: frappe.session.user, reqd: 1,
					get_query: () => ({ filters: { enabled: 1, user_type: "System User" } }),
					description: __("Yourself, or anyone else who works on it.") },
				{ fieldtype: "Small Text", fieldname: "note", label: __("Note"),
					description: __("What to remember, e.g. \"call the customer back\".") },
			],
			primary_action_label: __("Set Reminder"),
			primary_action: async (v) => {
				const at = v.when === "custom" ? v.remind_at : preset_time(v.when).format("YYYY-MM-DD HH:mm:ss");
				await frappe.xcall(API + "set_reminder", {
					reference_doctype: frm.doctype, reference_name: frm.doc.name, remind_at: at,
					for_user: v.for_user, note: v.note || null,
				});
				d.hide();
				frappe.show_alert({ message: __("Reminder set for {0}", [frappe.datetime.str_to_user(at)]), indicator: "green" });
				show(frm);
			},
		});
		d.show();
	}

	// Date: 2026-12-28
	// The pending reminders that concern the user, above the form.
	function show(frm) {
		const esc = frappe.utils.escape_html;
		frm.$wrapper.find(".rr-reminders").remove();
		frappe.xcall(API + "get_reminders", { reference_doctype: frm.doctype, reference_name: frm.doc.name }).then((rows) => {
			frm.$wrapper.find(".rr-reminders").remove();
			if (!rows || !rows.length) return;
			const items = rows.map((r) => `<div>🔔 ${esc(frappe.datetime.str_to_user(r.remind_at))} · ${esc(r.for_name || r.for_user)}`
				+ `${r.note ? ` · ${esc(r.note)}` : ""} <a href="#" data-cancel="${esc(r.name)}" class="small">${__("Cancel")}</a></div>`).join("");
			const $box = $(`<div class="rr-reminders alert alert-info small" style="margin:8px 15px">${items}</div>`);
			$box.find("[data-cancel]").on("click", (e) => {
				e.preventDefault();
				frappe.xcall(API + "cancel_reminder", { name: $(e.currentTarget).data("cancel") }).then(() => show(frm));
			});
			frm.$wrapper.find(".form-layout").first().before($box);
		}).catch(() => {});
	}

	["Complaint Information", "FTTH Work Order"].forEach((doctype) => {
		frappe.ui.form.on(doctype, {
			refresh(frm) {
				frm.$wrapper.find(".rr-reminders").remove();
				if (frm.is_new()) return;
				frm.add_custom_button(__("Set Reminder"), () => ask(frm));
				show(frm);
			},
		});
	});
})();
