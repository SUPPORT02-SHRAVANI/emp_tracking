# company_move.py: one-time move of company SWSPL into RKBG IPTECH, then SWSPL is deleted
# Created: 2027-01-02
# User: "move everything to RKBG IPTECH and delete SWSPL" (main site). Run by a System Manager:
#   POST /api/method/emp_tracking.company_move.run            -> trial: everything is done, checked, undone
#   POST /api/method/emp_tracking.company_move.run  apply=1   -> the same, kept
# It can be removed from the app once it has run on the main site.
#
# Why the rows are written directly: the fiber register is 1,568 submitted Stock Entries, whose Company and
# Warehouse cannot be changed through the document. Cancelling and re-entering them would give new numbers and
# dates. SWSPL has no GL Entry and every stock value is 0, so no accounting depends on the company.
# It refuses when that is not so, or when RKBG IPTECH's Fiber Store already holds stock (balances would mix).

import frappe
from frappe import _

from emp_tracking.fiber_store import WAREHOUSE

SOURCE, TARGET = "SWSPL", "RKBG IPTECH"

# Records that move: their Company field is changed
MOVE = ("Stock Entry", "Stock Ledger Entry", "Serial and Batch Bundle", "Attendance", "Employee",
	"Shift Assignment", "Communication")

# Fields that name something of the old company, in the records that move
WAREHOUSE_FIELDS = (("Stock Entry", "from_warehouse"), ("Stock Entry", "to_warehouse"),
	("Stock Entry Detail", "s_warehouse"), ("Stock Entry Detail", "t_warehouse"),
	("Stock Ledger Entry", "warehouse"), ("Serial and Batch Bundle", "warehouse"),
	("Serial and Batch Entry", "warehouse"), ("Bin", "warehouse"))
NAMED_FIELDS = (("Stock Entry Detail", "expense_account", "Account"), ("Stock Entry Detail", "cost_center", "Cost Center"),
	("Employee", "department", "Department"), ("Attendance", "department", "Department"),
	("Shift Assignment", "department", "Department"))

# Sample records deleted with the company (user agreed: 2 projects, 19 tasks)
DELETE = ("Task", "Project")

# Account rows per company inside shared masters (e.g. Expense Claim Type "Food"). ERPNext removes its own when
# the company is deleted, but not these, and they stop the delete. Other companies' rows stay.
SHARED_ROWS = ("Expense Claim Account", "Salary Component Account", "GST Account")

# After the delete nothing may still name one of these records of the old company
TEMPLATES = ("Item Tax Template", "Sales Taxes and Charges Template", "Purchase Taxes and Charges Template")
OWNED = ("Warehouse", "Account", "Cost Center", "Department", *TEMPLATES, *DELETE)


# Date: 2027-01-02
@frappe.whitelist(methods=["POST"])
def run(apply=0):
	"""Trial (default) or real run, all in one transaction; any failed check undoes everything."""
	frappe.only_for("System Manager")
	apply = frappe.utils.cint(apply)
	try:
		report = move(SOURCE, TARGET)
	except Exception:
		frappe.db.rollback()
		frappe.clear_cache()
		raise
	if apply:
		frappe.db.commit()
	else:
		frappe.db.rollback()
	frappe.clear_cache()
	return {"applied": bool(apply), **report}


# Date: 2027-01-02
def move(src, dst):
	"""Move src's records to dst and delete src. Does not commit. Returns the counts."""
	_check_can_move(src, dst)
	before = _totals(src)
	owned = {dt: frappe.get_all(dt, {"company": src}, pluck="name") for dt in OWNED}
	src_abbr, dst_abbr = (frappe.db.get_value("Company", c, "abbr") for c in (src, dst))
	old_wh, new_wh = f"{WAREHOUSE} - {src_abbr}", f"{WAREHOUSE} - {dst_abbr}"

	moved = {}
	for dt in MOVE:
		moved[dt] = frappe.db.count(dt, {"company": src})
	# 1. what the moved records name: same record of the new company ("Main - S" -> "Main - RI")
	for dt, field, kind in NAMED_FIELDS:
		for old in _used(dt, field, owned[kind]):
			new = f"{old.removesuffix(f' - {src_abbr}')} - {dst_abbr}"
			if not frappe.db.exists(kind, {"name": new, "company": dst}):
				frappe.throw(_("{0} {1} has no match {2} in {3}").format(kind, old, new, dst))
			_replace(dt, field, old, new)
	for dt, field in WAREHOUSE_FIELDS:
		_replace(dt, field, old_wh, new_wh)
	# 2. the company itself ("modified" is left as it was: nobody edited these records)
	for dt in MOVE:
		_replace(dt, "company", src, dst)
	if frappe.db.has_column("Bin", "company"):
		_replace("Bin", "company", src, dst)

	# 3. settings that name the old company. Permissions move too: removing one would show the person more
	frappe.db.sql("update `tabUser Permission` set for_value=%s where allow='Company' and for_value=%s", (dst, src))
	frappe.db.sql("update `tabDefaultValue` set defvalue=%s where defkey='company' and defvalue=%s", (dst, src))
	if frappe.db.get_single_value("Global Defaults", "default_company") == src:
		frappe.db.set_single_value("Global Defaults", "default_company", dst)
		frappe.db.set_default("company", dst)
	if frappe.db.has_column("Email Account", "company"):
		_replace("Email Account", "company", src, None)

	# 4. the samples, then the company (ERPNext deletes its accounts, warehouses, departments and templates)
	deleted = {}
	for dt in DELETE:
		deleted[dt] = len(owned[dt])
		for name in owned[dt]:
			frappe.delete_doc(dt, name, force=True, ignore_permissions=True)
	# the company's delete removes its tax templates but leaves their rows behind, so they are deleted here
	for dt in TEMPLATES:
		for name in owned[dt]:
			frappe.delete_doc(dt, name, force=True, ignore_permissions=True)
	for dt in SHARED_ROWS:
		if frappe.db.table_exists(dt):
			frappe.db.delete(dt, {"company": src})
	frappe.delete_doc("Company", src, ignore_permissions=True)

	# 5. same balances and counts as before, and nothing left that names the old company
	after = _totals(dst, new_wh)
	for key, value in before.items():
		if key == "stock" and value != after[key]:
			frappe.throw(_("Stock balances differ after the move: {0} / {1}").format(value, after[key]))
	for dt in ("Stock Entry", "Stock Ledger Entry", "Serial and Batch Bundle"):
		if after[dt] != before[dt]:
			frappe.throw(_("{0}: {1} before, {2} after").format(dt, before[dt], after[dt]))
	left = _left_over(src, owned)
	if left:
		frappe.throw(_("Still naming {0}: {1}").format(src, left))
	return {"moved": moved, "deleted": deleted, "stock": after["stock"],
		"default_company": frappe.db.get_single_value("Global Defaults", "default_company")}


def _check_can_move(src, dst):
	for company in (src, dst):
		if not frappe.db.exists("Company", company):
			frappe.throw(_("Company {0} not found").format(company))
	if frappe.db.exists("GL Entry", {"company": src}):
		frappe.throw(_("{0} has accounting entries; it cannot be moved this way.").format(src))
	if frappe.db.sql("select 1 from `tabStock Ledger Entry` where company=%s and stock_value<>0 limit 1", src):
		frappe.throw(_("The stock of {0} has a value; it cannot be moved this way.").format(src))
	new_wh = f"{WAREHOUSE} - {frappe.db.get_value('Company', dst, 'abbr')}"
	if not frappe.db.exists("Warehouse", {"name": new_wh, "company": dst}):
		frappe.throw(_("Warehouse {0} not found").format(new_wh))
	if frappe.db.exists("Stock Ledger Entry", {"company": dst}) or frappe.db.exists("Bin", {"warehouse": new_wh}):
		frappe.throw(_("{0} already has stock; the balances would mix.").format(dst))
	# only the Fiber Store may hold stock: no other warehouse is moved
	old_wh = f"{WAREHOUSE} - {frappe.db.get_value('Company', src, 'abbr')}"
	if frappe.db.exists("Stock Ledger Entry", {"company": src, "warehouse": ("!=", old_wh)}):
		frappe.throw(_("{0} has stock outside {1}.").format(src, old_wh))


def _totals(company, warehouse=None):
	"""Balances per item (Bin, and the ledger added up) and the number of stock records."""
	warehouse = warehouse or f"{WAREHOUSE} - {frappe.db.get_value('Company', company, 'abbr')}"
	bins = frappe.db.sql("select item_code, round(actual_qty, 3) from tabBin where warehouse=%s order by item_code", warehouse)
	ledger = frappe.db.sql("""select item_code, round(sum(actual_qty), 3) from `tabStock Ledger Entry`
		where warehouse=%s and is_cancelled=0 group by item_code order by item_code""", warehouse)
	return {"stock": {"balance": dict(bins), "ledger": dict(ledger)},
		**{dt: frappe.db.count(dt, {"company": company}) for dt in ("Stock Entry", "Stock Ledger Entry", "Serial and Batch Bundle")}}


def _used(doctype, field, names):
	if not names:
		return []
	return frappe.db.sql_list(f"select distinct `{field}` from `tab{doctype}` where `{field}` in %s", (tuple(names),))


def _replace(doctype, field, old, new):
	# doctype and field come from the lists above, never from the request
	frappe.db.sql(f"update `tab{doctype}` set `{field}`=%s where `{field}`=%s", (new, old))


def _left_over(src, owned):
	"""Every Link field of the site (Custom Fields and child tables too) that still names src or one of its
	records, as {"DocType.field": count}."""
	names = {"Company": [src], **{dt: n for dt, n in owned.items() if n}}
	fields = frappe.get_all("DocField", {"fieldtype": "Link", "options": ("in", list(names))}, ["parent", "fieldname", "options"])
	fields += [frappe._dict(parent=f.dt, fieldname=f.fieldname, options=f.options) for f in
		frappe.get_all("Custom Field", {"fieldtype": "Link", "options": ("in", list(names))}, ["dt", "fieldname", "options"])]
	skip = set(frappe.get_all("DocType", or_filters={"issingle": 1, "is_virtual": 1}, pluck="name"))
	left = {}
	for f in fields:
		if f.parent in skip or not frappe.db.table_exists(f.parent) or not frappe.db.has_column(f.parent, f.fieldname):
			continue
		n = frappe.db.sql(f"select count(*) from `tab{f.parent}` where `{f.fieldname}` in %s", (tuple(names[f.options]),))[0][0]
		if n:
			left[f"{f.parent}.{f.fieldname}"] = n
	every = tuple({n for dt, l in names.items() if dt not in DELETE for n in l})
	for doctype, field in frappe.db.sql("select doctype, field from tabSingles where value in %s", (every,)):
		left[f"{doctype}.{field}"] = 1
	return left
