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

window.field_edit_rules = {
	// True when the rules lock this field for the user on this form
	locked(frm, fieldname) {
		const list = (frm.doc.__onload || {}).locked_fields || [];
		return list.includes(fieldname);
	},

	// Make every locked field read only; call at the end of refresh
	apply(frm) {
		const list = (frm.doc.__onload || {}).locked_fields || [];
		list.forEach((f) => {
			if (frm.fields_dict[f]) frm.set_df_property(f, "read_only", 1);
		});
	},
};
