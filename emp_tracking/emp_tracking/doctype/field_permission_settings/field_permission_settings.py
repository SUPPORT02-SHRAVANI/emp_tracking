# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# Field Permission Settings (Single). Created 2026-12-30.
# Holds the grid edited on the Permission Settings page: for each complaint / work order field and each column
# of the user's sheet (NOC_and_OH_Fields.xlsx), "e" (edit), "v" (view) or "" (hidden). field_edit_rules.py reads
# it in place of its fixed sheet rules (user: "here add permission settings" in OverHead Project > Settings;
# chosen: an E / V editor). Written only by field_edit_rules.save_permission_grid, never typed here.
# Change log
#   2026-12-30  app_rules_json: what the mobile app shows, and to whom (Splicer / Assistant Splicer / Area Manager),
#               written by the page's "Mobile app" view (app_visibility.save_app_grid; user: "in OH and NOC settings
#               also add what to be shown on app and to whom").

from frappe.model.document import Document


class FieldPermissionSettings(Document):
	# Date: 2026-12-30
	def on_update(self):
		"""The rules are cached (field_edit_rules._effective, app_visibility.app_visibility); a save drops both."""
		from emp_tracking.app_visibility import clear_app_cache
		from emp_tracking.field_edit_rules import clear_rules_cache

		clear_rules_cache()
		clear_app_cache()
