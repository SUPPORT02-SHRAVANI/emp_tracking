# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# FTTH Site Pending Summary (created 2026-12-02, user's request): how many open sites are pending
# at each step of the process (YTS, ROW application, WIP, Survey, On Hold, KMZ, AT / HOTO & Billing),
# split by aging = days from the WO Received Date (PO receipt) to today. Closed and cancelled sites
# are left out. The bucket rules are logic.pending_bucket(); "Show sites" lists the sites instead.

import frappe
from frappe import _
from frappe.utils import getdate, today

from emp_tracking.ftth.logic import AGING_BANDS, BUCKETS, aging_band, aging_days, pending_bucket

# 2026-12-02: + creation and the A / B End permission ticks (ROW pending, logic.permissions_pending)
FIELDS = ["name", "unique_id", "end_location", "gis", "area", "stage", "issue_type", "wo_received_date",
		  "rfs_date", "work_completed_date", "kmz_done", "fiber_team", "survey_distance", "creation",
		  "a_end_permission", "b_end_permission"]


def execute(filters=None):
	filters = frappe._dict(filters or {})
	sites = get_sites(filters)
	if filters.show_sites:
		return site_columns(), site_rows(sites, filters.bucket)
	data = summary_rows(sites)
	return summary_columns(), data, None, get_chart(data)


def band_field(label):
	"""Column name of an aging band: "31-60" -> band_31_60, "365+" -> band_365_plus."""
	return "band_" + label.replace("-", "_").replace("+", "_plus")


def get_sites(filters):
	"""Open work orders (not Closed / Cancelled) with their bucket and live aging. Read through
	get_list, so user permissions (e.g. an Area Manager's own area) apply."""
	conds = {"stage": ["not in", ["Closed", "Cancelled"]]}
	if filters.from_date and filters.to_date:
		conds["wo_received_date"] = ["between", [filters.from_date, filters.to_date]]
	elif filters.from_date:
		conds["wo_received_date"] = [">=", filters.from_date]
	elif filters.to_date:
		conds["wo_received_date"] = ["<=", filters.to_date]
	for key in ("gis", "ibd_team", "segment"):
		if filters.get(key):
			conds[key] = filters.get(key)
	if filters.area:
		conds["area"] = ["like", f"%{filters.area}%"]
	now = getdate(today())
	sites = frappe.get_list("FTTH Work Order", filters=conds, fields=FIELDS, limit_page_length=0)
	for s in sites:
		s.bucket = pending_bucket(s, s.stage)
		# Computed here, not read from the stored field, so the report is right even before the
		# daily refresh has run.
		s.aging = aging_days(getdate(s.wo_received_date) if s.wo_received_date else None, now)
		s.band = aging_band(s.aging)
	return [s for s in sites if s.bucket]


def summary_columns():
	cols = [
		{"fieldname": "bucket", "label": _("Pending At"), "fieldtype": "Data", "width": 220},
		{"fieldname": "sites", "label": _("Sites"), "fieldtype": "Int", "width": 80},
	]
	cols += [{"fieldname": band_field(label), "label": _("{0} days").format(label), "fieldtype": "Int", "width": 95}
			 for label, _upto in AGING_BANDS]
	cols += [
		{"fieldname": "no_date", "label": _("No / wrong WO date"), "fieldtype": "Int", "width": 130},
		{"fieldname": "avg_aging", "label": _("Avg Aging (days)"), "fieldtype": "Float", "precision": 0, "width": 120},
		{"fieldname": "max_aging", "label": _("Oldest (days)"), "fieldtype": "Int", "width": 110},
	]
	return cols


def summary_rows(sites):
	"""One row per bucket in process order, then a Total row."""
	rows = []
	for bucket in BUCKETS + (None,):
		group = [s for s in sites if bucket is None or s.bucket == bucket]
		aged = [s.aging for s in group if s.aging is not None]
		row = {"bucket": bucket or _("Total"), "sites": len(group), "no_date": len(group) - len(aged),
			   "avg_aging": (sum(aged) / len(aged)) if aged else None, "max_aging": max(aged) if aged else None}
		for label, _upto in AGING_BANDS:
			row[band_field(label)] = sum(1 for s in group if s.band == label)
		if bucket is None:
			row["bold"] = 1
		rows.append(row)
	return rows


def site_columns():
	return [
		{"fieldname": "name", "label": _("Work Order"), "fieldtype": "Link", "options": "FTTH Work Order", "width": 130},
		{"fieldname": "unique_id", "label": _("Unique ID"), "fieldtype": "Data", "width": 100},
		{"fieldname": "end_location", "label": _("Site"), "fieldtype": "Data", "width": 200},
		{"fieldname": "gis", "label": _("GIS"), "fieldtype": "Link", "options": "GIS Node", "width": 80},
		{"fieldname": "area", "label": _("Area"), "fieldtype": "Data", "width": 130},
		{"fieldname": "bucket", "label": _("Pending At"), "fieldtype": "Data", "width": 200},
		{"fieldname": "issue_type", "label": _("Issue"), "fieldtype": "Data", "width": 150},
		{"fieldname": "stage", "label": _("Stage"), "fieldtype": "Data", "width": 200},
		{"fieldname": "wo_received_date", "label": _("WO Received"), "fieldtype": "Date", "width": 105},
		{"fieldname": "aging", "label": _("Aging (days)"), "fieldtype": "Int", "width": 100},
		{"fieldname": "band", "label": _("Aging Band"), "fieldtype": "Data", "width": 90},
	]


def site_rows(sites, bucket=None):
	"""The sites themselves, oldest first; optionally only one bucket."""
	rows = [s for s in sites if not bucket or s.bucket == bucket]
	return sorted(rows, key=lambda s: -(s.aging if s.aging is not None else -1))


def get_chart(data):
	"""Stacked bar: each bucket split by aging band."""
	rows = [r for r in data if not r.get("bold")]
	return {
		"data": {
			"labels": [r["bucket"] for r in rows],
			"datasets": [{"name": _("{0} days").format(label), "values": [r[band_field(label)] for r in rows]}
						 for label, _upto in AGING_BANDS],
		},
		"type": "bar",
		"barOptions": {"stacked": 1},
	}
