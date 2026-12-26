# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Employee login by employee code, no e-mail needed. Created 2026-12-26 (user: "i want to create user
# using emp code and not email id"; chosen: a button on the Employee form, password typed in the pop-up).
#
# How it works
#   The Employee form's "Create Login" button (public/js/employee.js) calls create_employee_login().
#   - Login name: the employee's code, as typed in the pop-up (filled with Employee Code, e.g. IPT-0080,
#     else the Employee ID, e.g. RKBG-MID-00080). It becomes the User's Username, and System Settings
#     "Allow Login using User Name" is turned on, so the person signs in with the code.
#   - A Frappe User always has an e-mail as its ID, so the login gets a placeholder address
#     <code>@<site name> (e.g. ipt-0080@rkbg-iptech.mymagicerp.com). No welcome mail is sent; the
#     placeholder is never used to reach the person.
#   - Password: typed in the pop-up (Frappe's password policy, if switched on, still applies).
#   - Roles: ticked in the pop-up, plus "Employee". The User is linked as the Employee's User ID.
#   Only System Manager / HR Manager / HR User may create logins; HR, Management and Accounts Manager
#   roles can be given by a System Manager only (SYSTEM_MANAGER_ONLY).
#
# Change history
#   2026-12-26  Created.
#   2026-12-26  create_employee_logins(): bulk from the Employee list (selected rows), same first password
#               and roles for all; employees with a login or a taken / bad login name are skipped and
#               listed. The checks and the User making are shared (_make_login).
#   2026-12-26  Roles by Designation (DESIGNATION_ROLES): ticked in the form's pop-up; in bulk each employee
#               gets their own designation's roles plus the ticked ones (user: "in roles select as per
#               their designation").

import re

import frappe
from frappe import _

CREATOR_ROLES = ("System Manager", "HR Manager", "HR User")

# Roles offered in the pop-up (the app's working roles); only those that exist on the site are shown
OFFERED_ROLES = (
	"Project Head", "FTTH Manager", "FTTH User", "Area Manager", "Fiber Team", "Splicing Team",
	"NOC Head", "NOC Manager", "Operations Manager", "Maintenance Agent",
	"Accounts User", "Accounts Manager", "Management", "HR User", "HR Manager",
)

# 2026-12-26: roles ticked by default from the employee's Designation (user: "in roles select as per their
# designation"). Keys are lower case; a designation not listed ticks nothing (Employee only). Same role
# meaning as the field edit rules (field_edit_rules.py): the NOC executives have the NOC Head role and the
# NOC head has NOC Manager; field staff work complaints in the app (Maintenance Agent) and splicing on work
# orders (Splicing Team). Roles the creator may not give (SYSTEM_MANAGER_ONLY for HR) are dropped.
DESIGNATION_ROLES = {
	"splicer": ("Maintenance Agent", "Splicing Team"),
	"assistant to the splicer": ("Maintenance Agent", "Splicing Team"),
	"rider": ("Maintenance Agent", "Splicing Team"),
	"operations & maintenance area manager": ("Area Manager",),
	"operations & maintenance manager": ("Operations Manager",),
	"senior operations & maintenance manager": ("Operations Manager",),
	"network operations center executive": ("NOC Head",),
	"noc executive": ("NOC Head",),
	"network operations center head": ("NOC Manager", "NOC Head"),
	"project manager": ("Project Head",),
	"accounts manager": ("Accounts Manager", "Accounts User"),
	"senior accounts manager": ("Accounts Manager", "Accounts User"),
	"account executive": ("Accounts User",),
}


def designation_roles(designation):
	"""Roles for a designation that this user may give (DESIGNATION_ROLES; empty when not listed)."""
	allowed = set(_offered_roles())
	return [r for r in DESIGNATION_ROLES.get((designation or "").strip().lower(), ()) if r in allowed]


# Frappe's own rule for usernames: letters, digits, "-", "_" and "."
LOGIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


# Only a System Manager may hand out these (HR must not be able to make more HR managers)
SYSTEM_MANAGER_ONLY = ("HR User", "HR Manager", "Management", "Accounts Manager")


def _check_creator():
	if not set(frappe.get_roles()) & set(CREATOR_ROLES):
		frappe.throw(_("Only System Manager or HR may create logins."), frappe.PermissionError)


def _offered_roles():
	"""The roles this user may give: all of OFFERED_ROLES for a System Manager, fewer for HR."""
	is_sm = "System Manager" in frappe.get_roles()
	return [r for r in OFFERED_ROLES
		if frappe.db.exists("Role", r) and (is_sm or r not in SYSTEM_MANAGER_ONLY)]


# Date: 2026-12-26
@frappe.whitelist()
def login_defaults(employee):
	"""For the pop-up: suggested login name, roles on offer, and whether the employee already has a login."""
	_check_creator()
	emp = frappe.db.get_value("Employee", employee,
		["name", "employee_name", "user_id", "custom_employee_code", "designation"], as_dict=True)
	if not emp:
		frappe.throw(_("Employee {0} not found").format(employee))
	return {
		"login": emp.custom_employee_code or emp.name,
		"user_id": emp.user_id,
		"roles": _offered_roles(),
		"designation": emp.designation,
		"suggested": designation_roles(emp.designation),  # 2026-12-26: ticked in the pop-up
		"domain": frappe.local.site,
	}


# Date: 2026-12-26
@frappe.whitelist(methods=["POST"])
def create_employee_login(employee, login, password, roles=None):
	"""Create a User whose Username is the employee code, link it to the Employee, return its ID."""
	_check_creator()
	roles = frappe.parse_json(roles) if isinstance(roles, str) else (roles or [])
	if not password:
		frappe.throw(_("Type a password."))
	_check_roles(roles)
	return _make_login(frappe.get_doc("Employee", employee), (login or "").strip(), password, roles)


def _check_roles(roles):
	allowed = _offered_roles()
	bad = [r for r in roles if r not in allowed]
	if bad:
		frappe.throw(_("These roles cannot be given here: {0}").format(", ".join(bad)))


# Date: 2026-12-26 (split out of create_employee_login for the bulk action)
def _make_login(emp, login, password, roles):
	"""Checks, then the User (Username = login, placeholder e-mail), linked to the Employee."""
	# checks first, so nothing is half made
	if emp.user_id:
		frappe.throw(_("{0} already has a login: {1}").format(emp.employee_name, emp.user_id))
	if not LOGIN_RE.match(login):
		frappe.throw(_("Login {0} may only have letters, digits, '-', '_' and '.'").format(frappe.bold(login)))
	email = f"{login.lower()}@{frappe.local.site}"
	if frappe.db.exists("User", email) or frappe.db.exists("User", {"username": login}):
		frappe.throw(_("A login {0} already exists.").format(frappe.bold(login)))

	# signing in with the code needs login by username
	if not frappe.db.get_single_value("System Settings", "allow_login_using_user_name"):
		frappe.db.set_single_value("System Settings", "allow_login_using_user_name", 1)

	first, _sep, last = (emp.employee_name or login).partition(" ")
	user = frappe.get_doc({
		"doctype": "User",
		"email": email,
		"username": login,
		"first_name": first,
		"last_name": last,
		"user_type": "System User",
		"send_welcome_email": 0,
		"new_password": password,
		"roles": [{"role": r} for r in roles],
	})
	# the creator passed _check_creator; System Manager rights on User are not needed for HR
	user.flags.ignore_permissions = True
	user.insert()

	# link without re-validating the whole Employee (old records may hold values the form now refuses)
	frappe.db.set_value("Employee", emp.name, "user_id", user.name)
	# "Employee" role only now: ERPNext removes it from a user that no Employee points to yet
	user.reload()
	user.flags.ignore_permissions = True
	user.add_roles("Employee")
	emp.add_comment("Info", _("Login {0} created by {1}").format(login, frappe.session.user))
	return {"user": user.name, "login": login}


# Most employees one bulk run may handle (each login is a full User insert)
BULK_LIMIT = 200


# Date: 2026-12-26
@frappe.whitelist(methods=["POST"])
def create_employee_logins(employees, password, roles=None, use="code", by_designation=1):
	"""Bulk (Employee list, selected rows): one login each, all with the same first password and roles.
	Login = Employee Code (use="code", falling back to the Employee ID) or Employee ID (use="id").
	2026-12-26: by_designation: each employee also gets the roles of their own Designation (DESIGNATION_ROLES).
	An employee that already has a login, or whose login name is taken / not allowed, is skipped with
	the reason; the others are still made (each in its own savepoint). Returns created + skipped."""
	_check_creator()
	employees = frappe.parse_json(employees) if isinstance(employees, str) else (employees or [])
	roles = frappe.parse_json(roles) if isinstance(roles, str) else (roles or [])
	if not password:
		frappe.throw(_("Type a password."))
	if len(employees) > BULK_LIMIT:
		frappe.throw(_("Select at most {0} employees at a time.").format(BULK_LIMIT))
	_check_roles(roles)

	created, skipped = [], []
	for name in employees:
		emp = frappe.get_doc("Employee", name)
		login = (emp.name if use == "id" else (emp.get("custom_employee_code") or emp.name)).strip()
		if emp.user_id:
			skipped.append({"employee": name, "name": emp.employee_name, "reason": _("already has a login")})
			continue
		own = list(dict.fromkeys([*roles, *(designation_roles(emp.designation) if frappe.utils.cint(by_designation) else [])]))
		frappe.db.savepoint("emp_login")
		try:
			r = _make_login(emp, login, password, own)
			created.append({"employee": name, "name": emp.employee_name, "login": r["login"],
				"roles": ", ".join(own) or _("Employee only")})
		except Exception as e:
			# undo only this employee's half-made login; the message box text is not wanted here
			frappe.db.rollback(save_point="emp_login")
			frappe.clear_messages()
			skipped.append({"employee": name, "name": emp.employee_name,
				"reason": frappe.utils.strip_html(str(e)) or type(e).__name__})
	return {"created": created, "skipped": skipped}
