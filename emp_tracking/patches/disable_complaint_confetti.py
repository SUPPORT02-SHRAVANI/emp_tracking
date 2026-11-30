# ---------------------------------------------------------------------------------------------
# Patch: turn off the Client Script "confetti" on Complaint Information. Created 2026-11-28.
# It was made in the desk (2026-10-03, not part of the app's code) and threw confetti over the
# screen after every complaint save; the user asked to remove it. It is only disabled (enabled = 0),
# not deleted, so it can be switched back on from the Client Script list if ever wanted.
# ---------------------------------------------------------------------------------------------

import frappe


def execute():
	for name in frappe.get_all("Client Script", filters={"dt": "Complaint Information", "enabled": 1}, pluck="name"):
		script = frappe.db.get_value("Client Script", name, "script") or ""
		# only the confetti script; the other Complaint Information client scripts stay on
		if name == "confetti" or "show_confetti" in script:
			frappe.db.set_value("Client Script", name, "enabled", 0)
