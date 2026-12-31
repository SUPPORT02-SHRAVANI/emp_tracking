

// Copyright (c) 2026, Softworld and contributors
// For license information, please see license.txt
//
// FTTH Work Order form: lookups, map links and the Route Map distance label.
//
// Change log
//   2026-10-29  Route Map shows the route length in metres on the line and under the map.
//   2026-10-29  Save button named after the next owner, as on New Project ("Send to Area Manager",
//               "Send to Project Head", "Send to Fiber Team", "Mark RFS Done", "Close Project").
//   2026-12-02  Extract & Fill also takes the vendor / IBD Team from "Hi <vendor> team,", the Area
//               and CORE (Fiber Type) from the MWO message.
//   2026-12-02  Company Engineer (No) and Area Manager (No) editable; refilled from a changed GIS.
//   2026-12-02  B End Lat, Long filled from the master when the B End is set (ODF words ignored).
//   2026-12-02  Picking an End / B End KMZ Pin fills that end's Lat, Long from the pin.
//   2026-12-02  Distance Issue split from B End Issue; either needs the B End approval (get_next_stage).
//   2026-12-02  Route Map: planned route (B end -> A end line) dashed orange with its own label.
//   2026-12-02  Route Map zooms to 22 (ftth.deep_zoom).
//   2026-12-02  Handover (HO) Date is the RFS date too (RFS Date field hidden); get_next_stage uses it.
//   2026-12-02  Extract & Fill runs once per click (messages were shown twice) and offers to
//               create a vendor missing from the IBD Team master.
//   2026-12-04  A / B End Permission Yes / No: a surveyed work order without A End "Yes" stays at Survey
//               (get_next_stage, red notice). B End Location: filled from Nearest ODF / JC, dropdown of
//               RFS buildings / earlier B ends (typing a new one still works). Route Map: the road
//               route (OpenRouteService) drawn solid blue with its length (ROAD_LINE).
//   2026-12-04  Splicing teams: as many Splicer + Assistant Splicer (was "Rider") teams as FTTH Settings
//               says (show_splicing_teams, 1-4). New work orders need the Route Video (Fiber Team) to
//               finish Fiber Work and both splicing photos to finish Splicing (get_next_stage, notice).
//   2026-12-10  Save first, then send: the primary button is always "Save" (stores the data only); a
//               separate "Send to ..." / "Mark RFS Done" / "Close Work Order" button on the saved form
//               moves the work order on and tells the next person (send_label, send_work_order).
//   2026-12-10  After a new work order's first save the form asks "Send this work order by mail?"
//               (mail_dialog): addresses suggested from FTTH Settings, more can be added. "Mail Work
//               Order" button opens it any time.
//   2026-12-10  A End Permission "No" stops the work order for good: stays at Survey (get_next_stage),
//               no Send button (send_label), red notice even without a survey distance (refresh).
//   2026-12-10  "Draw Route on Map" (KMZ section): map with A / B end pinned, click to add checkpoints,
//               saved as the work order's KMZ Route (draw_route_dialog).
//   2026-12-10  Drawing map: Index top right with the KMZ points nearby by pin type (tree, encloser,
//               pole ...; hide / show per type); clicking a point puts a checkpoint on it.
//   2026-12-10  A checkpoint put on a KMZ point stays linked to it (cp(...).kmz, sent as "links"): drawn
//               in that type's colour with its name, saved with the route, listed in Route Via; dragged
//               away it becomes a plain checkpoint; the same point cannot be added twice.
//   2026-12-10  "Approve KMZ" button (Project Head, from Final Details on): approval date = Work Completed Date.
//   2026-12-14  "Check Feeder Partner" asks "Replace it with RKBG Group?": Replace rewrites the Feeder
//               Partner line of the pasted WO Message, Keep leaves it (ask_replace_feeder_partner).
//   2026-12-14  Section Name shown before saving (user: "before saving show data in section name"):
//               filled as End Location / B End change and shown on opening when empty
//               (fill_section_name, show_section_name; same rule as the server's section_name_of).
//   2026-12-14  A End Permission "No" locks every field after it (lock_stopped_entry, stopped_fields).
//   2026-12-14  Draw Route: clicking a checkpoint opens a menu: "Insert as ODF" / "Insert as Encloser / JC"
//               saves it as a new KMZ Point and links it (checkpoint_menu, insert_kmz_point), or Remove.
//   2026-12-15  "Edit KMZ route" button on the Route Map itself (Location & Survey tab), opening the same
//               route drawing map, so the route need not be edited from the Distance & RFS tab
//               (ftth.route_edit_button; user: "here only give option to edit kmz instead of in another tab").
//   2026-12-15  "Draw Route on Map" button (draw_kmz_route) removed from the KMZ section, Distance & RFS tab
//               (user: "remove the draw route button from the other tab"); lock_stopped_entry now
//               shows / hides the Route Map button instead.
//   2026-12-15  Send button drops btn-default, so its white label no longer vanishes on hover.
//   2026-12-17  After Save, a popup offers the same "Send to ..." step at once (ask_send_after_save;
//               user: "at least give a popup: send to this person"); "Later" keeps the button.
//   2026-12-19  Extract & Fill also fills Customer Person Name / Customer Contact No from the MWO's
//               "Site Contact Person" / "Site Contact No" lines (MESSAGE_FIELD_MAP).
//   2026-12-19  Issue At / Issue Reason: the reason drop-down lists only the Issue At's reasons
//               (ISSUE_REASONS, set_issue_reason_options); both stay open on a stopped work order.
//   2026-12-19  "IBD Team / Vendor" is shown as "Vendor" (user: "it should be vendor only"); the
//               field (ibd_team) and its IBD Team master are unchanged.
//   2026-12-19  The IBD Team master is renamed "OH Vendor" (user: "rename IBD Team master to Vendor
//               too"): vendor lookup and "create it now?" use OH Vendor.
//   2026-12-19  Billing tab hidden from Project Head (user: "dont show billing data and tab to project
//               head"), also when they hold another role that could read it (hide_billing_tab). The
//               data itself is kept from them by permission levels 5 / 6 (ftth_stages.LEVEL_READ_DENIED).
//   2026-12-19  Extract & Fill fills Connect From (Primary / Secondary) from the MWO's "Connect From
//               Primary:- Y" / "Connect From Secondary:- Y" lines (get_connect_from); Cores Required is
//               worked out on save (logic.cores_required).
//   2026-12-19  Send confirms in a box who it was sent to and the stage it is at now (send_work_order;
//               user: "after clicking on send to area manager it should give acknowledgement").
//   2026-12-19  Billing tab shown to Accounts only (Accounts User / Accounts Manager / System Manager;
//               hide_billing_tab, BILLING_ROLES); fields closed to everyone else on the server too.
//   2026-12-19  B End Issue (tick = Yes) and New B End (shown only when ticked) moved into the "B end"
//               section (user: "here only give B end issue yes or no, if yes then new b end"); the
//               "Mail approval (Planning)" section is hidden from Area Managers (hide_mail_approval).
//   2026-12-19  History tab (user: "make history tab for overhead work order too"): stage moves and
//               every change (Vendor, Fiber Team, Splicers assigned / reassigned ...) with who and when
//               (render_wo_history, server ftth/wo_history.py).
//   2026-12-19  "AT & HOTO by Project Head" stage is now "AT & HOTO by Accounts" (user: "send AT & HOTO
//               stage to accounts"): STAGE_OWNERS, KMZ_APPROVAL_STAGES and get_next_stage follow logic.py.
//   2026-12-19  Splicer 1-4 list only Employees with Designation Splicer, Assistant Splicer 1-4 only
//               "Assistant to the Splicer" (field_staff_sync.splicer_query; user: "it should take employee
//               only whose designation is splicer").
//   2026-12-19  No "Send to Area Manager" (button or popup) for the Area Manager themselves: an unsent work
//               order at their own stage is not offered to the person it would notify (send_label,
//               is_stage_owner; user: "i logged in as area manager still it is asking should i send to
//               area manager?").
//   2026-12-19  First Save of a new work order asks "Send to Area Manager?" too, then the mail question
//               (user: "why no confirmation after sending to area manager from project head?": the
//               first save asked only about the mail, so the work order stayed unsent and no "Sent"
//               confirmation came). ask_send_after_save(frm, on_done); send_work_order returns its message.
//   2026-12-19  Orange notice at Survey while Survey Distance is empty: the Survey is not finished, so no
//               "Send to Fiber Team" even with a Fiber Team chosen (survey_distance_notice; user: "why no
//               button to send to fiber team?").
//   2026-12-19  Fiber Team locked until the Survey Distance is filled (lock_fiber_team, from
//               lock_stopped_entry and the survey_distance trigger; user: "make survey distance required
//               before choosing fiber team"). Server check: validate_fiber_team_after_survey.
//   2026-12-19  "Splicing Snaps A & B" read-only on new work orders (proof_files_required), in
//               lock_stopped_entry; older / imported ones keep the hand tick.
//   2026-12-19  The next stage's own people see "Move to <step>" instead of "Send to <themselves>" (e.g.
//               the Fiber Team on a work order the Area Manager did not send; send_label); the message
//               says "Moved" when nobody else is told (user: "im logged in as fiber team why it is asking
//               like this?").
//   2026-12-21  No "Send to ...?" popup after Save (user: "it should not ask for it but when clicked on send
//               to area manager then ask confirmation"): ask_send_after_save removed; the "Send to ..." /
//               "Move to ..." button opens a confirmation first (confirm_send). The mail question after a
//               first save stays.
//   2026-12-21  Later stages' tabs / sections hidden until the work order gets there (user: "next tabs should
//               not be visible if it is not needed or needed in next stage"): show_stage_tabs / STAGE_BLOCKS.
//               Fiber & Splicing from Fiber Team Assignment (photos & video from Fiber Work, splicing teams
//               from Splicer Assignment, splicing photos from Splicing), Distance & RFS from Final Details,
//               Billing from AT & HOTO. A block that already has data always shows.
//   2026-12-21  Route Video upload at Fiber Work saves the work order at once; the server sends it back to the
//               Area Manager (user: "once they will upload the video, send it back to area manager").
//   2026-12-21  Fiber Team photos & Route Video shown as soon as a Fiber Team is chosen (BLOCK_ALSO_WHEN), and
//               the upload saves / sends at Fiber Team Assignment too (user, as Fiber Team on FTTH-41492, still
//               unsent at Fiber Team Assignment: "why not able to upload video?").
//   2026-12-22  "Download KMZ" (user: "give option to download kmz"): a form button and a button on the Route Map
//               (beside "Edit KMZ route") download the Route Map as a .kmz (ftth.download_kmz, server
//               download_kmz). Shown on saved work orders that have a Route Map.
//   2026-12-22  "Issue Type" is labelled "Work Status / Issue" (user: "if cleared site why site issue"); with Site
//               Status "Clear Site" its drop-down offers only Completed / WIP / Yet to Start / Cancelled
//               (set_issue_type_options, PROGRESS_ISSUE_TYPES). Stored values are unchanged.
//   2026-12-23  Later steps' tabs / sections hidden per person (user: "the next stage tab or the information
//               should not be visible to a particular person"; chose "per person"): Area Manager sees up to
//               Splicing, Fiber Team up to Fiber Work, Splicing Team up to Splicing, even when a later block
//               holds data (view_limit / ROLE_LAST_STAGE). Office roles see as before.
//   2026-12-23  Area Manager may upload the splicing photos (user: "for area manager give option to upload
//               splicers photos"): write on level 4 (ftth_stages.LEVEL_WRITERS), Splicing section in view.
//   2026-12-23  Project Head strictly by stage (user: "even to project head dont show stagewise tab"): a later
//               tab / section shows only once the work order reaches it, even if it holds data
//               (strict_stage); Project Head no longer in FULL_VIEW_ROLES.
//   2026-12-23  ...and only the current stage's tab (user chose "only current stage's tab" after seeing Fiber &
//               Splicing and Distance & RFS as Project Head): earlier stages' blocks hide too (BLOCK_UNTIL).
//   2026-12-23  Same for the Area Manager (user: "same for area manager show only current stage tab"), in
//               strict_stage; still never past Splicing (ROLE_LAST_STAGE).
//   2026-12-23  Fix: whole tabs (Fiber & Splicing, Distance & RFS, Billing) were never hidden, only the sections
//               inside them: Frappe 16 does not put tabs in frm.fields_dict, so set_df_property skipped them
//               (user, as Project Head: "still seeing all tabs"). set_block_hidden / layout_tab hide the Tab
//               object itself; hide_billing_tab uses it too.
//   2026-12-23  Light colour per section inside each tab (user: "can you add light colors to subtabs"):
//               tint_sections / WO_TINT_CSS, this form only.
//   2026-12-23  Fiber Team also sees only the current stage's tab (user: "same for fiber team show only current
//               stage tab"), strict_stage; keeps its photos at Fiber Team Assignment once its team is chosen.
//               A block's window also ends at the role's own last step (Fiber & Splicing: Fiber Team up to Fiber Work).
//   2026-12-23  Input boxes white with a border / focus ring in the section's colour, buttons tinted (user: "box
//               is looking dull"), in WO_TINT_CSS.
//   2026-12-23  Values bold (user: "make data look bold"): read-only values and box contents, in WO_TINT_CSS.
//   2026-12-23  After a Save that leaves the work order ready for the Area Manager, a confirmation offers to send it
//               at once (user: "automatically send to area manager after asking confirmation alert"):
//               offer_send_to_area_manager in after_save; the first-save mail question comes after it.
//   2026-12-23  Testing switch (FTTH Settings test_notify; user: "for testing after sending give me email ka box"):
//               after a send (button or automatic on Save) a box asks who to notify (ask_test_notify).
//   2026-12-23  New B End Lat, Long (new_b_end_lat_long), required with B End Issue (user: "if new B end location
//               then ask for new B end lat long too"); moves the Route Map's B end (set_b_end_coordinates).
//   2026-12-23  Survey Distance defaults to the Planning Distance; Distance Issue ticked sets it to 0 (user: "get
//               this by default as survey as planning distance and if distance issue ticked then make it 0"),
//               default_survey_distance and the planning_distance / distance_issue triggers.
//   2026-12-23  Fix: "Send to ..." did nothing (user: "why it is not going to area manager even after clicking send
//               to area manager"). frappe.xcall got { freeze } where the HTTP method goes, jQuery threw and no
//               request was made. Same fix for the testing box, Save Route (Draw Route on Map) and Approve KMZ.
//               The testing box now starts with "Sent to ..." (user: "even if sent then it should show na ki sent").
//   2026-12-23  Fiber Used (A−B) worked out while the readings are typed, not only on save (user: "while typing
//               only show distance not after save"): live_fiber_used / set_fiber_used, same rule as logic.derive.
//   2026-12-23  Survey / Final / Shared Distance Used also while typing (user: "same for survey distance show while
//               typing"): set_eff_distances, same rule as logic.effective_distances.
//   2026-12-23  Area Manager / Fiber Team: past their own last step, the stage view shows their own steps' blocks again
//               (user: "where is fiber team and splicer info tab in area manager?" on a Splicing Done work order).
//   2026-12-23  Strict stage view: a completed stage's block stays visible, for the Project Head, Area Manager and
//               Fiber Team (user: "same for project head ... after completing that stage it should be visible na");
//               only later stages stay hidden. BLOCK_UNTIL removed.
//   2026-12-23  Fiber Team also sees the splicer sections (Splicer Assignment, Splicing photos) once reached
//               (user: "same for fiber team show splicer info also"): ROLE_LAST_STAGE Fiber Team = Splicing.
//   2026-12-23  Clear Site: Work Status / Issue hidden (depends_on) and emptied when the Site Status is set to Clear
//               Site (user: "if clear site then no need of work issue field"); set_issue_type_options.
//   2026-12-23  After Splicing the Area Manager checks the splicing photos and sends to the Project Head (user: "area
//               manager should check photos and send to project head"): note on the form (splicing_check_notice);
//               the Splicing Team gets no Send button there (SPLICING_CHECK_ROLES).
//   2026-12-23  Final Details: "Send to Accounts" (was "Mark RFS Done"), also before the Handover (HO) Date is in:
//               it then asks for that date first (user: "once checked by project head give button to send to
//               accounts"); final_details_ready_to_send / ask_handover_and_send.
//   2026-12-23  Billing: "Close Work Order" for Accounts also before the Payment Status is done: it asks for it (Fully
//               Received / Cancelled/ Written Off) first (user: "same for accounts give button to close after
//               billing"). Both steps now share FINISH_STEPS / finish_step / ask_value_and_send.
//   2026-12-23  KMZ Done follows the KMZ File: ticked on upload, unticked on removal (kmz_file trigger; user: "after
//               uploading the KMZ file, the KMZ done field should get ticked automatically").
//   2026-12-23  Payments Received table: Final Amount, Amount Received / Pending and Payment Status worked out while
//               typing (update_payment_totals; Final Amount showed ₹0.00 until saved).
//   2026-12-23  Billing Year filled with the HOTO Date's financial year when the date is picked (financial_year,
//               hoto_date trigger; user: "should come default"); the server fills it on save as well.
//   2026-12-23  History tab: "KMZ files" list, current + old ones kept on re-upload (kmz_files_html; user: "keep old
//               in history tab"); clearing the KMZ File no longer deletes it (ftth/kmz_versions.py).
//   2026-12-23  Work Status / Issue picks from the new FTTH Work Status master (user: "make its master"), enabled only.
//   2026-12-23  Testing box: "Employees" picker besides the e-mail addresses (user: "and some emp dont have email
//               id"); the result lists what reached each employee (bell / app / WhatsApp, or nothing).
//   2026-12-26  lock_fiber_team / lock_stopped_entry no longer unlock a field the user's roles may only view
//               (rule_locked, field_edit_rules.js; user's sheet NOC_and_OH_Fields.xlsx).
//   2026-12-29  The Area Manager also sees the Fiber Team's photos & Route Video section at Fiber Team Assignment once
//               the chosen team has uploaded something there (user: "fiber team snap and video should be seen by
//               AM"); before, it opened for him only at Fiber Work (show_stage_tabs).
//   2026-12-30  Team (Vendor) always shows beside the Area Manager and fills as soon as the GIS is picked
//               (show_vendor_team, gis trigger; user's screenshot: "here I told you to add a field name team in which
//               the vendor will be displayed"). A drop-down when the area does not give one vendor by itself (user:
//               "if not picked automatically then at least give list of vendors"); locked when exactly one is
//               mapped. It lists active OH Vendors, mapped by OH Vendor > Team Area (user: "here vendor ke naam not
//               fiber team").
//   2026-12-30  After a save with a changed Vendor, asks whether to use it in the site's FTTH Master Data row too
//               (ask_vendor_master; user: "it should ask, should we use the same vendor in master data or not").
//   2026-12-30  Restored the Team (Vendor) code above after an old copy of this file was saved over it at 11:35
//               (with a stray "oging " before refresh, which broke the form).
//   2026-12-30  Team (Vendor) from FTTH Master Data first: the vendors its rows name for the GIS node / B End
//               (user: "B end in master data is mapped to vendors"). One fills an empty field, still changeable;
//               several: pick one of them. Also re-checked when B End / New B End / Final B End change.
//   2026-12-31  Manager (Login) / Area Manager (Login) filled on the form before saving (fill_logins, server
//               logins_for; user: "still not coming").
//   2026-12-31  "Approve KMZ" keeps a Work Completed Date already set (the Area Manager's send to the Project Head
//               sets it now) and says so. A stray "t" typed into its confirm call (a syntax error) removed.
//   2026-12-31  "Send to Accounts" no longer asks for the HO Date (user: "dont ask for this"): it takes the Work
//               Completed Date, else today, and sends (FINISH_STEPS auto).
//   2026-12-31  AT & HOTO is "AT & HOTO by Senior O&M Manager" (AT_HOTO_STAGE; user: "accounts ka stage should go to
//               Senior Operations & Maintenance Manager"): STAGE_OWNERS, OWNER_ROLES, the Final Details button
//               "Send to Senior O&M Manager"; Billing stays with Accounts.

// Same name as logic.PLANNED_LINE (the planned A end -> B end line on the Route Map).
const PLANNED_LINE = "Planned route (A end to B end)";
// 2026-12-04: same name as logic.ROAD_LINE (the planned route along the roads)
const ROAD_LINE = "Road route (B end to A end)";
// 2026-12-04: logic.PERMISSION_TICKS_FROM: work orders created before it are not held by A End permission
const PERMISSION_FROM = "2026-12-02";
// 2026-12-04: logic.PROOF_FILES_FROM: from this date Route Video / splicing photos are needed to move on
const PROOF_FROM = "2026-12-04";
// 2026-12-04: (splicer, assistant splicer) per team, as ftth_settings.SPLICING_TEAM_FIELDS
const SPLICING_TEAM_FIELDS = [["splicer", "rider_1"], ["splicer_2", "rider_2"], ["splicer_3", "rider_3"], ["splicer_4", "rider_4"]];

const ftth = {
	parse_lat_long(text) {
		const nums = String(text || "").match(/-?\d+(?:\.\d+)?/g);
		if (!nums || nums.length < 2) return [null, null];
		const lat = parseFloat(nums[0]);
		const lon = parseFloat(nums[1]);
		if (Math.abs(lat) > 90 || Math.abs(lon) > 180) return [null, null];
		return [lat, lon];
	},
	maps_url(lat, lon) {
		return `https://www.google.com/maps?q=${lat},${lon}`;
	},
	// Date: 2026-10-29
	// Length of a Leaflet polyline in metres (sum of its segments; Leaflet's distanceTo is great-circle).
	line_length_m(layer) {
		let pts = layer.getLatLngs();
		while (pts.length && Array.isArray(pts[0])) pts = pts.flat();
		let total = 0;
		for (let i = 1; i < pts.length; i++) total += pts[i - 1].distanceTo(pts[i]);
		return total;
	},
	// Date: 2026-12-02
	// Zoom past 18 (user: "zoom in more"): Frappe's tile layers set no maxZoom, so Leaflet stops at
	// 18. Allow 22 and stretch the last real tiles (level 19) beyond it, as the NOC map does.
	deep_zoom(ctrl) {
		if (ctrl.__deep_zoom) return;
		ctrl.__deep_zoom = true;
		ctrl.map.setMaxZoom(22);
		[ctrl.streetLayer, ctrl.satelliteLayer, ctrl.labelsLayer, ctrl.terrainLayer].forEach((layer) => {
			if (!layer || !layer.options) return;
			layer.options.maxZoom = 22;
			layer.options.maxNativeZoom = 19;
			if (ctrl.map.hasLayer(layer)) layer.redraw();
		});
	},
	// Date: 2026-10-29
	// Put "<n> m" on every route line of the Route Map and a summary under the map.
	// The Geolocation control draws the map after refresh, so this retries a few times.
	show_route_distance(frm, tries = 0) {
		const ctrl = frm.fields_dict.route_map;
		if (!ctrl || !frm.doc.route_map) return;
		if (!ctrl.map || !ctrl.editableLayers) {
			if (tries < 10) setTimeout(() => ftth.show_route_distance(frm, tries + 1), 300);
			return;
		}
		ftth.deep_zoom(ctrl);
		let route_m = 0;
		ctrl.editableLayers.eachLayer((layer) => {
			if (!(layer instanceof L.Polyline) || layer instanceof L.Polygon) return;
			const m = ftth.line_length_m(layer);
			layer.unbindTooltip();
			// 2026-12-02: the planned route (straight B end -> A end line, logic.PLANNED_LINE) is drawn
			// dashed orange with its own label and is not counted as route covered.
			// 2026-12-04: the road route (OpenRouteService): solid blue, its length on hover; not counted
			// as route covered (it is the plan, not laid fiber)
			if (layer.feature?.properties?.name === ROAD_LINE) {
				layer.setStyle({ color: "#2563eb", weight: 4, opacity: 0.8 });
				layer.bindTooltip(__("Road route {0} m", [Math.round(frm.doc.road_distance || m)]), { sticky: true });
				return;
			}
			if (layer.feature?.properties?.name === PLANNED_LINE) {
				layer.setStyle({ color: "#f59e0b", weight: 3, dashArray: "8 6" });
				// 2026-12-02: worded so the pin-to-pin distance is not read as the cable length
				// (user: "why 17 m if planning is 90 m?")
				const plan = frm.doc.planning_distance
					? __(" · planned cable {0} m", [Math.round(frm.doc.planning_distance)]) : "";
				// 2026-12-02: shown on hover only (user: "hover karne pe hi info dikhao"); a wider
				// weight makes the thin dashed line easier to hover
				layer.setStyle({ weight: 4 });
				layer.bindTooltip(__("Straight line {0} m{1}", [Math.round(m), plan]), { sticky: true });
				return;
			}
			route_m += m;
			layer.bindTooltip(`${Math.round(m)} m`, { permanent: true, direction: "center" });
		});
		const parts = [];
		if (route_m) parts.push(__("Route covered: {0} m", [Math.round(route_m)]));
		if (frm.doc.latitude && frm.doc.longitude && frm.doc.b_end_latitude && frm.doc.b_end_longitude) {
			const straight = L.latLng(frm.doc.latitude, frm.doc.longitude).distanceTo(
				L.latLng(frm.doc.b_end_latitude, frm.doc.b_end_longitude)
			);
			parts.push(__("A end to B end straight line: {0} m", [Math.round(straight)]));
		}
		// 2026-12-04: the way along the roads (OpenRouteService), when found
		if (frm.doc.road_distance) parts.push(__("Road route: {0} m", [Math.round(frm.doc.road_distance)]));
		const $desc = $(ctrl.wrapper).find(".route-distance");
		const html = parts.length ? `<b>${parts.join(" &nbsp;|&nbsp; ")}</b>` : "";
		if ($desc.length) $desc.html(html);
		else $(ctrl.wrapper).find(".help-box, .control-input-wrapper").last().after(
			`<div class="route-distance text-muted small" style="margin-top:4px">${html}</div>`
		);
	},
	// Date: 2026-12-15
	// "Edit KMZ route" button on the Route Map (Location & Survey tab), user: "here only give option to
	// edit kmz instead of in another tab". It opens the route drawing map (draw_route_dialog; this
	// replaced the KMZ section's "Draw Route on Map" button, removed the same day), which saves the KMZ Route and reloads the form, so the Route Map
	// shows the new route at once. Shown with the same rule as that button (saved work order, A End
	// Permission not "No") and only to users who may edit the work order. The map is drawn after
	// refresh, so this retries a few times; the control is added once per map and only shown / hidden.
	route_edit_button(frm, tries = 0) {
		const ctrl = frm.fields_dict.route_map;
		if (!ctrl) return;
		if (!ctrl.map) {
			if (tries < 10) setTimeout(() => ftth.route_edit_button(frm, tries + 1), 300);
			return;
		}
		if (!ctrl.__route_edit) {
			const Edit = L.Control.extend({
				options: { position: "topleft" },
				onAdd() {
					const div = L.DomUtil.create("div", "leaflet-bar");
					div.innerHTML = `<a href="#" role="button" title="${__("Edit the KMZ route on a map")}"
						style="width:auto;padding:0 10px;font-size:12px;font-weight:600;white-space:nowrap">✏️ ${__("Edit KMZ route")}</a>`;
					L.DomEvent.disableClickPropagation(div);
					L.DomEvent.on(div.firstChild, "click", (e) => {
						L.DomEvent.preventDefault(e);
						draw_route_dialog(ctrl.frm || frm);  // the form the map belongs to now
					});
					return div;
				},
			});
			ctrl.__route_edit = new Edit().addTo(ctrl.map);
		}
		ctrl.frm = frm;
		const show = !frm.is_new() && frm.doc.a_end_permission !== "No" && frm.has_perm("write");
		$(ctrl.__route_edit.getContainer()).toggle(show);
		// 2026-12-22: "Download KMZ" next to it, for anyone who can open the saved work order
		if (!ctrl.__route_download) {
			const Download = L.Control.extend({
				options: { position: "topleft" },
				onAdd() {
					const div = L.DomUtil.create("div", "leaflet-bar");
					div.innerHTML = `<a href="#" role="button" title="${__("Download this route as a KMZ file (Google Earth)")}"
						style="width:auto;padding:0 10px;font-size:12px;font-weight:600;white-space:nowrap">⬇️ ${__("Download KMZ")}</a>`;
					L.DomEvent.disableClickPropagation(div);
					L.DomEvent.on(div.firstChild, "click", (e) => {
						L.DomEvent.preventDefault(e);
						ftth.download_kmz(ctrl.frm || frm);
					});
					return div;
				},
			});
			ctrl.__route_download = new Download().addTo(ctrl.map);
		}
		$(ctrl.__route_download.getContainer()).toggle(!frm.is_new() && !!frm.doc.route_map);
	},
	// Date: 2026-12-22
	// Downloads the work order's Route Map as a .kmz (server: ftth_work_order.download_kmz). Unsaved changes
	// are not in the file, so the user is told to save first.
	download_kmz(frm) {
		if (frm.is_dirty()) {
			frappe.msgprint(__("Save the work order first: the KMZ is made from the saved Route Map."));
			return;
		}
		window.open(
			"/api/method/emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.download_kmz?name="
				+ encodeURIComponent(frm.doc.name)
		);
	},
	directions_url(frm) {
		return (
			"https://www.google.com/maps/dir/?api=1" +
			`&origin=${frm.doc.b_end_latitude},${frm.doc.b_end_longitude}` +
			`&destination=${frm.doc.latitude},${frm.doc.longitude}&travelmode=walking`
		);
	},
};

// 2026-10-29: which line of the pasted MWO message fills which field (label normalised -> fieldname).
// Same message format as New Project's Extract & Fill.
const MESSAGE_FIELD_MAP = {
	mwono: "wo_number",
	wono: "wo_number",
	uniqueid: "unique_id",
	sitename: "end_location",
	sitelatlong: "end_lat_long",
	hp: "hp",
	giscode: "gis",
	bpoint: "b_end",
	feederlength: "planning_distance",
	nearestodfno: "nearest_odf",
	nearestodf: "nearest_odf",
	pincode: "pincode",
	rsu: "rsu",
	remarks: "remarks",
	// 2026-12-02: "Area:- Pimple Gurav" and "CORE:- 24F" (user's sample MWO message)
	area: "area",
	core: "fiber_type",
	// 2026-12-19: customer person and contact: "Site Contact Person:- Gupta Sir" and
	// "Site Contact No:- 98..." in the MWO message; the Customer ... spellings are accepted too.
	sitecontactperson: "customer_person_name",
	customercontactperson: "customer_person_name",
	customerpersonname: "customer_person_name",
	customername: "customer_person_name",
	contactperson: "customer_person_name",
	sitecontactno: "customer_contact_no",
	sitecontactnumber: "customer_contact_no",
	customercontactno: "customer_contact_no",
	customercontactnumber: "customer_contact_no",
	customercontact: "customer_contact_no",
	contactno: "customer_contact_no",
};
const FIBER_TYPES = ["12F", "24F", "48F", "96F"];

// Date: 2026-12-02
// Vendor / IBD team from the greeting: "Hi NILAM ENTERPRISES team," -> "NILAM ENTERPRISES".
function get_vendor(text) {
	const match = text.match(/^\W*(?:hi|hello|dear)\s+(.+?)\s+team\b/im);
	return match ? match[1].trim() : null;
}

// Date: 2026-12-02

// The OH Vendor record (was IBD Team) for a vendor name: same name (case does not matter), else the
// only active vendor whose name starts with it (the master has spellings like "... ENTERPRISESS").
async function find_ibd_team(vendor) {
	const exact = await frappe.db.get_value("OH Vendor", { team_name: vendor }, "name");
	if (exact.message && exact.message.name) return exact.message.name;
	const like = await frappe.db.get_list("OH Vendor", {
		filters: { team_name: ["like", `${vendor}%`], is_active: 1 },
		pluck: "name",
		limit: 2,
	});
	return like.length === 1 ? like[0] : null;
}
// Message values that go into number fields: "160 mtrs" -> 160.
const NUMBER_FIELDS = ["planning_distance", "hp"];
const SHORT_MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"];

// Date: 2026-10-29
// "Site Lat Long" -> "sitelatlong": lower case, letters and digits only.
function normalise_key(key) {
	return key.toLowerCase().replace(/[^a-z0-9]/g, "");
}

// Date: 2026-10-29
// Splits the pasted message into label/value pairs, one per line. Empty values and "-" are skipped.
// "→ Site Name:- Pokle Sankul" -> { sitename: "Pokle Sankul" }  (copied from New Project)
function parse_message(text) {
	const data = {};
	text.split(/\r?\n/).forEach((line) => {
		const match = line.match(/^[^A-Za-z0-9]*([^:]+?)\s*:-?\s*(.*)$/);
		if (!match) return;
		const value = match[2].replace(/["\s]+$/, "").trim();
		if (value && value !== "-") data[normalise_key(match[1])] = value;
	});
	return data;
}

// Date: 2026-10-29
// Release date in the message heading, used as the WO Received Date.
// "New MWO Released - 01-Oct-26" -> "2026-10-01"
function get_released_date(text) {
	const match = text.match(/Released\s*[-:]*\s*(\d{1,2})[-\s/]([A-Za-z]{3})[A-Za-z]*[-\s/](\d{2,4})/i);
	if (!match) return null;
	const month = SHORT_MONTHS.indexOf(match[2].toLowerCase()) + 1;
	if (!month) return null;
	const year = cint(match[3]) < 100 ? 2000 + cint(match[3]) : cint(match[3]);
	const date = new Date(year, month - 1, cint(match[1]));
	if (date.getMonth() !== month - 1) return null;
	return `${year}-${String(month).padStart(2, "0")}-${String(cint(match[1])).padStart(2, "0")}`;
}

// Date: 2026-12-19
// "Connect From Primary:- -" / "Connect From Secondary:- Y" -> "Secondary". Only one marked Y / Yes
// counts; none or both gives null. Same rule as logic.connect_from_message (server, on save).
function get_connect_from(text) {
	const marked = new Set();
	const re = /connect\s*from\s*(primary|secondary)\b[^:\n]*[:\-=]+\s*([^\n\r]*)/gi;
	let m;
	while ((m = re.exec(text || "")) !== null) {
		if (/^\s*y(es)?\b/i.test(m[2])) marked.add(m[1].toLowerCase() === "primary" ? "Primary" : "Secondary");
	}
	return marked.size === 1 ? [...marked][0] : null;
}

// Date: 2026-10-29
// City from the MWO No: the part after the state ("...-Maharashtra/PUNE/Capex/..." -> "Pune").
function get_city(wo) {
	const part = ((wo || "").split("/")[1] || "").trim();
	if (!/^[A-Za-z ]{3,}$/.test(part)) return null;
	return part.toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase());
}

// Date: 2026-12-02
// Vendor named in the MWO but not in the OH Vendor master (was IBD Team): ask to create it (and fill
// it in), for users allowed to create OH Vendors; others get it listed under "Not found in master".
function ask_create_ibd_team(frm, vendor, not_found) {
	const name = frappe.utils.escape_html(vendor).bold();
	if (!frappe.model.can_create("OH Vendor")) {
		// 2026-12-19: shown as "Vendor" (was "IBD Team / Vendor"), user's request
		not_found.push(__("Vendor {0}", [name]));
		return;
	}
	frappe.confirm(
		__("Vendor {0} is not in the master. Create it now?", [name]),
		async () => {
			const doc = await frappe.db.insert({ doctype: "OH Vendor", team_name: vendor, is_active: 1 });
			await frm.set_value("ibd_team", doc.name);
			frappe.show_alert({ message: __("Vendor {0} created", [name]), indicator: "green" });
		}
	);
}

// Date: 2026-10-29
// "Extract & Fill": parse the pasted message, fill the work order and report what was not found.
// Setting WO Number and the lat/long fields runs their own handlers below (WO ID / date, coordinates).
async function extract_and_fill(frm) {
	const text = frm.doc.wo_message || "";
	const data = parse_message(text);
	const values = {};
	const not_found = [];
	Object.keys(MESSAGE_FIELD_MAP).forEach((key) => {
		if (!data[key]) return;
		const fieldname = MESSAGE_FIELD_MAP[key];
		values[fieldname] = NUMBER_FIELDS.includes(fieldname) ? flt((data[key].match(/[\d.]+/) || [0])[0]) : data[key];
	});
	if (values.unique_id) values.unique_id = values.unique_id.toUpperCase();
	// B Point given as coordinates goes into B End Lat, Long instead of the B End name.
	if (values.b_end && ftth.parse_lat_long(values.b_end)[0] !== null && !/[a-z]{3}/i.test(values.b_end)) {
		values.b_end_lat_long = values.b_end;
		delete values.b_end;
	}
	// GIS must be an existing GIS Node.
	if (values.gis) {
		const code = values.gis.trim().toUpperCase();
		const found = await frappe.db.get_value("GIS Node", code, "name");
		if (found.message && found.message.name) values.gis = found.message.name;
		else {
			not_found.push(__("GIS {0}", [code.bold()]));
			delete values.gis;
		}
	}
	// 2026-12-02: CORE "24F" / "24" -> Fiber Type option; anything else is left out.
	if (values.fiber_type) {
		const core = `${(values.fiber_type.match(/\d+/) || [""])[0]}F`;
		if (FIBER_TYPES.includes(core)) values.fiber_type = core;
		else delete values.fiber_type;
	}
	// 2026-12-02: vendor (IBD Team) from the "Hi <vendor> team," greeting; kept when already chosen.
	// A vendor missing from the master is offered for creation after filling (ask_create_ibd_team).
	const vendor = get_vendor(text);
	let missing_vendor = null;
	if (vendor && !frm.doc.ibd_team) {
		const team = await find_ibd_team(vendor);
		if (team) values.ibd_team = team;
		else missing_vendor = vendor;
	}
	// 2026-12-19: Primary / Secondary, the one marked Y in the message
	const connect_from = get_connect_from(text);
	if (connect_from) values.connect_from = connect_from;
	const city = get_city(values.wo_number);
	if (city && !frm.doc.city) values.city = city;
	const released = get_released_date(text);
	if (released && !frm.doc.wo_received_date) values.wo_received_date = released;

	if (!Object.keys(values).length && !missing_vendor) {
		frappe.msgprint(__("Could not find any data in the message. Please check the pasted text."));
		return;
	}
	await frm.set_value(values);
	frappe.show_alert({
		message: __("{0} fields filled from the message", [Object.keys(values).length]),
		indicator: "green",
	});
	if (missing_vendor) ask_create_ibd_team(frm, missing_vendor, not_found);
	if (not_found.length) {
		frappe.msgprint({
			title: __("Not found in master"),
			indicator: "orange",
			message: __("These were not filled because no matching record exists: {0}", [not_found.join(", ")]),
		});
	}
	// The work is ours only when we are the feeder partner (same check as New Project).
	// 2026-12-02: our name is RKBG (e.g. "RKBG IPTECH PRIVATE LIMITED"), no longer Evision (user's request).
	// 2026-12-14: the warning asks whether to replace it with "RKBG Group" (user: "if this error ask
	// if replace with RKBG Group"); Replace rewrites the Feeder Partner line of the pasted message.
	if (data.feederpartner && !/r\s*k\s*b\s*g/i.test(data.feederpartner)) {
		ask_replace_feeder_partner(frm, data.feederpartner);
	}
}

// Date: 2026-12-14
// Automatic Section Name, the same rule as section_name_of() in ftth_work_order.py:
// "<End Location> to <B end>" (Final B End, else New B End, else B End Location), or null while
// either end is missing. Kept in step with the server so the name shown is the name saved.
function section_name_of(doc) {
	const clean = (v) => String(v || "").split(/\s+/).filter(Boolean).join(" ");
	const a = clean(doc.end_location);
	const b = clean(doc.final_b_end || doc.new_b_end || doc.b_end);
	return a && b ? `${a} to ${b}`.slice(0, 140) : null;
}

// Date: 2026-12-14
// User: "before saving show data in section name". An end typed / extracted fills the Section Name
// at once, while it is empty or still the automatic name of the previous ends (as the server does
// on save, set_section_name); a name typed by hand or taken from the HOTO sheet is never replaced.
function fill_section_name(frm) {
	const auto = section_name_of(frm.doc);
	const current = frm.doc.billing_section_name || "";
	const was_auto = !current || current === frm.__section_auto;
	frm.__section_auto = auto;
	if (auto && was_auto && current !== auto) frm.set_value("billing_section_name", auto);
}

// Date: 2026-12-14
// On opening: remember the automatic name of the current ends, and show it in an empty Section Name
// (work orders saved before 2026-12-10 have none). A saved work order is not marked "Not Saved" for
// it: the value is only shown, and the server sets the same name on its next save.
function show_section_name(frm) {
	const auto = section_name_of(frm.doc);
	frm.__section_auto = auto;
	if (!auto || frm.doc.billing_section_name) return;
	if (frm.is_new()) {
		frm.set_value("billing_section_name", auto);
	} else {
		frm.doc.billing_section_name = auto;
		frm.refresh_field("billing_section_name");
	}
}

// 2026-12-14: A End Permission "No" stops entry at that field (user: "if A end permission is no no
// moving further we will stop entry there itself"). Every field after it is locked except these, which
// stay open to change the answer, keep the refusal's photo and record why / cancel. Same list and rule
// as STOPPED_OPEN_FIELDS / stopped_locked_fields() in ftth_work_order.py, which refuses changes on save.
// 2026-12-19: + issue_at / issue_reason (as the server's STOPPED_OPEN_FIELDS)
const STOPPED_OPEN_FIELDS = ["a_end_permission", "a_end_photo", "site_status", "issue_type", "issue_at", "issue_reason",
	"rework_required_date", "issue_detail", "next_action"];

// 2026-12-19: Issue At -> its Issue Reasons, the same lists as logic.ISSUE_REASONS (the server refuses
// any other pair). The Issue Reason drop-down shows only the chosen Issue At's reasons.
const ISSUE_REASONS = {
	"A End": ["Permission Issue", "Customer Not Available"],
	"B End": ["Permission Issue", "Splitter Point Issue", "Terrace Key Issue"],
	"OLT End": ["Port Availability Issue", "Permission Issue"],
	"Planning Approval": ["Distance Issue", "End Issue"],
};

// Date: 2026-12-19
// Limit the Issue Reason drop-down to the Issue At's reasons. When Issue At is changed (clear = true) a
// reason that no longer fits is cleared; on opening the form nothing is changed, so it is not "Not Saved".
function set_issue_reason_options(frm, clear) {
	const reasons = ISSUE_REASONS[frm.doc.issue_at] || [];
	frm.set_df_property("issue_reason", "options", ["", ...reasons]);
	if (clear && frm.doc.issue_reason && !reasons.includes(frm.doc.issue_reason)) frm.set_value("issue_reason", "");
}

// Date: 2026-12-22, changed 2026-12-23
// "Work Status / Issue" (issue_type) and Site Status. 2026-12-22 a Clear Site got only the progress choices
// (Completed / WIP / Yet to Start / Cancelled; user: "if cleared site why site issue"). 2026-12-23 a Clear Site
// has no Work Status / Issue at all (user: "if clear site then no need of work issue field"; chose "hide it
// fully"): the field is hidden by its depends_on, and changing the Site Status to Clear Site (clear = true)
// empties it, as the server does (clear_issue_type_on_clear_site). On opening (clear = false) nothing is
// changed, so older Clear Sites keep their stored value and are not marked "Not Saved". The drop-down is
// always the doctype's full list now.
// "Completed" / "Cancelled" are kept (hidden): outcomes that set the Status (RFS Done / Cancelled), not issues;
// same list as the controller's KEEP_ON_CLEAR_SITE.
const KEEP_ON_CLEAR_SITE = ["Completed", "Cancelled"];

function set_issue_type_options(frm, clear) {
	const value = frm.doc.issue_type;
	if (clear && frm.doc.site_status === "Clear Site" && value && !KEEP_ON_CLEAR_SITE.includes(value)) {
		frm.set_value("issue_type", "");
	}
}
const STOPPED_LAYOUT = ["Section Break", "Column Break", "Tab Break", "HTML", "Heading", "Image", "Fold", "Button"];
const STOPPED_INTRO = __("A End Permission is No: entry stops here. Every field after it is locked until it is Yes; only Site Status & Issues stays open (to record why or cancel).");

// Date: 2026-12-14
// Fields locked by a "No": after A End Permission, editable by design (meta not read-only / hidden /
// virtual), not layout, not STOPPED_OPEN_FIELDS. The meta is the doctype's own, so the original
// read-only state is known and Yes gives back exactly what was editable before.
function stopped_fields(frm) {
	const fields = frm.meta.fields;
	const start = fields.findIndex((df) => df.fieldname === "a_end_permission");
	if (start < 0) return [];
	return fields.slice(start + 1).filter((df) => !STOPPED_LAYOUT.includes(df.fieldtype)
		&& !STOPPED_OPEN_FIELDS.includes(df.fieldname) && !df.read_only && !df.hidden && !df.is_virtual);
}

// Date: 2026-12-14
// "Approve KMZ" only for the Project Head, with a KMZ, from Final Details on, once (moved from refresh;
// same rules as ftth_work_order.approve_kmz)
function approve_kmz_visible(frm) {
	const d = frm.doc;
	return !frm.is_new() && !d.kmz_approved_date && !!(d.kmz_route || d.kmz_file)
		&& KMZ_APPROVAL_STAGES.includes(d.stage) && KMZ_APPROVER_ROLES.some((r) => frappe.user.has_role(r));
}

// Date: 2026-12-19
// Fiber Team can be chosen only once the Survey Distance is filled (user: "make survey distance
// required before choosing fiber team"); the server refuses it too (validate_fiber_team_after_survey).
// A Fiber Team already set stays editable, so it can still be changed or cleared.
function lock_fiber_team(frm) {
	if (!frm.fields_dict.fiber_team) return;
	const locked = !flt(frm.doc.survey_distance) && !frm.doc.fiber_team;
	// 2026-12-26: never unlock a field the user's roles may only view (field_edit_rules.js)
	frm.set_df_property("fiber_team", "read_only", locked || rule_locked(frm, "fiber_team") ? 1 : 0);
}

// Date: 2026-12-26
// True when field_edit_rules locks the field for this user (sheet: view only for the user's roles)
function rule_locked(frm, fieldname) {
	return !!(window.field_edit_rules && field_edit_rules.locked(frm, fieldname));
}

// Date: 2026-12-14
// Lock / unlock the fields after A End Permission, and hide the KMZ buttons while it is "No".
function lock_stopped_entry(frm) {
	const stopped = frm.doc.a_end_permission === "No";
	// 2026-12-26: a field the user's roles may only view stays read only (field_edit_rules.js)
	stopped_fields(frm).forEach((df) => frm.set_df_property(df.fieldname, "read_only",
		stopped || rule_locked(frm, df.fieldname) ? 1 : 0));
	if (!stopped) lock_fiber_team(frm);  // 2026-12-19: after the unlock above, which would undo it
	// 2026-12-19: on new work orders "Splicing Snaps A & B" only ticks itself from both splicing photos
	// (logic.derive resets a hand tick anyway); older / imported ones keep the hand tick, which alone
	// finishes Splicing there (user: "yes lock splicing snaps for new work orders").
	if (proof_files_required(frm.doc)) frm.set_df_property("splicing_snaps_done", "read_only", 1);
	// 2026-12-15: the Route Map's "Edit KMZ route" button replaces draw_kmz_route; it is shown / hidden in
	// ftth.route_edit_button (same rule), so refresh it here too when A End Permission changes.
	ftth.route_edit_button(frm);
	frm.toggle_display("approve_kmz", !stopped && approve_kmz_visible(frm));
}

// Our company name written into the message when NOC chooses to replace the feeder partner.
const OUR_FEEDER_PARTNER = "RKBG Group";

// Date: 2026-12-14
// Feeder Partner in the WO is someone else (e.g. Evision): ask before replacing it with RKBG Group.
function ask_replace_feeder_partner(frm, partner) {
	const esc = frappe.utils.escape_html;
	const d = new frappe.ui.Dialog({
		title: __("Check Feeder Partner"),
		indicator: "red",
		fields: [{
			fieldtype: "HTML",
			fieldname: "msg",
			options: `<p>${__("Feeder Partner in this WO is {0}, not RKBG.", [esc(partner).bold()])}</p>
				<p>${__("Replace it with {0}?", [esc(OUR_FEEDER_PARTNER).bold()])}</p>`,
		}],
		primary_action_label: __("Replace with {0}", [OUR_FEEDER_PARTNER]),
		primary_action: async () => {
			d.hide();
			const text = replace_feeder_partner(frm.doc.wo_message || "", OUR_FEEDER_PARTNER);
			if (text !== frm.doc.wo_message) await frm.set_value("wo_message", text);
			frappe.show_alert({
				message: __("Feeder Partner replaced: {0} → {1}", [esc(partner), OUR_FEEDER_PARTNER]),
				indicator: "green",
			});
		},
		secondary_action_label: __("Keep {0}", [partner]),
		secondary_action: () => d.hide(),
	});
	d.show();
}

// Date: 2026-12-14
// The pasted message with the value of its "Feeder Partner" line(s) replaced; every other line and
// the line's own label / separator ("→ Feeder Partner:- ") stay exactly as pasted. Labels are
// matched as parse_message() reads them (normalise_key), so spacing / case do not matter.
function replace_feeder_partner(text, partner) {
	return text
		.split(/(\r?\n)/)
		.map((line) => {
			const match = line.match(/^([^A-Za-z0-9]*([^:]+?)\s*:-?\s*)(.*)$/);
			return match && normalise_key(match[2]) === "feederpartner" ? match[1] + partner : line;
		})
		.join("");
}

// Date: 2026-12-02
// B End Lat, Long (only when empty) from KMZ pins / FTTH Master Data / other work orders, found by
// the B End building name without its ODF words ("Vitthal Seva Sadan-Plan ODF" -> "Vitthal Seva Sadan").
async function fill_b_end_lat_long(frm) {
	const b_end = frm.doc.new_b_end || frm.doc.b_end;
	if (!b_end || ftth.parse_lat_long(frm.doc.b_end_lat_long)[0] !== null) return;
	const found = await frappe.xcall(
		"emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.find_b_end_location",
		{ b_end, gis: frm.doc.gis, name: frm.is_new() ? null : frm.doc.name }
	);
	if (!found) return;
	const values = { b_end_lat_long: found.lat_long };
	if (found.point && !frm.doc.b_end_point) values.b_end_point = found.point;
	await frm.set_value(values);
	frappe.show_alert({
		message: __("B End Lat, Long of {0} from {1}", [frappe.utils.escape_html(found.building).bold(), __(found.source)]),
		indicator: "green",
	});
}

// Date: 2026-12-02
// Lat, Long from the chosen KMZ pin. The pin was picked on purpose, so it replaces what was there.
async function fill_from_pin(frm, point_field, ll_field) {
	const pin = frm.doc[point_field];
	if (!pin) return;
	const { message: p } = await frappe.db.get_value("KMZ Point", pin, ["latitude", "longitude"]);
	if (p && p.latitude && p.longitude) {
		await frm.set_value(ll_field, `${flt(p.latitude, 7).toFixed(7)}, ${flt(p.longitude, 7).toFixed(7)}`);
	}
}

// 2026-12-10: same as ftth_work_order.KMZ_APPROVAL_STAGES / KMZ_APPROVER_ROLES (Approve KMZ button)
// 2026-12-31: the AT & HOTO stage is the Senior O&M Manager's (logic.STAGE_AT_HOTO; was "AT & HOTO by Accounts")
const AT_HOTO_STAGE = "AT & HOTO by Senior O&M Manager";
const KMZ_APPROVAL_STAGES = ["Final Details by Project Head", AT_HOTO_STAGE, "Billing by Accounts"];
const KMZ_APPROVER_ROLES = ["Project Head", "System Manager"];

// Who acts at each Stage (same as New Project and logic.STAGE_OWNERS); the Send button is named after them.
const STAGE_OWNERS = {
	"Survey by Area Manager": "Area Manager",
	"B End Approval by Project Head": "Project Head",
	"Fiber Team Assignment by Area Manager": "Area Manager",
	"Fiber Work by Fiber Team": "Fiber Team",
	"Splicer Assignment by Area Manager": "Area Manager",
	"Splicing by Splicing Team": "Splicing Team",
	"Final Details by Project Head": "Project Head",
	[AT_HOTO_STAGE]: "Senior O&M Manager",  // 2026-12-31: was "AT & HOTO by Accounts" (before: by Project Head)
	"Billing by Accounts": "Accounts",
	Closed: null,
	Cancelled: null,
};
// Payment statuses that end the Billing stage (PAYMENT_DONE in logic.py).
const PAYMENT_DONE = ["Fully Received", "Cancelled/ Written Off"];

// Date: 2026-10-29
// The Stage the work order will be at once saved. Same rules as compute_stage() in logic.py.
function get_next_stage(doc) {
	if (doc.issue_type === "Cancelled") return "Cancelled";
	// 2026-12-10: A End Permission "No" stops everything at Survey (logic.a_end_refused)
	if (doc.a_end_permission === "No") return "Survey by Area Manager";
	// 2026-12-02: + Handover (HO) Date, which sets the (hidden) RFS Date on save
	if (doc.ho_date || doc.rfs_date || doc.work_completed_date || doc.issue_type === "Completed") {
		if (!(doc.at_status === "Done" && doc.hoto_date)) return AT_HOTO_STAGE;
		if (!PAYMENT_DONE.includes(doc.payment_status)) return "Billing by Accounts";
		return "Closed";
	}
	// 2026-12-02: B End Issue or Distance Issue (separate ticks) both need the approval
	if ((doc.b_end_issue || doc.distance_issue) && !doc.approval_date) return "B End Approval by Project Head";
	if (!doc.survey_distance) return "Survey by Area Manager";
	// 2026-12-04: no A End permission yet -> stays with the Area Manager (logic.a_end_blocked)
	if (a_end_blocked(doc)) return "Survey by Area Manager";
	if (!doc.fiber_team) return "Fiber Team Assignment by Area Manager";
	// 2026-12-04: + Route Video and both splicing photos on new work orders (logic.fiber_work_done / splicing_done)
	if (!fiber_work_done(doc)) return "Fiber Work by Fiber Team";
	if (!doc.splicer) return "Splicer Assignment by Area Manager";
	if (!splicing_done(doc)) return "Splicing by Splicing Team";
	return "Final Details by Project Head";
}

// Date: 2026-12-04
// Same rules as logic.proof_files_required / fiber_work_done / splicing_done: work orders created since
// PROOF_FROM (not from an FTTH Import) need the Route Video and both splicing photos; a tick is not enough.
function proof_files_required(doc) {
	const created = (doc.creation || frappe.datetime.now_datetime()).slice(0, 10);
	return !doc.ftth_import && created >= PROOF_FROM;
}
function fiber_work_done(doc) {
	const done = !!(doc.fiber_id || (doc.reading_a_snap && doc.reading_b_snap));
	return done && !!(doc.route_video || !proof_files_required(doc));
}
function splicing_done(doc) {
	const photos = !!(doc.splicing_snap_a && doc.splicing_snap_b);
	return photos || (!!doc.splicing_snaps_done && !proof_files_required(doc));
}

// Date: 2026-12-04
// Shows the number of Splicer + Assistant Splicer teams set in FTTH Settings (sent by the controller's
// onload); a team that already has someone stays visible even when the setting is lower.
function show_splicing_teams(frm) {
	const teams = cint((frm.doc.__onload || {}).splicing_teams) || 2;
	SPLICING_TEAM_FIELDS.forEach(([s, a], i) => {
		const show = i < teams || !!(frm.doc[s] || frm.doc[a]);
		frm.toggle_display([s, a], show);
	});
}

// Date: 2026-12-21
// Tabs / sections of later stages stay hidden until the work order reaches that stage (user: "next tabs
// should not be visible if it is not needed or needed in next stage"). Each block shows from its stage
// on (order of STAGE_OWNERS = logic.STAGES), or whenever it already holds data (imported rows,
// cancelled work orders), so nothing filled in is ever hidden. Location & Survey, Site Status & Issues
// and History always show. The Billing tab also stays Accounts-only (hide_billing_tab runs after this).
const STAGE_BLOCKS = [
	["tab_fiber", "Fiber Team Assignment by Area Manager"],
	["sb_snaps", "Fiber Work by Fiber Team"],
	["sb_splice", "Splicer Assignment by Area Manager"],
	["sb_splice_photos", "Splicing by Splicing Team"],
	["tab_rfs", "Final Details by Project Head"],
	["tab_billing", AT_HOTO_STAGE],
];
// 2026-12-21 (later): a block may open before its stage. The Fiber Team's photos & Route Video show as
// soon as a Fiber Team is chosen, even if the Area Manager has not sent the work order on yet (user, logged
// in as Fiber Team on FTTH-41492, still at Fiber Team Assignment: "why not able to upload video?").
const BLOCK_ALSO_WHEN = {
	sb_snaps: (doc) => !!doc.fiber_team,
};
const NO_DATA_TYPES = ["Section Break", "Column Break", "Tab Break", "Check", "Button", "HTML", "Heading"];
// Filled in automatically, not by a person, so they do not open a block early: KMZ Route (matched by the
// server, match_kmz_route) and Fiber Type (from the MWO message). On newsite 277 / 144 work orders at
// Survey had them, which would have shown Distance & RFS / Fiber & Splicing at once.
const AUTO_FILLED = ["kmz_route", "fiber_type"];

// True when a field of the tab / section (up to the next break of the same level) has a value that
// someone entered (read-only, calculated fields and ticks are left out).
function block_has_data(frm, block) {
	const fields = frm.meta.fields;
	const start = fields.findIndex((df) => df.fieldname === block);
	if (start < 0) return false;
	const is_tab = fields[start].fieldtype === "Tab Break";
	for (let i = start + 1; i < fields.length; i++) {
		const df = fields[i];
		if (df.fieldtype === "Tab Break" || (!is_tab && df.fieldtype === "Section Break")) break;
		if (NO_DATA_TYPES.includes(df.fieldtype) || df.read_only || AUTO_FILLED.includes(df.fieldname)) continue;
		const value = frm.doc[df.fieldname];
		if (Array.isArray(value) ? value.length : value) return true;
	}
	return false;
}

// Date: 2026-12-23
// Per person (user: "if it is on a particular stage, the next stage tab or the information should not be
// visible to a particular person"; chose "per person"): the field roles never see the blocks of steps after
// their own last step, whatever the stage and even when those blocks hold data. Area Manager: up to Splicing
// (the same day the Area Manager may also upload the splicing photos, user: "for area manager give option to
// upload splicers photos"; so no Distance & RFS, Billing); Fiber Team: up to Fiber Work; Splicing Team: up to
// Splicing. Office roles (FULL_VIEW_ROLES) and Administrator keep the stage rule only; a user with none
// of these roles too. A user holding several field roles gets the furthest of their limits.
// Display only: the field levels (ftth_stages.LEVEL_WRITERS) still decide who may edit what.
const ROLE_LAST_STAGE = {
	"Area Manager": "Splicing by Splicing Team",  // sees and uploads the splicing photos too
	// 2026-12-23: was Fiber Work; the splicer sections too, read-only by field levels (user: "same for fiber team
	// show splicer info also")
	"Fiber Team": "Splicing by Splicing Team",
	"Splicing Team": "Splicing by Splicing Team",
};
// 2026-12-23 (later): Project Head taken out (user: "even to project head dont show stagewise tab"), see
// strict_stage().
const FULL_VIEW_ROLES = ["System Manager", "FTTH Manager", "FTTH User", "Accounts User", "Accounts Manager"];

// Date: 2026-12-23
// Strict stage view (strict_stage) for the Project Head (user: "even to project head dont show stagewise tab"),
// the Area Manager and the Fiber Team: a block shows only once the work order has reached its stage
// (STAGE_BLOCKS); a later stage's block never shows early, even when it already holds data (imported rows).
// A completed stage's block stays visible (user: "same for project head show fiber and splicer info, after
// completing that stage it should be visible na"); the same day it first showed only the current stage's
// block (BLOCK_UNTIL, removed). A cancelled work order, which is at no stage, still shows the blocks that hold
// data. Details, Location & Survey, Site Status & Issues and History always show. System Manager and
// Administrator keep the normal rule (which also opens a block that holds data).

// 2026-12-23 (later): the Area Manager too (user: "same for area manager show only current stage tab"),
// unless they also hold an FTTH office role (as wo_area_manager_view in public/js/ftth_work_order.js).
function strict_stage() {
	if (frappe.session.user === "Administrator" || frappe.user.has_role("System Manager")) return false;
	if (frappe.user.has_role("Project Head")) return true;
	if (["FTTH Manager", "FTTH User"].some((r) => frappe.user.has_role(r))) return false;
	// 2026-12-23 (later): the Fiber Team too (user: "same for fiber team show only current stage tab")
	return frappe.user.has_role("Area Manager") || frappe.user.has_role("Fiber Team");
}

// Index (in the STAGE_OWNERS order) of the last step whose blocks this user may see; Infinity = no limit.
function view_limit(order) {
	if (frappe.session.user === "Administrator" || FULL_VIEW_ROLES.some((r) => frappe.user.has_role(r))) return Infinity;
	const own = Object.keys(ROLE_LAST_STAGE).filter((r) => frappe.user.has_role(r));
	return own.length ? Math.max(...own.map((r) => order.indexOf(ROLE_LAST_STAGE[r]))) : Infinity;
}

function show_stage_tabs(frm) {
	const order = Object.keys(STAGE_OWNERS);
	const stage = frm.doc.stage || "Survey by Area Manager";
	// Cancelled comes last in the order but has not reached any step: only blocks with data show.
	const at = stage === "Cancelled" ? -1 : order.indexOf(stage);
	const upto = view_limit(order);  // 2026-12-23: per person
	const strict = strict_stage();  // 2026-12-23 (later): Project Head
	STAGE_BLOCKS.forEach(([block, from]) => {
		if (!frm.fields_dict[block] && !layout_tab(frm, block)) return;  // 2026-12-23: tabs are not in fields_dict
		// 2026-12-23: in the strict view only the Fiber Team keeps BLOCK_ALSO_WHEN, and only at Fiber Team
		// Assignment (its photos / Route Video once its team is chosen: unsent older work orders must not block
		// the upload)
		// 2026-12-29: the Area Manager too, once that early block holds what the team uploaded (user: "fiber team
		// snap and video should be seen by AM")
		const early = strict && BLOCK_ALSO_WHEN[block] && stage === "Fiber Team Assignment by Area Manager" &&
			BLOCK_ALSO_WHEN[block](frm.doc) &&
			(frappe.user.has_role("Fiber Team") || (frappe.user.has_role("Area Manager") && block_has_data(frm, block)));
		// 2026-12-23: strict view: from the block's stage on, completed stages included (user, as Area Manager on
		// a "Splicing Done" work order: "where is fiber team and splicer info tab", then the same for the Project
		// Head); `upto` below still ends it at the person's own last step (Fiber Team: no splicing sections)
		const reached = strict
			? (at >= 0 ? at >= order.indexOf(from) || early : block_has_data(frm, block))
			: (at >= 0 && at >= order.indexOf(from)) || block_has_data(frm, block) ||
				(BLOCK_ALSO_WHEN[block] && at >= 0 && BLOCK_ALSO_WHEN[block](frm.doc));
		const show = reached && order.indexOf(from) <= upto;
		set_block_hidden(frm, block, !show);
	});
}

// Date: 2026-12-23
// Testing (user: "for testing after sending give me email ka box, i will type ki kisko jayega toh unko notify
// kardo, just for testing; once done then flow ke hisaab se jana chahiye"). While FTTH Settings > "Testing: ask
// who to notify on Send" is ticked, the server tells nobody on a send; this box asks for the address(es) and
// ftth_stages.notify_test sends the bell + phone push (logins) or an e-mail (other addresses). Unticked, the
// work order notifies its stage's people as usual and this box never shows.
function test_notify_on(frm) {
	return !!cint((frm.doc.__onload || {}).test_notify);
}

function ask_test_notify(frm, usual) {
	const esc = frappe.utils.escape_html;
	const d = new frappe.ui.Dialog({
		// 2026-12-23: says "Sent" first (user: "even if sent then it should show na ki sent"), then asks
		title: __("Sent. Testing: who should be notified?"),
		fields: [
			{
				fieldtype: "HTML",
				options: `<p class="text-success" style="font-weight:600">&#10004; ${(usual || []).length
					? __("Work order {0} was sent to {1}.", [esc(frm.doc.name), usual.map(esc).join(", ")])
					: __("Work order {0} was sent.", [esc(frm.doc.name)])}</p>`
					+ `<p>${__("Now at: {0}", [esc(__(frm.doc.stage || "")).bold()])}</p>`
					+ `<p class="text-muted">${__("Testing is on (OH Settings), so nobody was notified automatically. Choose employees and / or type email addresses:")}</p>`,
			},
			// 2026-12-23: employees picked by name, for staff with no e-mail (user: "and some emp dont have
			// email id"); they get the bell (if they have a login), the app push and WhatsApp on their mobile
			{
				fieldname: "employees", fieldtype: "MultiSelectList", label: __("Employees"),
				description: __("Search by name. Gets the bell (if they have a login), the app notification and WhatsApp on their mobile."),
				// name in bold, the ID and search text under it (the list prints both as HTML, hence escaped)
				get_data: (txt) => frappe.xcall("frappe.desk.search.search_link",
					{ doctype: "Employee", txt: txt || "", filters: { status: "Active" }, page_length: 20 }, "POST")
					.then((rows) => (rows || []).map((r) => ({
						value: r.value,
						label: esc(r.label || r.description || r.value),
						description: esc([...new Set([r.value, r.label ? r.description : ""].filter(Boolean))].join(" · ")),
					}))),
			},
			{
				// 2026-12-23: no longer required: an employee may be chosen instead
				fieldname: "emails", fieldtype: "Small Text", label: __("Email address(es)"),
				description: __("Comma or one per line. A login (e.g. areamanager@demo.local) gets the bell and the phone notification; any other address gets an e-mail."),
			},
		],
		primary_action_label: __("Notify"),
		primary_action: async (v) => {
			const employees = v.employees || [];
			if (!employees.length && !(v.emails || "").trim()) {
				frappe.msgprint(__("Choose an employee or type an email address."));
				return;
			}
			// 2026-12-23: "POST" is xcall's third argument, the options its fourth (see send_work_order)
			const r = await frappe.xcall("emp_tracking.ftth_stages.notify_test",
				{ work_order: frm.doc.name, emails: v.emails || "", employees }, "POST", { freeze: true });
			d.hide();
			// 2026-12-23: per employee, what reached them (nothing: no login, no app, no mobile)
			const lines = (r.employees || []).map((e) => `<li>${esc(e.name)}: ${e.via.length
				? esc(e.via.join(", ")) : `<span class="text-danger">${__("nothing (no login, app or mobile)")}</span>`}</li>`);
			const who = (r.users || []).concat(r.emails || []).map(esc).join(", ");
			frappe.msgprint({ title: __("Test notification sent"), indicator: "green",
				message: (who ? __("Sent to {0}.", [who]) + " " : "")
					+ (r.phones ? __("Phones: {0}.", [r.phones]) : "")
					+ (lines.length ? `<ul style="margin:8px 0 0">${lines.join("")}</ul>` : "") });
			frm.reload_doc();
		},
		secondary_action_label: __("Skip"),
	});
	d.show();
}

// Date: 2026-12-23
// B end coordinates of the Route Map (user: "if new B end location then ask for new B end lat long too"):
// with B End Issue ticked and a readable New B End Lat, Long, the new B end's; otherwise B End Lat, Long.
// Same rule as logic.derive on save.
function set_b_end_coordinates(frm) {
	const d = frm.doc;
	const fresh = d.b_end_issue ? ftth.parse_lat_long(d.new_b_end_lat_long) : [null, null];
	const [lat, lon] = fresh[0] !== null ? fresh : ftth.parse_lat_long(d.b_end_lat_long);
	frm.set_value({ b_end_latitude: lat, b_end_longitude: lon });
}

// Date: 2026-12-23
// Survey Distance by default = Planning Distance (user: "get this by default as survey as planning distance
// and if distance issue ticked then make it 0"). Filled while it is empty / 0 and Distance Issue is not
// ticked: when the Planning Distance is entered (also by Extract & Fill), when Distance Issue is unticked,
// and on opening a work order at Survey by someone who may edit it (permission level 2), which then shows
// "Not Saved" until saved. Distance Issue ticked sets it to 0 (distance_issue trigger): 0 counts as not
// surveyed (logic.compute_stage), so the work order waits at Survey for the real distance.
function default_survey_distance(frm) {
	const d = frm.doc;
	if (d.distance_issue || flt(d.survey_distance) || !flt(d.planning_distance)) return;
	if (!frm.is_new() && !((frm.perm || [])[2] || {}).write) return;
	frm.set_value("survey_distance", flt(d.planning_distance));
}

// Date: 2026-12-23
// Fiber Used (A−B) while typing (user: "while typing only show distance not after save"). Same rule as
// logic.derive on save: |A − B| when both readings are filled, blank otherwise. Float boxes only report
// a change when the cursor leaves them, so the two inputs' "input" events are watched as well, reading
// the text as it is typed. Bound once per form (the inputs are kept across refreshes).
const FIBER_READINGS = ["fiber_reading_a", "fiber_reading_b"];
const is_blank = (v) => v === null || v === undefined || String(v).trim() === "";

function fiber_used_value(a, b) {
	return is_blank(a) || is_blank(b) ? null : Math.abs(flt(a) - flt(b));
}

// only when it differs, so opening a saved work order does not mark it "Not Saved" (blank and 0 alike)
function set_if_changed(frm, field, value) {
	const now = frm.doc[field] ?? null;
	if (now === value || (!now && !value)) return;
	frm.set_value(field, value);
}

function set_fiber_used(frm, a, b) {
	set_if_changed(frm, "fiber_used", fiber_used_value(a, b));
}

// Date: 2026-12-23
// Survey / Final / Shared Distance Used while typing (user: "same for survey distance show while typing").
// Same rule as logic.effective_distances on save: a blank or 0 distance means "same as the step before"
// (Survey <- Planning, Final <- Survey, Shared <- Final).
const DISTANCES = ["planning_distance", "survey_distance", "final_distance", "distance_shared"];

function set_eff_distances(frm, v) {
	const given = (x) => (is_blank(x) || !flt(x) ? null : flt(x));
	const s = given(v.survey_distance) ?? (is_blank(v.planning_distance) ? null : flt(v.planning_distance));
	const f = given(v.final_distance) ?? s;
	const sh = given(v.distance_shared) ?? f;
	set_if_changed(frm, "eff_survey_distance", s);
	set_if_changed(frm, "eff_final_distance", f);
	set_if_changed(frm, "eff_shared_distance", sh);
}

// The text in a box as it is being typed (the saved value when the box is not editable here)
function typed_value(frm, field) {
	const c = frm.fields_dict[field];
	const $i = c && c.$input;
	return $i && $i.length && c.disp_status === "Write" ? $i.val() : frm.doc[field];
}

function typed_values(frm, fields) {
	return Object.fromEntries(fields.map((f) => [f, typed_value(frm, f)]));
}

// Float boxes only report a change when the cursor leaves them; their "input" events are watched so
// Fiber Used and the Distance Used values follow each key. Bound once per input (inputs are kept across
// refreshes; one made later is bound on the next refresh).
function live_fiber_used(frm) {
	const bind = (fields, recalc) => fields.forEach((f) => {
		const $i = frm.fields_dict[f] && frm.fields_dict[f].$input;
		if (!$i || !$i.length || $i.data("wo-live")) return;
		$i.data("wo-live", 1).on("input", () => recalc(typed_values(frm, fields)));
	});
	bind(FIBER_READINGS, (v) => set_fiber_used(frm, v.fiber_reading_a, v.fiber_reading_b));
	bind(DISTANCES, (v) => set_eff_distances(frm, v));
}

// Date: 2026-12-23
// Light colour per section (user: "can you add light colors to subtabs", on the Location & Survey tab's
// sections): each section inside a tab gets a pale background and a coloured left edge, the colours
// repeating blue, green, amber, violet, teal down the tab. Only on this form (class wo-tint on its
// wrapper, styles added once to the page), so the other forms using evision.form_style keep their look.
// color-mix over the theme's card colour keeps it light in light mode and dark in dark mode.
const WO_TINT_CSS = `
.wo-tint .tab-pane > .form-section { --wo-c: #2563eb; background: color-mix(in srgb, var(--wo-c) 6%, var(--card-bg, #fff));
	border-left: 3px solid color-mix(in srgb, var(--wo-c) 55%, transparent); border-radius: 10px; margin: 10px 0;
	border-bottom: 0 !important; }
.wo-tint .tab-pane > .form-section:nth-of-type(5n+2) { --wo-c: #16a34a; }
.wo-tint .tab-pane > .form-section:nth-of-type(5n+3) { --wo-c: #d97706; }
.wo-tint .tab-pane > .form-section:nth-of-type(5n+4) { --wo-c: #7c3aed; }
.wo-tint .tab-pane > .form-section:nth-of-type(5n+5) { --wo-c: #0d9488; }
.wo-tint .tab-pane > .form-section .section-head { color: color-mix(in srgb, var(--wo-c) 70%, var(--text-color, #1f2937)); }
/* 2026-12-23 (user: "box is looking dull"): input boxes white on the tinted section, with a light border
   and a focus ring in the section's colour; buttons (Attach, Extract & Fill) tinted to match */
.wo-tint .tab-pane > .form-section .frappe-control .form-control,
.wo-tint .tab-pane > .form-section .frappe-control .ql-editor {
	background: var(--card-bg, #fff) !important; border: 1px solid color-mix(in srgb, var(--wo-c) 25%, var(--border-color, #e5e7eb)) !important;
	border-radius: 8px; box-shadow: 0 1px 2px rgba(16, 24, 40, .05); transition: border-color .15s, box-shadow .15s; }
.wo-tint .tab-pane > .form-section .frappe-control .form-control:focus {
	border-color: color-mix(in srgb, var(--wo-c) 65%, transparent) !important;
	box-shadow: 0 0 0 3px color-mix(in srgb, var(--wo-c) 16%, transparent) !important; }
.wo-tint .tab-pane > .form-section .btn-default,
.wo-tint .tab-pane > .form-section .btn-attach {
	background: color-mix(in srgb, var(--wo-c) 12%, var(--card-bg, #fff)) !important;
	color: color-mix(in srgb, var(--wo-c) 80%, var(--text-color, #1f2937)) !important;
	border: 1px solid color-mix(in srgb, var(--wo-c) 30%, transparent) !important; font-weight: 500; }
/* 2026-12-23 (user: "make data look bold"): the values bold (read-only values and what is typed / picked in a
   box); labels and descriptions stay as they are */
.wo-tint .tab-pane > .form-section .frappe-control .like-disabled-input,
.wo-tint .tab-pane > .form-section .frappe-control .control-value,
.wo-tint .tab-pane > .form-section .frappe-control .form-control,
.wo-tint .tab-pane > .form-section .frappe-control .ql-editor { font-weight: 600; color: var(--heading-color, #111827); }
.wo-tint .tab-pane > .form-section .frappe-control .form-control::placeholder { font-weight: 400; }
.wo-tint .tab-pane > .form-section .btn-default:hover,
.wo-tint .tab-pane > .form-section .btn-attach:hover { background: color-mix(in srgb, var(--wo-c) 20%, var(--card-bg, #fff)) !important; }
`;

function tint_sections(frm) {
	if (!document.getElementById("wo-tint-style")) {
		$("<style id='wo-tint-style'>").text(WO_TINT_CSS).appendTo("head");
	}
	$(frm.wrapper).addClass("wo-tint");
}

// Date: 2026-12-23
// Frappe 16 keeps tabs out of frm.fields_dict (layout.make_tab only adds them to frm.layout.tabs), so
// frm.set_df_property(<Tab Break>, "hidden") changed nothing and the stage tabs always showed (user, as
// Project Head on a new work order: "still seeing all tabs"). Sections still go through set_df_property;
// a tab is hidden on its Tab object (Tab.refresh reads df.hidden), and when the open tab is hidden the
// first visible tab is opened instead.
function layout_tab(frm, fieldname) {
	return ((frm.layout && frm.layout.tabs) || []).find((t) => t.df && t.df.fieldname === fieldname);
}

function set_block_hidden(frm, block, hide) {
	if (frm.fields_dict[block]) {
		frm.set_df_property(block, "hidden", hide ? 1 : 0);
		return;
	}
	const tab = layout_tab(frm, block);
	if (!tab) return;
	tab.df.hidden = hide ? 1 : 0;
	tab.refresh();
	if (hide && tab.is_active()) {
		const first = frm.layout.tabs.find((t) => !t.hidden);
		if (first) first.set_active();
	}
}

// Date: 2026-12-04
// Red notice for the files still missing at Fiber Work / Splicing (new work orders only).
function proof_files_notice(frm) {
	const doc = frm.doc;
	if (!proof_files_required(doc)) return;
	if (doc.stage === "Fiber Work by Fiber Team" && !doc.route_video && (doc.fiber_id || (doc.reading_a_snap && doc.reading_b_snap))) {
		frm.set_intro(__("Upload the Route Video (Fiber Team) to finish Fiber Work."), "red");
	} else if (doc.stage === "Splicing by Splicing Team" && !(doc.splicing_snap_a && doc.splicing_snap_b)) {
		frm.set_intro(__("Upload both splicing photos (A End and B End) to finish Splicing."), "red");
	}
}

// Date: 2026-12-19
// The Survey is finished only with a Survey Distance (get_next_stage / logic.compute_stage). Without it
// the work order stays at Survey even with a Fiber Team chosen, and no "Send to Fiber Team" button
// shows (user: "why no button to send to fiber team?", FTTH-41270). Says so instead of leaving the
// button missing; the A End permission notices above take precedence.
function survey_distance_notice(frm) {
	const doc = frm.doc;
	if (frm.is_new() || doc.stage !== "Survey by Area Manager" || doc.survey_distance) return;
	if (doc.a_end_permission === "No" || doc.issue_type === "Cancelled") return;
	const next = doc.fiber_team ? __("send it to the Fiber Team") : __("choose the Fiber Team");
	frm.set_intro(__("Fill the Survey Distance (m) (Survey section) and save to finish the Survey; then you can {0}.", [next]), "orange");
}

// Date: 2026-12-04
// Same rule as logic.a_end_blocked: surveyed, A End Permission not "Yes", created since PERMISSION_FROM
function a_end_blocked(doc) {
	if (doc.a_end_permission === "No") return true;  // 2026-12-10: "No" blocks every work order
	const created = (doc.creation || frappe.datetime.now_datetime()).slice(0, 10);
	return !!doc.survey_distance && doc.a_end_permission !== "Yes" && created >= PERMISSION_FROM;
}

// Date: 2026-12-10 (was the renamed Save button of 2026-10-29)
// Save first, then send (user: "first give save button and then sent to whoever"). Save only stores
// the data; the work order goes to the next person with a separate "Send to ..." button, shown on a
// saved work order without unsaved changes. Same rule as logic.needs_send: a move within the same
// person's steps happens on Save and needs no button. Returns the button label, or null.
function send_label(doc) {
	// 2026-12-10: A End Permission "No": stopped, nothing to send (cancelling still goes through)
	if (doc.a_end_permission === "No" && doc.issue_type !== "Cancelled") return null;
	const saved = doc.stage;
	const next = get_next_stage(doc);
	if (next === saved) {
		// a new work order is saved unsent: the first Send tells the people at its stage. 2026-12-19: not
		// offered to those people themselves (an Area Manager was asked to "Send to Area Manager").
		const owner = STAGE_OWNERS[saved];
		return !doc.stage_sent && owner && !is_stage_owner(doc, owner) ? __("Send to {0}", [__(owner)]) : null;
	}
	if (next === "Cancelled") return __("Cancel Work Order");
	if (next === "Closed") return __("Close Work Order");
	// 2026-12-23: "Send to Accounts" (was "Mark RFS Done"; user: "once checked by project head give button to
	// send to accounts"): AT & HOTO is the Accounts' step. 2026-12-31: the Senior O&M Manager's step now
	if (saved === "Final Details by Project Head") return __("Send to {0}", [__("Senior O&M Manager")]);
	const owner = STAGE_OWNERS[next];
	if (!owner || owner === STAGE_OWNERS[saved]) return null;
	// 2026-12-19: the next stage's own people (e.g. the Fiber Team opening a work order the Area Manager
	// has not sent yet) are not asked to "Send to" themselves: they can move it on to their step instead,
	// so it is not stuck if the sender forgot (user: "im logged in as fiber team why it is asking like this?")
	if (is_stage_owner(doc, owner)) return __("Move to {0}", [__(next.split(" by ")[0])]);
	return __("Send to {0}", [__(owner)]);
}

// Date: 2026-12-19
// Roles behind each STAGE_OWNERS name (as ftth_stages.stage_users notifies them).
const OWNER_ROLES = {
	"Area Manager": ["Area Manager"],
	"Project Head": ["Project Head"],
	"Fiber Team": ["Fiber Team"],
	"Splicing Team": ["Splicing Team"],
	Accounts: ["Accounts User", "Accounts Manager"],
	// 2026-12-31: the server tells them by Designation (ftth_stages.senior_om_users); Management is their role
	"Senior O&M Manager": ["Management"],
};
// True when the logged-in user is one of the people the stage's Send would notify. Area Manager: the
// work order's own Area Manager login when it has one, else anyone with the role. Administrator holds
// every role, so is never treated as an owner (keeps the button for testing).
function is_stage_owner(doc, owner) {
	if (frappe.session.user === "Administrator") return false;
	if (owner === "Area Manager" && doc.area_manager_user) return doc.area_manager_user === frappe.session.user;
	return (OWNER_ROLES[owner] || []).some((role) => frappe.user_roles.includes(role));
}

// Date: 2026-12-23
// Who may send a work order on from Splicing (same list as the controller's SPLICING_CHECK_ROLES).
const SPLICING_CHECK_ROLES = ["Area Manager", "Project Head", "FTTH Manager", "FTTH User", "System Manager"];

// Date: 2026-12-23
// At Splicing with both splicing photos in, the work order waits for the Area Manager to check them and send
// it to the Project Head (the app's second photo no longer sends it on): a note says so on the form.
function splicing_check_notice(frm) {
	const d = frm.doc;
	if (frm.is_new() || d.stage !== "Splicing by Splicing Team" || !(d.splicing_snap_a && d.splicing_snap_b)) return;
	const checker = SPLICING_CHECK_ROLES.some((r) => frappe.user.has_role(r));
	frm.set_intro(checker
		? __("Splicing photos are in (Fiber & Splicing tab). Check them, then press \"Send to Project Head\".")
		: __("Splicing photos are in. Waiting for the Area Manager to check them and send the work order to the Project Head."),
	"blue");
}

// Date: 2026-12-23
// Steps that finish with one value, given from the button itself:
//   Final Details -> Accounts (user: "once checked by project head give button to send to accounts"): done once
//     the Handover (HO) Date is in (it is also the RFS date; logic.compute_stage).
//   Billing -> Closed (user: "same for accounts give button to close after billing"): done once the Payment
//     Status is Fully Received or Cancelled/ Written Off (logic.PAYMENT_DONE).
// A saved, sent work order at such a step without that value gets the button for whoever may fill the value
// (its permission level: HO Date 1 = Project Head / FTTH Manager / User; Payment Status 5 = Accounts / System
// Manager). The button asks for the value, saves it (a plain save keeps the stage, logic.needs_send) and sends,
// as the usual Send does. With the value already in, send_label gives the same label and only confirms.
const FINISH_STEPS = {
	"Final Details by Project Head": {
		label: () => __("Send to {0}", [__("Senior O&M Manager")]),  // 2026-12-31: was Accounts
		target: AT_HOTO_STAGE,
		missing: (d) => !d.ho_date,
		field: (d) => ({
			fieldname: "ho_date", fieldtype: "Date", label: __("Handover (HO) Date"),
			default: d.work_completed_date || frappe.datetime.get_today(),
			description: __("Also the RFS date (they are the same day)."),
		}),
		// 2026-12-31: not asked any more (user: "dont ask for this send to accounts"): the HO Date is the Work
		// Completed Date (the Area Manager's send to the Project Head), else today; still editable on the form
		auto: true,
	},
	"Billing by Accounts": {
		label: () => __("Close Work Order"),
		target: "Closed",
		missing: (d) => !PAYMENT_DONE.includes(d.payment_status),
		field: () => ({
			fieldname: "payment_status", fieldtype: "Select", label: __("Payment Status"),
			options: PAYMENT_DONE, default: PAYMENT_DONE[0],
		}),
	},
};

function finish_step(frm) {
	const d = frm.doc;
	const step = FINISH_STEPS[d.stage];
	if (!step || !cint(d.stage_sent) || !step.missing(d) || get_next_stage(d) !== d.stage) return null;
	const df = frm.fields_dict[step.field(d).fieldname]?.df;
	return df && ((frm.perm || [])[df.permlevel || 0] || {}).write ? step : null;
}

function ask_value_and_send(frm, step) {
	if (frm.is_dirty()) {
		frappe.msgprint(__("Save your changes first, then send."));
		return;
	}
	const esc = frappe.utils.escape_html;
	const field = { ...step.field(frm.doc), reqd: 1 };
	// 2026-12-31: a step marked auto takes its default and sends at once, without the pop-up
	if (step.auto) {
		(async () => {
			await frm.set_value(field.fieldname, field.default);
			await frm.save();  // a plain save keeps the stage (logic.needs_send); the send moves it on
			await send_work_order(frm);
		})();
		return;
	}
	const d = new frappe.ui.Dialog({
		title: __("{0}?", [step.label()]),
		fields: [
			{ fieldtype: "HTML", options: `<p>${__("Work order {0} will move to: {1}.", [esc(frm.doc.name).bold(), esc(__(step.target)).bold()])}</p>` },
			field,
		],
		primary_action_label: step.label(),
		async primary_action(v) {
			d.hide();
			await frm.set_value(field.fieldname, v[field.fieldname]);
			await frm.save();  // a plain save keeps the stage (logic.needs_send); the send moves it on
			await send_work_order(frm);
		},
		secondary_action_label: __("Cancel"),
	});
	d.show();
}

function set_send_button(frm) {
	if (frm.__send_label) {
		frm.remove_custom_button(frm.__send_label);
		frm.__send_label = null;
	}
	if (frm.is_new() || frm.is_dirty() || !frm.doc.stage) return;
	const label = send_label(frm.doc);
	// 2026-12-23: at Final Details without the Handover (HO) Date, or at Billing without a finished Payment
	// Status, the button still shows ("Send to Accounts" / "Close Work Order") and asks for that value first
	const step = !label && finish_step(frm);
	if (step) {
		frm.__send_label = step.label();
		frm.add_custom_button(frm.__send_label, () => ask_value_and_send(frm, step)).removeClass("btn-default").addClass("btn-primary");
		return;
	}
	if (!label) return;
	// 2026-12-23: from Splicing only the Area Manager (or Project Head / office) sends it on, after checking the
	// splicing photos (user: "area manager should check photos and send to project head"); same check on the
	// server (send_to_next_stage)
	if (frm.doc.stage === "Splicing by Splicing Team" && !SPLICING_CHECK_ROLES.some((r) => frappe.user.has_role(r))) return;
	frm.__send_label = label;
	// 2026-12-15: drop Frappe's btn-default too; with both classes the hover turned the button light
	// grey under white text, so the label vanished.
	frm.add_custom_button(label, () => confirm_send(frm, label)).removeClass("btn-default").addClass("btn-primary");
}

// Date: 2026-12-21
// The "Send to ..." button asks before sending (user: "it should not ask for it but when clicked on send
// to area manager then ask confirmation"). Replaces the 2026-12-17 popup that opened after every Save
// (ask_send_after_save). Cancel leaves the work order unsent, with the button still there.
// 2026-12-23: `after` (optional) runs once the dialog is answered either way (after_save: the new work order mail)
function confirm_send(frm, label, after) {
	if (frm.is_dirty()) {
		frappe.msgprint(__("Save your changes first, then send."));
		return;
	}
	const esc = frappe.utils.escape_html;
	const d = new frappe.ui.Dialog({
		title: __("{0}?", [esc(label)]),
		fields: [{
			fieldtype: "HTML",
			options: `<p>${__("Work order {0} will move to: {1}.", [esc(frm.doc.name).bold(), esc(__(get_next_stage(frm.doc))).bold()])}</p>`,
		}],
		primary_action_label: label,
		async primary_action() {
			d.hide();
			await send_work_order(frm);
			if (after) after();
		},
		secondary_action_label: __("Cancel"),
		secondary_action() {
			d.hide();
			if (after) after();
		},
	});
	d.show();
}

// Date: 2026-12-23
// After a Save, a work order that is ready to go to the Area Manager (its "Send to Area Manager" button would
// show: e.g. a new one from the Project Head, or after the B End approval) is offered straight away (user:
// "automatically send to area manager after asking confirmation alert"). Yes = sent at once, as the button
// does; Cancel = stays unsent and the button remains. Other hand-overs still go by their button or by the
// automatic sends on Save.
function offer_send_to_area_manager(frm, after) {
	const label = send_label(frm.doc);
	if (label && label === __("Send to {0}", [__("Area Manager")])) {
		confirm_send(frm, label, after);
		return true;
	}
	return false;
}

// Date: 2026-12-10
// Moves the saved work order to its next stage on the server (send_to_next_stage), which tells the
// next person (bell / WhatsApp, and the new work order mail on the first Send).
async function send_work_order(frm) {
	if (frm.is_dirty()) {
		frappe.msgprint(__("Save your changes first, then send."));
		return;
	}
	// 2026-12-23: frappe.xcall(method, args, type, opts): "POST" before the options. With { freeze } as the
	// third argument jQuery crashed on type.toUpperCase and the request never left the browser, so the
	// work order was not sent (user: "why it is not going to area manager even after clicking send").
	const stage = await frappe.xcall(
		"emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.send_to_next_stage",
		{ name: frm.doc.name },
		"POST",
		{ freeze: true }
	);
	await frm.reload_doc();
	// 2026-12-19: a clear confirmation of who it went to (user: "after clicking on sent to area
	// manager it should give acknowledgement"), instead of a toast that went by unnoticed.
	// The server returns {stage, sent, to}; "Nothing new to send" is already shown by the server.
	const r = typeof stage === "object" && stage ? stage : { stage, sent: 1, to: [] };
	if (!r.sent) return;
	// 2026-12-23: testing (FTTH Settings): nobody was told; ask who to notify instead of "Sent"
	if (test_notify_on(frm)) return ask_test_notify(frm, r.to);
	const esc = frappe.utils.escape_html;
	const to = (r.to || []).length ? r.to.map((n) => esc(n).bold()).join(", ") : null;
	// 2026-12-19: returns the message dialog (was waited on by ask_send_after_save, removed 2026-12-21)
	return frappe.msgprint({
		// 2026-12-19: "Moved" when nobody else was told (the user moved it to their own step)
		title: to ? __("Sent") : __("Moved"),
		indicator: "green",
		message: (to ? __("Work order {0} was sent to {1}.", [esc(frm.doc.name).bold(), to])
			: __("Work order {0} was sent.", [esc(frm.doc.name).bold()]))
			+ "<br>" + __("Now at: {0}", [esc(__(r.stage || "")).bold()]),
	});
}

// Date: 2026-12-10
// "Draw Route on Map" (KMZ section; user: "give option to map point on map and already have start and
// end point on it"). A map opens with the A end (green) and B end (red) pinned. Each click adds a
// checkpoint, put into the part of the line where it adds the least length, so points can be added
// anywhere along the way; a checkpoint can be dragged, and clicked to remove it. The road route and
// an existing KMZ route show faintly as guides. "Save Route" stores it as this work order's KMZ Route
// (ftth_work_order.save_drawn_route); drawing again later starts from the saved checkpoints.
async function draw_route_dialog(frm) {
	const d0 = frm.doc;
	if (frm.is_dirty()) {
		frappe.msgprint(__("Save the work order first, then draw the route."));
		return;
	}
	if (!(d0.latitude && d0.longitude && d0.b_end_latitude && d0.b_end_longitude)) {
		frappe.msgprint(__("Fill the End Lat, Long (A end) and B End Lat, Long first: the route is drawn between them."));
		return;
	}
	await Promise.all([frappe.require("leaflet.bundle.js"), frappe.require("leaflet.bundle.css")]);
	const saved = await frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.drawn_route", { name: d0.name });
	const a_end = L.latLng(d0.latitude, d0.longitude);
	const b_end = L.latLng(d0.b_end_latitude, d0.b_end_longitude);
	// a checkpoint is a LatLng; .kmz = {name, title, type, colour} when it is snapped to a KMZ Point (2026-12-10)
	const cp = (lat, lng, kmz) => Object.assign(L.latLng(lat, lng), { kmz: kmz || null });
	// checkpoints between the ends (the saved route's middle points, when it was drawn here before;
	// linked ones come back at their KMZ Point's current position)
	let checkpoints = saved.length > 2 ? saved.slice(1, -1).map((p) => cp(p[0], p[1], p[2])) : [];

	const dialog = new frappe.ui.Dialog({
		title: __("Draw Route: {0}", [d0.end_location || d0.name]),
		size: "extra-large",
		fields: [{ fieldtype: "HTML", fieldname: "map_html" }],
		primary_action_label: __("Save Route"),
		async primary_action() {
			const points = [a_end, ...checkpoints, b_end].map((p) => [p.lat, p.lng]);
			// 2026-12-10: the KMZ Point of each snapped checkpoint (null for the ends and plain checkpoints)
			const links = [null, ...checkpoints.map((p) => (p.kmz ? p.kmz.name : null)), null];
			// 2026-12-23: "POST" before the options (xcall's third argument is the HTTP method; see send_work_order)
			const r = await frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.save_drawn_route",
				{ name: d0.name, points, links }, "POST", { freeze: true });
			dialog.hide();
			await frm.reload_doc();
			frappe.show_alert({ message: __("KMZ Route saved: {0} m, {1} checkpoints on KMZ points",
				[Math.round(r.length_m), r.via]), indicator: "green" });
		},
		secondary_action_label: __("Remove all checkpoints"),
		secondary_action() {
			checkpoints = [];
			redraw();
		},
	});
	const $wrap = dialog.fields_dict.map_html.$wrapper;
	$wrap.html(`<div class="text-muted small" style="margin-bottom:6px">${__(
		"Click on the map to add a checkpoint. Drag a checkpoint to move it; click it to insert it as an ODF / Encloser or remove it. Green = A end, red = B end.")}
		<a class="wo-draw-fit" style="margin-left:8px;cursor:pointer">${__("Show A & B ends")}</a></div>
		<div class="wo-draw-map" style="height:65vh;border-radius:8px"></div>
		<div class="wo-draw-info" style="margin-top:6px;font-weight:600"></div>`);
	dialog.show();

	const md = frappe.utils.map_defaults;
	L.Icon.Default.imagePath = md.image_path;
	const map_div = $wrap.find(".wo-draw-map")[0];
	// a view from the start (centre of the two ends), so nothing is drawn against an unset view
	const map = L.map(map_div, { maxZoom: 22 }).setView(L.latLngBounds([a_end, b_end]).getCenter(), 17);
	const deep = (o) => ({ ...o, maxZoom: 22, maxNativeZoom: 19 });
	const street = L.tileLayer(md.tiles.default_tile.url, deep(md.tiles.default_tile.options)).addTo(map);
	const satellite = L.tileLayer(md.tiles.satellite_tile.url, deep(md.tiles.satellite_tile.options));
	// street / satellite switch top left: the top right holds the Index (2026-12-10)
	L.control.layers({ [__("Street")]: street, [__("Satellite")]: satellite }, null, { position: "topleft" }).addTo(map);

	// guides: the road route (OpenStreetMap) and the KMZ route already linked, if any
	const guides = L.featureGroup().addTo(map);
	try {
		const road = d0.road_route ? JSON.parse(d0.road_route) : null;
		if (road && road.length) {
			L.polyline(road.map((c) => [c[1], c[0]]), { color: "#2563eb", weight: 3, opacity: 0.35 })
				.bindTooltip(__("Road route (guide)")).addTo(guides);
		}
	} catch (e) {
		// a broken road route only means no guide line
	}
	if (d0.kmz_route && !saved.length) {
		frappe.db.get_value("KMZ Route", d0.kmz_route, "location").then(({ message: v }) => {
			if (v && v.location) {
				L.geoJSON(JSON.parse(v.location), { style: { color: "#6b7280", weight: 3, opacity: 0.5, dashArray: "4 6" } })
					.bindTooltip(__("Current KMZ Route (guide)")).addTo(guides);
			}
		});
	}

	// 2026-12-10: bigger end pins with labels always shown (user could not find them on the map)
	const end_icon = (colour) => L.divIcon({ className: "", iconSize: [24, 24], iconAnchor: [12, 12],
		html: `<div style="width:24px;height:24px;border-radius:50%;background:${colour};border:3px solid #fff;box-shadow:0 0 4px #000a"></div>` });
	const end_pin = (latlng, colour, label) => L.marker(latlng, { icon: end_icon(colour), zIndexOffset: 1000 })
		.bindTooltip(label, { permanent: true, direction: "top", offset: [0, -12] }).addTo(map);
	end_pin(a_end, "#16a34a", __("A end: {0}", [d0.end_location || ""]));
	end_pin(b_end, "#dc2626", __("B end: {0}", [d0.final_b_end || d0.b_end || ""]));

	const line = L.polyline([], { color: "#f97316", weight: 4 }).addTo(map);
	const points_layer = L.layerGroup().addTo(map);
	const cp_icon = L.divIcon({ className: "", iconSize: [14, 14], iconAnchor: [7, 7],
		html: '<div style="width:14px;height:14px;border-radius:50%;background:#f97316;border:2px solid #fff;box-shadow:0 0 3px #0008"></div>' });
	// 2026-12-10: a checkpoint on a KMZ Point: bigger, in its pin type's colour, with an orange ring
	const kmz_cp_icon = (colour) => L.divIcon({ className: "", iconSize: [18, 18], iconAnchor: [9, 9],
		html: `<div style="width:18px;height:18px;border-radius:50%;background:${colour};border:3px solid #f97316;box-shadow:0 0 3px #0008"></div>` });

	function redraw() {
		const all = [a_end, ...checkpoints, b_end];
		line.setLatLngs(all);
		points_layer.clearLayers();
		checkpoints.forEach((p, i) => {
			const label = p.kmz
				? `${__("Checkpoint {0}", [i + 1])}: ${frappe.utils.escape_html(p.kmz.title)} <span class="text-muted">· ${frappe.utils.escape_html(p.kmz.type)}</span>`
				: __("Checkpoint {0}", [i + 1]);
			const m = L.marker(p, { icon: p.kmz ? kmz_cp_icon(p.kmz.colour) : cp_icon, draggable: true }).bindTooltip(label);
			// dragging a checkpoint off its KMZ Point makes it a plain checkpoint again
			m.on("drag", (e) => { checkpoints[i] = cp(e.target.getLatLng().lat, e.target.getLatLng().lng); line.setLatLngs([a_end, ...checkpoints, b_end]); });
			m.on("dragend", redraw);
			// 2026-12-14: a click opens a small menu: insert a plain checkpoint as a new ODF / Encloser
			// KMZ point (user: "checkpoint 2 odf ya encloser hoga toh vo insert ka bhi option de do"), or
			// remove it (a click used to remove it straight away)
			m.on("click", () => checkpoint_menu(i));
			m.addTo(points_layer);
		});
		let total = 0;
		for (let i = 1; i < all.length; i++) total += all[i - 1].distanceTo(all[i]);
		const on_kmz = checkpoints.filter((p) => p.kmz).length;
		$wrap.find(".wo-draw-info").text(__("{0} checkpoints ({1} on KMZ points) · route length {2} m",
			[checkpoints.length, on_kmz, Math.round(total)]));
	}

	// Date: 2026-12-14
	// Menu of checkpoint i (a Leaflet popup on its marker): "Insert as ODF" / "Insert as Encloser / JC"
	// for a plain checkpoint, and "Remove checkpoint" for every checkpoint.
	function checkpoint_menu(i) {
		const p = checkpoints[i];
		const btn = (act, label, cls = "btn-default") =>
			`<button class="btn btn-xs ${cls}" data-act="${act}" style="display:block;width:100%;margin-top:4px">${label}</button>`;
		const $menu = $(`<div style="min-width:170px">
			<div style="font-weight:600">${__("Checkpoint {0}", [i + 1])}</div>
			${p.kmz ? `<div class="text-muted small">${frappe.utils.escape_html(p.kmz.title)} · ${frappe.utils.escape_html(p.kmz.type)}</div>`
				: btn("ODF", __("Insert as ODF")) + btn("Encloser", __("Insert as Encloser / JC"))}
			${btn("remove", __("Remove checkpoint"), "btn-danger")}
		</div>`);
		$menu.find("button").on("click", function () {
			const act = $(this).data("act");
			map.closePopup();
			if (act === "remove") {
				checkpoints.splice(i, 1);
				redraw();
			} else {
				insert_kmz_point(p, act);
			}
		});
		L.popup({ offset: [0, -6] }).setLatLng(p).setContent($menu[0]).openOn(map);
	}

	// Date: 2026-12-14
	// Saves a plain checkpoint as a new ODF / Encloser KMZ Point (server: add_checkpoint_kmz_point) and
	// links the checkpoint to it, so it is saved with the route like a checkpoint put on a KMZ point.
	function insert_kmz_point(p, kind) {
		const label = kind === "ODF" ? __("ODF") : __("Encloser / JC");
		frappe.prompt(
			[{
				fieldtype: "Data", fieldname: "point_name", reqd: 1, label: __("Name"),
				description: __("Building or place, e.g. Shree Heights. \"{0}\" is added when the name does not have it, so the map shows it as {1}.",
					[kind === "ODF" ? "ODF" : "Encloser", label]),
			}],
			async (v) => {
				const point = await frappe.xcall(
					"emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.add_checkpoint_kmz_point",
					{ name: d0.name, point_name: v.point_name, kind, lat: p.lat, lon: p.lng }
				);
				// the checkpoint may have moved in the list meanwhile: find it again by position
				const at = checkpoints.findIndex((c) => c === p || (c.lat === p.lat && c.lng === p.lng));
				if (at < 0) return;
				if (checkpoints.some((c, j) => j !== at && c.kmz && c.kmz.name === point.name)) {
					frappe.show_alert({ message: __("{0} is already a checkpoint", [point.title]), indicator: "orange" });
					return;
				}
				checkpoints[at] = cp(p.lat, p.lng, point);
				redraw();
				frappe.show_alert({ message: __("{0} added as {1}. Save Route to keep it on this route.",
					[frappe.utils.escape_html(point.title), point.type]), indicator: "green" });
			},
			__("Insert checkpoint as {0}", [label]),
			__("Insert")
		);
	}

	// a new checkpoint goes between the two points where it lengthens the line least
	// (2026-12-10: also used when a KMZ point is clicked, so the checkpoint sits exactly on it)
	function add_checkpoint(latlng, kmz) {
		// 2026-12-10: the same KMZ Point twice would be one point listed twice: ignore the second click
		if (kmz && checkpoints.some((p) => p.kmz && p.kmz.name === kmz.name)) {
			frappe.show_alert({ message: __("{0} is already a checkpoint", [kmz.title]), indicator: "orange" });
			return;
		}
		const all = [a_end, ...checkpoints, b_end];
		let best = 0, best_added = Infinity;
		for (let i = 1; i < all.length; i++) {
			const added = all[i - 1].distanceTo(latlng) + latlng.distanceTo(all[i]) - all[i - 1].distanceTo(all[i]);
			if (added < best_added) { best_added = added; best = i - 1; }
		}
		checkpoints.splice(best, 0, cp(latlng.lat, latlng.lng, kmz));
		redraw();
	}
	map.on("click", (e) => add_checkpoint(e.latlng));

	redraw();

	// 2026-12-10: Index, top right (user: "on top right add that map ka index so they can see the actual
	// points, tree hai, encloser hai"). The KMZ Points around the two ends, coloured by their KMZ Map pin
	// type (KMZ Map Settings); a row hides / shows that type. Clicking a point adds a checkpoint on it.
	const kmz_layers = [];
	const index = L.control({ position: "topright" });
	index.onAdd = () => {
		const div = L.DomUtil.create("div", "wo-draw-index");
		div.style.cssText = "background:var(--card-bg);color:var(--text-color);border:1px solid var(--border-color);"
			+ "border-radius:8px;padding:6px 10px;font-size:12px;min-width:170px;max-height:55vh;overflow:auto;box-shadow:0 1px 4px #0003";
		L.DomEvent.disableClickPropagation(div);  // clicks in the Index never add checkpoints
		L.DomEvent.disableScrollPropagation(div);
		return div;
	};
	index.addTo(map);
	const $index = $(index.getContainer());
	const dot = (c, round = true) => `<span style="width:11px;height:11px;border-radius:${round ? "50%" : "2px"};`
		+ `background:${c};display:inline-block;flex:none;border:1.5px solid #fff;box-shadow:0 0 2px #0006"></span>`;
	const row = (sw, label, extra = "") => `<div ${extra} style="display:flex;align-items:center;gap:7px;padding:2px 0">${sw}<span>${label}</span></div>`;
	function draw_index(data) {
		const counts = {};
		(data.points || []).forEach((p) => { counts[p[4]] = (counts[p[4]] || 0) + 1; });
		const types = (data.types || []).map((t, i) => counts[i] ? row(dot(t.colour),
			`${frappe.utils.escape_html(t.label)} <span class="text-muted">${counts[i]}</span>`,
			`class="wo-type" data-i="${i}" style="cursor:pointer;display:flex;align-items:center;gap:7px;padding:2px 0;`
			+ `${kmz_layers[i] && map.hasLayer(kmz_layers[i]) ? "" : "opacity:.4;text-decoration:line-through;"}"`) : "").join("");
		$index.html(`<div style="font-weight:600;margin-bottom:4px">${__("Index")}</div>
			${row(dot("#16a34a"), __("A end"))}${row(dot("#dc2626"), __("B end"))}${row(dot("#f97316"), __("Checkpoint"))}
			${row('<span style="width:13px;height:13px;border-radius:50%;background:#9ca3af;border:3px solid #f97316;flex:none"></span>',
				__("Checkpoint on a KMZ point"))}
			${row('<span style="width:18px;height:4px;background:#f97316;border-radius:2px;flex:none"></span>', __("Route being drawn"))}
			${row('<span style="width:18px;height:4px;background:#2563eb;opacity:.4;border-radius:2px;flex:none"></span>', __("Road route (guide)"))}
			<div class="text-muted" style="margin-top:6px;font-size:11px;font-weight:600;text-transform:uppercase">${__("KMZ points nearby")}</div>
			${types || `<div class="text-muted">${__("None within {0} m", [300])}</div>`}
			${data.limit_hit ? `<div class="text-muted" style="font-size:11px">${__("Showing the first {0}", [data.points.length])}</div>` : ""}
			<div class="text-muted" style="font-size:11px;margin-top:4px">${__("Click a row to hide / show. Click a point to put a checkpoint on it.")}</div>`);
		$index.find(".wo-type").on("click", function () {
			const layer = kmz_layers[$(this).data("i")];
			if (layer) map.hasLayer(layer) ? map.removeLayer(layer) : map.addLayer(layer);
			draw_index(data);
		});
	}
	draw_index({ types: [], points: [] });
	frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.nearby_kmz_points", { name: d0.name })
		.then((data) => {
			(data.types || []).forEach((t, i) => { kmz_layers[i] = L.layerGroup().addTo(map); });
			(data.points || []).forEach(([point, title, lat, lon, ti]) => {
				const t = data.types[ti] || { colour: "#7c3aed", label: "" };
				L.circleMarker([lat, lon], { radius: 5, color: "#fff", weight: 1.5, fillColor: t.colour, fillOpacity: 0.95,
					bubblingMouseEvents: false })  // its click must not also add a checkpoint where the map was clicked
					.bindTooltip(`${frappe.utils.escape_html(title || "")} <span class="text-muted">· ${frappe.utils.escape_html(t.label)}</span>`)
					// 2026-12-10: the checkpoint stays linked to this KMZ Point (saved with the route)
					.on("click", () => add_checkpoint(L.latLng(lat, lon),
						{ name: point, title: title || point, type: t.label, colour: t.colour }))
					.addTo(kmz_layers[ti]);
			});
			// keep the route and pins above the KMZ points
			line.bringToFront();
			draw_index(data);
		});

	// 2026-12-10: the dialog animates open, so the map box changes size after it is made. Fit the two
	// ends (and checkpoints) once the dialog is fully shown, again a moment later as a fallback, and
	// re-measure whenever the box changes size; the link above fits again on demand.
	const fit = () => {
		map.invalidateSize();
		map.fitBounds(L.latLngBounds([a_end, b_end, ...checkpoints]).pad(0.25), { maxZoom: 19 });
	};
	dialog.$wrapper.one("shown.bs.modal", fit);
	setTimeout(fit, 700);
	if (window.ResizeObserver) {
		const ro = new ResizeObserver(() => map.invalidateSize());
		ro.observe(map_div);
		dialog.$wrapper.one("hidden.bs.modal", () => ro.disconnect());
	}
	$wrap.find(".wo-draw-fit").on("click", fit);
}

// Date: 2026-12-10
// Mail the work order (user: "after saving the WO for first it should ask should i send it into mail
// to someone"). after_first_save: opened by itself, only when FTTH Settings says to ask. The To box
// starts with the settings' people (ftth_mail.mail_suggestions); addresses can be added or removed.
async function mail_dialog(frm, after_first_save) {
	const s = await frappe.xcall("emp_tracking.ftth_mail.mail_suggestions", { name: frm.doc.name });
	if (after_first_save && !s.ask) return;
	const d = new frappe.ui.Dialog({
		title: after_first_save ? __("Send this work order by mail?") : __("Mail Work Order"),
		fields: [
			{
				fieldtype: "Small Text",
				fieldname: "recipients",
				label: __("To"),
				reqd: 1,
				default: (s.recipients || []).join("\n"),
				description: __("Suggested from OH Settings. Add more addresses (comma or one per line) or remove any."),
			},
			{ fieldtype: "Data", fieldname: "subject", label: __("Subject"), default: s.subject, read_only: 1 },
		],
		primary_action_label: __("Send Mail"),
		async primary_action(values) {
			const sent = await frappe.xcall("emp_tracking.ftth_mail.send_work_order_mail", {
				name: frm.doc.name,
				recipients: values.recipients,
			});
			d.hide();
			frappe.show_alert({ message: __("Mail sent to {0}", [sent.join(", ")]), indicator: "green" });
			frm.reload_doc();  // shows the "mailed to" note in the timeline
		},
		secondary_action_label: after_first_save ? __("Not now") : __("Cancel"),
		secondary_action() {
			d.hide();
		},
	});
	d.show();
}

// Date: 2026-12-19
// The Billing tab is for Accounts only (user: "dont show billing tab to anyone except accounts"; was
// hidden from Project Head only): shown to Accounts User / Accounts Manager / System Manager, the same
// roles as ftth_stages.BILLING_ROLES, which alone may read its fields on the server.
// 2026-12-26: + Management (user's sheet: Dashrath Yewale edits the billing fields)
const BILLING_ROLES = ["System Manager", "Accounts User", "Accounts Manager", "Management"];
function hide_billing_tab(frm) {
	const allowed = BILLING_ROLES.some((role) => frappe.user.has_role(role));
	// 2026-12-23: through set_block_hidden, as tabs are not in fields_dict (this never ran before; the tab
	// was hidden only because its fields are on levels the user may not read)
	if (!allowed) set_block_hidden(frm, "tab_billing", true);
}

// Date: 2026-12-19
// History tab (user: "make history tab for overhead work order too"): who did what and when, by day,
// from ftth/wo_history.get_work_order_history: created, each Stage move, and every change such as
// Vendor / Fiber Team / Splicer 1-4 / Assistant Splicer 1-4 assigned or reassigned (old -> new).
// Same look as the NOC complaint's History tab; loaded on every refresh, as there.
function render_wo_history(frm) {
	const field = frm.fields_dict.history_html;
	if (!field || frm.is_new()) return;
	const esc = frappe.utils.escape_html;
	field.$wrapper.html(`<div class="text-muted">${__("Loading history...")}</div>`);
	// 2026-12-23: the KMZ files (current + old ones kept on re-upload; user: "keep old in history tab") on top
	const kmz = frappe.xcall("emp_tracking.ftth.kmz_versions.kmz_files", { work_order: frm.doc.name }, "GET")
		.then((rows) => kmz_files_html(rows || []), () => "");
	frappe.call({ method: "emp_tracking.ftth.wo_history.get_work_order_history", args: { work_order: frm.doc.name } })
		.then(async (r) => {
			const events = r.message || [];
			const kmz_html = await kmz;
			if (!events.length) {
				field.$wrapper.html(`${kmz_html}<div class="text-muted">${__("No history yet.")}</div>`);
				return;
			}
			let day = null;
			const html = events.map((ev) => {
				const d = ev.on.slice(0, 10);
				const head = d !== day ? `<h5 class="mt-3 mb-2">${esc(frappe.datetime.str_to_user(d))}</h5>` : "";
				day = d;
				const time = esc(frappe.datetime.str_to_user(ev.on).split(" ").slice(1).join(" "));
				let what = __("Edited");
				if (ev.kind === "created") what = `<b>${__("Work order created")}</b>`;
				else if (ev.kind === "stage") what = `<b>${esc(__(ev.stage_from || "—"))} → ${esc(__(ev.stage_to || ""))}</b>`;
				const changes = (ev.changes || []).map((c) =>
					`<li><span class="text-muted">${esc(c[0])}:</span> ${esc(c[1] || "")}${c[1] ? " → " : ""}${esc(c[2] || "")}</li>`).join("");
				return `${head}<div class="d-flex mb-2" style="gap:12px">
					<div class="text-muted" style="min-width:70px">${time}</div>
					<div><div>${what} <span class="text-muted">· ${esc(ev.user_name || ev.user || "")}</span></div>
					${changes ? `<ul class="small mb-0 pl-3">${changes}</ul>` : ""}</div></div>`;
			}).join("");
			field.$wrapper.html(`${kmz_html}<div class="wo-history">${html}</div>`);
		});
}

// Date: 2026-12-23
// "KMZ files" list for the History tab: every KMZ File of the work order, newest first, the one in the KMZ
// File field marked "Current", the others "Old" (kept by ftth/kmz_versions.py when the field is cleared).
function kmz_files_html(rows) {
	if (!rows.length) return "";
	const esc = frappe.utils.escape_html;
	const items = rows.map((r) => `<li class="mb-1">
		<a href="${esc(encodeURI(r.file_url))}" target="_blank" rel="noopener">${esc(r.file_name || r.file_url)}</a>
		<span class="indicator-pill ${r.current ? "green" : "gray"} ml-1">${r.current ? __("Current") : __("Old")}</span>
		<span class="text-muted small"> · ${esc(frappe.datetime.str_to_user(r.creation))} · ${esc(r.owner_name || r.owner)}</span></li>`).join("");
	return `<div class="mb-4"><h5 class="mb-2">${__("KMZ files")}</h5><ul class="pl-3 mb-0">${items}</ul></div>`;
}

// Date: 2026-12-23
// Indian financial year (April-March) of a "YYYY-MM-DD" date, as on the billing sheet: 2023-03-01 -> "2022-23".
// Same as logic.financial_year().
function financial_year(date) {
	if (!date) return null;
	const [year, month] = String(date).split("-").map(Number);
	const start = month >= 4 ? year : year - 1;
	return `${start}-${String(start + 1).slice(-2)}`;
}

// Date: 2026-12-23
// Payments Received (user: "we should get history of this too like how much paid how much remaining"): Final Amount
// = Base + GST, Amount Received = total of the rows, Amount Pending = Final - Received (not below 0), and with rows
// the Payment Status follows them (all in -> Fully Received, part -> Partially Received; "Cancelled/ Written Off"
// is kept). Same as logic.final_amount / payment_totals, which the server applies on save.
function update_payment_totals(frm) {
	const d = frm.doc;
	const has_amount = d.base_amount || d.gst_amount;
	const final = has_amount ? flt(d.base_amount) + flt(d.gst_amount) : null;
	const rows = d.payments || [];
	const received = flt(rows.reduce((sum, r) => sum + flt(r.amount), 0), 2);
	const values = { amount_received: received, amount_pending: final === null ? null : flt(Math.max(final - received, 0), 2) };
	if (final !== null) values.final_amount = final;
	if (rows.length && received > 0 && d.payment_status !== "Cancelled/ Written Off") {
		values.payment_status = final && received >= final ? "Fully Received" : "Partially Received";
	}
	for (const [field, value] of Object.entries(values)) {
		if (d[field] !== value) frm.set_value(field, value);
	}
}

// Date: 2026-12-30
// Team (Vendor) beside the Area Manager (user: "here I told you to add a field name team in which the vendor will be
// displayed of that particular area"). The doctype does not mark it read only, because Frappe hides read-only fields
// while they are empty, so the field was missing on new work orders and wherever no vendor is mapped.
// 2026-12-30 (later): a drop-down (user: "if not picked automatically then at least give list of vendors"). One vendor
// mapped to the GIS's Team Area: filled and locked. Several: pick one of them (the list shows only those). None: pick
// from every active vendor. The server keeps to the same rule on save (set_vendor_team).
// 2026-12-30 (later): the list is OH Vendors, mapped by OH Vendor > Team Area (user: "here vendor ke naam not fiber
// team"); it was Fiber Teams.
// 2026-12-30 (later): FTTH Master Data first (user: "B end in master data is mapped to vendors"): the vendors its rows
// name for this GIS node / B End. One: filled when empty, still changeable (not locked); several: pick one of them.
// The Team Area mapping (locked when one) only when Master Data names none.
// frm.__vendor_mapped / __vendor_source: the vendors to choose from and where they came from (vendor_team_for_gis),
// loaded once per GIS + B End (frm.__vendor_key).
function vendor_key(frm) {
	return [frm.doc.gis || "", frm.doc.final_b_end || frm.doc.new_b_end || frm.doc.b_end || ""].join("|");
}

async function load_vendor_candidates(frm) {
	const r = await frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.vendor_team_for_gis", {
		gis: frm.doc.gis || null,
		b_end: frm.doc.final_b_end || frm.doc.new_b_end || frm.doc.b_end || null,
	});
	frm.__vendor_key = vendor_key(frm);
	frm.__vendor_mapped = r.mapped || [];
	frm.__vendor_source = r.source || "";
	return r;
}

async function show_vendor_team(frm) {
	const field = frm.fields_dict.vendor_team;
	if (!field) return;
	const has_key = vendor_key(frm) !== "|";
	if (has_key && frm.__vendor_key !== vendor_key(frm)) await load_vendor_candidates(frm);
	const mapped = has_key ? frm.__vendor_mapped || [] : [];
	const from_master = frm.__vendor_source === "master";
	const one = !from_master && mapped.length === 1 && frm.doc.vendor_team === mapped[0];
	frm.set_df_property("vendor_team", "read_only", one ? 1 : 0);
	frm.set_query("vendor_team", () => (mapped.length > 1
		? { filters: { name: ["in", mapped] } }
		: { filters: { is_active: 1 } }));
	if (!one && field.$input) {
		field.$input.attr("placeholder", !has_key
			? __("Pick the GIS first, or choose the vendor")
			: mapped.length > 1
				? (from_master ? __("Choose one of the vendors Master Data has for this B End") : __("Choose one of this area's vendors"))
				: __("No vendor mapped to this area: choose one"));
	}
}

// 2026-12-30: GIS or a B End changed: the vendors again (same rule as the server's set_vendor_team on save)
async function refill_vendor_team(frm) {
	const r = await load_vendor_candidates(frm);
	if (r.vendor_team && (r.source === "area" || !frm.doc.vendor_team)) {
		await frm.set_value("vendor_team", r.vendor_team);
	} else if (frm.__vendor_mapped.length > 1 && !frm.__vendor_mapped.includes(frm.doc.vendor_team)) {
		await frm.set_value("vendor_team", "");
	}
	show_vendor_team(frm);
}

// Date: 2026-12-30
// "Use this vendor in master data too?" (user: "if someone enters the vendor name while filling the work order ...
// it should ask, should we use the same vendor in master data or not"). After a save with a changed Vendor
// (ibd_team), if the site's FTTH Master Data row has another or no vendor, ask; Yes writes it there
// (emp_tracking.vendor_master). Asked a moment after the save, so it comes after the Send / mail questions.
// 2026-12-30 (later): Team (Vendor) too, into the Master Data's "Team" column (user: "this is not asking if want to
// change in master also?" on Team (Vendor)). `field` = ibd_team or vendor_team; when the site has no Master Data
// row, a short note says so instead of staying silent.
async function ask_vendor_master(frm, field) {
	const r = await frappe.xcall("emp_tracking.vendor_master.vendor_master_check",
		{ doctype: frm.doctype, name: frm.doc.name, field });
	const label = __(frappe.meta.get_label(frm.doctype, field, frm.doc.name));
	if (r && r.no_master) {
		frappe.show_alert({ message: __("{0}: this site has no FTTH Master Data row, so nothing to update there.", [label]),
			indicator: "orange" }, 7);
		return;
	}
	if (!r || !r.master) return;
	const esc = frappe.utils.escape_html;
	// resolves on Yes, No or the X (Frappe calls the reject action on hide), so the next question follows
	await new Promise((resolve) => {
		frappe.confirm(
			__("Use {0} {1} for this site in {2} ({3}), column {4}, too? It has {5} there now.", [
				label, `<b>${esc(r.vendor)}</b>`, __(r.master), esc(r.master_name), __(r.label),
				r.current ? `<b>${esc(r.current)}</b>` : __("nothing")]),
			async () => {
				await frappe.xcall("emp_tracking.vendor_master.vendor_master_apply",
					{ doctype: frm.doctype, name: frm.doc.name, field }, "POST");
				frappe.show_alert({ message: __("{0} saved in {1} {2}", [label, __(r.master), r.master_name]), indicator: "green" });
				resolve();
			},
			resolve
		);
	});
}

frappe.ui.form.on("FTTH Work Order", {
	// 2026-12-30: Vendor / Team (Vendor) changed: ask about master data once the work order is saved
	ibd_team(frm) {
		(frm.__ask_vendor_master = frm.__ask_vendor_master || new Set()).add("ibd_team");
	},
	vendor_team(frm) {
		(frm.__ask_vendor_master = frm.__ask_vendor_master || new Set()).add("vendor_team");
	},
	after_save(frm) {
		const fields = [...(frm.__ask_vendor_master || [])];
		frm.__ask_vendor_master = null;
		if (!fields.length) return;
		// one question after the other (Vendor first, then Team (Vendor))
		setTimeout(async () => {
			for (const f of ["ibd_team", "vendor_team"].filter((x) => fields.includes(x))) await ask_vendor_master(frm, f);
		}, 800);
	},
});

// 2026-12-30: a changed B End (any of the three) can change FTTH Master Data's vendors for Team (Vendor). A block of
// its own, so the existing b_end / new_b_end handlers further down keep working.
frappe.ui.form.on("FTTH Work Order", {
	b_end: (frm) => refill_vendor_team(frm),
	new_b_end: (frm) => refill_vendor_team(frm),
	final_b_end: (frm) => refill_vendor_team(frm),
});

// Date: 2026-12-31
// Manager (Login) / Area Manager (Login) shown at once, not only after saving (user: "this should be auto filled",
// "still not coming" on a new work order). The server's logins_for uses the same rules as the save. A changed
// Manager / Area Manager looks its login up again (as the save does); otherwise only an empty login is filled, and
// a saved work order is left alone on opening (the patch / refill_logins keep those filled; no "Not Saved" mark).
async function fill_logins(frm, changed) {
	if (!frm.is_new() && !changed) return;
	const want = (f) => (changed ? changed === f.replace("_user", "") : !frm.doc[f]);
	if (!want("manager_user") && !want("area_manager_user")) return;
	const r = await frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.logins_for", {
		manager: frm.doc.manager || null,
		area_manager: frm.doc.area_manager || null,
		gis: frm.doc.gis || null,
	});
	const values = {};
	for (const f of ["manager_user", "area_manager_user"]) {
		if (want(f) && (r[f] || changed) && (frm.doc[f] || "") !== (r[f] || "")) values[f] = r[f] || "";
	}
	if (Object.keys(values).length) await frm.set_value(values);
}

frappe.ui.form.on("FTTH Work Order", {
	refresh: (frm) => fill_logins(frm, null),
	manager: (frm) => fill_logins(frm, "manager"),
	area_manager: (frm) => fill_logins(frm, "area_manager"),
	// the GIS fills Manager / Area Manager a moment later (fetch and the gis handler above)
	gis: (frm) => setTimeout(() => fill_logins(frm, null), 1200),
});

frappe.ui.form.on("FTTH Payment", {
	amount(frm) {
		update_payment_totals(frm);
	},
});

// Date: 2026-12-23
// An empty Billing Year shows its default as soon as the form opens (user, after it came only on save: "still did
// not came"): the HOTO Date's financial year, else this year's once the work order is with Accounts. Put in the
// document directly (not set_value), so opening a work order does not mark it "Not Saved"; the next save stores
// it, and set_billing_year on the server works out the same value anyway.
const BILLING_YEAR_STAGES = [AT_HOTO_STAGE, "Billing by Accounts", "Closed"];
function show_default_billing_year(frm) {
	if (frm.is_new() || frm.doc.billing_year) return;
	if (!frm.doc.hoto_date && !BILLING_YEAR_STAGES.includes(frm.doc.stage)) return;
	frm.doc.billing_year = financial_year(frm.doc.hoto_date || frappe.datetime.get_today());
	frm.refresh_field("billing_year");
}

// Date: 2026-12-19
// "Mail approval (Planning)" section not shown to an Area Manager (user: "dont show mail approval
// thing to area manager"); it is Project Head / Planning's part. Someone who also holds one of
// MAIL_ROLES still sees it. Only hidden in the form: its fields stay readable (level 1).
const MAIL_ROLES = ["System Manager", "Project Head", "FTTH Manager", "FTTH User"];
function hide_mail_approval(frm) {
	const area_manager = frappe.user.has_role("Area Manager") && !MAIL_ROLES.some((role) => frappe.user.has_role(role));
	if (area_manager && frm.fields_dict.sb_mail) frm.set_df_property("sb_mail", "hidden", 1);
}

frappe.ui.form.on("FTTH Work Order", {
	setup(frm) {
		// 2026-12-10: an unsaved change hides the Send button until the work order is saved again
		$(frm.wrapper).on("dirty", () => setTimeout(() => set_send_button(frm), 0));
		frm.set_query("gis", () => ({ filters: { is_active: 1 } }));
		frm.set_query("ibd_team", () => ({ filters: { is_active: 1 } }));
		frm.set_query("fiber_team", () => ({ filters: { is_active: 1 } }));
		// 2026-12-23: Work Status / Issue is a master now (FTTH Work Status); disabled ones are not offered
		frm.set_query("issue_type", () => ({ filters: { enabled: 1 } }));
		const staff = (types) => () => ({ filters: { is_active: 1, staff_type: ["in", types] } });
		frm.set_query("assistant_splicer", staff(["Assistant Splicer", "Splicer"]));
		// 2026-12-04: teams 1-4; "Rider" is called Assistant Splicer now (Field Staff typed Rider still listed)
		// 2026-12-19: only Employees by Designation (user: "it should take employee only whose designation is
		// splicer"): Splicer 1-4 = Designation Splicer, Assistant Splicer 1-4 = Assistant to the Splicer.
		// Their Field Staff records are kept by emp_tracking/field_staff_sync.py.
		const by_designation = (designations) => () => ({
			query: "emp_tracking.field_staff_sync.splicer_query",
			filters: { designations },
		});
		SPLICING_TEAM_FIELDS.forEach(([s, a]) => {
			frm.set_query(s, by_designation(["Splicer"]));
			frm.set_query(a, by_designation(["Assistant to the Splicer", "Assistant Splicer"]));
		});
		frm.set_query("end_point", () => ({ filters: frm.doc.gis ? { gis: ["in", [frm.doc.gis, ""]] } : {} }));
		frm.set_query("b_end_point", () => ({ filters: frm.doc.gis ? { gis: ["in", [frm.doc.gis, ""]] } : {} }));
		frm.set_query("kmz_route", () =>
			frm.doc.gis ? { filters: [["KMZ Route", "gis", "in", [frm.doc.gis, ""]]] } : {}
		);
		// 2026-12-04: B End Location suggestions while typing; any other name may still be typed
		frm.set_query("b_end", () => ({ query: "emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.b_end_choices" }));
		if (frm.fields_dict.b_end) frm.fields_dict.b_end.df.ignore_validation = 1;
	},

	// 2026-12-19: the Issue Reason choices follow Issue At
	issue_at(frm) {
		set_issue_reason_options(frm, true);
	},

	// 2026-12-22: a Clear Site gets only the progress choices in Work Status / Issue
	site_status(frm) {
		set_issue_type_options(frm, true);
	},

	// Date: 2026-12-30
	// GIS picked or changed: Team (Vendor) of its Team Area at once (the server sets the same on save).
	// 2026-12-30 (later): one mapped vendor fills it; with several, a pick outside them is cleared; with none, a pick
	// stays (show_vendor_team then offers the list).
	// 2026-12-30 (later): FTTH Master Data's vendors of the B end first (refill_vendor_team)
	async gis(frm) {
		await refill_vendor_team(frm);
	},

	refresh(frm) {
		show_section_name(frm);  // 2026-12-14: Section Name shown before saving
		set_issue_reason_options(frm, false);  // 2026-12-19
		set_issue_type_options(frm, false);  // 2026-12-22
		tint_sections(frm);  // 2026-12-23: light colour per section
		show_vendor_team(frm);  // 2026-12-30: Team (Vendor) visible even while empty
		live_fiber_used(frm);  // 2026-12-23: Fiber Used (A−B) and the Distance Used values while typing
		// 2026-12-23: the Billing Year the saved HOTO Date gives (or this year's), so hoto_date() knows the default
		frm.__billing_year_default = financial_year(frm.doc.hoto_date || frappe.datetime.get_today());
		show_default_billing_year(frm);  // 2026-12-23: user "still did not came" (it was filled only on save)
		// 2026-12-23: Survey Distance = Planning Distance while it is empty (work orders at Survey only)
		if (!frm.is_new() && (frm.doc.stage || "Survey by Area Manager") === "Survey by Area Manager") {
			default_survey_distance(frm);
		}
		show_stage_tabs(frm);  // 2026-12-21: before hide_billing_tab, which may hide Billing again
		hide_billing_tab(frm);  // 2026-12-19
		hide_mail_approval(frm);  // 2026-12-19
		render_wo_history(frm);  // 2026-12-19: History tab
		// 2026-12-04: work held until the A end permission is Yes
		if (frm.doc.a_end_permission === "No") {
			// 2026-12-10: "No" stops the work order (user: "if said No permission for A end then stop further process")
			// 2026-12-14: entry stops at that field: everything after it is locked
			frm.set_intro(STOPPED_INTRO, "red");
		} else if (a_end_blocked(frm.doc)) {
			frm.set_intro(__("A End Permission is not answered: this work order goes no further until it is Yes."), "red");
		}
		proof_files_notice(frm);  // 2026-12-04
		survey_distance_notice(frm);  // 2026-12-19
		splicing_check_notice(frm);  // 2026-12-23: Area Manager checks the splicing photos, then sends
		show_splicing_teams(frm);  // 2026-12-04
		if (frm.doc.has_warnings && frm.doc.warnings) {
			const items = frm.doc.warnings
				.split("\n")
				.map((w) => `<li>${frappe.utils.escape_html(w)}</li>`)
				.join("");
			frm.set_intro(`<b>${__("Please check")}</b><ul style="margin:4px 0 0">${items}</ul>`, "red");
		}
		if (frm.doc.latitude && frm.doc.longitude) {
			frm.add_custom_button(
				__("End Location"),
				() => window.open(ftth.maps_url(frm.doc.latitude, frm.doc.longitude)),
				__("Open in Maps")
			);
		}
		if (frm.doc.latitude && frm.doc.b_end_latitude) {
			frm.add_custom_button(
				__("Route B End → End"),
				() => window.open(ftth.directions_url(frm)),
				__("Open in Maps")
			);
		}
		ftth.show_route_distance(frm);
		ftth.route_edit_button(frm);  // 2026-12-15: edit the KMZ route from the Route Map itself
		set_send_button(frm);
		// 2026-12-10: mail the work order to anyone, any time
		if (!frm.is_new()) frm.add_custom_button(__("Mail Work Order"), () => mail_dialog(frm, false));
		// 2026-12-22: Route Map as a .kmz (user: "give option to download kmz"); server builds it from the
		// saved Route Map (ftth_work_order.download_kmz), read permission is enough
		if (!frm.is_new() && frm.doc.route_map) frm.add_custom_button(__("Download KMZ"), () => ftth.download_kmz(frm));
		// 2026-12-10: "Approve KMZ" only for the Project Head, with a KMZ, from Final Details on, once
		// (same rules as ftth_work_order.approve_kmz). 2026-12-14: rule moved to approve_kmz_visible(),
		// applied by lock_stopped_entry, which also locks every field after a "No" A End Permission.
		lock_stopped_entry(frm);
		const go = (label, doctype, name) =>
			name && frm.add_custom_button(label, () => frappe.set_route("Form", doctype, name), __("Connected"));
		if (!frm.is_new()) {
			go(__("GIS Node"), "GIS Node", frm.doc.gis);
			go(__("Link Register"), "FTTH Link", frm.doc.ftth_link);
			go(__("KMZ Route"), "KMZ Route", frm.doc.kmz_route);
			go(__("End KMZ Pin"), "KMZ Point", frm.doc.end_point);
			go(__("B End KMZ Pin"), "KMZ Point", frm.doc.b_end_point);
			go(__("Import"), "FTTH Import", frm.doc.ftth_import);
		}
	},

	// 2026-10-29: "Extract & Fill" button under the pasted WO message.
	// 2026-12-02: one run at a time; a second click while the master lookups were still running
	// filled the form twice and showed every message twice.
	async extract_data(frm) {
		if (frm.__extracting) return;
		frm.__extracting = true;
		try {
			await extract_and_fill(frm);
		} finally {
			frm.__extracting = false;
		}
	},

	// 2026-12-02: Company Engineer / Area Manager can be typed over (fetch only if empty), so a
	// changed GIS refills them here from the new GIS Node.
	async gis(frm) {
		if (!frm.doc.gis) return;
		const fields = ["company_engineer", "company_engineer_no", "area_manager", "area_manager_no"];
		const { message: v } = await frappe.db.get_value("GIS Node", frm.doc.gis, fields);
		if (v) await frm.set_value(Object.fromEntries(fields.map((f) => [f, v[f] || ""])));
	},

	wo_number(frm) {
		if (!frm.doc.wo_number) return;
		frappe
			.call("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.preview_wo_number", {
				wo_number: frm.doc.wo_number,
			})
			.then(({ message: m }) => {
				if (!m) return;
				frm.set_value({
					wo_id: m.wo_id,
					wo_date: m.wo_date,
					segment: m.segment,
					building_type: m.building_type,
				});
				if (!frm.doc.wo_received_date && m.wo_date) frm.set_value("wo_received_date", m.wo_date);
				if (m.existing && m.existing !== frm.doc.name) {
					frappe.msgprint({
						title: __("Already exists"),
						indicator: "orange",
						message: __("WO {0} is already saved as {1}.", [
							m.wo_id,
							`<a href="/app/ftth-work-order/${encodeURIComponent(m.existing)}">${m.existing}</a>`,
						]),
					});
				}
			});
	},

	end_lat_long(frm) {
		const [lat, lon] = ftth.parse_lat_long(frm.doc.end_lat_long);
		frm.set_value({ latitude: lat, longitude: lon });
	},

	b_end_lat_long(frm) {
		// 2026-12-23: a readable New B End Lat, Long (B End Issue) wins, as in logic.derive
		if (frm.doc.b_end_issue && ftth.parse_lat_long(frm.doc.new_b_end_lat_long)[0] !== null) return;
		const [lat, lon] = ftth.parse_lat_long(frm.doc.b_end_lat_long);
		frm.set_value({ b_end_latitude: lat, b_end_longitude: lon });
	},

	// 2026-12-02: a KMZ pin picked on the form puts its coordinates in the Lat, Long right away
	end_point(frm) {
		fill_from_pin(frm, "end_point", "end_lat_long");
	},
	b_end_point(frm) {
		fill_from_pin(frm, "b_end_point", "b_end_lat_long");
	},

	// 2026-12-02: B End typed / extracted -> its coordinates from the master (ODF words ignored)
	// 2026-12-14: and the Section Name follows the ends before saving (fill_section_name)
	b_end(frm) {
		fill_b_end_lat_long(frm);
		fill_section_name(frm);
	},
	new_b_end(frm) {
		fill_b_end_lat_long(frm);
		fill_section_name(frm);
	},
	end_location(frm) {
		fill_section_name(frm);
	},

	b_end_issue(frm) {
		frm.toggle_reqd("new_b_end", frm.doc.b_end_issue);
		set_b_end_coordinates(frm);  // 2026-12-23
	},
	// 2026-12-23: the new B end's coordinates move the Route Map's B end (logic.derive does the same on save)
	new_b_end_lat_long(frm) {
		set_b_end_coordinates(frm);
	},

	// 2026-12-04: Nearest ODF / JC typed -> its building is the B End Location (can be changed after)
	async nearest_odf(frm) {
		if (!frm.doc.nearest_odf) return;
		const name = await frappe.xcall(
			"emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.b_end_from_nearest_odf",
			{ nearest_odf: frm.doc.nearest_odf }
		);
		if (name && name !== frm.doc.b_end) {
			await frm.set_value("b_end", name);
			frappe.show_alert({ message: __("B End Location: {0} (from Nearest ODF)", [frappe.utils.escape_html(name).bold()]), indicator: "blue" });
		}
	},
	// 2026-12-15: the KMZ section's "Draw Route on Map" button (draw_kmz_route, 2026-12-10) was removed;
	// the route is drawn from the "Edit KMZ route" button on the Route Map (ftth.route_edit_button).

	// 2026-12-10: Project Head approves the KMZ; the approval date becomes the Work Completed Date
	approve_kmz(frm) {
		if (frm.is_dirty()) {
			frappe.msgprint(__("Save the work order first, then approve the KMZ."));
			return;
		}
		// 2026-12-31: a Work Completed Date already set (by the Area Manager's send to the Project Head) is kept
		const has_date = !!frm.doc.work_completed_date;
		frappe.confirm(
			has_date
				? __("Approve the KMZ? Today ({0}) becomes the KMZ Approved Date. The Work Completed Date stays {1}.",
					[frappe.datetime.str_to_user(frappe.datetime.get_today()), frappe.datetime.str_to_user(frm.doc.work_completed_date)])
				: __("Approve the KMZ? Today ({0}) becomes the KMZ Approved Date and the Work Completed Date of this work order.",
					[frappe.datetime.str_to_user(frappe.datetime.get_today())]),
			async () => {
				// 2026-12-23: "POST" before the options (xcall's third argument is the HTTP method; see send_work_order)
				await frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.approve_kmz",
					{ name: frm.doc.name }, "POST", { freeze: true });
				await frm.reload_doc();
				frappe.show_alert({ message: has_date ? __("KMZ approved.") : __("KMZ approved. Work Completed Date set."),
					indicator: "green" });
			}
		);
	},

	// 2026-12-10: remember a first save, so after_save can ask about the mail
	before_save(frm) {
		frm.__first_save = frm.is_new();
		frm.__sent_before = [frm.doc.stage, cint(frm.doc.stage_sent)];  // 2026-12-23: testing switch
	},
	// 2026-12-21: no "Send to ...?" popup after Save any more; the "Send to ..." button asks instead
	// (confirm_send). A first save still asks about the work order mail.
	after_save(frm) {
		// 2026-12-23: testing: a Save that sent the work order on by itself (Fiber Team chosen, Route Video,
		// Splicer) also asks who to notify
		const [stage, sent] = frm.__sent_before || [];
		if (!frm.__first_save && test_notify_on(frm) && cint(frm.doc.stage_sent) &&
			(stage !== frm.doc.stage || !sent)) {
			ask_test_notify(frm, []);
		}
		const first = frm.__first_save;
		frm.__first_save = false;
		// a first save still asks about the work order mail; 2026-12-23: after the send question, if any
		const mail = () => first && mail_dialog(frm, true);
		if (offer_send_to_area_manager(frm, mail)) return;  // 2026-12-23
		mail();
	},

	// 2026-12-04: the Save button and the notice follow the permission answer
	a_end_permission(frm) {
		set_send_button(frm);
		if (!a_end_blocked(frm.doc)) frm.set_intro("");
		// 2026-12-14: "No" locks every field after it at once; Yes / blank opens them again
		if (frm.doc.a_end_permission === "No") frm.set_intro(STOPPED_INTRO, "red");
		lock_stopped_entry(frm);
	},

	// 2026-12-19: Fiber Team opens once the Survey Distance is filled (lock_fiber_team)
	survey_distance(frm) {
		if (frm.doc.a_end_permission !== "No") lock_fiber_team(frm);
		set_eff_distances(frm, frm.doc);  // 2026-12-23: Distance Used values (also when set by code)
	},

	// 2026-12-23: Survey Distance follows the Planning Distance (default_survey_distance)
	planning_distance(frm) {
		default_survey_distance(frm);
		set_eff_distances(frm, frm.doc);  // 2026-12-23
	},
	// 2026-12-23: KMZ Done ticked as soon as a KMZ File is uploaded, unticked when it is removed (user: "after
	// uploading the KMZ file, the KMZ done field should get ticked automatically"); the server does the same
	// on save (set_kmz_done_from_file)
	kmz_file(frm) {
		frm.set_value("kmz_done", frm.doc.kmz_file ? 1 : 0);
	},

	// 2026-12-23: Billing Year = the HOTO Date's financial year as soon as the date is picked (user: "should come
	// default"), when it is empty or still the default; a year typed by Accounts is kept. Same rule on save
	// (set_billing_year in ftth_work_order.py).
	// 2026-12-23: Final Amount (and so Amount Pending) while typing; it showed ₹0.00 until saved
	base_amount(frm) {
		update_payment_totals(frm);
	},
	gst_amount(frm) {
		update_payment_totals(frm);
	},
	payments_remove(frm) {
		update_payment_totals(frm);
		// the last payment row deleted: the status the rows gave no longer holds (same on save, set_payment_totals)
		if (!(frm.doc.payments || []).length && ["Partially Received", "Fully Received"].includes(frm.doc.payment_status)) {
			frm.set_value("payment_status", "Awaiting Payment");
		}
	},

	hoto_date(frm) {
		const fy = financial_year(frm.doc.hoto_date);
		if (fy && (!frm.doc.billing_year || frm.doc.billing_year === frm.__billing_year_default)) {
			frm.set_value("billing_year", fy);
			frm.__billing_year_default = fy;
		}
	},

	// 2026-12-23: Final / Shared Distance Used on a change by paste or code (typing: live_fiber_used)
	final_distance(frm) {
		set_eff_distances(frm, frm.doc);
	},
	distance_shared(frm) {
		set_eff_distances(frm, frm.doc);
	},
	// 2026-12-23: Distance Issue ticked -> Survey Distance 0, so the Area Manager enters the real one;
	// unticked -> back to the Planning Distance
	distance_issue(frm) {
		if (frm.doc.distance_issue) frm.set_value("survey_distance", 0);
		else default_survey_distance(frm);
	},

	// 2026-12-23: Fiber Used (A−B) also on a change by paste / Extract & Fill (live_fiber_used covers typing)
	fiber_reading_a(frm) {
		set_fiber_used(frm, frm.doc.fiber_reading_a, frm.doc.fiber_reading_b);
	},
	fiber_reading_b(frm) {
		set_fiber_used(frm, frm.doc.fiber_reading_a, frm.doc.fiber_reading_b);
	},

	splicing_snap_a: (frm) => frm.trigger("auto_tick_snaps"),
	splicing_snap_b: (frm) => frm.trigger("auto_tick_snaps"),
	auto_tick_snaps(frm) {
		if (frm.doc.splicing_snap_a && frm.doc.splicing_snap_b) frm.set_value("splicing_snaps_done", 1);
	},
	// 2026-12-04: the Fiber Team's uploaded Route Video ticks Route Video Taken (logic.derive does it on save too)
	route_video(frm) {
		if (!frm.doc.route_video) return;
		const ticked = frm.set_value("route_video_done", 1);
		// 2026-12-21: at Fiber Work the upload saves at once, and the server then sends the work order back
		// to the Area Manager (auto_send_splicer; user: "once they will upload the video, send it back to
		// area manager"). The server says where it went. Elsewhere the video waits for a normal Save.
		// 2026-12-21 (later): also at Fiber Team Assignment (the Area Manager chose the team but did not send it)
		const fiber_stages = ["Fiber Team Assignment by Area Manager", "Fiber Work by Fiber Team"];
		if (!frm.is_new() && fiber_stages.includes(frm.doc.stage)) {
			ticked.then(() => frm.save());
		}
	},
});
