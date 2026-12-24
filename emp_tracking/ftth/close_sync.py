# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# A closed FTTH Work Order goes into the masters. Created: 2026-12-23.
#
# User: "after closing the wo the data should be there in link registers, KMZ map, areas, GIS node,
# sites, network links, and vendors". Choices made by the user (2026-12-23): create a missing record
# (existing ones are only filled where empty, never overwritten), both Site masters, the work order's
# KMZ file drawn on the KMZ map, and only for work orders closed from now on (no run on old ones).
#
# 2026-12-23 (later): also at the handover, i.e. when the Network Link is made (user: "after creating link network
# it should also get the data into FTTH master data, then link register, KMZ file, area master data, ... node
# site"): push_to_masters(doc, "handover") runs from ftth_stages.on_update when the HOTO Date is entered and from
# the form's "Create Network Link" button; the other masters wait until the Network Link exists. At Close the same
# runs again (on_closed) and fills whatever was added since. + FTTH Master Data (the site-wise master sheet).
#
# 2026-12-24: file restored. About 15:03 on 2026-12-23 the source was emptied to 0 bytes (not in git), so
# on_closed / push_to_masters were missing and entering a HOTO Date, closing a work order or "Create Network
# Link" failed with ImportError. Rebuilt from the 2026-12-23 edit history; before restoring, every function's
# bytecode, constants and docstrings were checked equal to the compiled copy of 14:57. No logic changed.
#
# push_to_masters(doc, when) - the parts, in this order:
#   FTTH Master Data  the site's row (by WO number, else RKBG Link ID, else End Location + GIS) filled, or a
#                 new row: WO, site, survey, approval, fiber, splicing, final distances, KMZ, RFS, Link ID
#   Area          the work order's Area text matched to an Area (same letters, then a spelling one letter
#                 off [2026-12-23], then find_area's loose rule); none -> a new Area, in its GIS Node's team area
#   Link Register FTTH Link with ID = RKBG Link ID: created or filled, + its HOTO row; WO.ftth_link set
#   Network Link  made as at the HOTO Date (ftth_stages.make_network_link) when still missing, then
#                 its empty Work Order / GIS node / lat-long filled
#   Node Site     the WO's Node Site (by work order, else End Location + GIS) linked, or created
#   Site          Site with this End Location under the GIS Node, or a new one (B location, vendor /
#                 team, RFS month; the ETIPL code is left for the planning team)
#   KMZ map       the KMZ File goes through the KMZ map's own import (KMZ Upload, queued); routes and
#                 pins it could not place get the work order's GIS Node
#   GIS Node / Vendors  nothing to create: the work order links its GIS Node and IBD Team (OH Vendor),
#                 whose forms list it under Connections, as do the new Link Register / Node Site rows.
# Each part runs on its own savepoint: one that fails is rolled back and logged (Error Log) and the
# work order still closes. What was done is left as a comment on the work order and shown to the user.
# ---------------------------------------------------------------------------------------------

import difflib

import frappe
from frappe import _
from frappe.utils import getdate

from emp_tracking.ftth.logic import norm

WORK_ORDER = "FTTH Work Order"
PINCODE_LEN = 6
# similarity (0-1) at which an Area name counts as the same locality spelt differently
AREA_MATCH_CUTOFF = 0.9


# Date: 2026-12-23
def on_closed(doc):
	"""A just-closed work order into the masters (everything, Network Link or not)."""
	return push_to_masters(doc, "closed")


# Date: 2026-12-23
def push_to_masters(doc, when="closed"):
	"""The work order's data into the masters; returns the list of what was done.
	when = "handover": the Network Link is made first and the other masters follow only once it exists.
	when = "closed": every master, also when the Network Link could not be made."""
	from emp_tracking.ftth_stages import NETWORK_LINK_FIELD

	done = []
	for label, step in (
		(_("Network Link"), sync_network_link),
		(_("Area"), sync_area),
		(_("Link Register"), sync_link_register),
		(_("FTTH Master Data"), sync_master_data),
		(_("Node Site"), sync_node_site),
		(_("Site"), sync_site),
		(_("KMZ map"), sync_kmz_map),
	):
		savepoint = f"close_sync_{step.__name__}"
		frappe.db.savepoint(savepoint)
		try:
			result = step(doc)
		except Exception:
			# one master's problem must not stop the save or the other masters
			frappe.db.rollback(save_point=savepoint)
			frappe.log_error(title=f"Work order {doc.name} to masters ({when}): {label}")
			result = _("failed (see Error Log)")
		if result:
			done.append(f"{label}: {result}")
		if step is sync_network_link and when == "handover" and not doc.get(NETWORK_LINK_FIELD):
			return done  # make_network_link already told the user what to fill; the rest waits for the link
	if done:
		title = _("Handed over to maintenance: masters updated") if when == "handover" else _("Work order closed: masters updated")
		doc.add_comment("Info", title + "<br>" + "<br>".join(done))
		frappe.msgprint("<br>".join(done), title=title, indicator="green")
	return done


def fill_empty(record, values):
	"""Set only the fields that are empty on the record; True when something changed."""
	changed = False
	for field, value in values.items():
		if value not in (None, "") and not record.get(field):
			record.set(field, value)
			changed = True
	return changed


def b_location(doc):
	"""The B end actually used: Final B End, else New B End, else the B End of the work order."""
	return (doc.get("final_b_end") or doc.get("new_b_end") or doc.get("b_end") or "").strip() or None


# ------------------------------------------------------------------ Area
# Date: 2026-12-23
def match_area(text):
	"""Area record for the text: same letters (case / spaces / dots ignored), else find_area's rule."""
	from emp_tracking.ftth_stages import find_area

	key = norm(text)
	if not key:
		return None
	names = {norm(name): name for name in frappe.get_all("Area", pluck="name")}
	if key in names:
		return names[key]
	# 2026-12-23: a spelling one letter off ("Salunkhe Vihar" / "Salunke Vihar", "Kondhawa" / "Kondhwa") is the
	# same locality, not a new Area
	close = difflib.get_close_matches(key, list(names), n=1, cutoff=AREA_MATCH_CUTOFF)
	if close:
		return names[close[0]]
	found = find_area(text)
	# find_area may return a Team Area ("Area 3"), which is not a locality
	return found if found and frappe.db.exists("Area", found) else None


def sync_area(doc):
	text = (doc.get("area") or "").strip()
	if not text:
		return _("no Area on the work order, skipped")
	if match_area(text):
		return None  # already there: nothing to report
	pincode = (doc.get("pincode") or "").strip()
	area = frappe.get_doc({
		"doctype": "Area",
		"area_name": text,
		"status": "Active",
		"pincode": pincode if len(pincode) == PINCODE_LEN and pincode.isdigit() else None,
		# the GIS Node's team area also gives the locality its Area Manager (Area.set_manager_from_team_area)
		"team_area": frappe.db.get_value("GIS Node", doc.gis, "team_area") if doc.get("gis") else None,
	}).insert(ignore_permissions=True)
	return _("{0} created").format(area.name)


# ------------------------------------------------------------------ Link Register (FTTH Link)
# Date: 2026-12-23
def sync_link_register(doc):
	link_id = (doc.get("evisions_link_id") or "").strip()
	if not link_id:
		return _("no RKBG Link ID, skipped")
	values = {
		"company": "Airtel",  # FTTH work orders are Airtel MWOs (as make_network_link)
		"link_type": "FTTH",
		"link_date": doc.get("wo_date") or doc.get("wo_received_date"),
		"installation_date": doc.get("rfs_date") or doc.get("ho_date"),
		"a_end": doc.get("end_location"),
		"b_end": b_location(doc),
		"area": doc.get("area"),
		"distance": doc.get("hoto_distance") or doc.get("eff_final_distance") or doc.get("final_distance"),
		"vendor": doc.get("ibd_team"),
		"gis": doc.get("gis"),
	}
	exists = frappe.db.exists("FTTH Link", link_id)
	link = frappe.get_doc("FTTH Link", link_id) if exists else frappe.new_doc("FTTH Link")
	if not exists:
		link.link_id = link_id
	changed = fill_empty(link, values)
	# its HOTO row, once (same hoto_no + date as the importer's check)
	if doc.get("hoto_no") or doc.get("hoto_date"):
		known = {(h.hoto_no, str(h.hoto_date)) for h in link.hotos}
		if (doc.get("hoto_no"), str(doc.get("hoto_date"))) not in known:
			link.append("hotos", {
				"hoto_no": doc.get("hoto_no"), "hoto_date": doc.get("hoto_date"), "year": doc.get("billing_year"),
				"section_name": doc.get("billing_section_name"), "gis": doc.get("gis"),
				"site_rfs_month": doc.get("rfs_date"), "fiber_type": doc.get("fiber_type"),
			})
			changed = True
	if not exists:
		link.insert(ignore_permissions=True)
	elif changed:
		link.save(ignore_permissions=True)
	if doc.get("ftth_link") != link.name:
		doc.db_set("ftth_link", link.name, update_modified=False)
	if not exists:
		return _("{0} created").format(link.name)
	return _("{0} updated").format(link.name) if changed else None


# ------------------------------------------------------------------ Network Link
# Date: 2026-12-23
def sync_network_link(doc):
	from emp_tracking.ftth_stages import NETWORK_LINK_FIELD, make_network_link

	made = linked = False
	if not doc.get(NETWORK_LINK_FIELD):
		# make_network_link links an existing link with this ID instead of making one, so tell the two apart
		link_id = (doc.get("evisions_link_id") or "").strip()
		existed = bool(link_id and frappe.db.exists("Network Link", link_id))
		make_network_link(doc)  # tells the user what to fill when something it needs is missing
		made = bool(doc.get(NETWORK_LINK_FIELD)) and not existed
		linked = bool(doc.get(NETWORK_LINK_FIELD)) and existed
	name = doc.get(NETWORK_LINK_FIELD)
	if not name:
		return _("not made (see the message about missing details)")
	link = frappe.get_doc("Network Link", name)
	changed = fill_empty(link, {
		"project": doc.name, "gis_node_id": doc.get("gis"), "node_id": doc.get("gis"),
		"latitude": doc.get("latitude"), "longitude": doc.get("longitude"),
		"society_building": doc.get("end_location"), "location": doc.get("end_location"),
	})
	if changed:
		link.save(ignore_permissions=True)
	if made:
		return _("{0} created").format(name)
	if linked:
		return _("{0} linked").format(name)
	return _("{0} updated").format(name) if changed else None


# ------------------------------------------------------------------ FTTH Master Data
def _num_text(value):
	"""A distance for the sheet's text columns: "350", "12.5"; None for empty / 0."""
	value = frappe.utils.flt(value)
	if not value:
		return None
	return str(int(value)) if value == int(value) else str(value)


def find_master_row(doc):
	"""The work order's FTTH Master Data row: same WO number, else same RKBG Link ID (the one for this site
	when several share it), else same End Location under the same GIS Node."""
	if doc.get("wo_number"):
		name = frappe.db.get_value("FTTH Master Data", {"wo": doc.wo_number.strip()})
		if name:
			return name
	site_key = norm(doc.get("end_location"))
	link_id = (doc.get("evisions_link_id") or "").strip()
	if link_id:
		rows = frappe.get_all("FTTH Master Data", filters={"evisions_link_id": link_id}, fields=["name", "end_location_name"])
		same_site = [r.name for r in rows if norm(r.end_location_name) == site_key]
		if same_site or len(rows) == 1:
			return (same_site or [rows[0].name])[0]
	if site_key and doc.get("gis"):
		for row in frappe.get_all("FTTH Master Data", filters={"gis": doc.gis}, fields=["name", "end_location_name"]):
			if norm(row.end_location_name) == site_key:
				return row.name
	return None


# Date: 2026-12-23
def sync_master_data(doc):
	if not (doc.get("end_location") or "").strip():
		return _("no End Location, skipped")
	rfs = doc.get("rfs_date") or doc.get("ho_date")
	values = {
		"company": "Airtel",
		"month": getdate(rfs).replace(day=1) if rfs else None,  # the sheet's "Months" = RFS month
		"year": getdate(rfs).year if rfs else None,
		"wo_received_mode": doc.get("communication_mode"),
		"wo_received_date": doc.get("wo_received_date"),
		"wo": doc.get("wo_number"),
		"wo_date": doc.get("wo_date"),
		"hp": str(doc.hp) if doc.get("hp") else None,
		"end_location_name": doc.get("end_location"),
		"end_location_lat_long": doc.get("end_lat_long"),
		"gis": doc.get("gis"),
		"area": doc.get("area"),
		"customer_name": doc.get("customer_person_name"),
		"customer_contact_no": doc.get("customer_contact_no"),
		"ibd_team": doc.get("ibd_team"),
		"ibd_team_no": frappe.db.get_value("OH Vendor", doc.ibd_team, "contact_no") if doc.get("ibd_team") else None,
		"company_engg_name": doc.get("company_engineer"),
		"company_engg_no": doc.get("company_engineer_no"),
		"survey_start_location": doc.get("b_end"),
		"survey_start_lat_long": doc.get("b_end_lat_long"),
		"survey_distance_planning": _num_text(doc.get("planning_distance")),
		"manager": doc.get("manager"),
		"team": doc.get("team"),
		"area_manager": doc.get("area_manager"),
		"area_manager_no": doc.get("area_manager_no"),
		"survey_a_end": doc.get("end_location"),
		"survey_b_end": b_location(doc),
		"survey_distance_am": _num_text(doc.get("survey_distance")),
		"b_end_issue": "Yes" if doc.get("b_end_issue") else "No",
		"new_b_end_location": doc.get("new_b_end"),
		"mail_sent_date": doc.get("mail_to_planning_date"),
		"approval_date": doc.get("approval_date"),
		"mail_approval_snap": doc.get("approval_snap"),
		"fiber_team": doc.get("fiber_team"),
		"fiber_id": doc.get("fiber_id"),
		"route_video": doc.get("route_video"),
		"fiber_reading_a_end": frappe.utils.cint(doc.get("fiber_reading_a")) or None,
		"fiber_reading_b_end": frappe.utils.cint(doc.get("fiber_reading_b")) or None,
		"splicer_name": doc.get("splicer"),
		"assistant_splicer_name": doc.get("assistant_splicer"),
		"splicing_snap_a_end": doc.get("splicing_snap_a"),
		"splicing_snap_b_end": doc.get("splicing_snap_b"),
		"final_distance": _num_text(doc.get("final_distance")),
		"distance_shared_to_airtel": _num_text(doc.get("distance_shared")),
		"kmz": "Yes" if doc.get("kmz_done") else None,
		"rfs_date": rfs,
		"evisions_link_id": doc.get("evisions_link_id"),
		"fiber_type": doc.get("fiber_type"),
	}
	name = find_master_row(doc)
	if name:
		row = frappe.get_doc("FTTH Master Data", name)
		if fill_empty(row, values):
			row.save(ignore_permissions=True)
			return _("{0} updated").format(name)
		return None
	row = frappe.get_doc({"doctype": "FTTH Master Data", **{k: v for k, v in values.items() if v not in (None, "")},
		"data_match_notes": _("From work order {0}").format(doc.name)}).insert(ignore_permissions=True)
	return _("{0} created").format(row.name)


# ------------------------------------------------------------------ Node Site
# Date: 2026-12-23
def sync_node_site(doc):
	site_name = (doc.get("end_location") or "").strip()
	if not site_name:
		return _("no End Location, skipped")
	key = f"{norm(site_name)}|{norm(doc.get('gis'))}"[:255]  # same key as NodeSite.validate
	name = frappe.db.get_value("Node Site", {"work_order": doc.name}) or frappe.db.get_value("Node Site", {"dedupe_key": key})
	values = {
		"gis": doc.get("gis"), "area": doc.get("area"), "engineer": doc.get("company_engineer"),
		"fiber_length": doc.get("eff_final_distance") or doc.get("final_distance"), "fiber_type": doc.get("fiber_type"),
		"route_start": b_location(doc), "route_end": site_name, "work_order": doc.name,
	}
	if name:
		site = frappe.get_doc("Node Site", name)
		if fill_empty(site, values):
			site.save(ignore_permissions=True)
			return _("{0} linked").format(name)
		return None
	site = frappe.get_doc({"doctype": "Node Site", "site_name": site_name, "dedupe_key": key,
		"source_file": doc.name, **values}).insert(ignore_permissions=True)
	return _("{0} created").format(site.name)


# ------------------------------------------------------------------ Site
# Date: 2026-12-23
def sync_site(doc):
	site_name = (doc.get("end_location") or "").strip()
	if not site_name or not doc.get("gis"):
		return _("End Location and GIS Node needed, skipped")
	key = norm(site_name)
	for row in frappe.get_all("Site", filters={"node": doc.gis}, fields=["name", "site_name"]):
		if norm(row.site_name) == key:
			return None  # already there
	rfs = doc.get("rfs_date") or doc.get("ho_date")
	site = frappe.get_doc({
		"doctype": "Site", "site_name": site_name, "node": doc.gis, "b_location": b_location(doc),
		"vendor_name": doc.get("ibd_team"),
		"month": getdate(rfs).strftime("%b/%Y") if rfs else None,  # same "Sep/2022" form as the sheet
	}).insert(ignore_permissions=True)
	return _("{0} created").format(site.name)


# ------------------------------------------------------------------ KMZ map
# Date: 2026-12-23
def sync_kmz_map(doc):
	url = doc.get("kmz_file")
	if not url:
		return None
	if not url.lower().endswith((".kmz", ".kml")):
		return _("KMZ File is not a .kmz / .kml, skipped")
	if frappe.db.exists("KMZ Upload", {"kmz_file": url}):
		return None  # this file is already on the map
	upload = frappe.get_doc({"doctype": "KMZ Upload", "kmz_file": url, "status": "Queued"}).insert(ignore_permissions=True)
	# the import reads ~thousands of placemarks in a big file, so it runs in the background like the map's own uploads
	frappe.enqueue("emp_tracking.ftth.close_sync.import_work_order_kmz", queue="long", timeout=3600,
		upload=upload.name, work_order=doc.name, enqueue_after_commit=True)
	return _("{0} queued for the KMZ map").format(upload.name)


# Date: 2026-12-23
def import_work_order_kmz(upload, work_order):
	"""Background job: the KMZ map's import, then the work order's GIS Node on routes / pins it could not
	place (a single site's KMZ usually has no node folder), and the work order's KMZ Route when it had none."""
	from emp_tracking.emp_tracking.doctype.kmz_upload.kmz_upload import run_import

	run_import(upload)
	if frappe.db.get_value("KMZ Upload", upload, "status") != "Completed":
		return
	gis, kmz_route = frappe.db.get_value(WORK_ORDER, work_order, ["gis", "kmz_route"])
	if gis:
		for doctype in ("KMZ Route", "KMZ Point"):
			frappe.db.sql(f"update `tab{doctype}` set gis = %s where custom_kmz_upload = %s and ifnull(gis, '') = ''",
				(gis, upload))
	if not kmz_route:
		longest = frappe.get_all("KMZ Route", filters={"custom_kmz_upload": upload}, fields=["name", "length_m"],
			order_by="length_m desc", limit=1)
		if longest:
			frappe.db.set_value(WORK_ORDER, work_order, {"kmz_route": longest[0].name,
				"kmz_route_length": longest[0].length_m}, update_modified=False)
	frappe.db.commit()
