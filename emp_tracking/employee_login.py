# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Employee login by employee code, no e-mail needed. Created 2026-12-26 (user: "i want to create user
# using emp code and not email id"; chosen: a button on the Employee form, password typed in the pop-up).
#
# How it works
#   The Employee form's "Create Login" button (public/js/employee.js) calls create_employee_login().
#   - Login name: as typed in the pop-up. Since 2026-12-26 it is filled with first.last.iptech from the
#     Employee Name (name_login); before, with the Employee Code (e.g. IPT-0080) or Employee ID. It
#     becomes the User's Username, and System Settings "Allow Login using User Name" is turned on, so
#     the person signs in with it.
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
#   2026-12-26  Login from the name, first.last.iptech (name_login; user: "create username for all
#               employee like name.lastname.iptech"): default in both pop-ups; the code stays as a choice.
#   2026-12-26  Employee "Username" field (custom_username) set when the login is made, and filled for
#               all employees on migrate (after_migrate); user: "here show username also".
#   2026-12-26  Username editable on the Employee form (System Manager / HR): employee_validate renames
#               the linked User's login (user: "make it editable on employee form").
#   2026-12-31  DESIGNATION_ROLES: "Fiber Team" designation -> Fiber Team role.
#   2026-12-31  DESIGNATION_ROLES: Senior Operations & Maintenance Manager + Management (AT & HOTO is their step now).
#   2027-01-02  A new login gets the Module Profile "RKBG Staff" / "RKBG HR", so it sees only its own module.
#   2027-01-02  reset_employee_password: HR may set a new password for ordinary staff logins ("Reset Password").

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
	# 2026-12-31: + Management, the role the AT & HOTO step (now theirs) is filled with (ftth_stages.SENIOR_OM_ROLE)
	"senior operations & maintenance manager": ("Operations Manager", "Management"),
	"network operations center executive": ("NOC Head",),
	"noc executive": ("NOC Head",),
	"network operations center head": ("NOC Manager", "NOC Head"),
	"project manager": ("Project Head",),
	"accounts manager": ("Accounts Manager", "Accounts User"),
	"senior accounts manager": ("Accounts Manager", "Accounts User"),
	"account executive": ("Accounts User",),
	# 2026-12-31: designation "Fiber Team" (made on main for the two contractor teams' logins)
	"fiber team": ("Fiber Team",),
}


def designation_roles(designation):
	"""Roles for a designation that this user may give (DESIGNATION_ROLES; empty when not listed)."""
	allowed = set(_offered_roles())
	return [r for r in DESIGNATION_ROLES.get((designation or "").strip().lower(), ()) if r in allowed]


# Frappe's own rule for usernames: letters, digits, "-", "_" and "."
LOGIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

# 2026-12-26: login from the name, first.last.<suffix> (user: "create username for all employee like
# name.lastname.iptech"); the suffix can be changed in the pop-ups
LOGIN_SUFFIX = "iptech"


def _slug(text):
	"""Lower-case letters and digits only ("D'Souza" -> "dsouza")."""
	return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def _login_taken(login):
	return bool(frappe.db.exists("User", f"{login.lower()}@{frappe.local.site}")
		or frappe.db.exists("User", {"username": login}))


# Date: 2026-12-26
def name_login(employee_name, suffix=LOGIN_SUFFIX):
	"""first.last.suffix from the Employee Name, or None when the name has no letters.
	Notes in brackets are dropped ("Arjun Govind Rathod (Middle name different in PAN ...)" ->
	arjun.rathod.iptech); a middle name is left out; a one-word name gives first.suffix. When the
	login is taken, a number is added to the name part: rahul.patil2.iptech, rahul.patil3.iptech ..."""
	name = re.sub(r"\([^)]*\)?", " ", employee_name or "")  # also an unclosed "(..." note
	words = [w for w in (_slug(x) for x in name.split()) if w]
	if not words:
		return None
	base = ".".join([words[0], words[-1]] if len(words) > 1 else words)
	tail = f".{_slug(suffix)}" if _slug(suffix) else ""
	for n in range(1, 100):
		login = f"{base}{n if n > 1 else ''}{tail}"
		if not _login_taken(login):
			return login
	return None


# Only a System Manager may hand out these (HR must not be able to make more HR managers)
SYSTEM_MANAGER_ONLY = ("HR User", "HR Manager", "Management", "Accounts Manager")


def _check_creator():
	if not set(frappe.get_roles()) & set(CREATOR_ROLES):
		frappe.throw(_("Only System Manager or HR may create or change logins."), frappe.PermissionError)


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
		# 2026-12-26: first.last.iptech by default; the code is still offered in the pop-up
		"login": name_login(emp.employee_name) or emp.custom_employee_code or emp.name,
		"code": emp.custom_employee_code or emp.name,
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
		"module_profile": module_profile(roles),
	})
	# the creator passed _check_creator; System Manager rights on User are not needed for HR
	user.flags.ignore_permissions = True
	user.insert()

	# link without re-validating the whole Employee (old records may hold values the form now refuses)
	# 2026-12-26: + the Username field shown on the Employee form (custom_username, fetched from the User)
	frappe.db.set_value("Employee", emp.name,
		{"user_id": user.name, **({"custom_username": user.username} if _has_username_field() else {})})
	# "Employee" role only now: ERPNext removes it from a user that no Employee points to yet
	user.reload()
	user.flags.ignore_permissions = True
	user.add_roles("Employee")
	emp.add_comment("Info", _("Login {0} created by {1}").format(login, frappe.session.user))
	return {"user": user.name, "login": login}


# Date: 2027-01-02
# Roles every staff login may have besides the ones HR can give
BASIC_ROLES = ("Employee", "Employee Self Service", "All", "Guest", "Desk User")


def _password_target(employee):
	"""The employee's User, if this person may set its password. Frappe itself lets only a System Manager do
	that; here HR may too, but only for a login whose every role HR could have given (_offered_roles).
	Otherwise HR could take over an admin, HR, Management or accounts login by giving it a new password."""
	_check_creator()
	emp = frappe.db.get_value("Employee", employee, ["employee_name", "user_id"], as_dict=True)
	if not emp:
		frappe.throw(_("Employee {0} not found").format(employee))
	if not emp.user_id:
		frappe.throw(_("{0} has no login yet.").format(emp.employee_name))
	user = frappe.get_doc("User", emp.user_id)
	if "System Manager" not in frappe.get_roles():
		allowed = {*_offered_roles(), *BASIC_ROLES}
		# Administrator holds every role without having them listed, so it is named here
		if user.name in frappe.STANDARD_USERS or {r.role for r in user.roles} - allowed:
			frappe.throw(_("The password of {0} can only be changed by a System Manager.").format(emp.employee_name),
				frappe.PermissionError)
	if not user.enabled:
		frappe.throw(_("The login of {0} is switched off.").format(emp.employee_name))
	return user


# Date: 2027-01-02
@frappe.whitelist()
def reset_password_info(employee):
	"""For the pop-up: the login name; refuses before a password is typed when it may not be changed."""
	user = _password_target(employee)
	return {"login": user.username or user.name}


# Date: 2027-01-02
@frappe.whitelist(methods=["POST"])
def reset_employee_password(employee, password):
	"""Set a new password for the employee's login and sign it out everywhere (browser and phone app)."""
	user = _password_target(employee)
	if not password:
		frappe.throw(_("Type a password."))
	# through the User document, so Frappe's password policy and its notice to the person apply
	user.new_password = password
	user.logout_all_sessions = 1
	user.flags.ignore_permissions = True  # checked in _password_target
	user.save()
	frappe.get_doc("Employee", employee).add_comment("Info",
		_("Password of login {0} changed").format(user.username or user.name))  # Frappe shows who did it
	return {"login": user.username or user.name}


# Date: 2027-01-02
def module_profile(roles):
	"""The Module Profile that hides other modules from this login's menus (menu_access.py), or None on a site
	that does not have it. The two profiles are records of the site, not made by the app."""
	name = "RKBG HR" if {"HR User", "HR Manager"} & set(roles) else "RKBG Staff"
	return name if frappe.db.exists("Module Profile", name) else None


def _has_username_field():
	return frappe.db.has_column("Employee", "custom_username")


# Date: 2026-12-26
def employee_validate(doc, method=None):
	"""doc_events Employee validate: the "Username" field (custom_username) is the linked User's login
	name. Typed over on the form (user: "make it editable on employee form"), it renames the login:
	only System Manager / HR, only letters, digits, '.', '-', '_', and not a name another User has
	(Frappe itself would silently blank a taken username). With another User ID linked, the field
	follows that User; with no User ID it is cleared."""
	if not doc.meta.has_field("custom_username"):
		return
	if not doc.user_id:
		doc.custom_username = None
		return
	current = frappe.db.get_value("User", doc.user_id, "username")
	before = doc.get_doc_before_save()
	typed = (doc.custom_username or "").strip()
	# field left as it was (or emptied): show the linked User's login name, also after a new User ID
	if not typed or typed == ((before.custom_username or "") if before else ""):
		doc.custom_username = current
		return
	if typed == current:
		return

	_check_creator()
	if not LOGIN_RE.match(typed):
		frappe.throw(_("Username {0} may only have letters, digits, '-', '_' and '.'").format(frappe.bold(typed)))
	if frappe.db.exists("User", {"username": typed, "name": ("!=", doc.user_id)}):
		frappe.throw(_("Username {0} is already used by another login.").format(frappe.bold(typed)))

	# through the User document, so Frappe's own checks and history apply
	user = frappe.get_doc("User", doc.user_id)
	user.username = typed
	user.flags.ignore_permissions = True  # HR passed _check_creator; System Manager rights on User not needed
	user.save()
	doc.custom_username = user.username
	frappe.msgprint(_("Login name changed from {0} to {1}. The password stays the same.").format(
		frappe.bold(current or "-"), frappe.bold(user.username)), alert=True)


# Date: 2026-12-26
def after_migrate():
	"""Employee "Username" (custom_username, fixture custom_field.json): fetched from the User on save, but
	most logins were linked without a save (frappe.db.set_value above, ERPNext's own Create User), so
	every migrate copies the linked User's username where it differs (one query)."""
	if not _has_username_field():
		return
	frappe.db.sql("""
		update `tabEmployee` e left join `tabUser` u on u.name = e.user_id
		set e.custom_username = u.username
		where not (ifnull(e.custom_username, '') <=> ifnull(u.username, ''))""")
	frappe.db.commit()


# Most employees one bulk run may handle (each login is a full User insert)
BULK_LIMIT = 200


# Date: 2026-12-26
@frappe.whitelist(methods=["POST"])
def create_employee_logins(employees, password, roles=None, use="name", by_designation=1, suffix=LOGIN_SUFFIX):
	"""Bulk (Employee list, selected rows): one login each, all with the same first password and roles.
	Login = first.last.<suffix> from the name (use="name", 2026-12-26; a number is added when taken),
	Employee Code (use="code", falling back to the Employee ID) or Employee ID (use="id").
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
		if emp.user_id:
			skipped.append({"employee": name, "name": emp.employee_name, "reason": _("already has a login")})
			continue
		if use == "name":
			login = name_login(emp.employee_name, suffix)
			if not login:
				skipped.append({"employee": name, "name": emp.employee_name, "reason": _("no name to make a login from")})
				continue
		else:
			login = (emp.name if use == "id" else (emp.get("custom_employee_code") or emp.name)).strip()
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
			reason = frappe.utils.strip_html(str(e)) or type(e).__name__
			# 2026-12-26: Frappe's own limit on new users per hour (User.throttle_user_creation, site config
			# throttle_user_limit, default 60); said plainly instead of "Throttled". Not bypassed.
			if reason == "Throttled":
				reason = _("not made: the site allows {0} new users an hour; run again later for the rest").format(
					frappe.local.conf.get("throttle_user_limit", 60))
			skipped.append({"employee": name, "name": emp.employee_name, "reason": reason})
	return {"created": created, "skipped": skipped}
