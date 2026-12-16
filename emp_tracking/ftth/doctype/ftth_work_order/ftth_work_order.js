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
};
const FIBER_TYPES = ["12F", "24F", "48F", "96F"];

// Date: 2026-12-02
// Vendor / IBD team from the greeting: "Hi NILAM ENTERPRISES team," -> "NILAM ENTERPRISES".
function get_vendor(text) {
	const match = text.match(/^\W*(?:hi|hello|dear)\s+(.+?)\s+team\b/im);
	return match ? match[1].trim() : null;
}

// Date: 2026-12-02
// The IBD Team record for a vendor name: same name (case does not matter), else the only active
// team whose name starts with it (the master has spellings like "... ENTERPRISESS").
async function find_ibd_team(vendor) {
	const exact = await frappe.db.get_value("IBD Team", { team_name: vendor }, "name");
	if (exact.message && exact.message.name) return exact.message.name;
	const like = await frappe.db.get_list("IBD Team", {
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

// Date: 2026-10-29
// City from the MWO No: the part after the state ("...-Maharashtra/PUNE/Capex/..." -> "Pune").
function get_city(wo) {
	const part = ((wo || "").split("/")[1] || "").trim();
	if (!/^[A-Za-z ]{3,}$/.test(part)) return null;
	return part.toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase());
}

// Date: 2026-12-02
// Vendor named in the MWO but not in the IBD Team master: ask to create it (and fill it in), for
// users allowed to create IBD Teams; others get it listed under "Not found in master".
function ask_create_ibd_team(frm, vendor, not_found) {
	const name = frappe.utils.escape_html(vendor).bold();
	if (!frappe.model.can_create("IBD Team")) {
		not_found.push(__("IBD Team / Vendor {0}", [name]));
		return;
	}
	frappe.confirm(
		__("IBD Team / Vendor {0} is not in the master. Create it now?", [name]),
		async () => {
			const doc = await frappe.db.insert({ doctype: "IBD Team", team_name: vendor, is_active: 1 });
			await frm.set_value("ibd_team", doc.name);
			frappe.show_alert({ message: __("IBD Team {0} created", [name]), indicator: "green" });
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
const STOPPED_OPEN_FIELDS = ["a_end_permission", "a_end_photo", "site_status", "issue_type",
	"rework_required_date", "issue_detail", "next_action"];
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

// Date: 2026-12-14
// Lock / unlock the fields after A End Permission, and hide the KMZ buttons while it is "No".
function lock_stopped_entry(frm) {
	const stopped = frm.doc.a_end_permission === "No";
	stopped_fields(frm).forEach((df) => frm.set_df_property(df.fieldname, "read_only", stopped ? 1 : 0));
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
const KMZ_APPROVAL_STAGES = ["Final Details by Project Head", "AT & HOTO by Project Head", "Billing by Accounts"];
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
	"AT & HOTO by Project Head": "Project Head",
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
		if (!(doc.at_status === "Done" && doc.hoto_date)) return "AT & HOTO by Project Head";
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
		// a new work order is saved unsent: the first Send tells the people at its stage
		const owner = STAGE_OWNERS[saved];
		return !doc.stage_sent && owner ? __("Send to {0}", [__(owner)]) : null;
	}
	if (next === "Cancelled") return __("Cancel Work Order");
	if (next === "Closed") return __("Close Work Order");
	if (saved === "Final Details by Project Head") return __("Mark RFS Done");
	const owner = STAGE_OWNERS[next];
	return owner && owner !== STAGE_OWNERS[saved] ? __("Send to {0}", [__(owner)]) : null;
}

function set_send_button(frm) {
	if (frm.__send_label) {
		frm.remove_custom_button(frm.__send_label);
		frm.__send_label = null;
	}
	if (frm.is_new() || frm.is_dirty() || !frm.doc.stage) return;
	const label = send_label(frm.doc);
	if (!label) return;
	frm.__send_label = label;
	// 2026-12-15: drop Frappe's btn-default too; with both classes the hover turned the button light
	// grey under white text, so the label vanished.
	frm.add_custom_button(label, () => send_work_order(frm)).removeClass("btn-default").addClass("btn-primary");
}

// Date: 2026-12-10
// Moves the saved work order to its next stage on the server (send_to_next_stage), which tells the
// next person (bell / WhatsApp, and the new work order mail on the first Send).
async function send_work_order(frm) {
	if (frm.is_dirty()) {
		frappe.msgprint(__("Save your changes first, then send."));
		return;
	}
	const stage = await frappe.xcall(
		"emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.send_to_next_stage",
		{ name: frm.doc.name },
		{ freeze: true }
	);
	await frm.reload_doc();
	frappe.show_alert({ message: __("Sent. Stage: {0}", [__(stage)]), indicator: "green" });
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
			const r = await frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.save_drawn_route",
				{ name: d0.name, points, links }, { freeze: true });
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

frappe.ui.form.on("FTTH Work Order", {
	setup(frm) {
		// 2026-12-10: an unsaved change hides the Send button until the work order is saved again
		$(frm.wrapper).on("dirty", () => setTimeout(() => set_send_button(frm), 0));
		frm.set_query("gis", () => ({ filters: { is_active: 1 } }));
		frm.set_query("ibd_team", () => ({ filters: { is_active: 1 } }));
		frm.set_query("fiber_team", () => ({ filters: { is_active: 1 } }));
		const staff = (types) => () => ({ filters: { is_active: 1, staff_type: ["in", types] } });
		frm.set_query("assistant_splicer", staff(["Assistant Splicer", "Splicer"]));
		// 2026-12-04: teams 1-4; "Rider" is called Assistant Splicer now (Field Staff typed Rider still listed)
		SPLICING_TEAM_FIELDS.forEach(([s, a]) => {
			frm.set_query(s, staff(["Splicer", "Assistant Splicer"]));
			frm.set_query(a, staff(["Assistant Splicer", "Rider"]));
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

	refresh(frm) {
		show_section_name(frm);  // 2026-12-14: Section Name shown before saving
		// 2026-12-04: work held until the A end permission is Yes
		if (frm.doc.a_end_permission === "No") {
			// 2026-12-10: "No" stops the work order (user: "if said No permission for A end then stop further process")
			// 2026-12-14: entry stops at that field: everything after it is locked
			frm.set_intro(STOPPED_INTRO, "red");
		} else if (a_end_blocked(frm.doc)) {
			frm.set_intro(__("A End Permission is not answered: this work order goes no further until it is Yes."), "red");
		}
		proof_files_notice(frm);  // 2026-12-04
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
		frappe.confirm(
			__("Approve the KMZ? Today ({0}) becomes the KMZ Approved Date and the Work Completed Date of this work order.",
				[frappe.datetime.str_to_user(frappe.datetime.get_today())]),
			async () => {
				await frappe.xcall("emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.approve_kmz",
					{ name: frm.doc.name }, { freeze: true });
				await frm.reload_doc();
				frappe.show_alert({ message: __("KMZ approved. Work Completed Date set."), indicator: "green" });
			}
		);
	},

	// 2026-12-10: remember a first save, so after_save can ask about the mail
	before_save(frm) {
		frm.__first_save = frm.is_new();
	},
	after_save(frm) {
		if (!frm.__first_save) return;
		frm.__first_save = false;
		mail_dialog(frm, true);
	},

	// 2026-12-04: the Save button and the notice follow the permission answer
	a_end_permission(frm) {
		set_send_button(frm);
		if (!a_end_blocked(frm.doc)) frm.set_intro("");
		// 2026-12-14: "No" locks every field after it at once; Yes / blank opens them again
		if (frm.doc.a_end_permission === "No") frm.set_intro(STOPPED_INTRO, "red");
		lock_stopped_entry(frm);
	},

	splicing_snap_a: (frm) => frm.trigger("auto_tick_snaps"),
	splicing_snap_b: (frm) => frm.trigger("auto_tick_snaps"),
	auto_tick_snaps(frm) {
		if (frm.doc.splicing_snap_a && frm.doc.splicing_snap_b) frm.set_value("splicing_snaps_done", 1);
	},
	// 2026-12-04: the Fiber Team's uploaded Route Video ticks Route Video Taken (logic.derive does it on save too)
	route_video(frm) {
		if (frm.doc.route_video) frm.set_value("route_video_done", 1);
	},
});
