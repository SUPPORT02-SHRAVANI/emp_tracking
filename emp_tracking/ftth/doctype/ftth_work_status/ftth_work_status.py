# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# FTTH Work Status: master of the FTTH Work Order's "Work Status / Issue" (issue_type), created
# 2026-12-23 (user, on the field's drop-down: "make its master"). Was a fixed Select list.
#
# - "Puts the work on hold" (on_hold): the work order's Status becomes "On Hold" (logic.compute_status)
#   and its bucket "On Hold" (logic.bucket); replaces the fixed logic.BLOCKING_ISSUES, which stays as
#   the fallback when the master cannot be read (e.g. before the first migrate).
# - SYSTEM_STATUSES are named in code (status, stage, buckets, Sites Dashboard, importer): they cannot
#   be deleted or disabled, and Completed / Cancelled / WIP / Yet to Start never put work on hold.
#   Records cannot be renamed (allow_rename 0), as work orders store the name.
# - DEFAULTS (the old list, in its order) are created by ensure_defaults() after every migrate when
#   missing, so the values already on work orders always exist. Existing records are not changed.
# Change log
#   2026-12-23  Created.
# ---------------------------------------------------------------------------------------------

import frappe
from frappe import _
from frappe.model.document import Document

DOCTYPE = "FTTH Work Status"
CACHE_KEY = "ftth_work_status_on_hold"

# Named in code: logic.compute_status / bucket, ftth/dashboards.py, ftth_work_order.js / .py
SYSTEM_STATUSES = ("Completed", "WIP", "Yet to Start", "Cancelled")

# The old Select list, in its order: (name, puts the work on hold). Same on-hold set as logic.BLOCKING_ISSUES.
DEFAULTS = (
	("Completed", 0),
	("WIP", 0),
	("Yet to Start", 0),
	("Permission Issue A End", 1),
	("Permission Issue B End", 1),
	("Permission Issue", 1),
	("Mail Approval Required", 1),
	("OLT Pending", 1),
	("Site Location Not Received", 1),
	("Details Not Received", 1),
	("B End Not RKBG", 1),
	("Access Issue", 1),
	("Wrong WO", 1),
	("Local Issue", 1),
	("Cancelled", 0),
	("Other", 1),
)


class FTTHWorkStatus(Document):
	# Date: 2026-12-23
	def autoname(self):
		"""Name = the text with single spaces, so "OLT  Pending " is the same as "OLT Pending"."""
		self.work_status = " ".join((self.work_status or "").split())
		self.name = self.work_status

	# Date: 2026-12-23
	def validate(self):
		"""The values named in code stay enabled and never put work on hold."""
		if self.name in SYSTEM_STATUSES:
			if not self.enabled:
				frappe.throw(_("{0} is used by the work order status rules and cannot be disabled.").format(self.name))
			if self.on_hold:
				frappe.throw(_("{0} is a progress / outcome value and cannot put the work on hold.").format(self.name))

	# Date: 2026-12-23
	def on_trash(self):
		if self.name in SYSTEM_STATUSES:
			frappe.throw(_("{0} is used by the work order status rules and cannot be deleted.").format(self.name))

	# The cached on-hold set (on_hold_statuses) is rebuilt after any change
	def on_update(self):
		_clear_cache()

	def after_delete(self):
		_clear_cache()


def _clear_cache():
	frappe.cache.delete_value(CACHE_KEY)
	frappe.local.ftth_work_status_on_hold = None


# Date: 2026-12-23
def on_hold_statuses():
	"""Names of the Work Statuses that put the work on hold (disabled ones too: work orders keep them).
	Cached; None when the master cannot be read, so the caller falls back to logic.BLOCKING_ISSUES."""
	try:
		# per request too: the dashboards ask once per work order
		local = getattr(frappe.local, "ftth_work_status_on_hold", None)
		if local is not None:
			return local
		cached = frappe.cache.get_value(CACHE_KEY)
		if cached is None:
			cached = frappe.get_all(DOCTYPE, filters={"on_hold": 1}, pluck="name", ignore_permissions=True)
			frappe.cache.set_value(CACHE_KEY, cached)
		frappe.local.ftth_work_status_on_hold = set(cached)
		return frappe.local.ftth_work_status_on_hold
	except Exception:
		return None


# Date: 2026-12-23
def ensure_defaults():
	"""after_migrate (hooks.py): create the DEFAULTS that are missing (first run: the old drop-down list),
	so every value already stored on a work order exists in the master. Records already there are left as
	the users set them."""
	if not frappe.db.exists("DocType", DOCTYPE):
		return
	for order, (name, on_hold) in enumerate(DEFAULTS, start=1):
		if frappe.db.exists(DOCTYPE, name):
			continue
		frappe.get_doc({"doctype": DOCTYPE, "work_status": name, "on_hold": on_hold, "enabled": 1,
			"sort_order": order * 10}).insert(ignore_permissions=True)
	_clear_cache()
