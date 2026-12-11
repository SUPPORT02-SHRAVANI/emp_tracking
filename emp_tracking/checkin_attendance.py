# Copyright (c) 2026, milind and contributors
# For license information, please see license.txt

"""Employee Checkin -> "Mark Present": HR approves a day's attendance as Present. Created 2026-12-10.

User's request (2026-12-10): "in Employee Checkin give a button on the top right corner to approve
attendance and mark it as present". Choices made by the user: the button is on the Employee Checkin
form and on the list (Actions, for the selected checkins); when the day already has an attendance
that is not Present (Absent, Half Day ...), it is replaced by a Present one; only HR Manager / HR User
(and System Manager) may use it.

How it works
	mark_present(checkins) takes Employee Checkin names. Each distinct (employee, day of the checkin
	time) becomes one Present Attendance:
		- already a submitted Present attendance: nothing changes (reported as "already present");
		- a draft attendance: set to Present and submitted;
		- a submitted attendance with another status: cancelled (HRMS unlinks its checkins), and a new
		  Present attendance is made as its amendment (amended_from), so the old one stays in history;
		- no attendance: a new Present attendance is made and submitted.
	The day's checkins are then linked to the Present attendance (Employee Checkin.attendance), as
	HRMS's auto attendance does, and a comment on the attendance records who approved it.
	Each day is saved on its own: one failing day (e.g. a leave on that day) does not stop the others,
	and its error is returned to the screen.

	The day is the calendar date of the checkin time, the same day the "Daily Punches" report uses.

Change log
	2026-12-10  Created.
"""

import frappe
from frappe import _
from frappe.utils import get_fullname, getdate

# Roles that may approve (user's choice, 2026-12-10). Also checked in the browser to show the button.
APPROVER_ROLES = {"HR Manager", "HR User", "System Manager"}


def can_approve(user=None):
	return bool(APPROVER_ROLES & set(frappe.get_roles(user or frappe.session.user)))


@frappe.whitelist()
def mark_present(checkins):
	"""Mark the employee-days of these checkins Present. Returns one result per employee-day."""
	if not can_approve():
		frappe.throw(_("Only HR Manager or HR User can approve attendance."), frappe.PermissionError)
	frappe.has_permission("Attendance", "create", throw=True)
	frappe.has_permission("Attendance", "submit", throw=True)

	names = frappe.parse_json(checkins) if isinstance(checkins, str) and checkins.startswith("[") else checkins
	if isinstance(names, str):
		names = [names]
	if not names:
		frappe.throw(_("Select at least one Employee Checkin."))

	rows = frappe.get_all("Employee Checkin", filters={"name": ["in", list(names)]},
						  fields=["name", "employee", "employee_name", "time", "shift"])
	days = {}
	for r in rows:
		day = getdate(r.time)
		d = days.setdefault((r.employee, day), {"employee": r.employee, "employee_name": r.employee_name,
												 "date": day, "shift": None})
		d["shift"] = d["shift"] or r.shift

	results = []
	for (_employee, _day), d in sorted(days.items(), key=lambda kv: (str(kv[0][1]), kv[0][0])):
		try:
			outcome, attendance = mark_day(d["employee"], d["date"], d["shift"])
			frappe.db.commit()  # each day on its own (see module doc)
			results.append({**d, "ok": 1, "outcome": outcome, "attendance": attendance})
		except Exception as e:
			frappe.db.rollback()
			results.append({**d, "ok": 0, "outcome": "error",
							"message": frappe.utils.strip_html(str(e)) or _("Could not mark attendance")})
	return results


def mark_day(employee, day, shift=None):
	"""Make (employee, day) Present. Returns (outcome, attendance name)."""
	existing = frappe.get_all("Attendance", filters={"employee": employee, "attendance_date": day, "docstatus": ["<", 2]},
							  fields=["name", "status", "docstatus"], order_by="docstatus desc, creation desc")
	approver = get_fullname(frappe.session.user)

	# Already Present and submitted: only make sure the day's checkins point to it.
	for a in existing:
		if a.docstatus == 1 and a.status == "Present":
			link_checkins(employee, day, a.name)
			return "already present", a.name

	amended_from = None
	for a in existing:
		doc = frappe.get_doc("Attendance", a.name)
		if a.docstatus == 0:
			# A draft: approve it as Present.
			doc.status = "Present"
			if shift and not doc.shift:
				doc.shift = shift
			doc.save()
			doc.submit()
			doc.add_comment("Comment", _("Marked Present from Employee Checkin by {0}.").format(approver))
			link_checkins(employee, day, doc.name)
			return "draft submitted as present", doc.name
		# Submitted with another status: cancel it; the new Present attendance amends it.
		doc.cancel()
		amended_from = amended_from or doc.name

	att = frappe.get_doc({
		"doctype": "Attendance",
		"employee": employee,
		"attendance_date": day,
		"status": "Present",
		"shift": shift,
		"company": frappe.db.get_value("Employee", employee, "company"),
		"amended_from": amended_from,
	})
	att.insert()
	att.submit()
	note = _("Marked Present from Employee Checkin by {0}.").format(approver)
	if amended_from:
		note += " " + _("Replaces {0}.").format(amended_from)
	att.add_comment("Comment", note)
	link_checkins(employee, day, att.name)
	return ("changed to present" if amended_from else "marked present"), att.name


def link_checkins(employee, day, attendance):
	"""Point the employee's checkins of that day to the attendance (as HRMS auto attendance does)."""
	names = frappe.get_all("Employee Checkin", filters={
		"employee": employee,
		"time": ["between", [f"{day} 00:00:00", f"{day} 23:59:59.999999"]],
	}, pluck="name")
	for name in names:
		frappe.db.set_value("Employee Checkin", name, "attendance", attendance, update_modified=False)
