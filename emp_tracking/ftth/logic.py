# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
"""Pure business rules for FTTH work orders.

Change log
  2026-10-29  compute_warnings(): warn when a work order is RFS Done but has no KMZ route mapped.
  2026-10-29  compute_stage(): who has to act next, with the same stage names as emp_tracking's
              New Project (Survey by Area Manager -> ... -> Final Details by Project Head).
  2026-10-29  compute_stage(): after RFS the work order goes on like New Project:
              AT & HOTO by Project Head -> Billing by Accounts -> Closed ("RFS Done" stage removed).
  2026-10-29  hoto_values(): Billing tab values (HOTO No / Date / AT and signature status) from the
              Link Register's HOTO rows; final_amount() = base + GST.
  2026-12-02  Site aging (user: no 180-day clock; aging from PO receipt = WO Received Date till
              today, until the site is closed financially and finally): closure_dates(),
              aging_days(), derive() fills financial / final closure dates and both agings.
              pending_bucket() / aging_band(): the stage-wise pending report's buckets.
  2026-12-02  Issue type "B End Not Evisions" renamed "B End Not RKBG" (EVision -> RKBG).
  2026-12-02  b_end_building(): B Point text without its ODF words, to find the B End in the master.
  2026-12-02  b_end_pin_names(): the B End's encloser pin names ("<Building> Encloser", "<GIS> Encloser").
  2026-12-02  Distance Issue is its own tick; it also needs the B End approval (compute_stage).
              ROW pending also when A / B End Permission Received is not ticked (permissions_pending).
  2026-12-02  route_map_geojson(): + planned route line B end -> A end (PLANNED_LINE).
  2026-12-02  derive(): RFS Date = Handover (HO) Date (one date on the form); HO Date filled from
              RFS / Work Completed Date on old rows.
  2026-12-04  A / B End Permission are Yes / No (were ticks). compute_stage(): a surveyed work order
              (created since PERMISSION_TICKS_FROM) stays at Survey until A End Permission is Yes
              (user: "if A end permission not received, no need to proceed further").
  2026-12-04  b_end_from_odf(): B End Location from Nearest ODF ("kindly connect from Exiting RFS ODF
              COOPERS ARCADE S6F07" -> "Coopers Arcade").
  2026-12-04  route_map_geojson(): road route (OpenRouteService, ROAD_LINE) instead of the straight
              planned line when the work order has one.
  2026-12-04  compute_stage(): work orders created since PROOF_FILES_FROM need the Route Video to
              finish Fiber Work and both Splicing Snaps to finish Splicing (fiber_work_done,
              splicing_done); derive() ticks Route Video Taken / Splicing Snaps from the files.
  2026-12-10  Save first, then send (user: "before sending any data or stage forward ... first give
              save button and then sent to whoever"): STAGE_OWNERS / needs_send() say when a stage
              change hands the work order to someone else; derive(keep_stage=) keeps the saved stage
              on a plain Save, so only the form's "Send to ..." button moves it on.
  2026-12-10  A End Permission "No" stops the work order (user: "if said No permission for A end then
              stop further process"): a_end_refused(); compute_stage() keeps it at Survey whatever
              else is filled (only Cancelled goes past), for every work order, surveyed or not, old or
              new. A blank answer still holds only new surveyed work orders (a_end_blocked, as before).
  2026-12-14  "Plan building" is not part of the B End name (user: "it should not include plan building
              na?" about "Plan builiding Vitthal Seva Sadan"): PLAN_BUILDING words dropped by
              b_end_from_odf() and b_end_building(), typos included ("builiding", "bulding", "bldg").
  2026-12-19  ISSUE_REASONS (Issue At -> its Issue Reasons), OLD_ISSUE_MAP and issue_reason_allowed()
              for the Sites Dashboard's issue drill-down.
  2026-12-19  Warning "IBD Team / Vendor missing." reads "Vendor missing." (user's request).
  2026-12-19  Connect From (Primary / Secondary, from the MWO's "Connect From Primary:- Y" /
              "Connect From Secondary:- Y" lines, connect_from_message) and Cores Required
              (cores_required): Primary = 1 core up to 64 HP, 2 up to 128, 3 above; Secondary =
              1 core per 8 HP (user's rule). Both filled by derive().
  2026-12-19  "AT & HOTO by Project Head" -> "AT & HOTO by Accounts", owner Accounts (user: "send AT &
              HOTO stage to accounts"; only Accounts see the Billing tab now). Saved work orders are
              renamed by patch ftth/patches/at_hoto_to_accounts.
  2026-12-21  compute_status() uses fiber_work_done() / splicing_done() like compute_stage() (user:
              "why the status is still on survey then?" - Stage had moved to Splicer on reading snaps
              without a Fiber ID). Saved work orders recalculated by patch ftth/patches/recalc_status.
  2026-12-23  derive(): with B End Issue ticked, a readable New B End Lat, Long gives the B end
              coordinates (Route Map, distances); warnings() flags a wrong format in it.
  2026-12-23  is_on_hold(): which Work Status / Issue values put the work on hold now comes from the FTTH
              Work Status master (user: "make its master"); BLOCKING_ISSUES is the fallback without it.
  2026-12-23  financial_year(): "2026-27" for a date (April-March), the Billing Year's default.
  2026-12-23  payment_totals(): Amount Received / Pending and the Payment Status from the Payments Received rows.
  2026-12-31  "AT & HOTO by Accounts" -> "AT & HOTO by Senior O&M Manager", owner "Senior O&M Manager" (user:
              "accounts ka stage should go to Senior Operations & Maintenance Manager"; chosen: AT & HOTO only,
              Billing stays Accounts'). Saved work orders renamed by patch ftth/patches/at_hoto_to_senior_om.

Nothing in this module imports frappe at load time (is_on_hold reads the master only when Frappe is
there), so it can be unit-tested anywhere and is shared by the DocType controller and the zip importer.
"""

import datetime as dt
import json
import math
import re

STATUSES = ("New", "Survey", "On Hold", "Fiber Laid", "Splicing Done", "RFS Done", "Cancelled")

# Free-text remark -> standard issue type. First matching rule wins.
ISSUE_RULES = (
	("Cancelled", r"cancel|cancle|\bdro+p\b|not required"),
	("Completed", r"complet|\bdone\b|\brfs\b"),
	("Permission Issue A End", r"permission.{0,12}\ba\s*-?\s*end|\ba\s*end.{0,12}permission|site end permission"),
	("Permission Issue B End", r"permission.{0,12}\bb\s*-?\s*end|\bb\s*end.{0,12}permission"),
	("Permission Issue", r"permission"),
	("Mail Approval Required", r"mail approval"),
	("OLT Pending", r"\bolt\b"),
	("Site Location Not Received", r"location not rec"),
	("Details Not Received", r"details? not rec"),
	("B End Not RKBG", r"not belong"),
	("Wrong WO", r"wrong wo"),
	("Access Issue", r"access"),
	("WIP", r"\bwip\b|work in progress"),
	("Yet to Start", r"yet to start|\bpending\b"),
	("Local Issue", r"local"),
)
BLOCKING_ISSUES = {
	"Permission Issue A End", "Permission Issue B End", "Permission Issue", "Mail Approval Required",
	"OLT Pending", "Site Location Not Received", "Details Not Received", "B End Not RKBG",
	"Wrong WO", "Access Issue", "Local Issue", "Other",
}


# Date: 2026-12-23
def is_on_hold(issue):
	"""True when the Work Status / Issue puts the work on hold. 2026-12-23: read from the FTTH Work Status
	master ("Puts the work on hold"; user: "make its master"), so values added there count too. The import
	is done here and fails quietly: without Frappe (or before the master exists) BLOCKING_ISSUES decides,
	so this module still runs without Frappe."""
	if not issue:
		return False
	try:
		from emp_tracking.ftth.doctype.ftth_work_status.ftth_work_status import on_hold_statuses

		names = on_hold_statuses()
	except Exception:
		names = None
	return issue in (names if names is not None else BLOCKING_ISSUES)

# 2026-12-19: where an Issue Site is stuck (Issue At) and why (Issue Reason), the user's own list for the
# Sites Dashboard drill-down: A end -> permission / customer not available; B end -> permission /
# splitter point / terrace key; OLT end -> port availability / permission; planning approval ->
# distance / end issue. Same lists in ftth_work_order.js (ISSUE_REASONS); order = order shown.
ISSUE_REASONS = {
	"A End": ("Permission Issue", "Customer Not Available"),
	"B End": ("Permission Issue", "Splitter Point Issue", "Terrace Key Issue"),
	"OLT End": ("Port Availability Issue", "Permission Issue"),
	"Planning Approval": ("Distance Issue", "End Issue"),
}
# 2026-12-19: old Issue Type -> (Issue At, Issue Reason) for Issue Sites, used once by the
# ftth_issue_at patch (user chose "map clear ones"); other types stay without an Issue At.
OLD_ISSUE_MAP = {
	"Permission Issue A End": ("A End", "Permission Issue"),
	"Permission Issue B End": ("B End", "Permission Issue"),
	"OLT Pending": ("OLT End", "Port Availability Issue"),
	"Mail Approval Required": ("Planning Approval", None),
}


def issue_reason_allowed(issue_at, reason):
	"""True when the Issue Reason belongs to the Issue At (a blank reason is always allowed)."""
	return not reason or reason in ISSUE_REASONS.get(issue_at or "", ())


def classify_issue(*texts):
	"""Pick a standard issue type from one or more remark texts (first text has priority)."""
	for text in texts:
		t = clean(str(text)) if text is not None else None
		if not t or t.lower() == "none":
			continue
		for label, pattern in ISSUE_RULES:
			if re.search(pattern, t, re.I):
				return label
		return "Other"
	return None


def fiber_type(value):
	"""'24' / '24F' / '24 F' -> '24F'"""
	m = re.search(r"(12|24|48|96)", str(value or ""))
	return f"{m.group(1)}F" if m else None


# Date: 2026-12-19
# The MWO says where the new building is fed from, one line each:
#   "Connect From Primary:- -"   "Connect From Secondary:- Y"
# The one marked Y / Yes wins; none (or both) marked gives None, so nothing is guessed.
CONNECT_FROM_RE = re.compile(r"connect\s*from\s*(primary|secondary)\b[^:\n]*[:\-=]+\s*([^\n\r]*)", re.I)


def connect_from_message(text):
	"""'Primary' / 'Secondary' from the MWO message, or None."""
	marked = {m.group(1).capitalize() for m in CONNECT_FROM_RE.finditer(str(text or ""))
		if re.match(r"\s*y(es)?\b", m.group(2), re.I)}
	return marked.pop() if len(marked) == 1 else None


# Date: 2026-12-19
# User's rule for the cores the building needs:
#   Primary:   up to 64 home passes = 1 core, 65-128 = 2 cores, above 128 = 3 cores (never more)
#   Secondary: 1 core per 8 home passes (8 = 1, 16 = 2, 17 = 3 ...)
def cores_required(connect_from, hp):
	"""Cores for a work order from Connect From and HP (Home Pass); None when either is missing."""
	hp = to_float(hp) or 0
	if hp <= 0 or connect_from not in ("Primary", "Secondary"):
		return None
	if connect_from == "Primary":
		return 1 if hp <= 64 else 2 if hp <= 128 else 3
	return math.ceil(hp / 8)


def excel_date(value):
	"""Date from a datetime, an Excel serial number (45431) or common text formats."""
	if isinstance(value, dt.datetime):
		return value.date()
	if isinstance(value, dt.date):
		return value
	if isinstance(value, (int, float)) and 30000 < value < 60000:
		return (dt.datetime(1899, 12, 30) + dt.timedelta(days=int(value))).date()
	if isinstance(value, str):
		v = value.strip()
		for fmt in ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%d.%m.%Y", "%d-%m-%y", "%d/%m/%y", "%d %B %y", "%d %b %Y"):
			try:
				return dt.datetime.strptime(v, fmt).date()
			except ValueError:
				pass
	return None


# ------------------------------------------------------------------ text helpers
def clean(value):
	"""Collapse whitespace; treat '-', 'NA' etc. as empty."""
	if isinstance(value, str):
		value = re.sub(r"\s+", " ", value).strip()
		return None if value in ("", "-", "--", "—", "NA", "N/A", "na", "n/a") else value
	return value


def norm(value):
	"""Lower-case alphanumerics only - used for loose name matching and dedupe keys."""
	return re.sub(r"[^a-z0-9]", "", str(value or "").lower())


def same(a, b):
	return norm(a) == norm(b)


# Date: 2026-12-02
# B Point text in the MWO names the building plus its ODF ("Vitthal Seva Sadan-Plan ODF",
# "Siddhivinayak Heights ODF-1", "Connect from VIMAL VILLA ( New ODF Plan using IP1 Cable )").
# The master lists the building alone, so the ODF words are dropped before looking it up.
# 2026-12-02: also "Exiting / Existing / Exsting / Old ODF (of)" ("S6F07-Exiting ODF",
# "Connect from exiting ODF of HOTEL KETAN").
_B_END_NOISE = re.compile(
	r"\b(?:(?:new|old|existing|exiting|exsting|plan(?:ned)?)\s+)*odf(?:\s*plan)?(?:\s*[-#]?\s*\d+)?(?:\s+of)?\b", re.I)
# 2026-12-14: "Plan building" / "Planned building" in front of the name, typed many ways ("Plan
# builiding Vitthal Seva Sadan", "plan bulding", "Plan Bldg"), and a lone "Plan" / "Planned": not
# part of the building's name. "Building" on its own stays ("Sai Building" is a real name).
PLAN_BUILDING = re.compile(r"\bplan(?:ned)?\b(?:\s*[-:]?\s*(?:bu?[il]{1,3}d{1,2}i?ng|bldg)\b)?", re.I)


def b_end_building(text):
	"""Building name of a B Point text without the ODF words, or None when nothing is left."""
	s = re.sub(r"\([^)]*\)?", " ", str(text or ""))  # "( New ODF Plan ... )"
	s = re.sub(r"^\s*(?:kindly\s+)?connect(?:ed)?\s+from\s+", "", s, flags=re.I)
	s = _B_END_NOISE.sub(" ", s)
	s = PLAN_BUILDING.sub(" ", s)  # 2026-12-14
	s = re.sub(r"\s+", " ", s).strip(" -_,.:/")
	return s or None


# Date: 2026-12-02
# KMZ pins for an ODF are the building's encloser: "<Building> Encloser" ("Ambadi Apartment
# Encloser"), or for a node ODF code "<GIS><nn>" ("S6F07") the node's own "<GIS> Encloser".
_ODF_CODE = re.compile(r"^([0-9A-Z]{3})\d{1,2}$", re.I)


def b_end_pin_names(building):
	"""KMZ pin names to try for a B End building, best first (user: the encloser should come)."""
	if not building:
		return []
	names = [building, f"{building} Encloser", f"{building} Enclosure"]
	code = _ODF_CODE.match(building)
	if code:
		gis = code.group(1).upper()
		names += [f"{gis} Encloser", f"{gis} Enclosure"]
	return names


def as_text_number(value):
	"""Phone numbers / IDs read from Excel come back as 9075849272.0 - keep them as text."""
	if value is None:
		return None
	s = str(value).strip()
	if re.fullmatch(r"\d+\.0", s):
		s = s[:-2]
	return s or None


def to_float(value):
	if value in (None, "", "-"):
		return None
	try:
		return float(value)
	except (TypeError, ValueError):
		return None


def yes(value):
	return 1 if str(value or "").strip().lower() in ("yes", "y", "1", "true", "done", "ok") else 0


# ------------------------------------------------------------------ WO number
def parse_wo_number(wo_number):
	"""Read the parts Airtel puts inside the WO number.

	BAL-ANG-UASL-ROM-Maharashtra/PUNE/Capex/FTTH/B2C/New Rollout/Midrise/IBW/20022025/104922
	-> wo_id 104922, wo_date 2025-02-20, segment B2C, building_type Midrise
	"""
	out = {"wo_id": None, "wo_date": None, "segment": None, "building_type": None}
	if not wo_number:
		return out
	parts = [p.strip() for p in str(wo_number).strip().split("/")]
	parts = [p for p in parts if p]
	if len(parts) < 2:
		return out  # not a WO number ('-', a lat/long, a building name …)
	m = re.search(r"\d{4,}", parts[-1])
	if not m:
		return out
	out["wo_id"] = m.group(0)
	# date: the last 8-digit ddmmyyyy block before the id
	for p in reversed(parts[:-1]):
		if re.fullmatch(r"\d{8}", p):
			try:
				out["wo_date"] = dt.datetime.strptime(p, "%d%m%Y").date()
			except ValueError:
				pass
			break
	for p in parts:
		if p.upper() in ("B2C", "B2B"):
			out["segment"] = p.upper()
	# building type sits two places before the date (…/Midrise/IBW/<date>/<id>)
	if len(parts) >= 4 and re.fullmatch(r"\d{8}", parts[-2]):
		out["building_type"] = parts[-4]
	return out


# ------------------------------------------------------------------ lat / long
def parse_lat_long(text):
	"""'18.5210, 73.9083' / '18.5210 73.9083' / '18.5210,73.9083' -> (18.521, 73.9083)."""
	if text in (None, ""):
		return None, None
	nums = re.findall(r"-?\d+(?:\.\d+)?", str(text))
	if len(nums) < 2:
		return None, None
	lat, lon = float(nums[0]), float(nums[1])
	if not (-90 <= lat <= 90 and -180 <= lon <= 180):
		return None, None
	return lat, lon


# ------------------------------------------------------------------ geometry
def haversine_m(lon1, lat1, lon2, lat2):
	r = 6371000.0
	p1, p2 = math.radians(lat1), math.radians(lat2)
	dp, dl = p2 - p1, math.radians(lon2 - lon1)
	h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
	return 2 * r * math.asin(math.sqrt(h))


def line_length_m(coords):
	"""coords: [(lon, lat), ...]"""
	return sum(haversine_m(*coords[i], *coords[i + 1]) for i in range(len(coords) - 1))


def feature_collection(features):
	return json.dumps({"type": "FeatureCollection", "features": features})


def point_feature(lat, lon, name=None):
	return {"type": "Feature", "properties": {"name": name} if name else {},
			"geometry": {"type": "Point", "coordinates": [lon, lat]}}


def line_feature(coords, name=None):
	return {"type": "Feature", "properties": {"name": name} if name else {},
			"geometry": {"type": "LineString", "coordinates": [list(c) for c in coords]}}


def line_from_geojson(text):
	"""Return [(lon, lat), ...] of the first LineString in a GeoJSON string."""
	try:
		data = json.loads(text) if isinstance(text, str) else text
	except (TypeError, ValueError):
		return []
	if not data:
		return []
	feats = data.get("features") or ([data] if data.get("type") == "Feature" else [])
	for f in feats:
		g = f.get("geometry") or {}
		if g.get("type") == "LineString":
			return [tuple(c[:2]) for c in g.get("coordinates", [])]
	return []


def split_route_name(name):
	"""'Gera Grand to ODF GARDEN VIEW' -> ('Gera Grand', 'ODF GARDEN VIEW')"""
	parts = re.split(r"(?i)\s+to\s+", name or "", maxsplit=1)
	return (clean(parts[0]), clean(parts[1])) if len(parts) == 2 else (clean(name), None)


# ------------------------------------------------------------------ derived values
def effective_distances(planning, survey, final, shared):
	"""Blank means 'same as the previous stage'."""
	s = survey if survey not in (None, 0, "") else planning
	f = final if final not in (None, 0, "") else s
	sh = shared if shared not in (None, 0, "") else f
	return s, f, sh



def compute_status(d):
	issue = d.get("issue_type")
	if issue == "Cancelled":
		return "Cancelled"
	if d.get("rfs_date") or d.get("work_completed_date") or issue == "Completed":
		return "RFS Done"
	# 2026-12-21: same "done" checks as compute_stage(), so Status and Stage agree (FTTH-41270 had
	# both reading snaps + Route Video and no Fiber ID: Stage was Splicer, Status stayed Survey).
	if splicing_done(d):
		return "Splicing Done"
	if fiber_work_done(d):
		return "Fiber Laid"
	if is_on_hold(issue):  # 2026-12-23: FTTH Work Status master (was BLOCKING_ISSUES)
		return "On Hold"
	if d.get("planning_distance"):
		return "Survey"
	return "New"


# 2026-10-29: stages a work order passes through; each names who has to act. Same list and wording
# as emp_tracking's New Project (after RFS: AT & HOTO, Billing, Closed).
STAGE_SURVEY = "Survey by Area Manager"
STAGE_B_END_APPROVAL = "B End Approval by Project Head"
STAGE_FIBER_TEAM = "Fiber Team Assignment by Area Manager"
STAGE_FIBER_WORK = "Fiber Work by Fiber Team"
STAGE_SPLICER = "Splicer Assignment by Area Manager"
STAGE_SPLICING = "Splicing by Splicing Team"
STAGE_FINAL = "Final Details by Project Head"
# 2026-12-31: the Senior Operations & Maintenance Manager's step (was "AT & HOTO by Accounts", before 2026-12-19
# "AT & HOTO by Project Head")
STAGE_AT_HOTO = "AT & HOTO by Senior O&M Manager"
STAGE_AT_HOTO_OLD = "AT & HOTO by Project Head"  # for the 2026-12-19 rename patch
STAGE_AT_HOTO_ACCOUNTS = "AT & HOTO by Accounts"  # for the 2026-12-31 rename patch
STAGE_BILLING = "Billing by Accounts"
STAGE_CLOSED = "Closed"
STAGE_CANCELLED = "Cancelled"
STAGES = (STAGE_SURVEY, STAGE_B_END_APPROVAL, STAGE_FIBER_TEAM, STAGE_FIBER_WORK, STAGE_SPLICER,
		  STAGE_SPLICING, STAGE_FINAL, STAGE_AT_HOTO, STAGE_BILLING, STAGE_CLOSED, STAGE_CANCELLED)
# Payment statuses that end the Billing stage (same as New Project's PAYMENT_DONE).
PAYMENT_DONE = ("Fully Received", "Cancelled/ Written Off")

# 2026-12-10: who acts at each stage (same as STAGE_OWNERS in ftth_work_order.js)
STAGE_OWNERS = {
	STAGE_SURVEY: "Area Manager",
	STAGE_B_END_APPROVAL: "Project Head",
	STAGE_FIBER_TEAM: "Area Manager",
	STAGE_FIBER_WORK: "Fiber Team",
	STAGE_SPLICER: "Area Manager",
	STAGE_SPLICING: "Splicing Team",
	STAGE_FINAL: "Project Head",
	STAGE_AT_HOTO: "Senior O&M Manager",  # 2026-12-31: was Accounts (before 2026-12-19 Project Head)
	STAGE_BILLING: "Accounts",
	STAGE_CLOSED: None,
	STAGE_CANCELLED: None,
}


# Date: 2026-12-10
def needs_send(saved_stage, next_stage):
	"""True when moving from saved_stage to next_stage must wait for the "Send to ..." button: the
	work order goes to someone else, or is cancelled / closed / marked RFS Done. A move within the
	same person's steps (e.g. Survey -> Fiber Team Assignment, both the Area Manager) happens on Save.
	Same rule as the form's send_label() (ftth_work_order.js)."""
	if not saved_stage or not next_stage or saved_stage == next_stage:
		return False
	if next_stage in (STAGE_CANCELLED, STAGE_CLOSED) or saved_stage == STAGE_FINAL:
		return True
	return STAGE_OWNERS.get(next_stage) != STAGE_OWNERS.get(saved_stage)


# Date: 2026-10-29
def compute_stage(d):
	"""The first step of the work that is not done yet, i.e. who has to act now.
	A finished (RFS / completed) work order skips the fiber checks, so old imported rows without
	survey or splicing details go on to AT & HOTO / Billing / Closed, as New Project does after RFS."""
	issue = d.get("issue_type")
	if issue == "Cancelled":
		return STAGE_CANCELLED
	if a_end_refused(d):  # 2026-12-10: A End Permission "No" stops everything at Survey
		return STAGE_SURVEY
	if d.get("rfs_date") or d.get("work_completed_date") or issue == "Completed":
		if not (d.get("at_status") == "Done" and d.get("hoto_date")):
			return STAGE_AT_HOTO
		if d.get("payment_status") not in PAYMENT_DONE:
			return STAGE_BILLING
		return STAGE_CLOSED
	# 2026-12-02: B End Issue and Distance Issue are separate ticks; either needs the approval
	if (d.get("b_end_issue") or d.get("distance_issue")) and not d.get("approval_date"):
		return STAGE_B_END_APPROVAL
	if not d.get("survey_distance"):
		return STAGE_SURVEY
	if a_end_blocked(d):  # 2026-12-04: no A End permission yet -> stays with the Area Manager
		return STAGE_SURVEY
	if not d.get("fiber_team"):
		return STAGE_FIBER_TEAM
	# 2026-12-04: + Route Video (fiber_work_done) and both splicing photos (splicing_done) on new work orders
	if not fiber_work_done(d):
		return STAGE_FIBER_WORK
	if not d.get("splicer"):
		return STAGE_SPLICER
	if not splicing_done(d):
		return STAGE_SPLICING
	return STAGE_FINAL


# ------------------------------------------------------------------ site aging (2026-12-02)
# Aging runs from the WO Received Date (the PO receipt; the Billing tab's PO Date is not used,
# user's choice 2026-12-02) and stops on the closure date. Two closures, shown separately:
#   financial closure = payment Fully Received / Written Off (PAYMENT_DONE)
#   final closure     = stage Closed (AT & HOTO done and payment done)
# Cancelled sites have no aging.
def closure_dates(d, stage, today):
	"""(financial_closure_date, final_closure_date): the stored date is kept while the site stays
	closed, today's date is set when it closes, and the date is cleared if it opens again."""
	paid = d.get("payment_status") in PAYMENT_DONE
	financial = (d.get("financial_closure_date") or today) if paid else None
	final = (d.get("final_closure_date") or today) if stage == STAGE_CLOSED else None
	return financial, final


def aging_days(start, end):
	"""Whole days from start to end, None without a start or when the start is after the end
	(wrong dates such as a received date in 2066 give no aging instead of a negative one)."""
	if not isinstance(start, dt.date) or not isinstance(end, dt.date) or start > end:
		return None
	return (end - start).days


# Stage-wise pending buckets (user's report request 2026-12-02). Each open site is in exactly one,
# checked in this order, so the counts add up to all open sites.
BUCKET_YTS = "YTS - Yet to Start"
BUCKET_ROW = "ROW Application Pending"
BUCKET_WIP = "WIP - Work in Progress"
BUCKET_SURVEY = "Survey Pending"
BUCKET_ON_HOLD = "On Hold - Other Issue"
BUCKET_KMZ = "KMZ Pending"
BUCKET_HOTO_BILLING = "AT / HOTO & Billing Pending"
BUCKETS = (BUCKET_YTS, BUCKET_ROW, BUCKET_WIP, BUCKET_SURVEY, BUCKET_ON_HOLD, BUCKET_KMZ, BUCKET_HOTO_BILLING)
ROW_ISSUES = ("Permission Issue A End", "Permission Issue B End", "Permission Issue")
# 2026-12-02: A / B End Permission Received ticks (Area Manager) count for work orders created from
# this date on; older ones never had the ticks, so they would all look ROW pending (user's choice).
PERMISSION_TICKS_FROM = dt.date(2026, 12, 2)


def permissions_pending(d):
	"""True when a surveyed site (created since PERMISSION_TICKS_FROM) lacks A or B End permission."""
	created = d.get("creation")
	if isinstance(created, str):  # "2026-12-02 17:00:00.123" on a document not saved yet
		try:
			created = dt.date.fromisoformat(created[:10])
		except ValueError:
			created = None
	created = created.date() if isinstance(created, dt.datetime) else created
	if not isinstance(created, dt.date) or created < PERMISSION_TICKS_FROM or not d.get("survey_distance"):
		return False
	# 2026-12-04: Yes / No selects (were ticks); only "Yes" counts as received
	return not (d.get("a_end_permission") == "Yes" and d.get("b_end_permission") == "Yes")


def created_since(d, since):
	"""True for a work order created on / after the date `since` (or not saved yet)."""
	created = d.get("creation")
	if not created:
		return True  # a new work order
	if isinstance(created, str):
		try:
			created = dt.date.fromisoformat(created[:10])
		except ValueError:
			return False
	created = created.date() if isinstance(created, dt.datetime) else created
	return isinstance(created, dt.date) and created >= since


def created_since_permission_ticks(d):
	"""True for a work order created on / after PERMISSION_TICKS_FROM (or not saved yet)."""
	return created_since(d, PERMISSION_TICKS_FROM)


# Date: 2026-12-10
def a_end_refused(d):
	"""A End Permission answered "No": the work order is stopped until it is changed to Yes."""
	return d.get("a_end_permission") == "No"


def a_end_blocked(d):
	"""2026-12-04: a surveyed work order without A End Permission "Yes" goes no further (the Area
	Manager has to get the permission first). Work orders older than the permission field are not held.
	2026-12-10: an explicit "No" blocks every work order, surveyed or not, old or new (a_end_refused)."""
	if a_end_refused(d):
		return True
	return bool(d.get("survey_distance")) and d.get("a_end_permission") != "Yes" and created_since_permission_ticks(d)


# 2026-12-04 (user: "Route Video should be uploaded by Fiber team"; "if no photo uploaded by Assistant
# Splicer and Splicer they cannot move to next stage"): work orders created from this date need the
# Route Video to finish Fiber Work and both Splicing Snaps (A and B) to finish Splicing - a tick alone
# no longer counts. Older work orders, and rows from an FTTH Import (sheets have ticks only), keep
# the old rule.
PROOF_FILES_FROM = dt.date(2026, 12, 4)


def proof_files_required(d):
	return not d.get("ftth_import") and created_since(d, PROOF_FILES_FROM)


def fiber_work_done(d):
	"""Fiber ID or both reading snaps; plus the Route Video when proof files are required."""
	done = bool(d.get("fiber_id") or (d.get("reading_a_snap") and d.get("reading_b_snap")))
	return done and bool(d.get("route_video") or not proof_files_required(d))


def splicing_done(d):
	"""Both splicing photos; on older work orders the "Splicing Snaps A & B" tick also counts."""
	photos = bool(d.get("splicing_snap_a") and d.get("splicing_snap_b"))
	return photos or (bool(d.get("splicing_snaps_done")) and not proof_files_required(d))
# Aging bands, (label, highest day in the band); the last band has no upper end.
AGING_BANDS = (("0-30", 30), ("31-60", 60), ("61-90", 90), ("91-180", 180), ("181-365", 365), ("365+", None))


def pending_bucket(d, stage):
	"""Bucket of an open site, None when the site is Closed or Cancelled.
	Before RFS: Yet to Start -> ROW (permission issues) -> WIP (issue WIP, or fiber team already
	given) -> Survey pending (no survey distance) -> On Hold (any other blocking issue) -> WIP.
	After RFS: KMZ pending until KMZ Done is ticked, then AT / HOTO & Billing."""
	if stage in (STAGE_CLOSED, STAGE_CANCELLED):
		return None
	issue = d.get("issue_type")
	if d.get("rfs_date") or d.get("work_completed_date") or issue == "Completed":
		return BUCKET_HOTO_BILLING if d.get("kmz_done") else BUCKET_KMZ
	if issue == "Yet to Start":
		return BUCKET_YTS
	if issue in ROW_ISSUES or permissions_pending(d):  # 2026-12-02: + permission ticks
		return BUCKET_ROW
	if issue == "WIP" or d.get("fiber_team"):
		return BUCKET_WIP
	if not d.get("survey_distance"):
		return BUCKET_SURVEY
	if is_on_hold(issue):  # 2026-12-23: FTTH Work Status master (was BLOCKING_ISSUES)
		return BUCKET_ON_HOLD
	return BUCKET_WIP


def aging_band(days):
	"""Label of the aging band for a number of days, None without aging."""
	if days is None:
		return None
	for label, upto in AGING_BANDS:
		if upto is None or days <= upto:
			return label


# Date: 2026-12-23
def financial_year(date):
	"""Indian financial year (April-March) of a date, written as in the billing sheet: 1 Mar 2023 -> "2022-23",
	1 Apr 2026 -> "2026-27". None without a date. Accepts a date or a "YYYY-MM-DD" text."""
	if not date:
		return None
	if isinstance(date, str):
		date = dt.date.fromisoformat(date[:10])
	start = date.year if date.month >= 4 else date.year - 1
	return f"{start}-{str(start + 1)[-2:]}"


# Date: 2026-10-29
def hoto_values(rows):
	"""Billing-tab values from a Link Register's HOTO rows (dicts with hoto_no, hoto_date, year,
	section_name), using the latest row. The billing sheet's "HOTO NO" column also holds statuses:
	  "HOTO 296"     -> HOTO No 296, AT Done, signature Done
	  "Sign Pending" -> AT Done, signature Pending (no HOTO No yet)
	  "AT Pending"   -> AT Pending
	Anything else (a name typed in the column) is kept as the HOTO No without a status."""
	rows = [r for r in rows or [] if r.get("hoto_no") or r.get("hoto_date")]
	if not rows:
		return {}
	last = max(rows, key=lambda r: str(r.get("hoto_date") or ""))
	text = " ".join(str(last.get("hoto_no") or "").split())
	out = {"hoto_date": last.get("hoto_date"), "billing_year": last.get("year"),
		   "billing_section_name": last.get("section_name")}
	low = text.lower()
	if low.startswith("hoto"):
		out.update(hoto_no=text, at_status="Done", hoto_signature_status="Done")
	elif "sign" in low and "pending" in low:
		out.update(at_status="Done", hoto_signature_status="Pending")
	elif low.startswith("at") and "pending" in low:
		out.update(at_status="Pending")
	elif text:
		out["hoto_no"] = text
	return {k: v for k, v in out.items() if v not in (None, "")}


# Date: 2026-10-29
def final_amount(base, gst):
	"""Billing Final Amount = Base Amount + GST Amount (None when both are empty)."""
	b, g = to_float(base), to_float(gst)
	return None if b is None and g is None else (b or 0) + (g or 0)


# Date: 2026-12-23
def payment_totals(final, amounts, status=None):
	"""(amount_received, amount_pending, payment_status) from the Payments Received rows (user: "how much paid
	how much remaining"). Pending = Final Amount - received, never below 0; None without a Final Amount.
	With rows, the status follows them: everything in -> "Fully Received", part -> "Partially Received".
	Without rows, or when the work order is "Cancelled/ Written Off", the status is left as it was."""
	received = round(sum(to_float(a) or 0 for a in amounts or []), 2)
	final = to_float(final)
	pending = None if final is None else round(max(final - received, 0), 2)
	if amounts and status != "Cancelled/ Written Off" and received > 0:
		status = "Fully Received" if final and received >= final else "Partially Received"
	return received, pending, status


def compute_warnings(d, survey_diff_pct=50, kmz_diff_pct=30):
	"""d: dict of work-order values (after derived values are filled)."""
	w = []
	if not d.get("gis"):
		w.append("GIS missing.")
	if not d.get("ibd_team"):
		w.append("Vendor missing.")
	if not d.get("wo_number") or not d.get("wo_id"):
		w.append("No WO number yet.")
	elif not d.get("wo_date"):
		w.append("Cannot read the date inside the WO number.")
	if d.get("end_lat_long") and d.get("latitude") in (None, 0):
		w.append("End Lat/Long format is wrong.")
	if d.get("b_end_lat_long") and d.get("b_end_latitude") in (None, 0):
		w.append("B End Lat/Long format is wrong.")
	# 2026-12-23: New B End Lat, Long (B End Issue)
	if d.get("new_b_end_lat_long") and parse_lat_long(d.get("new_b_end_lat_long"))[0] is None:
		w.append("New B End Lat/Long format is wrong.")
	plan, s_eff = to_float(d.get("planning_distance")), to_float(d.get("eff_survey_distance"))
	if plan and s_eff and abs(s_eff - plan) > plan * survey_diff_pct / 100:
		w.append(f"Survey distance ({s_eff:g} m) differs from Planning ({plan:g} m) by more than {survey_diff_pct:g}%.")
	f_eff, sh_eff = to_float(d.get("eff_final_distance")), to_float(d.get("eff_shared_distance"))
	if f_eff and sh_eff and sh_eff > f_eff:
		w.append(f"Distance shared to Airtel ({sh_eff:g} m) is more than Final distance ({f_eff:g} m).")
	kmz = to_float(d.get("kmz_route_length"))
	if kmz and f_eff and abs(kmz - f_eff) > f_eff * kmz_diff_pct / 100:
		w.append(f"KMZ route length ({kmz:.0f} m) differs from Final distance ({f_eff:g} m) by more than {kmz_diff_pct:g}%.")
	if d.get("rfs_date") and d.get("fiber_id") and not d.get("kmz_done"):
		w.append("RFS done but KMZ not marked done.")
	# 2026-10-29: a site that is Ready For Service must have its fiber route mapped (a matched
	# KMZ Route), otherwise the Route Map shows no line and no distance.
	if (d.get("status") == "RFS Done" or d.get("rfs_date")) and not d.get("kmz_route"):
		w.append("RFS done but no KMZ route is mapped.")
	if d.get("b_end_issue") and not d.get("new_b_end"):
		w.append("B End issue ticked but New B End is empty.")
	rfs, recv = d.get("rfs_date"), d.get("wo_received_date")
	if isinstance(rfs, dt.date) and isinstance(recv, dt.date) and (rfs.year, rfs.month) < (recv.year, recv.month):
		w.append("RFS date is before the WO received date.")
	return w


def derive(d, survey_diff_pct=50, kmz_diff_pct=30, keep_stage=None):
	"""Fill every automatic field of a work order. `d` is a dict (or dict-like) of values;
	returns a dict of field -> value to apply.
	2026-12-10: keep_stage = the stage as saved; when the new stage would hand the work order to
	someone else (needs_send), the saved stage is kept and out["next_stage"] says where it is going."""
	out = {}
	out.update(parse_wo_number(d.get("wo_number")))
	out["latitude"], out["longitude"] = parse_lat_long(d.get("end_lat_long"))
	out["b_end_latitude"], out["b_end_longitude"] = parse_lat_long(d.get("b_end_lat_long"))
	# 2026-12-23: a changed B end (B End Issue) has its own coordinates (New B End Lat, Long, user: "if new B
	# end location then ask for new B end lat long too"); the Route Map and distances use them when readable
	new_ll = parse_lat_long(d.get("new_b_end_lat_long")) if d.get("b_end_issue") else (None, None)
	if new_ll[0] is not None:
		out["b_end_latitude"], out["b_end_longitude"] = new_ll
	out["final_b_end"] = d.get("new_b_end") or d.get("b_end")
	# 2026-12-02: Handover (HO) Date and RFS Date are the same day (user: "keep only handover date").
	# HO Date is the one on the form; RFS Date (hidden) follows it, so stage, status, aging and the
	# reports keep using rfs_date. Old rows with only an RFS / Work Completed date get it as HO Date.
	# A date before 2000 (e.g. 1900-01-18 from an Excel blank) is not a real handover.
	ho = d.get("ho_date")
	if isinstance(ho, dt.date) and ho.year < 2000:
		ho = None
	rfs = ho or d.get("rfs_date") or d.get("work_completed_date")
	if rfs or d.get("ho_date"):
		out["rfs_date"] = out["ho_date"] = rfs
	if d.get("fiber_type"):
		out["fiber_type"] = fiber_type(d.get("fiber_type"))
	# 2026-12-19: Connect From read from the MWO message when not chosen; Cores Required from it and HP
	connect_from = d.get("connect_from") or connect_from_message(d.get("wo_message"))
	if connect_from and not d.get("connect_from"):
		out["connect_from"] = connect_from
	out["cores_required"] = cores_required(connect_from, d.get("hp"))
	s, f, sh = effective_distances(to_float(d.get("planning_distance")), to_float(d.get("survey_distance")),
								   to_float(d.get("final_distance")), to_float(d.get("distance_shared")))
	out["eff_survey_distance"], out["eff_final_distance"], out["eff_shared_distance"] = s, f, sh
	a, b = to_float(d.get("fiber_reading_a")), to_float(d.get("fiber_reading_b"))
	out["fiber_used"] = abs(a - b) if a is not None and b is not None else None
	rfs, recv = out.get("rfs_date") or d.get("rfs_date"), d.get("wo_received_date")
	out["rfs_month"] = rfs.strftime("%Y-%m") if isinstance(rfs, dt.date) else None
	out["rfs_year"] = rfs.year if isinstance(rfs, dt.date) else None
	out["days_to_rfs"] = (rfs - recv).days if isinstance(rfs, dt.date) and isinstance(recv, dt.date) and rfs >= recv else None
	if d.get("splicing_snap_a") and d.get("splicing_snap_b"):
		out["splicing_snaps_done"] = 1
	elif proof_files_required(d):
		out["splicing_snaps_done"] = 0  # 2026-12-04: new work orders tick only with both photos
	if d.get("route_video"):
		out["route_video_done"] = 1  # 2026-12-04: the Fiber Team's uploaded video ticks it
	elif proof_files_required(d):
		out["route_video_done"] = 0
	merged = {**dict(d), **out}
	out["status"] = merged["status"] = compute_status(merged)
	out["stage"] = compute_stage(merged)  # 2026-10-29
	# 2026-12-10: a plain Save does not hand the work order on; closure dates follow the kept stage
	if keep_stage and needs_send(keep_stage, out["stage"]):
		out["next_stage"], out["stage"] = out["stage"], keep_stage
	# 2026-12-02: closure dates and site aging ("today" can be passed in for tests)
	today = d.get("today") or dt.date.today()
	financial, final = closure_dates(d, out["stage"], today)
	out["financial_closure_date"], out["final_closure_date"] = financial, final
	cancelled = out["stage"] == STAGE_CANCELLED
	out["aging_financial"] = None if cancelled else aging_days(recv, financial or today)
	out["aging_final"] = None if cancelled else aging_days(recv, final or today)
	warnings = compute_warnings(merged, survey_diff_pct, kmz_diff_pct)
	out["warnings"] = "\n".join(warnings) or None
	out["has_warnings"] = 1 if warnings else 0
	return out


# Name of the A end -> B end line; the form draws it dashed and labels it (ftth_work_order.js).
PLANNED_LINE = "Planned route (A end to B end)"
# 2026-12-04: the planned route along the roads (OpenRouteService), drawn instead of the straight line
ROAD_LINE = "Road route (B end to A end)"


def route_map_geojson(d, route_coords=None, route_name=None, road_coords=None):
	feats = []
	a = (d.get("latitude"), d.get("longitude"))
	b = (d.get("b_end_latitude"), d.get("b_end_longitude"))
	if a[0] and a[1]:
		feats.append(point_feature(a[0], a[1], d.get("end_location") or "End"))
	if b[0] and b[1]:
		feats.append(point_feature(b[0], b[1], d.get("final_b_end") or "B End"))
	# 2026-12-02: planned route = straight line B end -> A end (user's choice), under the KMZ route
	# 2026-12-04: along the roads when a road route was found ([lon, lat] points), else straight
	if road_coords and len(road_coords) >= 2:
		feats.append(line_feature(road_coords, ROAD_LINE))
	elif a[0] and a[1] and b[0] and b[1]:
		feats.append(line_feature([(b[1], b[0]), (a[1], a[0])], PLANNED_LINE))
	if route_coords and len(route_coords) >= 2:
		feats.append(line_feature(route_coords, route_name))
	return feature_collection(feats) if feats else None


# ------------------------------------------------------------------ B end from Nearest ODF (2026-12-04)
# Words around the building name in Nearest ODF / JC ("NO:- kindly connect from Exiting RFS ODF
# COOPERS ARCADE S6F07", "Matoshree Apt ODF", "GREENVILLE Encloser", "ODF SWAMI SANKUL").
ODF_FILLER = re.compile(
	r"\b(no|kindly|please|pls|connect(ed)?|from|exi?sting|exiting|exisiting|rfs|odf|jc|"
	r"encl?oser|enclosure|node)\b|[:()\[\]\-/]+", re.I)
# an ODF / node code such as S6F07, S9I, R1M, 1KZ: letters and digits mixed, up to 6 characters
ODF_CODE = re.compile(r"^(?=.*\d)[A-Za-z0-9]{2,6}$")


def b_end_from_odf(text):
	"""Building name for the B End Location from Nearest ODF: instructions, the words ODF / JC /
	Encloser and the ODF code are dropped ("kindly connect from Exiting RFS ODF COOPERS ARCADE
	S6F07" -> "Coopers Arcade"). Numbers (coordinates) are dropped too. Text that is only a code
	("S9I") is kept as it is. All-capital names are put in title case, except short words such as
	"ASM"; mixed case is kept as typed."""
	text = (text or "").strip()
	if not text:
		return ""
	# 2026-12-14: "Plan building" words first (before "-" / ":" are blanked), then the ODF fillers
	words = [w for w in ODF_FILLER.sub(" ", PLAN_BUILDING.sub(" ", text)).split()
			 if not ODF_CODE.match(w) and not re.fullmatch(r"[\d.,]+", w)]
	name = " ".join(words).strip(" ,.-")
	if not name:
		return text
	if not name.isupper():
		return name
	return " ".join(w if len(w) <= 3 else w.title() for w in name.split())
