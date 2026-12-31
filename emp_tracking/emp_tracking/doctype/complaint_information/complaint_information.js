// Copyright (c) 2026, Frappe Technologies and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Complaint Information: form script
//
// How this file works
//   NOC logs an operator's complaint (Airtel, Vodafone or Railtel) on this form.
//     1. NOC picks the operator, then pastes the operator's message or attaches a screenshot.
//        A screenshot is read to text in the browser (Tesseract.js) and treated as pasted text.
//     2. parse_complaint_message() pulls out the incident number, priority, complaint type,
//        section, down time, node and so on, and the form fields are filled from it.
//     3. The LINKID (Network Link) is found from the node or from the link name in the message;
//        area, location, team and vendor then come from that link.
//     4. For FTTH, NOC picks the Node (from the GIS Node master), then the Society / Building (a Site
//        from the Site master); only that node's buildings are listed.
//     5. Before saving, open complaints with the same incident number or LINKID are shown so a
//        follow-up message is not logged as a new complaint.
//
// Change log
//   2026-09-26  File created with the doctype.
//   2026-09-30  Complaint form logic added (operator types, paste/screenshot parsing, LINKID
//               matching, duplicate check). Date taken from the git commit "complaint type added".
//   2026-10-07  Site picker added: filtered by Node ID, fills Society / Building and Node ID.
//   2026-10-07  Added this header, a description on every function, and a date on each.
//   2026-10-08  Node ID is now a link to the Node master. The Site field is the Society /
//               Building field; the old free-text name is hidden and copied from the Site.
//   2026-10-08  Airtel PON TT messages: port, society and customer count read in any order
//               (e.g. node 24W from "24W-G1/1/15" placed before the count).
//   2026-10-09  OH maintenance flow: ILL / LMC / Transport types for Airtel and Vodafone; other
//               operators (Gazon, Jio, ...) get every link type. Resolved complaints no longer
//               count as open in the duplicate check. Restoration, RFO, MTTR and SLA fields are
//               on the form (worked out by the server).
//   2026-10-09  Transport removed from the link types: it is the same as Backbone.
//   2026-10-24  Node ID links to the GIS Node master (FTTH Tracker); the separate Node master
//               was merged into it.
//   2026-11-02  Workflow stage tracker at the top of the form (complaint_stage_tracker, drawn by
//               evision.stepper from public/js/evision.js).
//   2026-11-02  Card layout for the form (evision.form_style).
//   2026-11-26  Picking a vendor empties Rider / Splicer / 2nd Rider / 2nd Splicer (hidden then).
//   2026-11-27  Airtel PON TT messages: the society line ("DAD COMPLEX ..., BIBWEWADI") is read
//               too (society_hint) and matched to the node's Sites and Network Links by words
//               (match_building / best_building_match), so Society / Building and LINKID fill
//               themselves when one building on the node clearly matches (user's request).
//   2026-11-27  Reading no longer stops at the down time: in messages where the date comes first,
//               the port (node) and society after it were lost.
//   2026-11-27  Node or LINKID chosen: Area and Area Manager from the node's team area, Area 1-6
//               (fill_team_area_manager; user's request "assign area manager according to area").
//   2026-11-27  A customer account line ("02036688293_wifi") is no longer taken as the building
//               (user's message: "D1J / date / 9 / 02036688293_wifi / D1J-L2/1/3 / NAMDEV SRUSHTI").
//   2026-11-27  Rider / Splicer pickers list the chosen team's riders / splicers; a team's only
//               rider / splicer is filled in (load_team_people).
//   2026-11-28  No team and no vendor: the EVisions team of the node's team area is filled in.
//   2026-11-28  "No Network Link has Node ID" is a note shown once per node (was two message boxes).
//   2026-11-28  Unique Cut dropdown (setup_unique_cut): pick the cut an operator's new complaint belongs to.
//   2026-11-30  Typing in Unique Cut searches every existing cut; the cut's other complaints are listed
//               under the field (show_cut_complaints) with "Open in list".
//   2026-12-12  Area is the locality at the end of the message's society line ("SIDDHARTH HEIGHTS
//               WANWADI" -> Wanowarie, fill_locality); an unknown name offers close spellings or a
//               new Area. The node only sets the team area now. Rider is called Assistant Splicer
//               and comes after Splicer; the team's "Assistant Splicer" members are its choices.
//   2026-12-12  2nd Team Area picker lists only the other team areas (complaint between two areas;
//               the server fills it from the position and notifies both Area Managers).
//   2026-12-14  A new Area from the dialog shows the floating "fill its details" reminder at once.
//   2026-12-14  Paste Image: a screenshot copied to the clipboard is pasted straight in (Ctrl+V on
//               the form, or the "Paste Image" button under the screenshot field), uploaded and read
//               like an attached one (setup_paste_image; user's request "instead of attach
//               screenshot give paste image option").
//   2026-12-15  Attach button removed from the screenshot field: the screenshot comes in only by
//               paste (Ctrl+V or Paste Image). User's request "remove attach image in new complaint
//               and just keep paste image".
//   2026-12-15  Society line cleaned before use (clean_society_line): a glued WhatsApp time and the
//               city ("... MOSHI Pune110:39 AM") are dropped, so Area = Moshi and the building
//               (Lovenest Apartment) are filled.
//   2026-12-15  Assigned Vendor filled from the LINKID only when a LINKID is picked; a vendor cleared
//               by NOC is no longer put back on save (field's fetch_from removed).
//   2026-12-15  Later-stage fields locked until their stage (doctype JSON depends_on /
//               read_only_depends_on): Team / Vendor / Splicers from Assigned to Area Manager, Fibre
//               Pulling and Restoration & Closure from Accepted, RKBG SR Closed On from Fiber Restored,
//               Company SR Closed On from Awaiting Operator Confirmation, delay reason once a team is
//               assigned. User: "we are able to enter info of further stage before hand".
//   2026-12-16  NOC executives' edit lock (setup_edit_lock): a restored complaint, or one created before
//               today, is read only for them, with a "Request Edit" button to ask the Complaint edit
//               approver (Rishi); the approver gets "Edit Requests" to approve / reject. Workflow
//               action buttons stay. The server check is complaint_edit_request.check_edit_lock.
//   2026-12-16  History tab (render_history): created, each stage change and edit, who and when, by day
//               (user: "if today the complaint is pending, then who solved it tomorrow").
//   2026-12-16  "Next" button at the bottom of every tab (add_next_tab_buttons), user's request.
//   2026-12-16  RFO Type and Reason for Delay pick from the RFO Type master (enabled ones only).
//   2026-12-16  SLA times (MTTR, aging, waiting, delay) read HH:MM:SS (user: "SLA format should be
//               HH:MM:SS"), through the docfield formatter frappe.format uses (ci_hms_formatters).
//   2026-12-17  "Request Edit" button inside the orange lock banner too (setup_edit_lock), user's
//               request; the toolbar button is kept.
//   2026-12-19  Area 1-6 are the Team Area master now: the 2nd Team Area picker needs no "team area"
//               filter, the "pick another Area" list no "locality" filter, and a LINKID's Area Manager
//               login is read from its Team Area.
//   2026-12-26  refresh: fields the user's roles may only view are read only (field_edit_rules.js; user's
//               sheet NOC_and_OH_Fields.xlsx).
//   2026-12-26  Area Manager picked: Area Manager (Login) filled from that person at once (area_manager_staff).
//   2026-12-28  Area Manager picked: their team is selected too (area.team_of_manager). People fields: a
//               person picked in one is not offered in the other three; team members show by name;
//               changing the team takes off people who are not in it.
//   2026-12-28  History tab: who worked on the complaint and the earlier complaints on the same LINKID /
//               Society / node (complaint_edit_request.get_complaint_background); a headline counts them.
//   2026-12-28  "Building not in the list? Add it" under Society / Building (setup_new_building, site.py).
//   2026-12-30  After a save with a changed Mapped Vendor, asks whether to use it for the LINKID's Network Link too
//               (ask_vendor_master; user: "if someone enters the vendor name while filling the work order or NOC
//               anything, then it should ask, should we use the same vendor in master data or not").
//   2026-12-30  Steps bar in the new order: ... In Progress, Operator Confirmation, Fiber Restored, Closed (Resolved
//               dropped); Fiber Restored counts as closed for the duplicate check (workflow.json, user's choice).
//               Confirmation Pending added after In Progress (user's handwritten flow).
//   2026-12-31  Section colours as on the work order form (tint_sections / CI_TINT_CSS; user: "add colors to noc
//               complaint doctype too"): pale background and coloured left edge per section, boxes white, values bold.
//   2026-12-31  close_hint(): at Fiber Restored without RFO / RFO Type the form says to fill them to close (Close
//               needs both; user: "closed why nahi hua?").
// ---------------------------------------------------------------------------------------------

// Date: 2026-12-31
// Light colour per section, the same look as the FTTH Work Order form (WO_TINT_CSS in ftth_work_order.js; the two
// forms' scripts load separately, so the rules are repeated here under this form's own class ci-tint). Each section
// inside a tab gets a pale background and a coloured left edge, repeating blue, green, amber, violet, teal down the
// tab; color-mix over the theme's card colour keeps it light in light mode and dark in dark mode.
const CI_TINT_CSS = `
.ci-tint .tab-pane > .form-section { --ci-c: #2563eb; background: color-mix(in srgb, var(--ci-c) 6%, var(--card-bg, #fff));
	border-left: 3px solid color-mix(in srgb, var(--ci-c) 55%, transparent); border-radius: 10px; margin: 10px 0;
	border-bottom: 0 !important; }
.ci-tint .tab-pane > .form-section:nth-of-type(5n+2) { --ci-c: #16a34a; }
.ci-tint .tab-pane > .form-section:nth-of-type(5n+3) { --ci-c: #d97706; }
.ci-tint .tab-pane > .form-section:nth-of-type(5n+4) { --ci-c: #7c3aed; }
.ci-tint .tab-pane > .form-section:nth-of-type(5n+5) { --ci-c: #0d9488; }
.ci-tint .tab-pane > .form-section .section-head { color: color-mix(in srgb, var(--ci-c) 70%, var(--text-color, #1f2937)); }
.ci-tint .tab-pane > .form-section .frappe-control .form-control,
.ci-tint .tab-pane > .form-section .frappe-control .ql-editor {
	background: var(--card-bg, #fff) !important; border: 1px solid color-mix(in srgb, var(--ci-c) 25%, var(--border-color, #e5e7eb)) !important;
	border-radius: 8px; box-shadow: 0 1px 2px rgba(16, 24, 40, .05); transition: border-color .15s, box-shadow .15s; }
.ci-tint .tab-pane > .form-section .frappe-control .form-control:focus {
	border-color: color-mix(in srgb, var(--ci-c) 65%, transparent) !important;
	box-shadow: 0 0 0 3px color-mix(in srgb, var(--ci-c) 16%, transparent) !important; }
.ci-tint .tab-pane > .form-section .btn-default,
.ci-tint .tab-pane > .form-section .btn-attach {
	background: color-mix(in srgb, var(--ci-c) 12%, var(--card-bg, #fff)) !important;
	color: color-mix(in srgb, var(--ci-c) 80%, var(--text-color, #1f2937)) !important;
	border: 1px solid color-mix(in srgb, var(--ci-c) 30%, transparent) !important; font-weight: 500; }
.ci-tint .tab-pane > .form-section .btn-default:hover,
.ci-tint .tab-pane > .form-section .btn-attach:hover { background: color-mix(in srgb, var(--ci-c) 20%, var(--card-bg, #fff)) !important; }
.ci-tint .tab-pane > .form-section .frappe-control .like-disabled-input,
.ci-tint .tab-pane > .form-section .frappe-control .control-value,
.ci-tint .tab-pane > .form-section .frappe-control .form-control,
.ci-tint .tab-pane > .form-section .frappe-control .ql-editor { font-weight: 600; color: var(--heading-color, #111827); }
.ci-tint .tab-pane > .form-section .frappe-control .form-control::placeholder { font-weight: 400; }
`;

function tint_sections(frm) {
	if (!document.getElementById("ci-tint-style")) {
		$("<style id='ci-tint-style'>").text(CI_TINT_CSS).appendTo("head");
	}
	$(frm.wrapper).addClass("ci-tint");
}

// Date: 2026-12-16
// The complaint's Duration fields (seconds), shown as HH:MM:SS instead of Frappe's "1d 4h 5m".
// Hours go past 24 ("27:05:00"), so a long outage is not hidden in days. Also used by the list view
// (complaint_information_list.js has its own copy, the two files load separately).
// Date: 2026-12-28
// The four people fields of a team assignment; one person is offered in only one of them.
const CI_PEOPLE_FIELDS = ["splicer", "rider", "second_splicer", "second_rider"];

const CI_HMS_FIELDS = ["delay_in_assigning", "evision_mttr", "waiting_for_confirmation", "company_mttr", "aging"];
function ci_hms(seconds) {
	const s = Math.round(Number(seconds) || 0);
	if (s <= 0) return "00:00:00";
	const pad = (n) => String(n).padStart(2, "0");
	return `${pad(Math.floor(s / 3600))}:${pad(Math.floor((s % 3600) / 60))}:${pad(s % 60)}`;
}
// frappe.format() uses frappe.meta.get_docfield(doctype, field).formatter when set (checked on
// Frappe 16.54, formatters.js). Read-only fields are displayed through frappe.format; if a later
// Frappe stops doing that, the fields fall back to Frappe's own duration text (nothing breaks).
function ci_hms_formatters() {
	CI_HMS_FIELDS.forEach((f) => {
		const df = frappe.meta.get_docfield("Complaint Information", f);
		if (df) df.formatter = (value) => ci_hms(value);
	});
}

// Workflow states after which a complaint no longer counts as open (for the duplicate check).
// 2026-12-30: + Fiber Restored, which now follows the operator's confirmation (Resolved is no longer used).
const CLOSED_STATES = ["Fiber Restored", "Resolved", "Closed"];

// Date: 2026-11-02
// The OHP Maintenance Workflow's main path (fixtures/workflow.json), with short tracker labels.
// "Rejected" is not on the path: the Maintenance Team sent it back and the Area Manager reassigns
// it, so the tracker shows it at the Maintenance Team step in the stopped (red) style.
const COMPLAINT_STEPS = [
	{ key: "New", label: "New" },
	{ key: "NOC Verification", label: "NOC Verification" },
	{ key: "Assigned to Area Manager", label: "Area Manager" },
	{ key: "Assigned to Maintenance Team", label: "Maintenance Team" },
	{ key: "Accepted", label: "Accepted" },
	// 2026-12-30: Operator Confirmation before Fiber Restored, no Resolved (user: "yeh flow change nahi kiya?");
	// Confirmation Pending (NOC executive checks the photos) before it (user's handwritten flow)
	{ key: "In Progress", label: "In Progress" },
	{ key: "Confirmation Pending", label: "Confirmation Pending" },
	{ key: "Awaiting Operator Confirmation", label: "Operator Confirmation" },
	{ key: "Fiber Restored", label: "Fiber Restored" },
	{ key: "Closed", label: "Closed" },
];

// Date: 2026-11-02
// Draws the stage tracker for the complaint's workflow state. Who acts at a step is read from the
// workflow's own transitions (the roles allowed to move a record out of that state), so the
// tracker follows any later change to the workflow without editing this file.
function complaint_stage_tracker(frm) {
	if (!window.evision || frm.is_new()) return;
	const state = frm.doc.workflow_state;
	if (!state) return;
	let transitions = [];
	try {
		transitions = frappe.workflow.get_all_transitions(frm.doctype) || [];
	} catch (e) {
		transitions = []; // no workflow loaded: the tracker just shows no owner
	}
	const roles_from = (s) => [...new Set(transitions.filter((t) => t.state === s).map((t) => t.allowed))];
	const steps = COMPLAINT_STEPS.map((s) => Object.assign({ title: s.key, owner: roles_from(s.key).join(" / ") }, s));
	const roles = roles_from(state);
	const owner = roles.join(" / ") || null;

	if (state === "Rejected") {
		evision.stepper(frm, {
			steps,
			current: "Assigned to Maintenance Team",
			state: "stopped",
			state_label: __("Rejected by Maintenance Team"),
			owner,
			roles,
		});
		return;
	}
	if (!steps.some((s) => s.key === state)) return;
	evision.stepper(frm, {
		steps,
		current: state,
		state: state === "Closed" ? "finished" : "active",
		owner: state === "Closed" ? null : owner,
		roles,
	});
	close_hint(frm);
}

// Date: 2026-12-31
// At Fiber Restored the workflow's "Close" shows only with RFO and RFO Type (condition doc.rfo and doc.rfo_type), and
// nothing said so (user: "closed why nahi hua?", CMP-2612-41736 had neither). Says what is missing and where; cleared
// again once both are in (only the intro this function set).
function close_hint(frm) {
	const missing = [!frm.doc.rfo && __("RFO"), !frm.doc.rfo_type && __("RFO Type")].filter(Boolean);
	if (frm.doc.workflow_state === "Fiber Restored" && missing.length) {
		frm.set_intro(__("To close: fill {0} on the Closure & SLA tab and save; then Close appears.", [missing.join(" + ")]), "orange");
		frm.__close_hint = true;
	} else if (frm.__close_hint) {
		frm.set_intro("");
		frm.__close_hint = false;
	}
}

// Every link type, for operators without their own list (2026-10-09).
const ALL_TYPES = ["Backbone", "FTTH", "Small Cell", "ILL", "LMC"];

// What NOC should paste, per operator.
const PASTE_HINTS = {
	Airtel: "Paste the Airtel WhatsApp message, or paste a screenshot of it (Ctrl+V). Everything fills automatically.",
	Vodafone: "Paste the Vodafone HPSM screenshot (Ctrl+V): its text is read and fills priority, alarm time, fault and location. Or paste the ticket text here.",
	Railtel: "Paste the Railtel message, or paste a screenshot of it (Ctrl+V). The link name/number is used to find the LINKID.",
};

// Complaint types per operator (the server enforces the same rule). Railtel has none,
// and only Airtel gives an incident number.
const OPERATOR_TYPES = {
	Airtel: ["Backbone", "FTTH", "ILL", "LMC"],
	Vodafone: ["Backbone", "Small Cell", "ILL", "LMC"],
	Railtel: [],
};

frappe.ui.form.on("Complaint Information", {
	// Date: 2026-11-26
	// A vendor sends its own people: picking a vendor empties Rider / Splicer / 2nd Rider /
	// 2nd Splicer (the fields are hidden while a vendor is set; the server does the same on save).
	mapped_vendor(frm) {
		if (!frm.doc.mapped_vendor) return;
		["rider", "splicer", "second_rider", "second_splicer"].forEach((f) => {
			if (frm.doc[f]) frm.set_value(f, null);
		});
	},

	// Date: 2026-09-30
	// Runs once when the form is built: set which LINKIDs and Sites can be picked.
	setup(frm) {
		ci_hms_formatters(); // 2026-12-16: SLA times as HH:MM:SS
		// With a Node ID, only links on that node can be picked as LINKID.
		frm.set_query("linkid", () => (frm.doc.node_id ? { filters: { node_id: frm.doc.node_id } } : {}));
		// 2026-10-07: added with the Site master.
		// One node has many sites: with a Node ID, only that node's sites can be picked.
		frm.set_query("site", () => (frm.doc.node_id ? { filters: { node: frm.doc.node_id } } : {}));
		// 2026-11-27: with a team chosen, Rider / Splicer list only that team's riders / splicers
		// 2026-12-28: a person already in one of the other three people fields is left out (user:
		// "Akash already selected, don't show his name again in 2nd Splicer")for testi
		const team_query = (role, field) => () => {
			const taken = CI_PEOPLE_FIELDS.filter((f) => f !== field).map((f) => frm.doc[f]).filter(Boolean);
			const team_ids = (frm.__team_people || {})[role];
			if (team_ids && team_ids.length) {
				const ids = team_ids.filter((id) => !taken.includes(id));
				return { filters: { name: ["in", ids.length ? ids : [""]] } };
			}
			return taken.length ? { filters: { name: ["not in", taken] } } : {};
		};
		// 2026-12-12: 2nd Team Area (complaint between two areas): another of the team areas Area 1-6
		// (2026-12-19: the field links to Team Area, so only the own team area is left out)
		frm.set_query("second_team_area", () => ({
			filters: { name: ["!=", frm.doc.team_area || ""] },
		}));
		// 2026-12-12: rider / second_rider are labelled Assistant Splicer (team role of that name)
		frm.set_query("rider", team_query("Assistant Splicer", "rider"));
		frm.set_query("second_rider", team_query("Assistant Splicer", "second_rider"));
		frm.set_query("splicer", team_query("Splicer", "splicer"));
		frm.set_query("second_splicer", team_query("Splicer", "second_splicer"));
		// 2026-12-16: RFO Type master: only enabled types are offered (RFO Type and Reason for Delay)
		frm.set_query("rfo_type", () => ({ filters: { enabled: 1 } }));
		frm.set_query("delay_reason", () => ({ filters: { enabled: 1 } }));
	},

	// Date: 2026-11-27
	// Team chosen: its riders / splicers become the choices, and a team's only rider or only
	// splicer is filled in (user's request "assign splicer and rider according to the team").
	maintenance_team(frm) {
		load_team_people(frm, true);
	},

	// Date: 2026-12-12
	// Area (locality) chosen by hand on a complaint with no node: its team area and manager follow.
	area(frm) {
		if (!frm.doc.node_id && frm.doc.area) fill_team_area_manager(frm, null);
	},

	// Date: 2026-12-26
	// Area Manager picked: their login shows at once (the server sets it again on save, from the same
	// rule, area.login_of_manager). User: "no need to select login when selected area manager".
	async area_manager_staff(frm) {
		const staff = frm.doc.area_manager_staff;
		const login = staff
			? await frappe.xcall("emp_tracking.emp_tracking.doctype.area.area.manager_login", { staff })
			: null;
		if ((login || "") !== (frm.doc.area_manager || "")) frm.set_value("area_manager", login || "");
		// 2026-12-28: the manager's own team is selected (user: "Amar is area manager of TEAM 6, then
		// TEAM 6 should be selected automatically"); a vendor complaint keeps its vendor
		if (!staff || frm.doc.mapped_vendor) return;
		const team = await frappe.xcall("emp_tracking.emp_tracking.doctype.area.area.team_of_manager", { staff });
		if (team && team !== frm.doc.maintenance_team) await frm.set_value("maintenance_team", team);
	},

	// Date: 2026-09-30
	// Form opened or reloaded: set the paste hint and type options for the chosen operator.
	// 2026-11-02: also draws the workflow stage tracker.
	refresh(frm) {
		// 2026-11-02: card layout for the form (evision.css section 5)
		if (window.evision) evision.form_style(frm);
		tint_sections(frm);  // 2026-12-31: section colours, as on the work order form
		// 2026-12-26: fields the user's roles may only view are read only (field_edit_rules.js, user's
		// sheet); before setup_edit_lock, which then remembers them as read only
		if (window.field_edit_rules) field_edit_rules.apply(frm);
		complaint_stage_tracker(frm);
		set_paste_hint(frm);
		set_type_options(frm);
		load_team_people(frm, false);   // 2026-11-27: Rider / Splicer choices from the team
		setup_unique_cut(frm);          // 2026-11-28: Unique Cut dropdown
		show_cut_complaints(frm);       // 2026-11-30: the other complaints of this cut
		setup_paste_image(frm);         // 2026-12-14: paste a screenshot instead of attaching it
		setup_edit_lock(frm);           // 2026-12-16: NOC executives' edit lock / edit requests
		render_history(frm);            // 2026-12-16: History tab
		add_next_tab_buttons(frm);      // 2026-12-16: "Next" at the bottom of every tab
		setup_new_building(frm);        // 2026-12-28: "Building not in the list? Add it"
		if (frm.is_new() && frm.doc.message_attachment) {
			frm.add_custom_button(__("Read Screenshot Again"), () => read_screenshot_text(frm));
		}
	},

	// Date: 2026-09-30
	// Operator changed: update the paste hint and type options; only Airtel keeps an INC number.
	operatorcustomer(frm) {
		set_paste_hint(frm);
		set_type_options(frm);
		if (frm.doc.operatorcustomer !== "Airtel" && frm.doc.incident_number) frm.set_value("incident_number", "");
	},

	// Date: 2026-09-30
	// Message pasted: parse it, fill the fields it contains, find the LINKID, check for duplicates.
	paste_message(frm) {
		const text = (frm.doc.paste_message || "").trim();
		if (!text) return;
		const p = emp_tracking.parse_complaint_message(text, frm.doc.operatorcustomer);

		if (p.operator && frm.doc.operatorcustomer && p.operator !== frm.doc.operatorcustomer) {
			frappe.msgprint(__("This message looks like {0}, but Operator is set to {1}. Please check the operator.", [p.operator, frm.doc.operatorcustomer]));
		}
		if (p.operator && !frm.doc.operatorcustomer) frm.set_value("operatorcustomer", p.operator);
		const op = frm.doc.operatorcustomer || p.operator;
		if (p.incident_number && op === "Airtel") frm.set_value("incident_number", p.incident_number);
		if (p.priority) frm.set_value("priority", p.priority);
		if (p.complaint_type && (OPERATOR_TYPES[op] || []).includes(p.complaint_type)) {
			frm.set_value("complaint_type", p.complaint_type);
		}
		if (p.section) frm.set_value("section", p.section);
		if (p.down_time) frm.set_value("complaint_date_and_time", p.down_time);
		for (const f of ["link_as_reported", "operator_site_name", "fault_reported", "operator_district",
			"operator_latitude", "operator_longitude", "operator_due_date", "customers_affected", "node_id"]) {
			if (p[f]) frm.set_value(f, p[f]);
		}
		frm.set_value("received_via", "WhatsApp");
		if (!frm.doc.complaint_details) frm.set_value("complaint_details", text);
		// 2026-11-27: the building named in the message, used to pick the node's Site and LINKID
		frm.__society_hint = p.society_hint || null;
		if (p.node_id && p.society_hint) match_building(frm, p.node_id, p.society_hint);
		// 2026-12-12: the society line's last word is the locality (Area), e.g. WANWADI
		if (p.society_hint) fill_locality(frm, p.society_hint, p.node_id);

		const filled = Object.entries(p).filter(([, v]) => v).map(([k]) => k.replace(/_/g, " "));
		frappe.show_alert({
			message: filled.length ? __("Filled from message: {0}", [filled.join(", ")]) : __("Nothing recognised. Please fill the form by hand."),
			indicator: filled.length ? "green" : "orange",
		});

		// 2026-10-08: Node ID is a link now; a node missing from the master is dropped.
		// 2026-10-24: the master is GIS Node (Node was merged into it).
		if (p.node_id) {
			frappe.db.exists("GIS Node", p.node_id).then((found) => {
				if (!found) frappe.msgprint(__("Node {0} from the message is not in the GIS Node master. Add it there, or pick the node by hand.", [p.node_id]));
			});
		}
		if (p.node_id && !frm.doc.linkid) pick_link_by_node(frm, p.node_id);
		else if (p.link_hint && !frm.doc.linkid) suggest_link(frm, p.link_hint);
		check_duplicates(frm, false);
	},

	// Date: 2026-09-30
	// A screenshot was attached: read its text into the paste box, which then fills the form.
	message_attachment(frm) {
		if (frm.doc.message_attachment && frm.is_new()) read_screenshot_text(frm);
	},

	// Date: 2026-09-30
	// Incident number changed: warn if an open complaint already has it.
	incident_number(frm) {
		check_duplicates(frm, false);
	},

	// Date: 2026-09-30
	// Node ID changed: upper-case it, drop a Site or LINKID from another node, pick the node's link.
	// Date: 2026-11-30
	// Unique Cut changed: show the complaints already in that cut under the field.
	unique_cut(frm) {
		show_cut_complaints(frm);
	},

	node_id(frm) {
		const node = (frm.doc.node_id || "").trim().toUpperCase();
		if (node !== frm.doc.node_id) {
			frm.set_value("node_id", node);
			return;
		}
		setup_unique_cut(frm); // 2026-11-28: the same node's cuts first in the Unique Cut dropdown
		if (!node) return;
		fill_team_area_manager(frm, node); // 2026-11-27
		// 2026-10-07: clear the Site when the Node ID changes to a different node.
		if (frm.doc.site) {
			// A site from another node is no longer valid.
			frappe.db.get_value("Site", frm.doc.site, "node").then((r) => {
				if ((r.message || {}).node !== node) frm.set_value("site", "");
			});
		}
		if (frm.doc.linkid) {
			// A LINKID from another node is no longer valid.
			frappe.db.get_value("Network Link", frm.doc.linkid, "node_id").then((r) => {
				if ((r.message || {}).node_id !== node) frm.set_value("linkid", "");
			});
		} else {
			pick_link_by_node(frm, node);
		}
	},

	// Date: 2026-10-07
	// Society / Building (Site) picked: copy its name, and fill the Node ID if empty.
	async site(frm) {
		if (!frm.doc.site) {
			frm.set_value("society_name", "");
			return;
		}
		// ETIPL Code and B Location arrive through fetch_from. Here: the node and society name.
		const site = await frappe.db.get_value("Site", frm.doc.site, ["site_name", "node"]);
		const s = site?.message || {};
		if (!frm.doc.node_id && s.node) await frm.set_value("node_id", s.node);
		if (s.site_name && frm.doc.society_name !== s.site_name) await frm.set_value("society_name", s.site_name);
	},

	// Date: 2026-09-30
	// LINKID picked: fill node, type, section, society and Area Manager from the Network Link.
	async linkid(frm) {
		check_duplicates(frm, false);
		if (!frm.doc.linkid) return;
		// Area, location, coordinates, team and node info arrive through fetch_from.
		// Here: the editable fields NOC hasn't filled yet, plus the vendor and the Area Manager.
		const link = await frappe.db.get_value("Network Link", frm.doc.linkid,
			["network_type", "section", "society_building", "area", "node_id", "mapped_vendor"]);
		const l = link?.message || {};
		if (!frm.doc.node_id && l.node_id) await frm.set_value("node_id", l.node_id);
		// 2026-12-15: the vendor only when a LINKID is picked (no longer fetch_from, which put a
		// cleared vendor back on every save); the server does the same (fill_from_link)
		if (!frm.doc.mapped_vendor && l.mapped_vendor) await frm.set_value("mapped_vendor", l.mapped_vendor);
		const allowed = OPERATOR_TYPES[frm.doc.operatorcustomer];
		if (!frm.doc.complaint_type && l.network_type && (!allowed || allowed.includes(l.network_type))) {
			await frm.set_value("complaint_type", l.network_type);
		}
		if (!frm.doc.section && l.section) await frm.set_value("section", l.section);
		if (!frm.doc.society_name && l.society_building) await frm.set_value("society_name", l.society_building);
		// 2026-11-27: the team area's manager (Field Staff) comes from the node; the login below
		// stays as before for areas that have one
		if (l.node_id && await fill_team_area_manager(frm, l.node_id)) return;
		if (l.area) {
			// 2026-12-19: a LINKID's Area is its team area (Team Area master)
			const am = await frappe.db.get_value("Team Area", l.area, "area_manager");
			const manager = am?.message?.area_manager;
			if (manager && !frm.doc.area_manager) await frm.set_value("area_manager", manager);
			if (!manager && !frm.doc.area_manager_staff) {
				frappe.show_alert({ message: __("Area {0} has no Area Manager set. Please choose one.", [l.area]), indicator: "orange" });
			}
		}
	},

	// Date: 2026-09-30
	// Before save: if an open complaint matches, ask NOC to confirm before saving a new one.
	async validate(frm) {
		if (frm.__duplicate_ok) return;
		const dups = await find_duplicates(frm);
		if (!dups.length) return;
		frappe.validated = false;
		frappe.confirm(
			duplicate_message(dups) + "<br><br>" + __("Save this as a new complaint anyway?"),
			() => {
				frm.__duplicate_ok = true;
				frm.save();
			}
		);
	},
});

// Field labels that change with the operator.
const OPERATOR_LABELS = {
	Airtel: { complaint_date_and_time: "Down Time" },
	Vodafone: { complaint_date_and_time: "Alarm Occurred Time" },
	Railtel: { complaint_date_and_time: "Complaint Received On" },
};
const DEFAULT_LABELS = { complaint_date_and_time: "Complaint Received On" };

// Screenshot reading (OCR) runs in the NOC's browser with Tesseract.js, so the image never
// leaves the NOC's computer. The library and its English data (~10 MB) download on first use.
const TESSERACT_URL = "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js";

// Date: 2026-09-30
// Loads the Tesseract.js text-reading library once; resolves when it is ready to use.
function load_tesseract() {
	if (window.Tesseract) return Promise.resolve();
	return new Promise((resolve, reject) => {
		const s = document.createElement("script");
		s.src = TESSERACT_URL;
		s.onload = resolve;
		s.onerror = () => reject(new Error(__("Could not load the text reader. Check the internet connection.")));
		document.head.appendChild(s);
	});
}

// Date: 2026-09-30
// Small or phone-photo screenshots read far better when enlarged and greyscaled first.
async function prepare_image(url) {
	const blob = await (await fetch(url, { credentials: "same-origin" })).blob();
	const bitmap = await createImageBitmap(blob);
	const scale = Math.max(1, Math.min(3, 1800 / bitmap.width));
	const canvas = document.createElement("canvas");
	canvas.width = Math.round(bitmap.width * scale);
	canvas.height = Math.round(bitmap.height * scale);
	const ctx = canvas.getContext("2d");
	ctx.filter = "grayscale(1) contrast(1.3)";
	ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
	return canvas;
}

// Date: 2026-09-30
// Reads the text of the attached screenshot and puts it in the paste box, which fills the form.
async function read_screenshot_text(frm) {
	frappe.dom.freeze(__("Reading text from the screenshot…"));
	try {
		await load_tesseract();
		const image = await prepare_image(frm.doc.message_attachment);
		const { data } = await window.Tesseract.recognize(image, "eng");
		const text = (data.text || "").trim();
		if (!text) {
			frappe.msgprint(__("No text could be read from this image. Please fill the form by hand."));
			return;
		}
		// Setting the paste box runs the same parser as pasted text.
		await frm.set_value("paste_message", text);
		frappe.show_alert({
			message: __("Text read from the screenshot. Please check the filled fields: photos can be misread."),
			indicator: "blue",
		}, 8);
	} catch (e) {
		frappe.msgprint(e.message || String(e));
	} finally {
		frappe.dom.unfreeze();
	}
}

// Date: 2026-12-14
// Paste Image: NOC copies the operator's screenshot (WhatsApp / HPSM, Win+Shift+S) and pastes it.
//   - Ctrl+V anywhere on a new complaint form with an image in the clipboard, or
//   - the "Paste Image" button under the screenshot field (reads the clipboard; the browser asks once).
// 2026-12-15: Frappe's own Attach button on the field is hidden; pasting is the only way in.
// The image is uploaded like an attachment and set on message_attachment, so the existing
// message_attachment handler reads its text (read_screenshot_text). A text paste is left alone.
function setup_paste_image(frm) {
	const field = frm.fields_dict.message_attachment;
	if (!field) return;
	// Button under the field: drawn once per field wrapper.
	const $wrap = $(field.wrapper);
	// 2026-12-15: paste only, no Attach. Frappe shows / hides its Attach button itself whenever the
	// value changes (e.g. after the screenshot is removed), so it is hidden by a CSS rule on the
	// wrapper rather than once with .hide(). The pasted file's link and remove (x) stay.
	$wrap.addClass("ci-paste-only");
	if (!document.getElementById("ci-paste-only-style")) {
		$(`<style id="ci-paste-only-style">.ci-paste-only .btn-attach { display: none !important; }</style>`).appendTo("head");
	}
	if (!$wrap.find(".ci-paste-image").length) {
		$(`<button type="button" class="btn btn-default btn-xs ci-paste-image" style="margin-top:6px">
				${frappe.utils.icon("clipboard", "xs")} ${__("Paste Image")}</button>`)
			.appendTo($wrap)
			.on("click", () => paste_from_clipboard(frm));
	}
	$wrap.find(".ci-paste-image").toggle(!!frm.is_new() && !frm.doc.message_attachment);

	// One document-level paste listener; it acts only on a new complaint form that is on screen.
	if (window.__ci_paste_bound) return;
	window.__ci_paste_bound = true;
	document.addEventListener("paste", (e) => {
		const f = window.cur_frm;
		if (!f || f.doctype !== "Complaint Information" || !f.is_new()) return;
		if (frappe.get_route_str().indexOf("complaint-information") === -1 && frappe.get_route()[1] !== "Complaint Information") return;
		if ($(".modal.show").length) return;  // a dialog (e.g. the upload dialog) handles its own paste
		const files = [...((e.clipboardData && e.clipboardData.items) || [])]
			.filter((i) => i.kind === "file" && i.type.startsWith("image/"))
			.map((i) => i.getAsFile())
			.filter(Boolean);
		if (!files.length) return;  // plain text: the message box takes it as before
		e.preventDefault();
		upload_pasted_image(f, files[0]);
	});
}

// Date: 2026-12-14
// "Paste Image" button: reads an image from the clipboard (Clipboard API, needs https and the
// browser's permission); without it, NOC is told to press Ctrl+V instead.
async function paste_from_clipboard(frm) {
	try {
		if (!navigator.clipboard || !navigator.clipboard.read) throw new Error("no clipboard api");
		for (const item of await navigator.clipboard.read()) {
			const type = item.types.find((t) => t.startsWith("image/"));
			if (type) return upload_pasted_image(frm, await item.getType(type));
		}
		frappe.msgprint(__("No image in the clipboard. Copy the screenshot first (right-click > Copy image, or Win+Shift+S), then press Paste Image or Ctrl+V."), __("Paste Image"));
	} catch (e) {
		frappe.msgprint(__("The browser did not allow reading the clipboard. Click on the form and press Ctrl+V to paste the screenshot."), __("Paste Image"));
	}
}

// Date: 2026-12-14
// Uploads a pasted image (private file, through Frappe's upload_file) and sets it as the screenshot.
// The new complaint has no name yet: Frappe links Attach-field files to the record when it is saved.
async function upload_pasted_image(frm, blob) {
	const ext = ((blob.type || "image/png").split("/")[1] || "png").replace("jpeg", "jpg");
	const stamp = frappe.datetime.now_datetime().replace(/[^0-9]/g, "");
	const file = new File([blob], `pasted-screenshot-${stamp}.${ext}`, { type: blob.type || "image/png" });
	const fd = new FormData();
	fd.append("file", file, file.name);
	fd.append("is_private", 1);
	fd.append("folder", "Home/Attachments");
	frappe.dom.freeze(__("Uploading the pasted screenshot…"));
	try {
		const res = await fetch("/api/method/upload_file", {
			method: "POST",
			body: fd,
			headers: { "X-Frappe-CSRF-Token": frappe.csrf_token, Accept: "application/json" },
			credentials: "same-origin",
		});
		const out = await res.json();
		if (!res.ok || !out.message || !out.message.file_url) {
			throw new Error(__("Could not upload the pasted image."));
		}
		frappe.dom.unfreeze();
		// Setting the field runs message_attachment(), which reads the text and fills the form.
		await frm.set_value("message_attachment", out.message.file_url);
		$(frm.fields_dict.message_attachment.wrapper).find(".ci-paste-image").hide();
	} catch (e) {
		frappe.dom.unfreeze();
		frappe.msgprint(e.message || String(e));
	}
}

// Date: 2026-09-30
// Limits Complaint Type to the types the chosen operator uses, clearing a type that no longer fits.
// 2026-10-09: operators without their own list (Gazon, Jio, ...) get every type.
function set_type_options(frm) {
	const types = OPERATOR_TYPES[frm.doc.operatorcustomer] || ALL_TYPES;
	frm.set_df_property("complaint_type", "options", ["", ...types].join("\n"));
	if (frm.doc.complaint_type && !types.includes(frm.doc.complaint_type)) frm.set_value("complaint_type", "");
}

// Date: 2026-09-30
// Sets the paste box label and hint, and the date field's label, for the chosen operator.
function set_paste_hint(frm) {
	const op = frm.doc.operatorcustomer;
	frm.set_df_property("paste_message", "description", PASTE_HINTS[op] || "");
	frm.set_df_property("paste_message", "label", op ? __("Paste {0} Message", [op]) : __("Paste Message"));
	const labels = OPERATOR_LABELS[op] || DEFAULT_LABELS;
	for (const [field, label] of Object.entries(labels)) frm.set_df_property(field, "label", __(label));
}

// Date: 2026-09-30
// Returns open complaints (other than this one) with the same incident number or LINKID.
async function find_duplicates(frm) {
	const or_filters = [];
	if (frm.doc.incident_number) or_filters.push(["incident_number", "=", frm.doc.incident_number]);
	if (frm.doc.linkid) or_filters.push(["linkid", "=", frm.doc.linkid]);
	if (!or_filters.length) return [];
	const filters = [["workflow_state", "not in", CLOSED_STATES]];
	if (!frm.is_new()) filters.push(["name", "!=", frm.doc.name]);
	return frappe.db.get_list("Complaint Information", {
		filters,
		or_filters,
		fields: ["name", "incident_number", "linkid", "workflow_state", "complaint_date_and_time"],
		limit: 10,
	});
}

// Date: 2026-09-30
// Shows an "Already open" message when find_duplicates() finds any.
async function check_duplicates(frm) {
	const dups = await find_duplicates(frm);
	if (dups.length) frappe.msgprint({ title: __("Already open"), indicator: "orange", message: duplicate_message(dups) });
}

// Date: 2026-09-30
// Builds the HTML list of duplicate complaints shown to NOC.
function duplicate_message(dups) {
	const rows = dups
		.map(
			(d) =>
				`<li><a href="/desk/complaint-information/${encodeURIComponent(d.name)}">${frappe.utils.escape_html(d.name)}</a>` +
				` · ${frappe.utils.escape_html(d.incident_number || "-")} · ${frappe.utils.escape_html(d.linkid || "-")}` +
				` · <b>${frappe.utils.escape_html(d.workflow_state || "")}</b></li>`
		)
		.join("");
	return __("An open complaint already exists for this incident number or LINKID:") + `<ul>${rows}</ul>` +
		__("If this is a follow-up (\"share ETR\", \"expedite\"), update that complaint instead.");
}

// Date: 2026-09-30
// Airtel FTTH: the LINKID is the Network Link on the message's node (e.g. MPJ).
async function pick_link_by_node(frm, node) {
	// 2026-11-27: society_building too, and up to 500 links, so the message's building can pick one
	const links = await frappe.db.get_list("Network Link", { filters: { node_id: node }, fields: ["name", "society_building"], limit: 500 });
	const by_name = links.length > 1 && frm.__society_hint ? best_building_match(frm.__society_hint, links, "society_building") : null;
	if (by_name) {
		await frm.set_value("linkid", by_name.name);
		frappe.show_alert({ message: __("LINKID {0} matched to {1}", [by_name.name, by_name.society_building]), indicator: "green" });
	} else if (links.length === 1) {
		await frm.set_value("linkid", links[0].name);
		frappe.show_alert({ message: __("LINKID {0} is on node {1}", [links[0].name, node]), indicator: "green" });
	} else if (links.length > 1) {
		frappe.show_alert({ message: __("Several links are on node {0}. Please pick the LINKID.", [node]), indicator: "orange" });
	} else if (frm.__no_link_node !== node) {
		// 2026-11-28: once per node, as a note (the paste and the node change both ask, which
		// showed the same message box twice); the complaint can still be saved without a LINKID
		frm.__no_link_node = node;
		frappe.show_alert({ message: __("No Network Link has Node ID {0}. Add it to the right link first, or check the node name.", [node]),
			indicator: "orange" }, 10);
	}
}

// Date: 2026-11-27
// The chosen Maintenance Team's active members by role, for the Rider / Splicer pickers. With
// fill set (team just chosen), an empty Rider / Splicer gets the team's only rider / splicer.
// Date: 2026-11-28
// Unique Cut dropdown (user: several operator complaints can be one cut for EVision, so NOC picks
// the cut they belong to). Lists every cut with an open complaint and recent closed ones
// (get_unique_cuts; days back in EVision Settings), the same node's first. Typing a new value
// or leaving it blank still works: blank = this complaint is its own cut (set_unique_cut on save).
function setup_unique_cut(frm) {
	const field = frm.get_field("unique_cut");
	if (!field || !field.$input || !window.Awesomplete) return;
	const input = field.$input.get(0);
	if (!input.__ev_cut) {
		input.__ev_cut = new Awesomplete(input, { minChars: 0, maxItems: 30, autoFirst: false, sort: false,
			filter: () => true, // the server searches (get_unique_cuts txt), 2026-11-30
			item: (text) => $(`<li>${text.label}</li>`).get(0),
			replace: (text) => { input.value = text.value; } });
		field.$input.on("focus click", () => { input.__ev_cut.evaluate(); input.__ev_cut.open(); });
		// 2026-11-30: typing searches every existing cut (any date) on the server
		let timer;
		field.$input.on("input", () => {
			clearTimeout(timer);
			timer = setTimeout(() => load_unique_cuts(frm, input, input.value), 300);
		});
		field.$input.on("awesomplete-selectcomplete", (e) => {
			const value = e.originalEvent ? e.originalEvent.text.value : input.value;
			frm.set_value("unique_cut", value);
			const c = (frm.__cuts || []).find((x) => x.cut === value);
			if (c) frappe.show_alert({ message: __("Added to cut {0}: {1} complaint(s) already in it", [value, c.count]), indicator: "blue" });
		});
	}
	load_unique_cuts(frm, input, "");
}

// Date: 2026-11-30
// Fills the Unique Cut list: txt empty = open / recent cuts, else every cut matching txt.
// A reply that arrives after a newer search is dropped.
function load_unique_cuts(frm, input, txt) {
	const esc = frappe.utils.escape_html;
	const ask = (input.__ev_cut_ask = (input.__ev_cut_ask || 0) + 1);
	frappe.xcall("emp_tracking.emp_tracking.doctype.complaint_information.complaint_information.get_unique_cuts", {
		node: frm.doc.node_id || null, team_area: frm.doc.team_area || null, exclude: frm.is_new() ? null : frm.doc.name,
		txt: (txt || "").trim() || null,
	}).then((cuts) => {
		if (ask !== input.__ev_cut_ask) return;
		frm.__cuts = cuts || [];
		input.__ev_cut.list = frm.__cuts.map((c) => ({
			value: c.cut,
			label: `<b>${esc(c.cut)}</b>${c.same_node ? ` <span style="color:var(--blue-600)">· ${__("same node")}</span>` : ""}` +
				`<br><small style="opacity:.75">${__("{0} complaint(s), {1} open", [c.count, c.open])}` +
				[c.node, c.building, c.team_area, c.operators].filter(Boolean).map((v) => " · " + esc(v)).join("") +
				(c.last ? " · " + esc(frappe.datetime.str_to_user(c.last)) : "") + `</small>`,
		}));
		if (txt && document.activeElement === input) { input.__ev_cut.evaluate(); input.__ev_cut.open(); }
	}).catch(() => {});
}

// Date: 2026-11-30
// The box under Unique Cut (user: "how will the cut be viewed"): every other complaint of this
// cut with INC, operator, status, building and time, each opening its form, and "Open in list",
// the Complaint list filtered by this cut. Nothing is shown for a cut with no other complaint.
function show_cut_complaints(frm) {
	const field = frm.get_field("unique_cut");
	if (!field || !field.$wrapper) return;
	field.$wrapper.find(".ev-cut-box").remove();
	const cut = (frm.doc.unique_cut || "").trim();
	if (!cut) return;
	const esc = frappe.utils.escape_html;
	frappe.xcall("emp_tracking.emp_tracking.doctype.complaint_information.complaint_information.get_cut_complaints", {
		cut, exclude: frm.is_new() ? null : frm.doc.name,
	}).then((rows) => {
		field.$wrapper.find(".ev-cut-box").remove();
		if (!rows || !rows.length || (frm.doc.unique_cut || "").trim() !== cut) return;
		const when = (s) => (s ? frappe.datetime.str_to_user(s) : "");
		// one two-line row per complaint (the form column is narrow): INC · operator · status, then building · time
		const items = rows.map((r) => `<div data-name="${esc(r.name)}" style="cursor:pointer;padding:5px 0;border-top:1px solid var(--border-color)">
			<div><a style="font-weight:600">${esc(r.incident_number || r.complaint_code || r.name)}</a>
				<span style="opacity:.75"> · ${esc(r.operatorcustomer || "")} · ${esc(__(r.workflow_state || ""))}</span></div>
			<div style="font-size:12px;opacity:.75">${[r.society_name || r.site || r.node_id, when(r.complaint_date_and_time)].filter(Boolean).map(esc).join(" · ")}</div>
		</div>`).join("");
		const $box = $(`<div class="ev-cut-box" style="margin-top:8px;border:1px solid var(--border-color);border-radius:8px;padding:8px 10px;background:var(--subtle-fg)">
			<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px">
				<b>${__("{0} other complaint(s) in cut {1}", [rows.length, esc(cut)])}</b>
				<button class="btn btn-xs btn-default" data-list>${__("Open in list")}</button></div>
			<div style="max-height:260px;overflow:auto;font-size:13px">${items}</div></div>`);
		$box.find("[data-name]").on("click", (e) => frappe.set_route("Form", "Complaint Information", $(e.currentTarget).data("name")));
		$box.find("[data-list]").on("click", () => frappe.set_route("List", "Complaint Information", { unique_cut: cut }));
		field.$wrapper.append($box);
	}).catch(() => {});
}

async function load_team_people(frm, fill) {
	frm.__team_people = null;
	if (!frm.doc.maintenance_team) return;
	const team = await frappe.db.get_doc("Maintenance Team", frm.doc.maintenance_team).catch(() => null);
	if (!team) return;
	// 2026-12-12: "Rider" is called Assistant Splicer (a row still saying Rider counts as one)
	const people = { "Assistant Splicer": [], Splicer: [] };
	(team.members || []).forEach((m) => {
		const role = m.role === "Rider" ? "Assistant Splicer" : m.role;
		if (m.active && m.employee && people[role]) people[role].push(m.employee);
		// 2026-12-28: the member's name is known here, so the field shows it, not the code; Frappe's
		// own lookup needs read access to that Employee, which a limited user lacks (it showed RKBG-MID-00088)
		if (m.employee && m.employee_name) frappe.utils.add_link_title("Employee", m.employee, m.employee_name);
	});
	frm.__team_people = people;
	CI_PEOPLE_FIELDS.forEach((f) => frm.doc[f] && frm.refresh_field(f));
	if (!fill || frm.doc.mapped_vendor) return;   // a vendor sends its own people
	// 2026-12-28: team changed: people who are not in the new team are taken off
	const members = [...people.Splicer, ...people["Assistant Splicer"]];
	for (const f of CI_PEOPLE_FIELDS) {
		if (frm.doc[f] && !members.includes(frm.doc[f])) await frm.set_value(f, null);
	}
	if (!frm.doc.splicer && people.Splicer.length === 1) await frm.set_value("splicer", people.Splicer[0]);
	const assistants = people["Assistant Splicer"];
	if (!frm.doc.rider && assistants.length === 1) await frm.set_value("rider", assistants[0]);
}

// Date: 2026-11-27
// Area and Area Manager from the node's EVision team area (Area 1-6): the manager follows the
// area, the login only fills an empty field. True when the node has a team area.
async function fill_team_area_manager(frm, node) {
	const r = await frappe.xcall("emp_tracking.emp_tracking.doctype.area.area.team_area_of_node",
		{ node, area: frm.doc.area || null });
	if (!r || !r.area) return false;
	// 2026-12-12: the Area stays the locality (from the message); only the team area follows the node
	const changed = frm.doc.team_area !== r.area;
	if (changed) await frm.set_value("team_area", r.area);
	// 2026-11-28: no team and no vendor yet -> the EVisions team of that area (its riders /
	// splicers then become the choices); a team or vendor already chosen is kept
	if (r.team && !frm.doc.maintenance_team && !frm.doc.mapped_vendor) await frm.set_value("maintenance_team", r.team);
	if (r.staff && (changed || !frm.doc.area_manager_staff)) await frm.set_value("area_manager_staff", r.staff);
	if (r.user && (changed || !frm.doc.area_manager)) await frm.set_value("area_manager", r.user);
	return true;
}

// Date: 2026-12-12
// Area (locality) from the message's society line, user's request: "area should be picked from the
// last word, like Wanwadi". The server matches known spellings (WANWADI -> Wanowarie) and locality
// names. An unknown name is never created silently: NOC picks a close spelling (a typo in the
// message) or creates the new Area, which goes under the node's team area. An Area already chosen
// by hand is kept.
async function fill_locality(frm, society, node) {
	if (frm.doc.area) return;
	const r = await frappe.xcall("emp_tracking.emp_tracking.doctype.area.area.locality_from_text", { text: society })
		.catch(() => null);
	if (!r) return;   // one word only: the line names no locality
	if (r.area) {
		await frm.set_value("area", r.area);
		frappe.show_alert({ message: __("Area: {0}", [r.area]), indicator: "green" });
		return;
	}
	ask_locality(frm, r.name, r.suggestions || [], node);
}

// Date: 2026-12-28
// A link under Society / Building to add a building that is not in the Site master (user: "the building
// is not in our data, what can we do"; chosen: add it from the form). NOC executives cannot create Sites
// themselves, so the server adds it (site.create_from_complaint) on the complaint's Node and leaves a
// Master Data Reminder for its other details. Shown only while the field can be changed.
function setup_new_building(frm) {
	const field = frm.fields_dict.site;
	if (!field || !field.$wrapper) return;
	field.$wrapper.find(".ci-new-building").remove();
	// the field's own wrapper hides the link while the field is hidden (not FTTH); a user who cannot change
	// the complaint, or a field shown read only, gets no link
	if (frm.doc.docstatus > 0 || !(frm.perm && frm.perm[0] && frm.perm[0].write) || field.disp_status === "Read") return;
	const $link = $(`<div class="ci-new-building small mt-1"><a href="#">${__("Building not in the list? Add it")}</a></div>`);
	$link.find("a").on("click", (e) => {
		e.preventDefault();
		ask_new_building(frm);
	});
	field.$wrapper.append($link);
}

function ask_new_building(frm) {
	const d = new frappe.ui.Dialog({
		title: __("Add a new Society / Building"),
		fields: [
			{ fieldtype: "Data", fieldname: "site_name", label: __("Society / Building name"), reqd: 1 },
			{ fieldtype: "Link", fieldname: "node", options: "GIS Node", label: __("Node"), reqd: 1,
				default: frm.doc.node_id, description: __("The building is added on this node.") },
		],
		primary_action_label: __("Add and use"),
		primary_action: async (v) => {
			const site = await frappe.xcall("emp_tracking.emp_tracking.doctype.site.site.create_from_complaint",
				{ site_name: v.site_name, node: v.node, complaint: frm.is_new() ? null : frm.doc.name });
			if (!frm.doc.node_id) await frm.set_value("node_id", v.node);
			await frm.set_value("site", site);
			frappe.show_alert({ message: __("Building added: {0}", [v.site_name]), indicator: "green" });
			d.hide();
			// floating "fill its details" reminder (master_reminder.js), as for a new Area
			if (window.emp_tracking && emp_tracking.master_reminder && emp_tracking.master_reminder.refresh) {
				emp_tracking.master_reminder.refresh(frm, true);
			}
		},
	});
	d.show();
}

// Date: 2026-12-12
// "Wanwadi" is not an Area: a dialog with the close existing spellings and "Create new Area".
function ask_locality(frm, name, suggestions, node) {
	const esc = frappe.utils.escape_html;
	const d = new frappe.ui.Dialog({
		title: __("Area \"{0}\" not found", [name]),
		fields: [
			{ fieldtype: "HTML", fieldname: "info" },
			// 2026-12-19: every Area is a locality now (no "team area" filter)
			{ fieldtype: "Link", fieldname: "other", options: "Area", label: __("Or pick another Area") },
		],
		primary_action_label: __("Create new Area \"{0}\"", [name]),
		primary_action: async () => {
			const other = d.get_value("other");
			if (other) {
				await frm.set_value("area", other);
				d.hide();
				return;
			}

			const created = await frappe.xcall("emp_tracking.emp_tracking.doctype.area.area.create_locality",
				{ name, node: node || frm.doc.node_id || null });
			await frm.set_value("area", created);
			frappe.show_alert({ message: __("New Area created: {0}", [created]), indicator: "green" });
			d.hide();
			// 2026-12-14: floating "fill its details" reminder for the new Area (master_reminder.js)
			if (emp_tracking.master_reminder && emp_tracking.master_reminder.refresh) {
				emp_tracking.master_reminder.refresh(frm, true);
			}
		},
		secondary_action_label: __("Skip"),
		secondary_action: () => d.hide(),
	});
	const buttons = suggestions.map((s) =>
		`<button class="btn btn-default btn-sm" style="margin:0 6px 6px 0" data-area="${esc(s)}">${esc(s)}</button>`).join("");
	d.fields_dict.info.$wrapper.html(suggestions.length
		? `<p>${__("The message names \"{0}\". Is it a spelling of one of these Areas?", [esc(name)])}</p><div>${buttons}</div>`
		: `<p>${__("The message names \"{0}\", which is not in the Area list and has no close spelling.", [esc(name)])}</p>`);
	d.fields_dict.info.$wrapper.find("[data-area]").on("click", async (e) => {
		await frm.set_value("area", $(e.currentTarget).data("area"));
		d.hide();
	});
	d.show();
}

// Date: 2026-11-27
// The message names a building on the node: pick that node's Site (Society / Building) by name.
// The LINKID is picked by pick_link_by_node(), which uses the same hint (frm.__society_hint).
async function match_building(frm, node, hint) {
	if (frm.doc.site) return;
	const sites = await frappe.db.get_list("Site", { filters: { node }, fields: ["name", "site_name"], limit: 1000 });
	const best = best_building_match(hint, sites, "site_name");
	if (best) {
		await frm.set_value("site", best.name);
		frappe.show_alert({ message: __("Building matched: {0}", [best.site_name]), indicator: "green" });
	} else {
		frappe.show_alert({ message: __("Building \"{0}\" from the message is not a Site of node {1}. Please pick it.", [hint, node]), indicator: "orange" });
	}
}

// Date: 2026-11-27
// Best record for a building name from a message, or null when none (or two) match clearly.
// Words are compared without case, punctuation or filler words; a record must have at least 3 of
// every 4 of its words in the message, and the message's building part (before the first comma,
// e.g. "DAD COMPLEX DEFENCE ACCOUNT DEPARTMENT" of "..., BIBWEWADI") half of its words in the record.
function best_building_match(hint, records, field) {
	const FILLER = new Set(["SOCIETY", "SOC", "CHS", "CHSL", "APARTMENT", "APARTMENTS", "APPT", "APT", "BUILDING",
		"BLDG", "CO", "OP", "HSG", "LTD", "PVT", "THE", "AND", "OF", "NEW"]);
	const words = (s) => (s || "").toUpperCase().replace(/[^A-Z0-9]+/g, " ").split(" ").filter((w) => w && !FILLER.has(w));
	const all = new Set(words(hint));
	const head = words(hint.split(",")[0]);
	let best = null, best_score = 0, tie = false;
	for (const r of records) {
		const w = words(r[field]);
		if (!w.length || !head.length) continue;
		const in_msg = w.filter((x) => all.has(x)).length / w.length;
		const in_rec = head.filter((x) => w.includes(x)).length / head.length;
		if (in_msg < 0.75 || in_rec < 0.5) continue;
		const score = in_msg + in_rec;
		if (score > best_score) {
			best = r; best_score = score; tie = false;
		} else if (score === best_score && r[field] !== best[field]) {
			tie = true;
		}
	}
	return tie ? null : best;
}

// Date: 2026-09-30
// Looks for a Network Link matching the link name/number from the message; sets it if exactly one matches.
async function suggest_link(frm, hint) {
	const like = `%${hint}%`;
	const links = await frappe.db.get_list("Network Link", {
		or_filters: [
			["name", "like", like],
			["operator_link_id", "like", like],
			["section", "like", like],
			["society_building", "like", like],
			["node_id", "like", like],
			["gis_node_id", "like", like],
			["node_a", "like", like],
			["node_b", "like", like],
			["location", "like", like],
		],
		fields: ["name"],
		limit: 5,
	});
	if (links.length === 1) {
		frm.set_value("linkid", links[0].name);
		frappe.show_alert({ message: __("LINKID {0} matched from the message", [links[0].name]), indicator: "green" });
	} else if (links.length > 1) {
		frappe.show_alert({ message: __("Several links match \"{0}\". Please pick the LINKID.", [hint]), indicator: "orange" });
	}
}

// Date: 2026-12-15
// The society line as WhatsApp copies it can end with the city and the message's own time glued on:
// "LOVENEST APARTMENT MOSHI Pune110:39 AM" -> "LOVENEST APARTMENT MOSHI". Without this the last word
// (the locality, here MOSHI) is "AM" / "PUNE" and the building match gets extra words.
function clean_society_line(l) {
	return l
		.replace(/\s*\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm)?\s*$/i, "")   // WhatsApp time "10:39 AM"
		// the city is not the locality; digits glued to it ("Pune1") go too, while a building's own
		// number ("GOLDEN TOWER 2", "WING B2") is kept
		.replace(/[\s,]+(?:pune|pcmc|pimpri[\s-]*chinchwad)\d*\s*$/i, "")
		.replace(/[\s,]+$/, "")
		.trim() || l;
}

// Date: 2026-09-30
// Parses operator WhatsApp/Telegram messages. Kept as a pure function so it can be tested on its own.
window.emp_tracking = window.emp_tracking || {};
emp_tracking.parse_complaint_message = function (text, operator) {
	const out = {};
	const one_line = text.replace(/\s+/g, " ");
	const pad = (n) => String(n).padStart(2, "0");

	// Vodafone HPSM ticket: "HPSM Ticket ID : 40983629" style lines. Text read from a photo
	// (OCR) often turns ":" into "©", "%" or "*", so any of those count as the separator.
	const SEP = "\\s*(?:[:©%*;\"|]|\\.(?=\\s))?\\s*";
	const clean = (s) => (s || "").replace(/^[\s:©%*;"|.,'-]+|[\s|!:;.,'-]+$/g, "");
	const vi_value = (label) => {
		const m = text.match(new RegExp(label + SEP + "([^\\n]+(?:\\n(?!\\s*[A-Za-z][A-Za-z ]{2,30}" + SEP + ")[^\\n]+)*)", "i"));
		return m ? clean(m[1].replace(/\s+/g, "")) : null;
	};
	const line = (label) => {
		const m = text.match(new RegExp(label + SEP + "([^\\n]+)", "i"));
		return m ? clean(m[1]) : null;
	};
	// OCR can drop the decimal point: 1856527 -> 18.56527 (Indian lat/long have 2 whole digits)
	const coord = (s) => {
		const digits = ((s || "").match(/\d[\d.]*/) || [""])[0];
		if (!digits) return NaN;
		return digits.includes(".") ? parseFloat(digits) : parseFloat(digits.slice(0, 2) + "." + digits.slice(2));
	};
	const iso = (s) => {
		const m = (s || "").match(/(\d{4})-(\d{2})-(\d{2})T?\s*(\d{2})[:.](\d{2})(?:[:.](\d{2}))?/);
		return m ? `${m[1]}-${m[2]}-${m[3]} ${m[4]}:${m[5]}:${m[6] || "00"}` : null;
	};
	if (operator === "Vodafone" || /HPSM\s*Ticket\s*ID/i.test(text)) {
		out.operator = "Vodafone";
		const id = (vi_value("HPSM\\s*Ticket\\s*ID") || "").match(/\d{6,}/);
		if (id) out.incident_number = id[0];
		const pr = (line("Task\\s*Priority") || "").match(/P\s*([1-4])/i);
		if (pr) out.priority = { 1: "Critical", 2: "High", 3: "Medium", 4: "Low" }[pr[1]];
		const site = (vi_value("Site\\s*Name") || "").replace(/_TO(\d)/g, "_T0$1");
		if (/^[A-Z]{2}_[A-Z]/.test(site)) out.link_hint = out.operator_site_name = site;
		// Alarm time is the first date-time on the ticket (its label often splits over two lines)
		const alarm = iso(vi_value("Alarm\\s*Occ?urr?e?d?\\s*Time")) || iso(text) || iso(vi_value("Open\\s*Date"));
		if (alarm) out.down_time = alarm;
		const due = iso(vi_value("Due\\s*Date"));
		if (due) out.operator_due_date = due;
		const task = line("Task\\s*Type");
		if (task) out.fault_reported = task;
		const district = line("District");
		if (district) out.operator_district = district;
		const lat = coord(line("Latitude")), lng = coord(line("Longitude"));
		if (lat > 5 && lat < 40) out.operator_latitude = lat;
		if (lng > 65 && lng < 100) out.operator_longitude = lng;
		if (/FTTH|PON/i.test(one_line)) out.complaint_type = "FTTH";
		return out;
	}
	if (operator === "Railtel") out.operator = "Railtel";

	// Airtel: INC000254439929, optionally "-High"
	const inc = one_line.match(/\bINC\d{6,}\b/i);
	if (inc) {
		out.incident_number = inc[0].toUpperCase();
		out.operator = "Airtel";
		const pr = one_line.match(/\bINC\d{6,}\s*-\s*(Critical|High|Medium|Low)\b/i);
		if (pr) out.priority = pr[1][0].toUpperCase() + pr[1].slice(1).toLowerCase();
	} else if (/\brail\s*tel\b/i.test(one_line)) {
		out.operator = "Railtel";
	}

	// "Section - Chakan hill to chakan chowk" => Backbone
	const sec = text.match(/Section\s*[-:–]\s*(.+)/i);
	if (sec) {
		// stop at the next label when the message arrives on one line
		out.section = sec[1].split(/\s+(?:Down\s*(?:Time|Since)|Ageing|Aging|INC\d)/i)[0].trim();
		out.complaint_type = "Backbone";
		out.link_hint = out.link_as_reported = out.section;
	} else if (/\b(PON|FTTH)\b/i.test(one_line)) {
		out.complaint_type = "FTTH";
	}

	// Airtel FTTH, one value per line after the INC number. The 3-character node ID is used, and
	// (2026-11-27) the society line as society_hint; PON ports are not kept:
	//   S1B / 2 (customers down) / 9/9/2026 4:22:39 PM (down time)          -> node S1B
	//   PON TT / 17 / MPJ-H1/5/3 / PLANET MILLENNIUM ... / [down time]      -> node MPJ
	//   PON TT / 24W-G1/1/15 / VRUNDAVAN SANKUL,SHIVANE / 16 / [down time]   -> node 24W
	// 2026-10-08: after "PON TT" the port, society and customer count can come in any order.
	if (inc && !sec) {
		const lines = text.split(/\n/).map((l) => l.trim().replace(/,$/, "").trim()).filter(Boolean);
		const i = lines.findIndex((l) => /^INC\d{6,}\b/i.test(l));
		if (i >= 0) {
			let rest = lines.slice(i + 1);
			const is_pon_tt = /^PON\s*TT$/i.test(rest[0] || "");
			if (is_pon_tt) rest = rest.slice(1);
			let node = null;
			if (!is_pon_tt && /^[A-Z0-9]{3}$/i.test(rest[0] || "") && !/^\d+$/.test(rest[0])) node = rest.shift();   // S1B
			let customers = null;
			let society = null;
			for (const l of rest) {
				if (/^\d{1,2}:\d{2}\s*(?:am|pm)?$/i.test(l)) continue;   // WhatsApp's own "5:17 PM"
				const t = parse_date_time(l);
				if (t) {
					// 2026-11-27: the first date is the down time; reading goes on, because the date can
					// come before the port and society ("date / 1 / GGG-L1/1/11 / DAD COMPLEX ...")
					if (!out.down_time) out.down_time = t;
					continue;
				}
				if (customers === null && /^\d{1,5}$/.test(l)) {
					customers = parseInt(l, 10);
					continue;
				}
				const port = l.match(/^([A-Z0-9]{3})-[A-Z0-9]{1,4}(?:\/\d{1,3}){1,3}$/i);   // MPJ-H1/5/3 -> MPJ
				if (port) {
					if (!node) node = port[1];
					continue;
				}
				// 2026-11-27: a customer account such as "02036688293_wifi" (one word with a long
				// number) is not the society
				if (!/\s/.test(l) && /\d{5,}/.test(l)) continue;
				// 2026-11-27: the first line with words is the society, e.g. "VRUNDAVAN SANKUL,SHIVANE"
				if (!society && /[A-Z]{3,}/i.test(l)) society = clean_society_line(l);
			}
			if (is_pon_tt || node || customers !== null) {
				out.complaint_type = "FTTH";
				if (customers !== null) out.customers_affected = customers;
				if (node) out.node_id = node.toUpperCase();
				if (society) out.society_hint = society;
			}
		}
	}

	// Railtel style "SBI Zonal to SBI East street 3861 link down"
	if (!out.link_hint) {
		const ld = one_line.match(/(?:^|[.\n]|\s)([A-Za-z0-9][^.\n]{2,80}?)\s+link\s+down/i);
		if (ld) {
			// drop WhatsApp mentions like "@Evision NOC @EVISION NOC 2"
			out.link_as_reported = ld[1]
				.replace(/@\S+(?:\s+NOC(?:\s+\d)?\b)?/gi, " ")
				.replace(/^\s*NOC(?:\s+\d)?\s+/i, "")
				.replace(/\s+/g, " ")
				.trim();
			const num = ld[1].match(/\b(\d{3,})\b/);
			out.link_hint = num ? num[1] : ld[1].trim();
		}
	}

	// "Down Time :09/09/2026 03:09 pm"
	const dt = one_line.match(/Down\s*(?:Time|Since)\s*[:\-]?\s*(\d{1,2}[\/.\-]\d{1,2}[\/.\-]\d{4}\s*\d{1,2}:\d{2}(?::\d{2})?\s*(?:am|pm)?)/i);
	if (dt && !out.down_time) out.down_time = parse_date_time(dt[1]);
	return out;
};

// "09/09/2026 03:09 pm" or "9/9/2026 4:22:39 PM" -> "2026-09-09 16:22:39".
// Day first (Indian format) unless that is impossible, e.g. 9/13/2026 is read as 13 Sep.
function parse_date_time(s) {
	const m = s.match(/(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{4})\s*(\d{1,2}):(\d{2})(?::(\d{2}))?\s*(am|pm)?/i);
	if (!m) return null;
	let [, a, b, y, hh, mm, ss, ap] = m;
	let [day, month] = [parseInt(a, 10), parseInt(b, 10)];
	if (month > 12 && day <= 12) [day, month] = [month, day];
	let h = parseInt(hh, 10);
	if (ap) {
		ap = ap.toLowerCase();
		if (ap === "pm" && h < 12) h += 12;
		if (ap === "am" && h === 12) h = 0;
	}
	const pad = (n) => String(n).padStart(2, "0");
	return `${y}-${pad(month)}-${pad(day)} ${pad(h)}:${mm}:${ss || "00"}`;
}

// ---- 2026-12-16: NOC executives' edit lock -------------------------------------------------------

const EDIT_REQUEST_API = "emp_tracking.emp_tracking.doctype.complaint_edit_request.complaint_edit_request.";
// Empty closure fields an executive may still fill on a locked complaint (server: FILL_WHEN_EMPTY)
const FILL_WHEN_EMPTY = ["rfo", "rfo_type", "closure_remarks", "evision_closed_on", "company_closed_on"];

// Date: 2026-12-16
// Locked for this NOC executive (restored, or created before today) and no approval: every field
// read only except empty closure fields; headline + "Request Edit". The approver gets "Edit Requests".
// The fields' own read_only is remembered and put back once the lock is gone (approval, reload).
function setup_edit_lock(frm) {
	const info = (frm.doc.__onload || {}).edit_lock || {};
	const locked = !frm.is_new() && info.executive && info.locked && !info.approved_till;

	frm.__lock_saved = frm.__lock_saved || {};
	Object.keys(frm.__lock_saved).forEach((f) => {
		if (!locked) frm.set_df_property(f, "read_only", frm.__lock_saved[f]);
	});
	if (!locked) frm.__lock_saved = {};

	if (locked) {
		(frm.meta.fields || []).forEach((df) => {
			if (frappe.model.no_value_type.includes(df.fieldtype) && !frappe.model.table_fields.includes(df.fieldtype)) return;
			if (FILL_WHEN_EMPTY.includes(df.fieldname) && !frm.doc[df.fieldname]) return;
			if (!(df.fieldname in frm.__lock_saved)) frm.__lock_saved[df.fieldname] = df.read_only || 0;
			frm.set_df_property(df.fieldname, "read_only", 1);
		});
		const who = info.approver_name ? frappe.utils.escape_html(info.approver_name) : __("the approver");
		// 2026-12-17: the "Request Edit" button is also inside the lock banner (user: "give request
		// button here"), next to the message that mentions it; the toolbar button stays as well.
		const $banner = frm.dashboard.set_headline_alert(
			`<div class="d-flex align-items-center justify-content-between flex-wrap" style="gap: 8px">` +
			`<div class="text-muted">🔒 ${__("Locked for editing")}: ${frappe.utils.escape_html(info.locked)}. ` +
			(info.my_pending
				? __("Your edit request {0} is waiting for {1}.", [info.my_pending, who])
				: __("To change it, use Request Edit to ask {0}. Workflow actions still work.", [who])) + "</div>" +
			(info.my_pending ? "" : `<button class="btn btn-xs btn-primary ci-request-edit" style="margin-right: 20px">${__("Request Edit")}</button>`) +
			"</div>",
			"orange");
		if (!info.my_pending) {
			if ($banner) $banner.find(".ci-request-edit").on("click", () => request_edit_dialog(frm));
			frm.add_custom_button(__("Request Edit"), () => request_edit_dialog(frm));
		}
	} else if (info.executive && info.approved_till) {
		frm.dashboard.set_headline_alert(
			`<div>${__("Edit allowed by the approver until {0}.", [frappe.datetime.str_to_user(info.approved_till)])}</div>`, "green");
	}

	const pending = info.to_decide || [];
	if (info.is_approver && pending.length) {
		frm.add_custom_button(__("Edit Requests ({0})", [pending.length]), () => decide_edit_dialog(frm, pending));
		frm.dashboard.set_headline_alert(
			`<div>${__("{0} edit request(s) waiting for your decision.", [pending.length])}</div>`, "orange");
	}
}

// Date: 2026-12-16
// "Request Edit": the executive says what must change and why; the approver is notified.
function request_edit_dialog(frm) {
	const d = new frappe.ui.Dialog({
		title: __("Request Edit"),
		fields: [{ fieldname: "reason", fieldtype: "Small Text", reqd: 1, label: __("What needs to change and why") }],
		primary_action_label: __("Send Request"),
		primary_action(values) {
			frappe.call({
				method: EDIT_REQUEST_API + "request_complaint_edit",
				args: { complaint: frm.doc.name, reason: values.reason },
				freeze: true,
			}).then((r) => {
				d.hide();
				frappe.show_alert({ message: __("Edit request {0} sent", [r.message]), indicator: "green" });
				frm.reload_doc();
			});
		},
	});
	d.show();
}

// Date: 2026-12-16
// The approver's list of this complaint's pending requests, each with Approve / Reject.
function decide_edit_dialog(frm, pending) {
	const esc = frappe.utils.escape_html;
	const d = new frappe.ui.Dialog({
		title: __("Edit Requests"),
		fields: [
			{ fieldname: "list", fieldtype: "HTML" },
			{ fieldname: "remarks", fieldtype: "Small Text", label: __("Remarks (optional)") },
		],
	});
	d.fields_dict.list.$wrapper.html(pending.map((p) => `
		<div class="border rounded p-2 mb-2">
			<div><b>${esc(p.requested_by_name || "")}</b> · ${esc(frappe.datetime.str_to_user(p.creation))} · ${esc(p.name)}</div>
			<div class="text-muted small">${__("Locked")}: ${esc(p.lock_reason || "")}</div>
			<div class="my-1">${esc(p.reason || "")}</div>
			<button class="btn btn-xs btn-primary" data-req="${esc(p.name)}" data-decision="Approved">${__("Approve (till midnight)")}</button>
			<button class="btn btn-xs btn-default" data-req="${esc(p.name)}" data-decision="Rejected">${__("Reject")}</button>
		</div>`).join(""));
	d.fields_dict.list.$wrapper.on("click", "button[data-req]", (e) => {
		const b = $(e.currentTarget);
		frappe.call({
			method: EDIT_REQUEST_API + "decide_complaint_edit",
			args: { request: b.attr("data-req"), decision: b.attr("data-decision"), remarks: d.get_value("remarks") },
			freeze: true,
		}).then(() => {
			d.hide();
			frappe.show_alert({ message: __("Request {0}", [__(b.attr("data-decision"))]), indicator: "green" });
			frm.reload_doc();
		});
	});
	d.show();
}

// ---- 2026-12-16: History tab ----------------------------------------------------------------------

// Date: 2026-12-16
// Who did what and when, grouped by day, so "pending today, solved tomorrow by X" can be read off.
function render_history(frm) {
	const field = frm.fields_dict.history_html;
	if (!field || frm.is_new()) return;
	const esc = frappe.utils.escape_html;
	field.$wrapper.html(`<div class="text-muted">${__("Loading history...")}</div>`);
	// 2026-12-28: with who worked on it and the earlier complaints on the same link (get_complaint_background)
	const name = frm.doc.name;
	Promise.all([
		frappe.call({ method: EDIT_REQUEST_API + "get_complaint_history", args: { complaint: name } }),
		frappe.call({ method: EDIT_REQUEST_API + "get_complaint_background", args: { complaint: name } }).catch(() => ({})),
	]).then(([r, b]) => {
		if (frm.doc.name !== name) return;   // another complaint opened meanwhile
		const top = background_html(frm, (b && b.message) || {});
		const events = r.message || [];
		if (!events.length) {
			field.$wrapper.html(`${top}<div class="text-muted">${__("No history yet.")}</div>`);
			return;
		}
		let day = null;
		const html = events.map((ev) => {
			const d = ev.on.slice(0, 10);
			const head = d !== day ? `<h5 class="mt-3 mb-2">${esc(frappe.datetime.str_to_user(d))}</h5>` : "";
			day = d;
			const time = esc(frappe.datetime.str_to_user(ev.on).split(" ").slice(1).join(" "));
			let what = "";
			if (ev.kind === "created") what = `<b>${__("Registered")}</b>`;
			else if (ev.kind === "stage") what = `<b>${esc(__(ev.stage_from || ""))} → ${esc(__(ev.stage_to || ""))}</b>`;
			else if (ev.kind === "request") what = esc(ev.note || "");
			else what = __("Edited");
			const changes = (ev.changes || []).map((c) =>
				`<li><span class="text-muted">${esc(c[0])}:</span> ${esc(c[1] || "")}${c[1] ? " → " : ""}${esc(c[2] || "")}</li>`).join("");
			return `${head}<div class="d-flex mb-2" style="gap:12px">
				<div class="text-muted" style="min-width:70px">${time}</div>
				<div><div>${what} <span class="text-muted">· ${esc(ev.user_name || ev.user || "")}</span></div>
				${changes ? `<ul class="small mb-0 pl-3">${changes}</ul>` : ""}</div></div>`;
		}).join("");
		field.$wrapper.html(`${top}<h4 class="mt-4 mb-1">${__("Timeline")}</h4><div class="complaint-history">${html}</div>`);
	});
}

// Date: 2026-12-28
// History tab, top part (user: "history means who worked on it, and if that complaint came before, its
// information"): who worked on this complaint, then the earlier complaints on the same LINKID / Society /
// node with their team, people, RFO and closing. A headline on the form says how many there were.
function background_html(frm, data) {
	const esc = frappe.utils.escape_html;
	const when = (s) => (s ? esc(frappe.datetime.str_to_user(s)) : "");
	const pairs = (rows) => (rows || []).map((p) => `<span class="mr-3"><span class="text-muted">${esc(p[0])}:</span> ${esc(p[1])}</span>`).join("");
	let html = "";
	if ((data.worked || []).length) {
		html += `<h4 class="mb-2">${__("Who worked on it")}</h4><div class="mb-3">${pairs(data.worked)}</div>`;
	}
	const earlier = data.earlier || [];
	if (data.match) {
		const title = __("Earlier complaints on {0} {1}", [esc(data.match[0]), esc(data.match[1])]);
		html += `<h4 class="mt-3 mb-2">${title} (${earlier.length}${earlier.length === 20 ? "+" : ""})</h4>`;
		html += earlier.length
			? earlier.map((c) => `<div class="border rounded p-2 mb-2">
				<div><a href="${frappe.utils.get_form_link("Complaint Information", c.name)}"><b>${esc(c.name)}</b></a>
					<span class="text-muted">· ${when(c.on)}</span> · ${esc(__(c.stage || ""))}
					${c.incident ? `<span class="text-muted">· ${esc(c.incident)}</span>` : ""}</div>
				<div class="small">${pairs([[__("Team"), c.team], [__("Area Manager"), c.manager], ...c.people,
					[__("RFO"), [c.rfo, c.rfo_type].filter(Boolean).join(" / ")], [__("Closed On"), c.closed_on ? frappe.datetime.str_to_user(c.closed_on) : ""]].filter((p) => p[1]))}</div>
				${c.remarks ? `<div class="small text-muted">${esc(c.remarks)}</div>` : ""}</div>`).join("")
			: `<div class="text-muted mb-2">${__("None: this is the first complaint here.")}</div>`;
	}
	if (earlier.length && frm.dashboard) {
		frm.dashboard.set_headline(__("{0} earlier complaint(s) on this {1}: see the History tab.", [earlier.length, esc(data.match[0])]), "orange");
	}
	return html;
}

// ---- 2026-12-16: "Next" button on every tab -------------------------------------------------------

// Date: 2026-12-16
// A "Next" button at the bottom of each tab opens the next visible tab (user's request). Uses
// frm.layout.tabs, Tab.wrapper / is_hidden() / set_active() (checked on Frappe 16.54); guarded so a
// change there only removes the button and never breaks the form.
function add_next_tab_buttons(frm) {
	const tabs = (frm.layout && frm.layout.tabs) || [];
	if (tabs.length < 2) return;
	const next_of = (tab) => {
		const i = tabs.indexOf(tab);
		return tabs.slice(i + 1).find((t) => !(t.is_hidden && t.is_hidden()) && !t.hidden);
	};
	tabs.forEach((tab) => {
		if (!tab.wrapper || !tab.set_active) return;
		tab.wrapper.find(".complaint-next-tab").remove();
		const nxt = next_of(tab);
		if (!nxt) return;
		const bar = $(`<div class="complaint-next-tab text-right mt-3 mb-2">
			<button class="btn btn-sm btn-default">${__("Next")}: ${frappe.utils.escape_html(__(nxt.label || ""))} →</button></div>`);
		bar.find("button").on("click", () => {
			const target = next_of(tab); // tabs can show / hide as the complaint moves on
			if (!target) return;
			target.set_active();
			const top = frm.layout.wrapper && frm.layout.wrapper.offset ? (frm.layout.wrapper.offset() || {}).top : 0;
			$("html, body").animate({ scrollTop: Math.max((top || 0) - 120, 0) }, 200);
		});
		tab.wrapper.append(bar);
	});
}

// Date: 2026-12-30
// "Use this vendor in master data too?" After a save with a changed Mapped Vendor, if the LINKID's Network Link has
// another or no vendor, ask; Yes writes it there (emp_tracking.vendor_master). The other save questions come first.
async function ask_vendor_master(frm) {
	const r = await frappe.xcall("emp_tracking.vendor_master.vendor_master_check",
		{ doctype: frm.doctype, name: frm.doc.name });
	// 2026-12-30 (later): no LINKID / Network Link: say so instead of staying silent
	if (r && r.no_master) {
		frappe.show_alert({ message: __("Mapped Vendor: no LINKID (Network Link) on this complaint, so nothing to update in the master."),
			indicator: "orange" }, 7);
		return;
	}
	if (!r || !r.master) return;
	const esc = frappe.utils.escape_html;
	frappe.confirm(
		__("Use vendor {0} for link {1} in {2} too? It has {3} there now.", [
			`<b>${esc(r.vendor)}</b>`, esc(r.master_name), __(r.master),
			r.current ? `<b>${esc(r.current)}</b>` : __("no vendor")]),
		async () => {
			await frappe.xcall("emp_tracking.vendor_master.vendor_master_apply",
				{ doctype: frm.doctype, name: frm.doc.name }, "POST");
			frappe.show_alert({ message: __("Vendor saved in {0} {1}", [__(r.master), r.master_name]), indicator: "green" });
		}
	);
}

frappe.ui.form.on("Complaint Information", {
	// 2026-12-30: the Mapped Vendor changed: ask about the Network Link once the complaint is saved
	mapped_vendor(frm) {
		frm.__ask_vendor_master = true;
	},
	after_save(frm) {
		if (!frm.__ask_vendor_master) return;
		frm.__ask_vendor_master = false;
		setTimeout(() => ask_vendor_master(frm), 800);
	},
});
