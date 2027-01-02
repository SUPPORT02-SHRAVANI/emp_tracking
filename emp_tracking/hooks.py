app_name = "emp_tracking"
app_title = "Emp Tracking"
app_publisher = "milind"
app_description = "Tracking"
app_email = "support02@softworld.co.in"
app_license = "mit"

# Apps
# ------------------

# 2026-10-24: Site and Complaint Information link to GIS Node, which comes from FTTH Tracker
# (the Node master was merged into it), so FTTH Tracker must be installed first.
# 2026-11-24: the FTTH Tracker code now lives in this app (module "FTTH", emp_tracking/ftth/),
# so ftth_tracker is no longer a separate app and is not required.
# required_apps = []

# 2026-12-02: the app's logo. Without it Frappe 16 draws a letter icon ("E" from "Emp Tracking")
# in the sidebar header / app switcher; user asked for RKBG there instead.
app_logo_url = "/assets/emp_tracking/images/rkbg_group_logo.png"

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "emp_tracking",
# 		"logo": "/assets/emp_tracking/logo.png",
# 		"title": "Emp Tracking",
# 		"route": "/emp_tracking",
# 		"has_permission": "emp_tracking.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# 2026-11-02: EVision design layer (tokens, skeleton / empty states, stage tracker) and its
# helpers. Plain files served from public/, so they need no bench build. emp_tracking is only
# installed on the Evision site, so other sites on the bench do not load them.
# 2026-11-02: "?v=" makes browsers fetch a changed file (assets are cached for 12 hours); raise
# EV_ASSET_VERSION whenever evision.css / evision.js change.
# 2026-11-26: "20261126a" dark-mode token fix; "20261126b" NOC report cell styles / formatter;
# "20261126c" light-mode tokens; "20261126d" month bands on charts;
# "20261126e" NOC reports full screen; "20261126f"/"g" report chart axis options; "20261126h" fluid report tables;
# "20261126i" SLA % colours on any _pct column; "20261126j" whole-number chart axis;
# "20261126k" fluid tables removed; "20261128h" map hover settings (map_hover); "20261128i" one stepper after save; "20261130a" map settings button; "20261130b" List Settings for NOC Head
# "20261202a" map settings dialog: side panel apart from hover; "20261202b" RKBG / Dark Blue themes
# "20261203a" NOC reports: columns widen to their longest value (no "..."); "20261203b" alternating row colours; "20261203c" report "Open in new tab"; "20261203d" new tab opens on the table
# "20261210a" + oh_tools.js (OverHead dashboards, Export to Excel, Paste Image); "20261210b" dashboards redesigned
# "20261211a" + hr_company_picker.js; "20261211b" company icon tiles; "20261211c" soft company filter on HR lists
# "20261214a" + master_reminder.js (floating "fill its details" reminder for new master records)
# "20261217a" evision.js: empty sidebar headings not drawn (NOC executives' hidden sections)
# "20261219a" evision.js: Billing Dashboard link not in a Project Head's sidebar (SIDEBAR_DENIED)
# "20261219b" oh_tools.js: Sites Dashboard drill-down boxes (render_drill)
# "20261219c" evision.js: team area block reads Area 1-6 from the Team Area master
# "20261226a" + field_edit_rules.js (fields the user's roles may only view are read only)
# "20261226b" evision.js / .css: list rows tinted by status (tint_list_rows, section 7)
# "20261226c" evision.js: pending complaints / work orders first in their lists (pending_first)
# "20261228a" field_edit_rules.js: fields with no e / v for the user's roles are hidden
# "20261228b" + record_reminder.js ("Set Reminder" on complaints and work orders)
# "20270102a" field_edit_rules.js: work order stage locks can be lifted again; "not your stage" note (2027-01-02)
EV_ASSET_VERSION = "20270102a"
# 2026-12-02: + the RKBG desk themes (rkbg_themes.css / .js, server side emp_tracking/rkbg_theme.py)
app_include_css = [
	f"/assets/emp_tracking/css/evision.css?v={EV_ASSET_VERSION}",
	f"/assets/emp_tracking/css/rkbg_themes.css?v={EV_ASSET_VERSION}",
]
app_include_js = [
	f"/assets/emp_tracking/js/evision.js?v={EV_ASSET_VERSION}",
	f"/assets/emp_tracking/js/rkbg_themes.js?v={EV_ASSET_VERSION}",
	# 2026-12-10: OverHead Project tools: Sites / Billing dashboard renderer, "Export to Excel" on
	# OverHead lists and reports, "Paste Image" in upload dialogs
	f"/assets/emp_tracking/js/oh_tools.js?v={EV_ASSET_VERSION}",
	# 2026-12-11: desk home "Frappe HR" tile asks which company (RKBG IPTECH / INFRATECH / AUTOTECH)
	f"/assets/emp_tracking/js/hr_company_picker.js?v={EV_ASSET_VERSION}",
	# 2026-12-14: on every form, a record made with "+ Create a new ..." gets a floating reminder
	# (with an arrow to it) until its details are filled (doctype Master Data Reminder)
	f"/assets/emp_tracking/js/master_reminder.js?v={EV_ASSET_VERSION}",
	# 2026-12-26: complaint / work order fields the user's roles may only view are read only
	f"/assets/emp_tracking/js/field_edit_rules.js?v={EV_ASSET_VERSION}",
	# 2026-12-28: "Set Reminder" on complaints and work orders: bell + phone push at that time (record_reminder.py)
	f"/assets/emp_tracking/js/record_reminder.js?v={EV_ASSET_VERSION}",
	# 2027-01-02: "Install the Mobile App" pop-up after signing in (app_apk.py)
	f"/assets/emp_tracking/js/app_apk_popup.js?v={EV_ASSET_VERSION}",
]

# include js, css files in header of web template
# web_include_css = "/assets/emp_tracking/css/emp_tracking.css"
# web_include_js = "/assets/emp_tracking/js/emp_tracking.js"
# 2027-01-02: the app's APK in the desk menu (top left). Frappe adds the row to Navbar Settings on migrate.
# Hidden until an APK is uploaded (app_apk.extend_bootinfo) and inside the mobile app's own web view ("; wv)").
standard_navbar_items = [
	{
		"item_label": "Download Mobile App",
		"item_type": "Route",
		"route": "/api/method/emp_tracking.app_apk.download",
		"icon": "smartphone",
		"condition": "frappe.boot.app_apk_available && !/; wv\\)/.test(navigator.userAgent)",
		"is_standard": 1,
	},
]
extend_bootinfo = [
	"emp_tracking.app_apk.extend_bootinfo",
	# 2027-01-02: Apps / Modules menus show only the login's own module (menu_access.py)
	"emp_tracking.menu_access.extend_bootinfo",
]

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "emp_tracking/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# 2026-10-24: Site Diagram on the GIS Node form (moved from the merged Node doctype)
# 2026-10-31: FTTH Work Order gets New Project's "Send Mail to Planning" / "Create Network Link"
# 2026-11-20: Employee form shows the company-wise Employee Code (IPT-/AUT-/INF-) when a company is picked
doctype_js = {
	"GIS Node": "public/js/gis_node.js",
	"FTTH Work Order": "public/js/ftth_work_order.js",
	"Employee": "public/js/employee.js",
	# 2026-12-10: "Mark Present" (top right) approves the day's attendance (checkin_attendance.py)
	"Employee Checkin": "public/js/employee_checkin.js",
}
# 2026-11-02: FTTH Work Order list: stage pipeline strip and clearer columns (extends FTTH
# Tracker's own list settings; runs after them).
# 2026-11-25: Shift Assignment list: "Weekly Roster" button (keeps HRMS's own list onload).
# 2026-12-10: Employee Checkin list: Actions > "Mark Present" (keeps HRMS's own list onload).
# 2026-12-26: Employee list: Actions > "Create Users (employee code)" for the selected employees
doctype_list_js = {
	"FTTH Work Order": "public/js/ftth_work_order_list.js",
	"Shift Assignment": "public/js/shift_assignment_list.js",
	"Employee Checkin": "public/js/employee_checkin_list.js",
	"Employee": "public/js/employee_list.js",
}
# 2026-12-11: soft company filter: these HR / payroll lists open filtered to the company chosen on
# the "Frappe HR" desk tile (hr_company_filter.js -> hr_company_picker.js). Doctypes missing on an
# older HRMS are simply never loaded. Names start with "_" so Frappe does not read them as hooks.
_HR_COMPANY_FILTER_JS = "public/js/hr_company_filter.js"
_HR_COMPANY_LISTS = [
	"Employee", "Attendance", "Attendance Request", "Shift Assignment", "Shift Request",
	"Leave Application", "Leave Allocation", "Leave Policy Assignment", "Leave Encashment",
	"Leave Adjustment", "Leave Ledger Entry", "Leave Period",
	"Employee Advance", "Expense Claim", "Travel Request", "Overtime Slip",
	"Employee Onboarding", "Employee Separation", "Employee Promotion", "Employee Transfer",
	"Full and Final Statement", "Exit Interview", "Appraisal", "Job Opening", "Job Offer",
	"Payroll Entry", "Salary Slip", "Salary Structure", "Salary Structure Assignment",
	"Additional Salary", "Arrear", "Payroll Correction", "Salary Withholding", "Employee Incentive",
	"Retention Bonus", "Gratuity", "Employee Benefit Application", "Employee Benefit Claim",
	"Employee Tax Exemption Declaration", "Employee Tax Exemption Proof Submission",
]
for _dt in _HR_COMPANY_LISTS:
	_existing = doctype_list_js.get(_dt)
	doctype_list_js[_dt] = [*([_existing] if _existing else []), _HR_COMPANY_FILTER_JS]
del _dt, _existing
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "emp_tracking/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "emp_tracking.utils.jinja_methods",
# 	"filters": "emp_tracking.utils.jinja_filters"
# }

# Installation
# ------------

# 2026-11-24: FTTH roles and FTTH Settings defaults (moved here from the ftth_tracker app)
before_install = "emp_tracking.ftth.install.before_install"
after_install = "emp_tracking.ftth.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "emp_tracking.uninstall.before_uninstall"
# after_uninstall = "emp_tracking.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "emp_tracking.utils.before_app_install"
# after_app_install = "emp_tracking.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "emp_tracking.utils.before_app_uninstall"
# after_app_uninstall = "emp_tracking.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "emp_tracking.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "emp_tracking.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["emp_tracking.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
# 2026-12-02: a Fiber Team login sees only its own team's work orders (emp_tracking/ftth_access.py)
# 2026-12-16: an Area Manager login (no HR / NOC Head / Management role) sees only its own team's
# employees and their check-ins, attendance, pings, shifts, regularizations, home locations and
# leaves (emp_tracking/area_manager_access.py)
# 2026-12-17: a NOC executive's complaint lists leave out Resolved and Closed (emp_tracking/noc_access.py)
# 2026-12-18: an Area Manager login (same limit as above) sees only its own complaints (Area Manager
# (Login) is the user, or its 2nd Team Area is theirs). Two rules on Complaint Information: Frappe
# runs every method in the list and joins their conditions with AND.
# 2026-12-18: the same login's Master Data lists (and opening one of those records) show only its team
# areas; drop-downs stay open (area_manager_access.master_conditions / master_permission).
# 2026-12-19: + Team Area (Area 1-6 moved out of Area into their own master)
# 2026-12-22: Master Data for everyone, not only Area Managers (emp_tracking/master_access.py): all but
# NOC Head / NOC Manager / Project Head / System Manager see only the rows linked to the complaints or
# FTTH work orders they can see (Area Managers keep their whole team areas too); + RFO Type.
_AM = "emp_tracking.area_manager_access."
_MA = "emp_tracking.master_access."
# 2026-12-28: + the FTTH project masters (Field Staff, Fiber Team, FTTH Link, KMZ Point / Route / Polygon, Node
# Site, OH Vendor): same rule, by the user's work orders (master_access.MASTERS)
_AM_MASTERS = ("Team Area", "Area", "GIS Node", "Site", "Network Link", "Maintenance Team", "Maintenance Vendor", "RFO Type",
	"Field Staff", "Fiber Team", "FTTH Link", "KMZ Point", "KMZ Route", "KMZ Polygon", "Node Site", "OH Vendor")
permission_query_conditions = {
	**{dt: _MA + "master_conditions" for dt in _AM_MASTERS},
	"FTTH Work Order": "emp_tracking.ftth_access.get_permission_query_conditions",
	"Complaint Information": ["emp_tracking.noc_access.complaint_conditions", _AM + "complaint_conditions"],
	"Employee": _AM + "employee_conditions",
	"Employee Checkin": _AM + "employee_checkin_conditions",
	"Attendance": _AM + "attendance_conditions",
	"Location Ping": _AM + "location_ping_conditions",
	"Shift Assignment": _AM + "shift_assignment_conditions",
	"Employee Regularization Request": _AM + "regularization_conditions",
	"Employee Home Location": _AM + "home_location_conditions",
	"Leave Application": _AM + "leave_application_conditions",
}
has_permission = {
	"FTTH Work Order": "emp_tracking.ftth_access.has_permission",
	"Complaint Information": _AM + "complaint_permission",
	**{dt: _MA + "master_permission" for dt in _AM_MASTERS},
	**{dt: _AM + "has_permission" for dt in (
		"Employee", "Employee Checkin", "Attendance", "Location Ping", "Shift Assignment",
		"Employee Regularization Request", "Employee Home Location", "Leave Application",
	)},
}
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"emp_tracking.tasks.all"
# 	],
# 	"daily": [
# 		"emp_tracking.tasks.daily"
# 	],
# 	"hourly": [
# 		"emp_tracking.tasks.hourly"
# 	],
# 	"weekly": [
# 		"emp_tracking.tasks.weekly"
# 	],
# 	"monthly": [
# 		"emp_tracking.tasks.monthly"
# 	],
# }

# 2026-10-09: after every migrate (also on Frappe Cloud) rebuild the roles, desk tiles and the
# OverHead menu, so nobody has to run apply_access by hand after a deploy.
after_migrate = [
	"emp_tracking.emp_tracking.page.workforce_dashboard.setup.after_migrate",
	# 2026-10-26: Fiber Store (cable drum inward / outward on ERPNext stock) and its dashboard
	"emp_tracking.fiber_store.after_migrate",
	# 2026-10-29: New Project roles (Project Head, Area Manager, Fiber / Splicing Team) on FTTH Work Order
	"emp_tracking.ftth_stages.after_migrate",
	# 2026-11-20: Company "Employee Code Prefix" field + IPT / AUT / INF defaults (Employee Code series)
	"emp_tracking.overrides.employee.after_migrate",
	# 2026-11-23: Shift Types for attendance from mobile-app punches (HRMS Auto Attendance)
	"emp_tracking.app_attendance.after_migrate",
	# 2026-11-23: Remarks field on Additional Salary (salary Advance entries, like the Excel)
	"emp_tracking.payroll_advance.after_migrate",
	# 2026-11-24: Company "Name on Payslip" + "Company Stamp" fields (RKBG Payslip Classic print format)
	"emp_tracking.payslip_print.after_migrate",
	# 2026-11-24: HR setup shipped as JSON (Salary Components, Leave Types, Salary Structures,
	# HR / Payroll Settings, RKBG IPTECH Letter Head); only created where missing
	"emp_tracking.hr_setup.after_migrate",
	# 2026-11-24: FTTH Manager / FTTH User roles (was ftth_tracker's after_migrate)
	"emp_tracking.ftth.install.ensure_roles",
	# 2026-12-11: Employee Checkin "Check Out" / "Hours Worked" / "Day Entry" fields + fill older days
	"emp_tracking.checkin_merge.after_migrate",
	# 2026-12-22: "Demo Admin" role, landing on the Admin Dashboard after login
	"emp_tracking.emp_tracking.page.admin_dashboard.admin_dashboard.after_migrate",
	# 2026-12-23: FTTH Work Status master (Work Status / Issue): the old drop-down's values, where missing
	"emp_tracking.ftth.doctype.ftth_work_status.ftth_work_status.ensure_defaults",
	# 2026-12-26: Operations Manager / Management rights for the field edit rules (field_edit_rules.py)
	"emp_tracking.field_edit_rules.after_migrate",
	# 2026-12-26: "Pending" flag on complaints / work orders filled for every row (list_pending.py)
	"emp_tracking.list_pending.after_migrate",
	# 2026-12-26: Employee "Username" filled from the linked User (employee_login.py)
	"emp_tracking.employee_login.after_migrate",
]

# 2026-10-26: Fiber Store stock entries: check drum readings, fill the metres the dashboard sums
doc_events = {
	"Stock Entry": {"validate": "emp_tracking.fiber_store.stock_entry_validate"},
	# 2026-10-29: FTTH Work Order stage changes notify the next person, like New Project
	# 2026-10-31: the same hook makes the Network Link when the HOTO Date is entered
	# 2026-12-04: a new work order is mailed to the people chosen in FTTH Settings (ftth_mail.py)
	# 2026-12-10: no automatic mail any more; the form asks after the first save (after_insert removed)
	# 2026-12-26: onload / before_validate: who may edit which field (field_edit_rules.py, user's sheet)
	"FTTH Work Order": {
		"on_update": "emp_tracking.ftth_stages.on_update",
		"onload": "emp_tracking.field_edit_rules.onload",
		"before_validate": "emp_tracking.field_edit_rules.before_validate",
		# 2026-12-26: pending work orders first in the list (list_pending.py)
		"before_save": "emp_tracking.list_pending.before_save",
	},
	# 2026-11-30: complaint assigned to the field team -> phone notification to the Rider / Splicer
	"Complaint Information": {
		"on_update": "emp_tracking.complaint_push.on_update",
		"onload": "emp_tracking.field_edit_rules.onload",
		"before_validate": "emp_tracking.field_edit_rules.before_validate",
		# 2026-12-26: pending complaints first in the list (list_pending.py)
		"before_save": "emp_tracking.list_pending.before_save",
	},
	# 2026-12-10: OH Field app push notifications (app_push.py): leave decided -> employee; new leave /
	# home location / regularization request -> their manager(s)
	"Leave Application": {
		"after_insert": "emp_tracking.app_push.leave_after_insert",
		"on_submit": "emp_tracking.app_push.leave_on_submit",
	},
	"Employee Home Location": {"after_insert": "emp_tracking.app_push.home_location_after_insert"},
	"Employee Regularization Request": {"after_insert": "emp_tracking.app_push.regularization_after_insert"},
	# 2026-12-11: a company Holiday List saved -> its holidays copied into the employees' own lists
	# (weekly offs from the Employee Roster page, weekly_off_roster.py)
	"Holiday List": {"on_update": "emp_tracking.weekly_off_roster.sync_company_holidays"},
	# 2026-12-11: check in + check out on one row per day with the hours worked (checkin_merge.py)
	"Employee Checkin": {
		"on_update": "emp_tracking.checkin_merge.on_checkin_change",
		"after_delete": "emp_tracking.checkin_merge.on_checkin_change",
	},
	# 2026-11-20: company-wise Employee Code (IPT-####, AUT-####, INF-####) given on insert
	# 2026-11-23: Mode of Attendance "Mobile App" sets / clears the Default Shift (app_attendance.py)
	"Employee": {
		"before_insert": "emp_tracking.overrides.employee.before_insert",
		"before_save": "emp_tracking.app_attendance.employee_before_save",
		# 2026-12-26: "Username" typed over renames the linked User's login (employee_login.py)
		"validate": "emp_tracking.employee_login.employee_validate",
		# 2026-12-19: Splicer / Assistant to the Splicer employees kept as Field Staff (field_staff_sync.py)
		# 2026-12-31: + a new User ID fills the empty Manager / Area Manager (Login) of their work orders
		"on_update": [
			"emp_tracking.field_staff_sync.on_employee_update",
			"emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.refill_logins_for_employee",
		],
	},
	# 2026-11-21: leave encashment per day = Gross / 30 when left blank (field staff encash leaves)
	"Salary Structure Assignment": {
		"before_validate": "emp_tracking.overrides.salary_structure_assignment.before_validate"
	},
	# 2026-11-28: masters get a Series No (NOD-00001, ARE-00001 ...) on insert (master_series.py)
	**{dt: {"before_insert": "emp_tracking.master_series.set_series_no"} for dt in (
		"GIS Node", "Area", "Site", "Network Link", "Maintenance Team", "Maintenance Vendor", "Field Staff", "Fiber Team")},
	# 2026-12-22: field value checks (phone, pincode, lat-long, numbers not negative ...) on every form of this
	# app's own modules; other apps' doctypes return at once (field_validation.py)
	"*": {"validate": "emp_tracking.field_validation.validate"},
}

# 2026-10-09: refresh the Aging of open complaints every hour.
scheduler_events = {
	"hourly": [
		"emp_tracking.emp_tracking.doctype.complaint_information.complaint_information.update_open_aging",
		# 2026-12-14: office / home / field hours on today's and yesterday's Employee Checkin day rows
		"emp_tracking.checkin_merge.refresh_location_hours",
	],
	# 2026-12-02: FTTH site aging (WO received -> financial / final closure, or today)
	"daily": [
		"emp_tracking.ftth.doctype.ftth_work_order.ftth_work_order.update_site_aging"
	],
	# 2026-12-11: missing check-in / check-out reminders (times in EVision Settings, Office Attendance)
	"cron": {
		"*/15 * * * *": [
			"emp_tracking.punch_reminders.send_due_reminders"
		],
		# 2026-12-28: reminders set on complaints / work orders ("Set Reminder"), sent when due
		"*/5 * * * *": [
			"emp_tracking.record_reminder.send_due_reminders"
		],
		# 2026-12-29: field staff punched in whose phone stopped sending location get a push
		"*/10 * * * *": [
			"emp_tracking.tracking_watchdog.check_tracking"
		],
	},
}

# Testing
# -------

# before_tests = "emp_tracking.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "emp_tracking.custom.task.CustomTaskMixin"
# }

# 2026-10-21: employees with "Allow Punch From Anywhere" skip the shift location radius check.
extend_doctype_class = {
	"Employee Checkin": ["emp_tracking.overrides.employee_checkin.EmployeeCheckinMixin"],
}

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "emp_tracking.event.get_events"
# }
# 2026-11-30: NOC Head may save List Settings (columns) of the NOC Helpdesk lists; every other
# user / doctype goes on to Frappe's own function (emp_tracking/overrides/list_view_settings.py)
override_whitelisted_methods = {
	"frappe.desk.doctype.list_view_settings.list_view_settings.save_listview_settings":
		"emp_tracking.overrides.list_view_settings.save_listview_settings",
	# 2026-12-14: Excel exports formatted (header colour, borders, widths, frozen header, filter
	# arrows, date formats) after Frappe's own export runs (emp_tracking/overrides/xlsx_export.py)
	"frappe.desk.reportview.export_query": "emp_tracking.overrides.xlsx_export.export_query",
	"frappe.desk.query_report.export_query": "emp_tracking.overrides.xlsx_export.export_query_report",
	# 2026-12-23: a work order's KMZ File is kept as an old version (History tab) instead of being deleted
	# when cleared; every other attachment is removed by Frappe's own function (ftth/kmz_versions.py)
	"frappe.desk.form.utils.remove_attach": "emp_tracking.ftth.kmz_versions.remove_attach",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# 2026-10-24: Sites and Complaints in GIS Node's Connections panel (Node merged into GIS Node)
override_doctype_dashboards = {
	"GIS Node": ["emp_tracking.overrides.gis_node.get_dashboard_data"],
}

# 2026-12-03: Maintenance Team dropdowns show only the team name (no series no / area line under
# it); the search still matches series no and area (maintenance_team.team_query)
standard_queries = {
	"Maintenance Team": "emp_tracking.emp_tracking.doctype.maintenance_team.maintenance_team.team_query",
}

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["emp_tracking.utils.before_request"]
# after_request = ["emp_tracking.utils.after_request"]
# Job Events
# ----------
# before_job = ["emp_tracking.utils.before_job"]
# after_job = ["emp_tracking.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"emp_tracking.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# Fixtures
# --------
# HD Ticket "Complaint Information" custom fields and the Default ticket template rows
# that expose them in the Helpdesk UI. Exported to emp_tracking/fixtures/ so they are
# stored in git and re-created on any install/migrate.
# 2026-11-24: doctypes whose Customize Form changes (Property Setters, module "Emp Tracking") ship as fixtures
HR_FORM_DOCTYPES = [
    "Employee", "Attendance", "Expense Claim", "Expense Claim Detail", "Expense Taxes and Charges", "Gratuity",
    "Leave Allocation", "Leave Application", "Leave Encashment", "Payroll Entry", "Salary Slip",
]

fixtures = [
    # 2026-12-17: + NOC Manager (NOC reports, pages, settings and editable master data; noc_access.py)
    {"dt": "Role", "filters": [["name", "in", ["NOC Head", "Area Manager", "Maintenance Agent", "Project Head", "Fiber Team",
        "Splicing Team", "NOC Manager", "Operations Manager"]]]},  # 2026-12-26: + Operations Manager (field_edit_rules.py)
    {"dt": "Workflow State", "filters": [["name", "in", [
        "New", "NOC Verification", "Assigned to Area Manager", "Assigned to Maintenance Team", "Accepted",
        "Rejected", "In Progress", "Restoration", "Fiber Restored", "Awaiting Operator Confirmation",
        # 2026-12-30: + Confirmation Pending (NOC executive checks the field team's photos; user's flow note)
        "Resolved", "Closed", "Confirmation Pending"]]]},
    {"dt": "Workflow Action Master", "filters": [["name", "in", [
        "Start Verification", "Assign to Area Manager", "Assign Maintenance Team", "Accept", "Reject", "Reassign",
        # 2026-10-09: restoration and closure steps.
        "Start Work", "Fiber Restored", "Inform Operator", "Confirm Restored", "Not Restored", "Close",
        # 2026-12-30: into / back from Confirmation Pending
        "Send for Confirmation", "Send Back"]]]},
    {"dt": "Workflow", "filters": [["name", "=", "OHP Maintenance Workflow"]]},
    # 2026-11-30: "Helpdesk NOC" Workspace Sidebar / Desktop Icon fixtures removed (user: no "Helpdesk"
    # on the site); setup.make_navigation deletes them, and the NOC menu is the "NOC Operations" tile.
    # 2026-11-20: Employee form laid out in the 13 sections of the employee master sheet, made with
    # Customize Form (Custom Fields + Property Setters, module "Emp Tracking"). After changing the
    # Employee form in Customize Form, set Module = Emp Tracking on new rows and re-export fixtures.
    {"dt": "Custom Field", "filters": [["dt", "=", "Employee"], ["module", "=", "Emp Tracking"]]},
    # 2026-11-24: + the HR / Payroll form and list settings made in Customize Form (naming series,
    # Salary Slip / Payroll Entry list columns, track changes, hidden accounting dimensions). Their
    # Property Setters carry module "Emp Tracking" too. Masters and settings: see hr_setup.py.
    {"dt": "Property Setter", "filters": [["doc_type", "in", HR_FORM_DOCTYPES], ["module", "=", "Emp Tracking"]]},
]
