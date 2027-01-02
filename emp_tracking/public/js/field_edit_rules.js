// Copyright (c) 2026, Softworld and contributors
// For license information, please see license.txt
//
// Complaint / work order fields the user's roles may only view are read only on the form.
// Created 2026-12-26 (user's sheet NOC_and_OH_Fields.xlsx: E = edit, V / empty = view).
// The server sends the list in __onload.locked_fields (field_edit_rules.py onload) and refuses a save
// that changes one of them anyway (before_validate). A new, unsaved record has no list: nothing locked.
//
// Other form code that unlocks fields (A End Permission stop, Fiber Team lock) asks
// field_edit_rules.locked(frm, fieldname) first, so it does not unlock a field the rules lock.
//
// Change history
//   2026-12-26  Created.
//   2026-12-28  Also hides the fields in __onload.hidden_fields (user: "where there is no e or v that field
//               dont show for that particular role"); field_edit_rules.hidden(frm, f) for other form code.
//   2027-01-02  Work orders are also locked by stage (field_edit_rules.py stage_locked_fields: edit only at your
//               own stage), so the list can shrink while the form stays open (the work order reaches your stage):
//               a field this code locked before and no longer in the list gets its own read-only setting back.
//               __onload.stage_lock_note (why your part is read only now) is shown on the form's dashboard.

window.field_edit_rules = {
	// True when the rules lock this field for the user on this form
	locked(frm, fieldname) {
		const list = (frm.doc.__onload || {}).locked_fields || [];
		return list.includes(fieldname);
	},

	// True when the rules hide this field from the user (2026-12-28)
	hidden(frm, fieldname) {
		return ((frm.doc.__onload || {}).hidden_fields || []).includes(fieldname);
	},

	// Make every locked field read only and hide every field the user's roles may not see; call at the
	// end of refresh. 2026-12-28: hidden = no "e" or "v" for any of the user's roles in the sheet.
	apply(frm) {
		const onload = frm.doc.__onload || {};
		const now = onload.locked_fields || [];
		// 2027-01-02: unlock what this code locked on an earlier refresh and the server no longer locks (back to
		// the field's own setting in the DocType); other form code re-checks its own locks on each refresh
		const before = frm.__fer_locked || [];
		before
			.filter((f) => !now.includes(f) && frm.fields_dict[f])
			.forEach((f) => {
				const df = (frappe.get_meta(frm.doctype).fields || []).find((d) => d.fieldname === f);
				frm.set_df_property(f, "read_only", df && df.read_only ? 1 : 0);
			});
		frm.__fer_locked = now.slice();
		now.forEach((f) => {
			if (frm.fields_dict[f]) frm.set_df_property(f, "read_only", 1);
		});
		// 2027-01-02: why the user's own part is read only now (work order not at their stage)
		// (the headline is ours alone: the work order form's own hints use set_intro)
		if (onload.stage_lock_note && frm.dashboard) {
			frm.dashboard.add_comment(frappe.utils.escape_html(onload.stage_lock_note), "blue", true);
			frm.__fer_note = true;
		} else if (frm.__fer_note && frm.dashboard) {
			frm.dashboard.clear_headline();
			frm.__fer_note = false;
		}
		(onload.hidden_fields || []).forEach((f) => {
			if (frm.fields_dict[f]) frm.set_df_property(f, "hidden", 1);
		});
	},
};
