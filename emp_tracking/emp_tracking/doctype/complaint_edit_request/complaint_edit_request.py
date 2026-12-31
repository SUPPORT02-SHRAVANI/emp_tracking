# Copyright (c) 2026, Frappe Technologies and contributors
# For license information, please see license.txt

# ---------------------------------------------------------------------------------------------
# Complaint Edit Request: NOC executives' edit lock on complaints, and the approval that lifts it.
# Created 2026-12-16 (user's request: "NOC executive cannot edit any complaint if the complaint is
# restored ... it should go to Rishi for permission, and they can edit only today's complaint").
#
# How it works
#   - A NOC executive is a user with the NOC Head role who is neither the Complaint edit approver
#     (EVision Settings, Rishi) nor a System Manager. There is no separate NOC Executive role:
#     executives and the NOC head share NOC Head (see CHANGELOG 2026-12-01).
#     2026-12-17: a user who also has the new NOC Manager role is not an executive either; what an
#     executive may see in NOC Operations is in emp_tracking/noc_access.py.
#   - For an executive a saved complaint is locked when it is restored (RESTORED_STATES), or when it
#     was created before today (the day runs midnight to midnight, user's choice 2026-12-16).
#   - check_edit_lock() (Complaint Information.validate) refuses an executive's save that changes a
#     field of a locked complaint, unless the approver has approved an edit request for that
#     executive and complaint that is still valid (till midnight of the approval day).
#   - Workflow actions are never blocked (user: "it should still go on next stage and do not wait to
#     get the permission"): Frappe's apply_workflow reloads the complaint from the database, so such
#     a save changes only the workflow state. Filling an empty closure field (FILL_WHEN_EMPTY) is
#     allowed too, because Close needs the RFO.
#   - get_complaint_history(): the complaint's history (created, every stage change and edit with
#     who and when, edit requests), from Frappe's Version log; shown in the form's History tab.
#   - 2026-12-28 get_complaint_background(): who worked on the complaint, and the earlier complaints on
#     the same LINKID / Society / node with their team, people and RFO (History tab, user's request).
# ---------------------------------------------------------------------------------------------

import json

import frappe
from frappe import _
from frappe.model import no_value_fields, table_fields
from frappe.model.document import Document
from frappe.utils import add_days, cstr, flt, get_datetime, get_datetime_str, getdate, now_datetime, nowdate

# Workflow steps from which a complaint counts as restored (fixtures/workflow.json).
# 2026-12-30: + Confirmation Pending (field work in; new order In Progress -> Confirmation Pending -> Operator
# Confirmation -> Fiber Restored -> Closed)
RESTORED_STATES = ("Confirmation Pending", "Fiber Restored", "Awaiting Operator Confirmation", "Resolved", "Closed")

# Fields an executive may fill while they are empty, even on a locked complaint: the closure details
# the Close step needs. Changing a filled value still needs approval.
FILL_WHEN_EMPTY = ("rfo", "rfo_type", "closure_remarks", "evision_closed_on", "company_closed_on")

# Not compared as edits: set by the workflow or worked out by the server on every save.
NOT_EDITS = {"workflow_state", "modified", "modified_by"}

NUMBER_TYPES = ("Int", "Float", "Currency", "Percent", "Check", "Duration", "Rating")
DATE_TYPES = ("Date", "Datetime", "Time")


class ComplaintEditRequest(Document):
	pass


# Date: 2026-12-16
def approver():
	"""The Complaint edit approver's login (EVision Settings), or None when it is not set."""
	from emp_tracking.emp_tracking.doctype.evision_settings.evision_settings import setting

	return setting("complaint_edit_approver") or None


# Date: 2026-12-16

def is_noc_executive(user=None):
	"""True for a NOC Head user who is not the approver, a System Manager or Administrator."""
	user = user or frappe.session.user
	if user in ("Administrator", "Guest") or user == approver():
		return False
	roles = frappe.get_roles(user)
	# 2026-12-17: a NOC Manager (Rishi and the managers, noc_access.py) is not an executive either
	return "NOC Head" in roles and "System Manager" not in roles and "NOC Manager" not in roles


# Date: 2026-12-16
def lock_reason(doc):
	"""Why a saved complaint is locked for executives ('' when it is not). doc holds the saved values."""
	if not doc or not doc.get("creation"):
		return ""
	if doc.get("workflow_state") in RESTORED_STATES:
		return _("Restored ({0})").format(_(doc.workflow_state))
	# midnight to midnight: created on an earlier calendar day than today
	if getdate(doc.creation) < getdate(nowdate()):
		return _("Created on {0}, not today").format(frappe.format(getdate(doc.creation), {"fieldtype": "Date"}))
	return ""


# Date: 2026-12-16
def _norm(df, value):
	"""A field value in one comparable form (the browser sends strings, the database gives types)."""
	if df.fieldtype in NUMBER_TYPES:
		return flt(value)
	if df.fieldtype in DATE_TYPES:
		return cstr(get_datetime(value)) if value else ""
	return cstr(value).strip()


# Date: 2026-12-16
def _rows(doc, df):
	"""A child table as plain comparable rows (no name / idx / owner / timestamps)."""
	meta = frappe.get_meta(df.options)
	return [
		{f.fieldname: _norm(f, row.get(f.fieldname)) for f in meta.fields if f.fieldtype not in no_value_fields}
		for row in (doc.get(df.fieldname) or [])
	]


# Date: 2026-12-16
def changed_fields(doc, before):
	"""Field names the user changed between the saved complaint (before) and this save (doc).

	Read-only fields are skipped: the server works them out on every save (MTTR, SLA, aging ...).
	So are fetch_from fields: Frappe refills them from their link before validate (e.g. Area Manager
	(Login) from the Area Manager), and a change of the link itself is still caught."""
	changed = []
	for df in doc.meta.fields:
		if df.fieldname in NOT_EDITS or df.read_only or df.fetch_from:
			continue
		if df.fieldtype in table_fields:
			if _rows(doc, df) != _rows(before, df):
				changed.append(df.fieldname)
		elif df.fieldtype not in no_value_fields:
			if _norm(df, doc.get(df.fieldname)) != _norm(df, before.get(df.fieldname)):
				# an empty closure field may be filled in (Close needs it)
				if df.fieldname in FILL_WHEN_EMPTY and not before.get(df.fieldname):
					continue
				changed.append(df.fieldname)
	return changed


# Date: 2026-12-16
def approved_till(complaint, user=None):
	"""Until when user may edit complaint by an approved request (None when there is no valid one)."""
	user = user or frappe.session.user
	till = frappe.db.get_value("Complaint Edit Request",
		{"complaint": complaint, "requested_by": user, "status": "Approved", "valid_till": [">", now_datetime()]},
		"valid_till", order_by="valid_till desc")
	return till or None


# Date: 2026-12-16
def check_edit_lock(doc):
	"""Called first in Complaint Information.validate: refuse a NOC executive's edit of a locked
	complaint without a valid approval. New complaints and workflow-only saves always pass."""
	if doc.is_new() or doc.flags.ignore_edit_lock or not is_noc_executive():
		return
	before = doc.get_doc_before_save()
	reason = lock_reason(before)
	if not reason:
		return
	changed = changed_fields(doc, before)
	if not changed or approved_till(doc.name):
		return
	labels = ", ".join(_(doc.meta.get_label(f)) for f in changed[:6]) + (" ..." if len(changed) > 6 else "")
	frappe.throw(
		_("This complaint is locked for editing: {0}. Changed: {1}.<br>Use <b>Request Edit</b> to ask {2} for permission. Workflow actions still work.").format(
			reason, labels, frappe.utils.get_fullname(approver()) if approver() else _("the Complaint edit approver")),
		title=_("Complaint Locked"))


# Date: 2026-12-16
def edit_lock_info(doc):
	"""What the form needs to know (set as __onload.edit_lock by Complaint Information.onload)."""
	info = {"executive": is_noc_executive(), "is_approver": False, "locked": "", "approved_till": None,
		"my_pending": None, "to_decide": [], "approver_name": None}
	user = frappe.session.user
	appr = approver()
	info["approver_name"] = frappe.utils.get_fullname(appr) if appr else None
	info["is_approver"] = user == appr or "System Manager" in frappe.get_roles(user)
	if doc.is_new():
		return info
	if info["executive"]:
		info["locked"] = lock_reason(doc)
		info["approved_till"] = approved_till(doc.name)
		info["my_pending"] = frappe.db.get_value("Complaint Edit Request",
			{"complaint": doc.name, "requested_by": user, "status": "Pending"}, "name")
	if info["is_approver"]:
		info["to_decide"] = frappe.get_all("Complaint Edit Request",
			filters={"complaint": doc.name, "status": "Pending"},
			fields=["name", "requested_by_name", "reason", "lock_reason", "creation"], order_by="creation")
	return info


# Date: 2026-12-16
def _notify(users, doc_name, subject, reference=("Complaint Information", None)):
	"""Bell notification (Notification Log) for users about a complaint."""
	from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification

	users = [u for u in users if u]
	if users:
		enqueue_create_notification(users, {"type": "Alert", "document_type": reference[0],
			"document_name": reference[1] or doc_name, "subject": subject, "from_user": frappe.session.user})


# Date: 2026-12-16
@frappe.whitelist()
def request_complaint_edit(complaint, reason):
	"""A NOC executive asks the approver to edit a locked complaint. Returns the request's name."""
	reason = cstr(reason).strip()
	if not reason:
		frappe.throw(_("Write what needs to change and why."))
	doc = frappe.get_doc("Complaint Information", complaint)
	doc.check_permission("read")
	if not is_noc_executive():
		frappe.throw(_("Only NOC executives need to request an edit."))
	why = lock_reason(doc)
	if not why:
		frappe.throw(_("This complaint is not locked: you can edit it."))
	if approved_till(complaint):
		frappe.throw(_("You already have permission to edit this complaint."))
	appr = approver()
	if not appr:
		frappe.throw(_("No Complaint edit approver is set in EVision Settings. Please ask the administrator."))
	user = frappe.session.user
	pending = frappe.db.get_value("Complaint Edit Request",
		{"complaint": complaint, "requested_by": user, "status": "Pending"}, "name")
	if pending:
		return pending
	req = frappe.get_doc({"doctype": "Complaint Edit Request", "complaint": complaint, "requested_by": user,
		"lock_reason": why, "reason": reason[:1000], "status": "Pending", "approver": appr})
	# NOC executives only read this doctype; the request is made here, after the checks above
	req.insert(ignore_permissions=True)
	doc.add_comment("Info", _("Edit requested by {0} ({1}): {2}").format(
		frappe.utils.get_fullname(user), req.name, frappe.utils.escape_html(reason[:300])))
	_notify([appr], complaint, _("{0} asks to edit complaint {1}: {2}").format(
		frappe.utils.get_fullname(user), complaint, reason[:100]))
	return req.name


# Date: 2026-12-16
@frappe.whitelist()
def decide_complaint_edit(request, decision, remarks=None):
	"""The approver (or a System Manager) approves or rejects a pending request. An approval lets the
	executive edit the complaint until midnight of today."""
	if decision not in ("Approved", "Rejected"):
		frappe.throw(_("Decision must be Approved or Rejected."))
	user = frappe.session.user
	if user != approver() and "System Manager" not in frappe.get_roles(user):
		frappe.throw(_("Only the Complaint edit approver can decide edit requests."), frappe.PermissionError)
	req = frappe.get_doc("Complaint Edit Request", request)
	if req.status != "Pending":
		frappe.throw(_("This request is already {0}.").format(_(req.status)))
	req.status = decision
	req.decided_by = user
	req.decided_on = now_datetime()
	req.approver_remarks = cstr(remarks).strip()[:1000] or None
	# midnight to midnight: the permission ends at the end of the day it is given
	req.valid_till = get_datetime(f"{add_days(nowdate(), 1)} 00:00:00") if decision == "Approved" else None
	req.save(ignore_permissions=True)
	frappe.get_doc("Complaint Information", req.complaint).add_comment("Info",
		_("Edit request {0} of {1} {2} by {3}{4}").format(req.name, req.requested_by_name or req.requested_by,
			_("approved (till midnight)") if decision == "Approved" else _("rejected"),
			frappe.utils.get_fullname(user), (": " + frappe.utils.escape_html(req.approver_remarks)) if req.approver_remarks else ""))
	_notify([req.requested_by], req.complaint, _("Your edit request for complaint {0} was {1}").format(
		req.complaint, _("approved: you can edit it until midnight") if decision == "Approved" else _("rejected")))
	return req.status


# ---- complaint history (2026-12-16, user: "who solved it tomorrow ... history should be visible") ----

# Worked out by the server on every save or every hour: left out of the history, they would bury the
# real changes.
HISTORY_SKIP = {"aging", "delay_in_assigning", "evision_mttr", "company_mttr", "waiting_for_confirmation",
	"evision_sla", "company_sla", "modified", "society_name", "team_leader_name", "area_manager_staff_no"}


# Date: 2026-12-16
def _show(df, value):
	"""A value as the history shows it (dates formatted, links as they are, long text shortened)."""
	if value in (None, ""):
		return "—"
	if df and df.fieldtype in ("Datetime", "Date"):
		return frappe.format(value, df)
	text = cstr(value)
	return text if len(text) <= 80 else text[:77] + "..."


# Date: 2026-12-16
@frappe.whitelist()
def get_complaint_history(complaint):
	"""Everything that happened to a complaint, oldest first: created, each stage change and field edit
	(from the Version log, track_changes) with who and when, and edit requests / decisions.

	Each event: {on, user, user_name, kind ('created' | 'stage' | 'edit' | 'request'), stage_from,
	stage_to, changes: [[label, old, new]], note}."""
	doc = frappe.get_doc("Complaint Information", complaint)
	doc.check_permission("read")
	meta = doc.meta
	names = {}

	def name_of(user):
		if user not in names:
			names[user] = frappe.utils.get_fullname(user) if user else ""
		return names[user]

	events = [{"on": get_datetime_str(doc.creation), "user": doc.owner, "user_name": name_of(doc.owner),
		"kind": "created", "stage_to": "New", "changes": [], "note": _("Complaint registered")}]

	for v in frappe.get_all("Version", filters={"ref_doctype": meta.name, "docname": complaint},
			fields=["owner", "creation", "data"], order_by="creation asc"):
		try:
			data = json.loads(v.data or "{}")
		except ValueError:
			continue
		ev = {"on": get_datetime_str(v.creation), "user": v.owner, "user_name": name_of(v.owner),
			"kind": "edit", "changes": []}
		for field, old, new in data.get("changed") or []:
			if field == "workflow_state":
				ev.update(kind="stage", stage_from=old, stage_to=new)
				continue
			if field in HISTORY_SKIP:
				continue
			df = meta.get_field(field)
			label = _(df.label) if df else field
			# long texts (the pasted message ...) shortened would look the same: just say it changed
			if df and df.fieldtype in ("Small Text", "Text", "Long Text", "Text Editor") and max(
					len(cstr(old)), len(cstr(new))) > 80:
				ev["changes"].append([label, "", _("text changed")])
			else:
				ev["changes"].append([label, _show(df, old), _show(df, new)])
		for key in ("added", "removed", "row_changed"):
			for row in data.get(key) or []:
				df = meta.get_field(row[0])
				label = _(df.label) if df else row[0]
				ev["changes"].append([label, "", {"added": _("row added"), "removed": _("row removed"),
					"row_changed": _("row changed")}[key]])
		if ev["kind"] == "stage" or ev["changes"]:
			events.append(ev)

	for r in frappe.get_all("Complaint Edit Request", filters={"complaint": complaint},
			fields=["name", "requested_by", "requested_by_name", "reason", "status", "creation",
				"decided_by", "decided_on", "approver_remarks"], order_by="creation"):
		events.append({"on": get_datetime_str(r.creation), "user": r.requested_by,
			"user_name": r.requested_by_name or name_of(r.requested_by), "kind": "request", "changes": [],
			"note": _("Asked to edit ({0}): {1}").format(r.name, r.reason)})
		if r.decided_on:
			events.append({"on": get_datetime_str(r.decided_on), "user": r.decided_by,
				"user_name": name_of(r.decided_by), "kind": "request", "changes": [],
				"note": _("Edit request {0} {1}{2}").format(r.name, _(r.status).lower(),
					(": " + r.approver_remarks) if r.approver_remarks else "")})

	events.sort(key=lambda e: e["on"])
	return events


# Date: 2026-12-28
# The people fields of a complaint, in the order shown (label, field).
WORK_PEOPLE = (("Splicer", "splicer"), ("Assistant Splicer", "rider"), ("2nd Splicer", "second_splicer"),
	("2nd Assistant Splicer", "second_rider"))


@frappe.whitelist()
def get_complaint_background(complaint):
	"""For the History tab (user: "history means who worked on it, and if that complaint came before, its
	information"):
	  worked:  who worked on this complaint: registered by, Area Manager, team, splicers;
	  earlier: complaints registered before this one on the same LINKID (else the same Society /
	           Building, else the same node), newest first, at most 20, each with its team, people, RFO
	           and dates; match = which of the three was used.
	Read permission on this complaint is enough to see the earlier ones on its link (an Area Manager
	otherwise sees only complaints assigned to them)."""
	doc = frappe.get_doc("Complaint Information", complaint)
	doc.check_permission("read")

	worked = [[_("Registered by"), doc.registered_by or frappe.utils.get_fullname(doc.owner)],
		[_("Area Manager"), doc.area_manager_staff], [_("Team"), doc.maintenance_team]]
	if doc.get("mapped_vendor"):
		worked.append([_("Vendor"), doc.mapped_vendor])
	people = {f: doc.get(f) for _label, f in WORK_PEOPLE if doc.get(f)}
	earlier, match = [], None
	for field, label in (("linkid", _("LINKID")), ("site", _("Society / Building")), ("node_id", _("Node"))):
		if doc.get(field):
			match = [label, doc.get(field)]
			earlier = frappe.get_all("Complaint Information",
				filters={field: doc.get(field), "name": ["!=", doc.name], "creation": ["<", doc.creation]},
				fields=["name", "registered_on", "creation", "workflow_state", "incident_number",
					"maintenance_team", "mapped_vendor", "area_manager_staff", "rfo", "rfo_type",
					"closure_remarks", "evision_closed_on", *[f for _l, f in WORK_PEOPLE]],
				order_by="creation desc", limit=20)
			break
	for row in earlier:
		people.update({f"{row.name}:{f}": row.get(f) for _l, f in WORK_PEOPLE if row.get(f)})
	names = dict(frappe.get_all("Employee", filters={"name": ["in", list(set(people.values()))]},
		fields=["name", "employee_name"], as_list=True)) if people else {}

	def people_of(d):
		return [[_(label), names.get(d.get(f)) or d.get(f)] for label, f in WORK_PEOPLE if d.get(f)]

	worked += people_of(doc)
	return {
		"worked": [w for w in worked if w[1]],
		"match": match,
		"earlier": [{
			"name": r.name, "on": get_datetime_str(r.registered_on or r.creation), "stage": r.workflow_state,
			"incident": r.incident_number, "team": r.mapped_vendor or r.maintenance_team,
			"manager": r.area_manager_staff, "people": people_of(r), "rfo": r.rfo, "rfo_type": r.rfo_type,
			"remarks": r.closure_remarks,
			"closed_on": get_datetime_str(r.evision_closed_on) if r.evision_closed_on else None,
		} for r in earlier],
	}
