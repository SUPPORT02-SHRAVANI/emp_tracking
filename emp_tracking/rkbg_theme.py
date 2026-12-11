# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# RKBG desk themes, created 2026-12-02 (user: "add RKBG and dark blue theme").
#
# Frappe's own setting (User.desk_theme) only accepts Light / Dark / Automatic, so each extra
# theme is a base mode plus a colour layer: the base goes into desk_theme as usual, the colour
# theme into the user's defaults ("rkbg_theme"), which Frappe already sends to the browser at
# login (frappe.boot.user.defaults). public/js/rkbg_themes.js shows the themes in Frappe's Toggle
# Theme dialog and puts data-rkbg-theme on the page; public/css/rkbg_themes.css holds the colours.

import frappe
from frappe import _

# theme key -> Frappe base mode. Add a theme here and in rkbg_themes.css / rkbg_themes.js.
THEMES = {
	"rkbg": "Light",
	"dark-blue": "Dark",
}
DEFAULT_KEY = "rkbg_theme"


# Date: 2026-12-02
@frappe.whitelist(methods=["POST"])
def set_theme(theme=None):
	"""Saves the current user's colour theme (empty = Frappe's own Light / Dark / Automatic) and,
	for an RKBG theme, its base mode in User.desk_theme."""
	theme = (theme or "").strip()
	if theme and theme not in THEMES:
		frappe.throw(_("Unknown theme {0}").format(theme))
	frappe.defaults.set_user_default(DEFAULT_KEY, theme)
	if theme:
		frappe.db.set_value("User", frappe.session.user, "desk_theme", THEMES[theme])
	return theme
