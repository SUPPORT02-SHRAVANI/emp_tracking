// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// FTTH Work Order (FTTH Tracker): OverHead project buttons, added from this app through
// doctype_js in hooks.py. Created 2026-10-31, when New Project was merged into FTTH Work Order.
//
// How this file works
//   Two buttons that New Project had and FTTH Work Order did not (ported from new_project.js):
//     1. "Send Mail to Planning": when the Area Manager ticked "B End / Distance Issue", the
//        Project Head opens an editable email draft to the Planning team with the WO, the site,
//        Planning's B End / distance and the survey result.
//     2. "Create Network Link": the server makes the Network Link (maintenance handover) by
//        itself when the HOTO Date is entered (emp_tracking/ftth_stages.py). This button is for
//        work orders that got their HOTO Date before that, or whose first try missed data.
//   Both are shown only to the Project Head (and System Manager).
//   Every user also sees a stage tracker at the top of the form (wo_stage_tracker): the work
//   order's steps from Survey to Closed, which are done, the current one and who acts now.
//
// Change log
//   2026-10-31  Created.
//   2026-11-02  Stage tracker (evision.stepper from public/js/evision.js) on every refresh.
//   2026-11-02  Summary header on the tracker (wo_hero: place, IDs, issue, key distances) and
//               the card layout for the form (evision.form_style).
//   2026-11-02  Layout the user chose: header with Stage / Status / Issue badges (no figure
//               tiles), a "Check this work order" box for FTTH Tracker's warnings and a Network
//               Link row (with "Create Network Link" for the Project Head) under the tracker.
//   2026-12-02  "B End / Distance Issue" split into B End Issue and Distance Issue: the B End
//               approval step and "Send Mail to Planning" show for either tick.
//   2026-12-02  Area Manager view (wo_area_manager_view): an Area Manager without an office role
//               sees only IBD Team, HP, GIS, Area, Company Engineer, Site status & issues and the
//               Location & Survey / Fiber & Splicing tabs (user's request).
//   2026-12-02  Fiber Team view (wo_fiber_team_view): a Fiber Team-only user sees only the
//               Fiber & Splicing tab (user's request).
//   2026-12-19  Stage tracker: "AT & HOTO by Accounts", owner Accounts (was "by Project Head"; user: "send
//               AT & HOTO stage to accounts").
//   2026-12-21  Fiber Team view: + the Details tab, as the Area Manager sees it (AM_HIDDEN left out)
//               (user: "fiber team show details tab ka info jo area manager ko dikh raha tha").
//   2026-12-21  Fiber Team view: Area Manager name / number shown on the Details tab, and a "Contacts & site
//               files" card on the Fiber & Splicing tab (wo_fiber_info_card): contact person, Area Manager,
//               Vendor, Company Engineer with tap-to-call numbers, A / B End photos and the KMZ (user's request).
//   2026-12-21  Header (wo_hero) shows "Created <date time>" for every user (user: "that created on date
//               should be for everyone"); the Fiber Team card's own "WO created on" row removed.
//   2026-12-21  "Contacts & site files" card removed again (user: "remove this", chose "whole card"); the
//               Fiber Team sees the contacts on the Details tab (GIS / Node section).
//   2026-12-23  Fiber Team view opens Fiber & Splicing only when the stage rule shows it (user: "same for
//               fiber team show only current stage tab").
//   2026-12-26  refresh: fields the user's roles may only view are read only (field_edit_rules.js; user's
//               sheet NOC_and_OH_Fields.xlsx).
//   2026-12-29  Area Manager view: the Details tab's key fields shown again (WO Number, WO ID, Unique ID, Status,
//               Stage, WO Date, Segment, Building Type, Link ID / Register, City, Team, Area Manager + No); user's
//               choice "Key fields, view only" (field_edit_rules.py). AM_HIDDEN now hides only the rest. The Fiber
//               Team view keeps the earlier list (FIBER_DETAILS_HIDDEN), so what it sees does not change.
//   2026-12-29  Area Manager view: Manager no longer hidden (user: "manager name and number should be visible in
//               details tab of area manager"); Vendor / Vendor Number / Manager Number come from field_edit_rules.
//   2026-12-31  Stage tracker: "AT & HOTO by Senior O&M Manager", owner Senior O&M Manager (was Accounts; user:
//               "accounts ka stage should go to Senior Operations & Maintenance Manager").
// ---------------------------------------------------------------------------------------------

// Date: 2026-11-02
// The work order's steps, in the order ftth/logic.py compute_stage() moves through them,
// with short labels for the tracker and the role that acts at each (as in ftth_stages.py).
// "B End Approval" only applies when the Area Manager ticked B End / Distance Issue.
const WO_STEPS = [
	{ key: "Survey by Area Manager", label: "Survey", owner: "Area Manager" },
	{ key: "B End Approval by Project Head", label: "B End Approval", owner: "Project Head", b_end: true },
	{ key: "Fiber Team Assignment by Area Manager", label: "Fiber Team", owner: "Area Manager" },
	{ key: "Fiber Work by Fiber Team", label: "Fiber Work", owner: "Fiber Team" },
	{ key: "Splicer Assignment by Area Manager", label: "Splicer", owner: "Area Manager" },
	{ key: "Splicing by Splicing Team", label: "Splicing", owner: "Splicing Team" },
	{ key: "Final Details by Project Head", label: "Final Details", owner: "Project Head" },
	// 2026-12-31: the Senior O&M Manager's step (was "AT & HOTO by Accounts"; before 2026-12-19 Project Head)
	{ key: "AT & HOTO by Senior O&M Manager", label: "AT & HOTO", owner: "Senior O&M Manager" },
	{ key: "Billing by Accounts", label: "Billing", owner: "Accounts" },
	{ key: "Closed", label: "Closed" },
];

// Date: 2026-11-02
// Draws the stage tracker for the saved Stage. Cancelled shows the steps greyed out; Closed
// shows all done. Accounts is a team name, so its "you" check uses the two accounts roles.
function wo_stage_tracker(frm) {
	if (!window.evision || !frm.doc.stage) return;
	const stage = frm.doc.stage;
	const approval = frm.doc.b_end_issue || frm.doc.distance_issue; // 2026-12-02: either tick
	const steps = WO_STEPS.filter((s) => !s.b_end || approval || stage === s.key).map((s) =>
		Object.assign({ title: s.key }, s)
	);
	let $body;
	if (stage === "Cancelled") {
		$body = evision.stepper(frm, {
			hero: wo_hero(frm),
			steps,
			current: null,
			state: "stopped",
			state_label: __("Cancelled"),
			owner: null,
			after: wo_notices(frm),
		});
	} else {
		if (!steps.some((s) => s.key === stage)) return;
		const now = steps.find((s) => s.key === stage);
		$body = evision.stepper(frm, {
			hero: wo_hero(frm),
			steps,
			current: stage,
			state: stage === "Closed" ? "finished" : "active",
			roles: now.owner === "Accounts" ? ["Accounts User", "Accounts Manager"] : undefined,
			after: wo_notices(frm),
		});
	}
	if ($body && $body.find) {
		$body.find('[data-ev-action="network-link"]').on("click", () => wo_create_network_link(frm));
	}
}

// Date: 2026-11-02
// Boxes under the tracker: FTTH Tracker's warnings, and the Network Link for maintenance (its
// name as a link, or "Create Network Link" for the Project Head once HOTO is done).
function wo_notices(frm) {
	const d = frm.doc;
	let html = "";
	if (d.has_warnings && d.warnings) {
		html += evision.notice_html({ icon: "warn", title: __("Check this work order"), text: d.warnings });
	}
	if (d.custom_network_link) {
		html += evision.notice_html({ icon: "link", text: __("Network Link: {0}", [d.custom_network_link]) });
	} else if (d.hoto_date && d.issue_type !== "Cancelled" && wo_is_project_head()) {
		html += evision.notice_html({
			icon: "link",
			text: __("HOTO is done but there is no Network Link for maintenance yet."),
			action: { id: "network-link", label: __("Create Network Link") },
		});
	}
	return html;
}

// Date: 2026-11-02
// Stage badge colour = who acts, as on the list: Area Manager orange, Project Head blue, Fiber
// Team yellow, Splicing purple, Accounts cyan, Closed green, Cancelled red.
function wo_stage_color(stage) {
	if (stage === "Closed") return "green";
	if (stage === "Cancelled") return "red";
	const owner = (WO_STEPS.find((s) => s.key === stage) || {}).owner;
	return (
		{ "Area Manager": "orange", "Project Head": "blue", "Fiber Team": "yellow", "Splicing Team": "purple", Accounts: "cyan" }[
			owner
		] || "gray"
	);
}

// Date: 2026-11-02
// Issue Type colours, as on the list (public/js/ftth_work_order_list.js): done green, in work
// blue, waiting on permissions / access orange, dead ends red, the rest grey.
function wo_issue_color(issue) {
	if (issue === "Completed") return "green";
	if (issue === "WIP") return "blue";
	if (["B End Not RKBG", "Wrong WO", "Cancelled"].includes(issue)) return "red";
	if (/Permission|Access|Local/.test(issue || "")) return "orange";
	return "gray";
}

// Date: 2026-11-02
// The header at the top of the form: the place, its IDs and date, and badges for the Stage
// (short name), the Status (only when it says more than the stage) and the Issue Type.
// Empty values are left out by evision.hero_html.
function wo_hero(frm) {
	const d = frm.doc;
	const step = WO_STEPS.find((s) => s.key === d.stage);
	const stage_label = step ? step.label : d.stage;
	return {
		title: d.end_location || d.name,
		meta: [
			d.name,
			d.wo_id ? `WO ${d.wo_id}` : "",
			d.area,
			d.wo_date ? frappe.datetime.str_to_user(d.wo_date) : "",
			// 2026-12-21: when the work order was made in the system, for everyone (user: "that created on
			// date should be for everyone"); seconds left out
			d.creation && !frm.is_new()
				? __("Created {0}", [frappe.datetime.str_to_user(d.creation).replace(/:\d{2}$/, "")])
				: "",
		],
		badges: [
			d.stage ? { label: stage_label, color: wo_stage_color(d.stage) } : null,
			d.status && d.status !== stage_label ? { label: d.status, color: "outline" } : null,
			d.issue_type ? { label: d.issue_type, color: wo_issue_color(d.issue_type) } : null,
		],
	};
}

// Date: 2026-10-31
// Only the Project Head mails Planning and hands a link over to maintenance (as on New Project).
function wo_is_project_head() {
	return frappe.user.has_role(["Project Head", "System Manager"]);
}

// Date: 2026-12-02
// What an Area Manager (without Project Head / FTTH office / System Manager) does not see. Kept:
// IBD Team, HP, GIS, Area, Company Engineer (+ No), Site status & issues, and the Location &
// Survey and Fiber & Splicing tabs. Only hidden on screen; the fields are still readable via API.
// 2026-12-29: the Details key fields left out of this list (user's choice "Key fields, view only"); the sheet
// rules (field_edit_rules) hide the other Details fields and keep the shown ones read only.
const AM_HIDDEN = [
	// 2026-12-29 (later): "manager" taken out: the Area Manager sees the Manager and his number now
	"sb_paste", "wo_received_date", "communication_mode", "area_manager_user",
	"tab_rfs", "tab_billing",
];
// 2026-12-29: the Area Manager's list as it was until then, still used for the Fiber Team's Details tab
// (wo_fiber_team_view), so the Fiber Team's view is unchanged.
const FIBER_DETAILS_HIDDEN = [
	"sb_paste", "wo_number", "unique_id", "wo_received_date", "communication_mode", "city", "wo_id",
	"status", "stage", "wo_date", "segment", "building_type", "evisions_link_id", "ftth_link",
	"team", "manager", "area_manager", "area_manager_no", "area_manager_user",
	"tab_rfs", "tab_billing",
];
const OFFICE_ROLES = ["Project Head", "FTTH Manager", "FTTH User", "System Manager"];

function wo_area_manager_view(frm) {
	const only_am = frappe.user.has_role("Area Manager") && !frappe.user.has_role(OFFICE_ROLES);
	if (!only_am) return;
	AM_HIDDEN.forEach((f) => frm.get_field(f) && frm.toggle_display(f, false));
}

// Date: 2026-12-02
// Fiber Team view (user: "fiber team will see only fiber & splicing tab"): a user whose only work
// role is Fiber Team (same list as emp_tracking/ftth_access.py) sees just the Fiber & Splicing tab.
// Every section and tab outside it is hidden; Frappe then hides the empty tabs and opens this one.
// 2026-12-21: except the Details tab, shown as the Area Manager sees it (without AM_HIDDEN).
// Screen-only, like the Area Manager view.
const FIBER_TAB = "tab_fiber";
const NOT_FIBER_ONLY_ROLES = OFFICE_ROLES.concat(["Area Manager", "Splicing Team", "Accounts User",
	"Accounts Manager", "Management"]);

function wo_fiber_team_view(frm) {
	if (!frappe.user.has_role("Fiber Team") || frappe.user.has_role(NOT_FIBER_ONLY_ROLES)) return;
	let tab = null; // fields before the first Tab Break are on the first ("Details") tab
	const hide = [];
	frm.meta.fields.forEach((df) => {
		if (df.fieldtype === "Tab Break") {
			tab = df.fieldname;
			if (tab !== FIBER_TAB) hide.push(df.fieldname);
		} else if (tab !== null && tab !== FIBER_TAB && df.fieldtype === "Section Break") {
			// 2026-12-21: the Details tab (tab === null) stays: the Fiber Team sees what the Area Manager
			// sees there (user: "fiber team show details tab ka info jo area manager ko dikh raha tha")
			hide.push(df.fieldname);
		}
	});
	// 2026-12-21: and, on the Details tab, not what the Area Manager does not see either, except the Area
	// Manager's own name and number (user: the Fiber Team needs the Area Manager's mobile)
	hide.push(...FIBER_DETAILS_HIDDEN.filter((f) => !FIBER_SHOWN.includes(f)));  // 2026-12-29: was AM_HIDDEN
	hide.forEach((f) => frm.get_field(f) && frm.toggle_display(f, false));
	frm.get_field("area_manager_user") && frm.toggle_display("area_manager_user", false);
	// 2026-12-21: the "Contacts & site files" card (wo_fiber_info_card) was removed the same day (user: "remove
	// this" on its screenshot, then "whole card"); the contacts are on the Details tab (GIS / Node).
	const fiber = (frm.layout.tabs || []).find((t) => t.df && t.df.fieldname === FIBER_TAB);
	// 2026-12-23: not when the stage rule hid it (show_stage_tabs in the doctype's own form script: the
	// Fiber Team sees Fiber & Splicing only at its stage); opening a hidden tab left a blank page
	if (fiber && !fiber.df.hidden) fiber.set_active();
}

// Date: 2026-12-21
// Area Manager fields the Fiber Team sees although the Area Manager view hides them.
const FIBER_SHOWN = ["area_manager", "area_manager_no"];


frappe.ui.form.on("FTTH Work Order", {
	// Date: 2026-10-31
	// Form opened or saved: add the buttons that apply to this work order right now.
	// 2026-11-02: also draws the stage tracker (for every user, before the Project Head check).
	refresh(frm) {
		if (window.evision) evision.form_style(frm);
		wo_stage_tracker(frm);
		wo_area_manager_view(frm); // 2026-12-02
		wo_fiber_team_view(frm); // 2026-12-02
		// 2026-12-26: fields the user's roles may only view are read only (user's sheet)
		if (window.field_edit_rules) field_edit_rules.apply(frm);
		if (frm.is_new() || !wo_is_project_head()) return;
		if (frm.doc.b_end_issue || frm.doc.distance_issue) { // 2026-12-02: either tick
			frm.add_custom_button(__("Send Mail to Planning"), () => wo_send_mail_to_planning(frm), __("Project"));
		}
		if (frm.doc.hoto_date && !frm.doc.custom_network_link && frm.doc.issue_type !== "Cancelled") {
			frm.add_custom_button(__("Create Network Link"), () => wo_create_network_link(frm), __("Project"));
		}
	},
});

// Date: 2026-10-31
// Asks the server to make the Network Link now, then reloads the form to show it.
function wo_create_network_link(frm) {
	if (frm.is_dirty()) {
		frappe.msgprint(__("Please save the work order first."));
		return;
	}
	frappe
		.call({
			method: "emp_tracking.ftth_stages.create_network_link",
			args: { work_order: frm.doc.name },
			freeze: true,
		})
		.then(() => frm.reload_doc());
}

// Date: 2026-10-31 (from New Project's send_mail_to_planning, 2026-10-07)
// Opens the email composer with a ready draft; the Project Head edits it, adds recipients and sends.
// The draft is a table of the WO, the site, Planning's B End / distance, the survey and the issue.
function wo_send_mail_to_planning(frm) {
	if (frm.is_dirty()) {
		frappe.msgprint(__("Please save the work order first."));
		return;
	}
	const doc = frm.doc;
	const esc = frappe.utils.escape_html;
	const row = (label, value) =>
		`<tr><td style="padding:4px 10px;border:1px solid #ccc;"><b>${label}</b></td>` +
		`<td style="padding:4px 10px;border:1px solid #ccc;">${esc(String(value ?? "") || "-")}</td></tr>`;
	const wo = doc.wo_number || doc.wo_id;
	const site = doc.end_location || doc.name;

	const message = `<p>Dear Planning Team,</p>
<p>During the site survey for the work order below, our Area Manager found an issue with the B End / distance. Please review and approve the new B End location.</p>
<table style="border-collapse:collapse;">
${row("WO", wo)}
${row("WO Date", doc.wo_date ? frappe.datetime.str_to_user(doc.wo_date) : "")}
${row("Unique ID", doc.unique_id)}
${row("Site", doc.end_location)}
${row("Site Lat Long", doc.end_lat_long)}
${row("GIS", doc.gis)}
${row("HP", doc.hp)}
${row("B End (Planning)", doc.b_end)}
${row("B End Lat Long (Planning)", doc.b_end_lat_long)}
${row("Planning Distance (m)", doc.planning_distance)}
${row("Survey Distance (m)", doc.survey_distance)}
${row("Issue", doc.issue_detail)}
${row("New B End Location", doc.new_b_end)}
</table>
<p>Kindly confirm the approval by reply.</p>
<p>Regards,<br>${esc(frappe.session.user_fullname)}</p>`;

	new frappe.views.CommunicationComposer({
		doc: doc,
		frm: frm,
		subject: __("B End issue: approval required for {0}", [site]) + (wo ? ` (${wo})` : ""),
		message: message,
	});
}
