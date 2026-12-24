# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# FTTH Settings: values shared by every work order, the automatic checks, and (2026-12-04) who gets
# the "New work order" mail (sent by emp_tracking/ftth_mail.py; off until switched on here).
#
# Change log
#   2026-12-04  Splicing Teams per Work Order (splicing_team_size): 1 to 4, default 2; the work order
#               form shows that many Splicer + Assistant Splicer teams (splicing_team_count()).
#   2026-12-10  New work order mail: "Ask to mail a new work order after its first save" (new_wo_mail,
#               default on); the recipients are the suggestions in the form's mail dialog
#               (ftth_mail.mail_suggestions), where more addresses can be added.
#   2026-12-10  Road Route Provider (road_route_provider): OpenStreetMap (OSRM), no key, the default; or
#               OpenRouteService with its key (ftth_work_order.road_route).
#   2026-12-23  Testing section: "Testing: ask who to notify on Send" (test_notify). While ticked, a sent work
#               order notifies only the address(es) typed in the form's box (ftth_stages.notify_test).

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint

# Team fields on FTTH Work Order: (splicer, assistant splicer) per team. The assistant fields keep
# their old "rider_n" names so existing data, imports and reports stay as they were.
SPLICING_TEAM_FIELDS = (("splicer", "rider_1"), ("splicer_2", "rider_2"), ("splicer_3", "rider_3"),
						("splicer_4", "rider_4"))
DEFAULT_SPLICING_TEAMS = 2


class FTTHSettings(Document):
	def validate(self):
		teams = cint(self.splicing_team_size)
		if teams and not 1 <= teams <= len(SPLICING_TEAM_FIELDS):
			frappe.throw(_("Splicing Teams per Work Order must be from 1 to {0}.").format(len(SPLICING_TEAM_FIELDS)))


def splicing_team_count():
	"""Teams the work order form shows (FTTH Settings; 2 when not set, at most 4)."""
	teams = cint(frappe.db.get_single_value("FTTH Settings", "splicing_team_size")) or DEFAULT_SPLICING_TEAMS
	return max(1, min(teams, len(SPLICING_TEAM_FIELDS)))
