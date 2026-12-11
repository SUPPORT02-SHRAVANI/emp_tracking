// Copyright (c) 2026, Softworld and contributors
// For license information, please see license.txt
//
// RKBG desk themes, created 2026-12-02 (user: "add RKBG and dark blue theme").
//
// How it works
//   - On every desk page: the user's saved colour theme (user default "rkbg_theme", sent by
//     Frappe in frappe.boot.user.defaults) is put on <html> as data-rkbg-theme; the colours are
//     in public/css/rkbg_themes.css.
//   - Frappe's Toggle Theme dialog (frappe.ui.ThemeSwitcher) gets the extra themes after Light /
//     Dark / Automatic, with previews in their colours. Picking one sets Frappe's base mode
//     (light / dark) and saves the colour theme (emp_tracking.rkbg_theme.set_theme); picking
//     Light / Dark / Automatic clears it.
//   - Only the dialog's methods are wrapped (fetch_themes, refresh, get_preview_html,
//     toggle_theme). If a Frappe update renames them, the dialog simply shows Frappe's three
//     themes again; a saved theme still applies on load.
//
// Change log
//   2026-12-02  Created: RKBG (light) and Dark Blue (dark).

(function () {
	const SAVE = "emp_tracking.rkbg_theme.set_theme";
	// name: data-rkbg-theme value and key in rkbg_theme.py THEMES; base: Frappe mode it sits on
	const RKBG_THEMES = [
		{ name: "rkbg", base: "light", label: __("RKBG"), info: __("Light theme in RKBG blue") },
		{ name: "dark-blue", base: "dark", label: __("Dark Blue"), info: __("Dark theme on navy blue") },
	];
	const find = (name) => RKBG_THEMES.find((t) => t.name === name);

	function apply(name) {
		const root = document.documentElement;
		if (find(name)) root.setAttribute("data-rkbg-theme", name);
		else root.removeAttribute("data-rkbg-theme");
	}

	function saved_theme() {
		const defaults = (frappe.boot && frappe.boot.user && frappe.boot.user.defaults) || {};
		return defaults.rkbg_theme || "";
	}

	function remember(name) {
		// keep the boot copy in step, so a page that re-reads it sees the new choice
		if (frappe.boot && frappe.boot.user && frappe.boot.user.defaults) frappe.boot.user.defaults.rkbg_theme = name;
	}

	apply(saved_theme());

	const TS = frappe.ui && frappe.ui.ThemeSwitcher;
	if (!TS || TS.__rkbg_themes) return;
	TS.__rkbg_themes = true;
	const proto = TS.prototype;
	const orig = {
		fetch_themes: proto.fetch_themes,
		refresh: proto.refresh,
		get_preview_html: proto.get_preview_html,
		toggle_theme: proto.toggle_theme,
	};
	if (Object.values(orig).some((fn) => typeof fn !== "function")) return; // dialog changed upstream

	// the extra themes after Frappe's three
	proto.fetch_themes = function () {
		return orig.fetch_themes.call(this).then(() => {
			RKBG_THEMES.forEach((t) => this.themes.push(Object.assign({}, t)));
			return this.themes;
		});
	};

	// an RKBG theme is the selected card (Frappe would mark its base light / dark instead)
	proto.refresh = function () {
		orig.refresh.call(this);
		const mine = document.documentElement.getAttribute("data-rkbg-theme");
		if (find(mine)) this.current_theme = mine;
	};

	// preview in the theme's own colours: base mode + data-rkbg-theme on the preview window
	proto.get_preview_html = function (theme) {
		const $card = orig.get_preview_html.call(this, theme);
		const t = find(theme.name);
		if (t) $card.find(".theme-preview-container").attr("data-theme", t.base).attr("data-rkbg-theme", t.name);
		return $card;
	};

	proto.toggle_theme = function (theme) {
		const t = find(theme);
		if (!t) {
			// Frappe's own theme: drop the colour layer, then Frappe does the rest
			apply("");
			remember("");
			frappe.xcall(SAVE, { theme: "" });
			return orig.toggle_theme.call(this, theme);
		}
		this.current_theme = t.name;
		apply(t.name);
		remember(t.name);
		// desk.js watches data-theme-mode and sets data-theme from it
		document.documentElement.setAttribute("data-theme-mode", t.base);
		if (frappe.ui.set_theme) frappe.ui.set_theme();
		frappe.show_alert(__("Theme Changed"), 3);
		frappe.xcall(SAVE, { theme: t.name }); // also stores the base mode in User.desk_theme
	};
})();
