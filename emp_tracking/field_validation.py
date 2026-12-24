# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Field value checks for every form of this app (created 2026-12-22, user: "apply validation everywhere ... like
# number hoga toh number field ka validation and all to all fields").
#
# Runs on validate of every document of the app's own modules (Emp Tracking, FTTH), and of their child-table
# rows, so it holds for the desk form, Data Import, the REST API and the mobile app alike (hooks.py
# doc_events "*"). All problems of one save are listed together in one message.
#
#   Phone numbers   (PHONE_FIELDS)    10-digit Indian number (mobile, or landline without its 0), or with a 0 /
#                                     91 / +91 in front; several may be given, separated by , / ;
#   Pincode         (PINCODE_FIELDS)  6 digits, not starting with 0
#   "Lat, Long"     (LATLONG_FIELDS)  two numbers, latitude -90..90 and longitude -180..180
#   Numbers in text (NUMBER_TEXT)     a number, optionally with m / km after it ("120", "120 m", "1.2 km")
#   E-mail lists    (EMAIL_LIST)      every address valid
#   Vehicle number  (VEHICLE_FIELDS)  Indian plate, e.g. MH12AB1234 or 22BH1234AA
#   Int / Float / Currency / Percent fields (by type, NUMERIC_RULE):
#                                     latitude -90..90, longitude -180..180, percent 0..100, opacity 0..1,
#                                     year 1990..2100, anything else not below 0 (points fields "pts_*"
#                                     may be negative: penalties).
#
# Only a value that is new or changed in this save is checked, so older / imported records with untidy values
# still open and save; they are refused only when that field is edited. Not checked: imports (Data Import,
# FTTH Import: doc.flags.from_ftth_import), patches, migrate, installs, and records the system writes itself
# (SYSTEM_DOCTYPES: mobile-app pings, trips, computed monthly figures), where a refused save would lose data.
# A caller may also set doc.flags.ignore_field_validation.

import re

import frappe
from frappe import _
from frappe.utils import cstr, flt, validate_email_address

MODULES = {"Emp Tracking", "FTTH"}

# Written by the app / mobile app, not typed by people (a refused save would drop the ping / trip)
SYSTEM_DOCTYPES = {"Location Ping", "Trip 2", "Trip Stop", "Employee Timeline", "Staff Monthly Performance",
				   "Team Monthly Cable", "Salary Formula Viewer"}

PHONE_FIELDS = {"customer_contact_no", "ibd_team_no", "company_engg_no", "company_engineer_no", "area_manager_no",
				"contact_no", "contact_number", "ibd_contact_no", "test_mobile_number"}
PINCODE_FIELDS = {"pincode"}
# 2026-12-23: + new_b_end_lat_long (FTTH Work Order, New B End Lat, Long)
LATLONG_FIELDS = {"end_lat_long", "b_end_lat_long", "end_location_lat_long", "survey_start_lat_long",
				  "new_b_end_lat_long"}
NUMBER_TEXT = {"hp", "survey_distance_planning", "survey_distance_am", "survey_distance_new_b_end", "final_distance",
			   "distance_shared_to_airtel", "avg_speed_kmh"}
EMAIL_LIST = {"mail_emails"}
VEHICLE_FIELDS = {"vehicle_number"}
NUMERIC_TYPES = {"Int", "Float", "Currency", "Percent"}

PINCODE_RE = re.compile(r"^[1-9]\d{5}$")
NUMBER_TEXT_RE = re.compile(r"^\d+(\.\d+)?\s*(m|mtr|mtrs|meter|meters|metre|metres|km|kms)?$", re.I)
# MH12AB1234, MH 12 AB 1234, MH12A1234, DL1C1234; Bharat series 22BH1234AA
VEHICLE_RE = re.compile(r"^([A-Z]{2}\d{1,2}[A-Z]{0,3}\d{4}|\d{2}BH\d{4}[A-Z]{1,2})$")


# Date: 2026-12-22
def validate(doc, method=None):
	"""doc_events "*" validate hook: check the new / changed values of this document and its table rows."""
	if _skipped(doc):
		return
	before = doc.get_doc_before_save() if not doc.is_new() else None
	errors = _check(doc, before)
	before_rows = {}
	if before:
		for row in before.get_all_children():
			before_rows[row.name] = row
	for row in doc.get_all_children():
		if row.meta.module in MODULES:
			label = _("Row {0} of {1}").format(row.idx, _(doc.meta.get_label(row.parentfield)))
			errors += [f"{label}: {e}" for e in _check(row, before_rows.get(row.name))]
	if errors:
		frappe.throw("<br>".join(errors), title=_("Please correct these values"))


def _skipped(doc):
	flags = frappe.flags
	return (
		doc.meta.module not in MODULES
		or doc.doctype in SYSTEM_DOCTYPES
		or flags.in_import or flags.in_patch or flags.in_migrate or flags.in_install or flags.in_fixtures
		or doc.flags.from_ftth_import or doc.flags.ignore_field_validation
	)


def _check(doc, before):
	"""Problems in one document or row, as "Label: message" texts. A value equal to the saved one is skipped."""
	errors = []
	for df in doc.meta.fields:
		name, value = df.fieldname, doc.get(df.fieldname)
		if value in (None, "") or (before is not None and cstr(before.get(name)) == cstr(value)):
			continue
		message = _field_problem(df, value)
		if message:
			errors.append(f"<b>{_(df.label or name)}</b>: {message}")
	return errors


def _field_problem(df, value):
	"""The problem with one value, or None when it is fine."""
	name = df.fieldname
	if df.fieldtype in NUMERIC_TYPES:
		return _number_problem(df, flt(value))
	if df.fieldtype not in ("Data", "Small Text", "Text"):
		return None
	text = cstr(value).strip()
	if name in PHONE_FIELDS:
		bad = [p for p in re.split(r"[,/;]|\bor\b", text) if p.strip() and not is_phone(p)]
		return _("{0} is not a valid phone number (10 digits, may start with 0, 91 or +91).").format(
			frappe.bold(", ".join(p.strip() for p in bad))) if bad else None
	if name in PINCODE_FIELDS:
		return None if PINCODE_RE.match(text) else _("a pincode has 6 digits, e.g. 411001.")
	if name in LATLONG_FIELDS:
		return None if is_lat_long(text) else _(
			"give latitude and longitude, e.g. 18.5204, 73.8567 (latitude -90 to 90, longitude -180 to 180).")
	if name in NUMBER_TEXT:
		return None if NUMBER_TEXT_RE.match(text) else _("only a number is allowed (m or km after it is fine).")
	if name in EMAIL_LIST:
		bad = [e for e in re.split(r"[\s,;]+", text) if e and not validate_email_address(e)]
		return _("not valid e-mail address(es): {0}").format(frappe.bold(", ".join(bad))) if bad else None
	if name in VEHICLE_FIELDS:
		plate = re.sub(r"[\s\-]", "", text.upper())
		return None if VEHICLE_RE.match(plate) else _("not a valid vehicle number, e.g. MH12AB1234.")
	return None


def _number_problem(df, n):
	"""Range rule of an Int / Float / Currency / Percent field (NUMERIC_RULE in the header)."""
	name = df.fieldname
	if name.startswith("pts_"):  # leaderboard points: penalties are negative
		return None
	if "latitude" in name:
		ok, rule = -90 <= n <= 90, _("must be between -90 and 90")
	elif "longitude" in name:
		ok, rule = -180 <= n <= 180, _("must be between -180 and 180")
	elif df.fieldtype == "Percent" or name.endswith("_pct"):
		ok, rule = 0 <= n <= 100, _("must be between 0 and 100")
	elif name == "fill_opacity":
		ok, rule = 0 <= n <= 1, _("must be between 0 and 1")
	elif name == "year":
		ok, rule = n == 0 or 1990 <= n <= 2100, _("must be a year such as 2026")
	else:
		ok, rule = n >= 0, _("cannot be negative")
	return None if ok else rule


# Date: 2026-12-22
def is_phone(text):
	"""Indian phone number: 10 digits (mobile, or landline without its 0), or 0 / 91 / +91 + 10 digits.
	Spaces, dashes, dots and brackets are ignored."""
	digits = re.sub(r"[\s\-().]", "", cstr(text))
	if digits.startswith("+"):
		digits = digits[1:]
		if not digits.startswith("91"):
			return False
	if not digits.isdigit():
		return False
	if len(digits) == 12 and digits.startswith("91"):
		digits = digits[2:]
	elif len(digits) == 11 and digits.startswith("0"):
		digits = digits[1:]
	return len(digits) == 10 and digits[0] not in "01"


def is_lat_long(text):
	"""Two numbers in range, same reading as ftth.logic.parse_lat_long ("18.52, 73.85")."""
	nums = re.findall(r"-?\d+(?:\.\d+)?", cstr(text))
	if len(nums) != 2:
		return False
	lat, lon = float(nums[0]), float(nums[1])
	return -90 <= lat <= 90 and -180 <= lon <= 180
