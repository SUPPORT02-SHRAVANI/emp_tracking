# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# New FTTH Work Order mail
#
# How this file works
#   2026-12-10: nothing is mailed automatically any more. After a new work order's first save the
#   form asks "Send this work order by mail?" (ftth_work_order.js, when FTTH Settings > "Ask to mail
#   a new work order" is on); the "Mail Work Order" button opens the same dialog later. The dialog
#   suggests the people chosen in FTTH Settings > New work order mail (mail_suggestions), the user
#   may add / remove addresses, and send_work_order_mail() sends it. Suggested people
#   (user: "when work order is created give setting option on mail who should get notified"):
#     - the work order's Area Manager and / or Manager (from its GIS Node): their login's email,
#       else the Employee's company / preferred / personal email (Field Staff > Employee);
#     - everyone with the chosen roles, the chosen users, and any other addresses typed there.
#   FTTH Imports never ask or send. frappe.sendmail queues the mail (Email Queue).
#
# Change log
#   2026-12-04  Created.
#   2026-12-10  Save first, then send: a work order typed on the form is mailed with its first Send
#               (mail_new_work_order, called from ftth_stages.on_update), not when it is created.
#   2026-12-10  Replaced by asking (user: "after saving the WO for first it should ask should i send it
#               into mail to someone, in settings give option to add email address"): the automatic
#               mail (after_insert hook, first Send) is gone; mail_suggestions() / send_work_order_mail()
#               serve the form's mail dialog, which shows the settings' recipients and takes more.
#   2026-12-19  Mail row "IBD Team / Vendor" reads "Vendor" (user's request).
# ---------------------------------------------------------------------------------------------

import re

import frappe
from frappe import _
from frappe.utils import escape_html, get_url_to_form, validate_email_address

from emp_tracking.ftth_stages import users_with_role


# Date: 2026-12-10
@frappe.whitelist()
def mail_suggestions(name):
	"""For the form's mail dialog: the suggested addresses (FTTH Settings), the subject, and whether
	the form should ask by itself after a new work order's first save (the settings switch)."""
	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("read")
	return {
		"recipients": recipients_for(doc),
		"subject": subject(doc),
		"ask": bool(frappe.db.get_single_value("FTTH Settings", "new_wo_mail")),
	}


# Date: 2026-12-10
@frappe.whitelist(methods=["POST"])
def send_work_order_mail(name, recipients):
	"""Queue the work order mail to the addresses chosen in the dialog (comma / space / new line
	separated). A wrong address stops the send with a message, so a typo is noticed."""
	doc = frappe.get_doc("FTTH Work Order", name)
	doc.check_permission("read")
	emails = [e.strip() for e in re.split(r"[,;\s]+", recipients or "") if e.strip()]
	bad = [e for e in emails if not validate_email_address(e)]
	if bad:
		frappe.throw(_("Not a valid email address: {0}").format(", ".join(escape_html(b) for b in bad)))
	emails = list(dict.fromkeys(emails))  # same address once
	if not emails:
		frappe.throw(_("Add at least one email address."))
	frappe.sendmail(
		recipients=emails,
		subject=subject(doc),
		message=message(doc),
		reference_doctype=doc.doctype,
		reference_name=doc.name,
	)
	# shown in the work order's timeline, so others see who was told
	doc.add_comment("Info", _("Work order mailed to {0}").format(", ".join(emails)))
	return emails


def subject(doc):
	return _("New work order {0}: {1}").format(doc.wo_id or doc.name, doc.end_location or doc.unique_id or "")


# Date: 2026-12-04 (2026-12-10: suggestions for the dialog, no longer tied to the settings switch)
def recipients_for(doc):
	"""Email addresses from FTTH Settings > New work order mail."""
	s = frappe.get_cached_doc("FTTH Settings")
	emails = []
	if s.get("mail_area_manager"):
		emails.append(person_email(doc.get("area_manager_user"), doc.get("area_manager")))
	if s.get("mail_manager"):
		emails.append(person_email(doc.get("manager_user"), doc.get("manager")))
	for row in s.get("mail_roles") or []:
		emails += [user_email(u) for u in users_with_role(row.role)]
	for row in s.get("mail_users") or []:
		emails.append(user_email(row.user))
	emails += re.split(r"[,;\s]+", s.get("mail_emails") or "")
	# valid, distinct addresses only (a bad one typed in the settings is skipped, not an error)
	seen = []
	for e in emails:
		e = (e or "").strip()
		if e and e.lower() not in [x.lower() for x in seen] and validate_email_address(e):
			seen.append(e)
	return seen


# Date: 2026-12-04
def user_email(user):
	"""A login's email (the User's email field; the name for older users without one)."""
	if not user or user in ("Administrator", "Guest"):
		return None
	return frappe.db.get_value("User", user, "email") or (user if "@" in user else None)


# Date: 2026-12-04
def person_email(user, person):
	"""Email of the Area Manager / Manager: their login's email, else their Employee's company,
	preferred or personal email (Field Staff > Employee)."""
	email = user_email(user)
	if email or not person:
		return email
	employee = frappe.db.get_value("Field Staff", person.strip(), "employee")
	if not employee:
		return None
	e = frappe.db.get_value("Employee", employee, ["company_email", "prefered_email", "personal_email"], as_dict=True) or {}
	return e.get("company_email") or e.get("prefered_email") or e.get("personal_email")


# Date: 2026-12-04
def message(doc):
	"""The mail's body: the work order's main details and a link to open it."""
	rows = [
		(_("WO ID"), doc.wo_id), (_("Airtel Unique ID"), doc.unique_id), (_("End location"), doc.get("end_location")),
		(_("B end"), doc.get("b_end")), (_("GIS"), doc.gis), (_("Area"), doc.area),
		(_("Area Manager"), doc.area_manager), (_("Manager"), doc.manager), (_("Segment"), doc.segment),
		(_("WO received"), frappe.format(doc.wo_received_date, {"fieldtype": "Date"}) if doc.wo_received_date else None),
		(_("Vendor"), doc.ibd_team), (_("HP"), doc.hp),
	]
	table = "".join(
		f'<tr><td style="padding:4px 12px 4px 0;color:#6b7280">{escape_html(label)}</td>'
		f'<td style="padding:4px 0"><b>{escape_html(str(value))}</b></td></tr>'
		for label, value in rows if value not in (None, "")
	)
	link = get_url_to_form(doc.doctype, doc.name)
	return (
		f"<p>{escape_html(_('A new work order was created.'))}</p><table>{table}</table>"
		f'<p><a href="{link}">{escape_html(_("Open work order {0}").format(doc.name))}</a></p>'
	)
