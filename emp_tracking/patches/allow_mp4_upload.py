# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# ---------------------------------------------------------------------------------------------
# Allow MP4 uploads. Created: 2026-12-19.
#
# User: "allow mp4 in video". The OverHead work order's Route Video (uploaded by the Fiber Team) was
# refused because System Settings > Allowed File Extensions lists only images, PDF, Office files,
# KMZ / KML, TXT, JSON and ZIP. This adds MP4 to that list. An empty list means every type is allowed
# already, so it is left empty. Runs once per site (patches.txt); safe to run again.
# ---------------------------------------------------------------------------------------------

import frappe


def execute():
	current = frappe.db.get_single_value("System Settings", "allowed_file_extensions") or ""
	extensions = [line.strip() for line in current.splitlines() if line.strip()]
	# empty = no restriction at all: nothing to add
	if not extensions or "MP4" in {e.upper() for e in extensions}:
		return
	extensions.append("MP4")
	# Database: one Single value; set_single_value also clears the System Settings cache
	frappe.db.set_single_value("System Settings", "allowed_file_extensions", "\n".join(extensions))
