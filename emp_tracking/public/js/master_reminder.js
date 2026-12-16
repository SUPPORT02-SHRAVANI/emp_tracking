// ---------------------------------------------------------------------------------------------
// Floating "fill its details" reminder for new master records. Created 2026-12-14.
// User: "while filling out details if someone has created new data in master of other, keep a
// Reminder at top floating to fill that details too and give arrow to that doctype".
// When asked, they chose: every form, and the reminder stays until the new record's details are filled.
//
// How it works
//   1. Frappe's "+ Create a new ..." on a link field (quick entry, or the full form) hands the new
//      record back to the calling form through frappe.ui.form.update_calling_link. That function is
//      wrapped here: after Frappe has set the value, the new record is registered as a Master Data
//      Reminder (server: master_data_reminder.register). The Complaint form's "Create new Area"
//      dialog registers its Area on the server (area.create_locality).
//   2. On every form refresh (and when the browser tab gets focus back) the form's linked records
//      are compared with the open reminders (open_keys, loaded once per page and cached); only when
//      one matches is the server asked for details (for_form), so most forms make no extra call.
//   3. Each match is a row in a bar inside the form's sticky page header, so it floats at the top
//      while scrolling: "New Area Wanwadi needs its details: Team Area, Area Manager  [Fill details →]".
//      The arrow opens the record in a new tab, so the form being filled is not lost. "✕" hides a
//      row for this browser session only; the reminder comes back on the next visit until done.
//   4. The server closes a reminder once the record was saved again and its main fields are filled.
//
// Change log
//   2026-12-14  Created.
// ---------------------------------------------------------------------------------------------

frappe.provide("emp_tracking.master_reminder");

(function () {
	const MR = emp_tracking.master_reminder;
	const API = "emp_tracking.emp_tracking.doctype.master_data_reminder.master_data_reminder.";
	const HIDDEN_KEY = "mr_hidden";  // sessionStorage: reminders hidden with ✕ in this session
	let keys_promise = null;

	if (!document.getElementById("mr-style")) {
		$(`<style id="mr-style">
			.mr-bar { border-top: 1px solid var(--yellow-200, #fde68a); background: var(--yellow-50, #fffbeb);
				padding: 6px 0; font-size: var(--text-sm); }
			.mr-row { display: flex; align-items: center; gap: 10px; padding: 2px 0; }
			.mr-row .mr-icon { flex: none; color: var(--yellow-600, #d97706); font-size: 15px; }
			.mr-row .mr-text { flex: 1; min-width: 0; color: var(--text-color); }
			.mr-row .mr-missing { color: var(--text-muted); }
			.mr-row .mr-go { flex: none; font-weight: 600; white-space: nowrap; color: var(--blue-600, #2563eb); }
			.mr-row .mr-go:hover { text-decoration: underline; }
			.mr-row .mr-hide { flex: none; border: 0; background: none; color: var(--text-muted); cursor: pointer;
				padding: 0 4px; line-height: 1; font-size: 16px; }
			[data-theme="dark"] .mr-bar { background: rgba(217, 119, 6, 0.12); border-top-color: rgba(217, 119, 6, 0.35); }
		</style>`).appendTo("head");
	}

	// the open reminders as a Set of "Doctype::name"; force = ask the server again
	MR.load_keys = function (force) {
		if (force || !keys_promise) {
			keys_promise = frappe
				.xcall(API + "open_keys")
				.then((keys) => new Set(keys || []))
				.catch((e) => {
					console.warn("Master reminder: open reminders could not be loaded", e);
					return new Set();
				});
		}
		return keys_promise;
	};

	function hidden_keys() {
		try {
			return new Set(JSON.parse(sessionStorage.getItem(HIDDEN_KEY) || "[]"));
		} catch (e) {
			return new Set();
		}
	}

	function hide_key(key) {
		const keys = hidden_keys();
		keys.add(key);
		sessionStorage.setItem(HIDDEN_KEY, JSON.stringify([...keys]));
	}

	// every record the form links to, child table rows included: "Doctype::name"
	function linked_keys(frm) {
		const keys = new Set();
		const walk = (doctype, row) => {
			const meta = frappe.get_meta(doctype);
			((meta && meta.fields) || []).forEach((df) => {
				const value = row[df.fieldname];
				if (!value) return;
				if (df.fieldtype === "Link") {
					keys.add(`${df.options}::${value}`);
				} else if (df.fieldtype === "Dynamic Link" && row[df.options]) {
					keys.add(`${row[df.options]}::${value}`);
				} else if (["Table", "Table MultiSelect"].includes(df.fieldtype) && Array.isArray(value)) {
					value.forEach((child) => walk(df.options, child));
				}
			});
		};
		walk(frm.doctype, frm.doc);
		return keys;
	}

	// draw (or remove) the bar in the form's sticky page header
	function render(frm, rows) {
		const $head = $(frm.page && frm.page.wrapper).find(".page-head").first();
		$head.find(".mr-bar").remove();
		if (!rows.length || !$head.length) return;
		const esc = frappe.utils.escape_html;
		const $bar = $(`<div class="mr-bar"><div class="container"></div></div>`);
		rows.forEach((r) => {
			const key = `${r.doctype}::${r.name}`;
			const name = r.title ? `${r.title} (${r.name})` : r.name;
			const missing = r.missing.length
				? __("fill its details: {0}", [r.missing.map(esc).join(", ")])
				: __("open it, check its details and save");
			const $row = $(`<div class="mr-row">
				<span class="mr-icon">⚠</span>
				<span class="mr-text ellipsis" title="${esc(r.doctype_label)} ${esc(name)}">
					${__("New {0} <b>{1}</b> was created", [esc(r.doctype_label), esc(name)])}:
					<span class="mr-missing">${missing}</span>
				</span>
				<a class="mr-go" href="${esc(r.url)}" target="_blank" rel="noopener"
					title="${__("Opens in a new tab, so this form stays as it is")}">
					${r.can_write ? __("Fill details") : __("Open")} ${esc(r.doctype_label)} →</a>
				<button class="mr-hide" title="${__("Hide for now (comes back next time)")}">×</button>
			</div>`);
			$row.find(".mr-hide").on("click", () => {
				hide_key(key);
				$row.remove();
				if (!$bar.find(".mr-row").length) $bar.remove();
			});
			$bar.find(".container").append($row);
		});
		$head.append($bar);
	}

	// check the form's linked records against the open reminders and draw the bar
	MR.refresh = async function (frm, force) {
		if (!frm || !frm.doc || !frm.page || frm.doctype === "Master Data Reminder") return;
		try {
			const open = await MR.load_keys(force);
			const hidden = hidden_keys();
			const keys = [...linked_keys(frm)].filter((k) => open.has(k) && !hidden.has(k));
			if (!keys.length) return render(frm, []);
			const rows = (await frappe.xcall(API + "for_form", { keys })) || [];
			// reminders the server just closed (details filled) leave the cache too
			const still = new Set(rows.map((r) => `${r.doctype}::${r.name}`));
			keys.forEach((k) => !still.has(k) && open.delete(k));
			render(frm, rows);
		} catch (e) {
			console.warn("Master reminder: could not be shown", e);  // never break the form over it
		}
	};

	// 1. "+ Create a new ..." on a link field: register the new record once Frappe has set it
	function wrap_update_calling_link() {
		const form = frappe.ui.form;
		if (!form || !form.update_calling_link || form.update_calling_link.__mr_wrapped) return;
		const original = form.update_calling_link;
		const wrapped = async function (newdoc) {
			const from = frappe._from_link;  // Frappe deletes it inside the original
			const source_frm = from && from.field_obj && from.field_obj.frm;
			const source = from && from.doc;
			const out = await original.apply(this, arguments);
			if (source && newdoc && newdoc.doctype && newdoc.name) {
				frappe
					.xcall(API + "register", {
						reference_doctype: newdoc.doctype,
						reference_name: newdoc.name,
						created_from_doctype: (source_frm && source_frm.doctype) || source.doctype,
						created_from_name: (source_frm && source_frm.doc && source_frm.doc.name) || source.name,
					})
					.then((ok) => ok && MR.refresh(source_frm || window.cur_frm, true))
					.catch((e) => console.warn("Master reminder: could not register", e));
			}
			return out;
		};
		wrapped.__mr_wrapped = true;
		form.update_calling_link = wrapped;
	}

	// 2. every form refresh; the form code may load after this file, so wrap on first form load too
	$(document).on("form-load form-refresh", (e, frm) => {
		wrap_update_calling_link();
		if (e.type === "form-refresh") MR.refresh(frm);
	});
	wrap_update_calling_link();

	// back from the new tab where the details were filled: check again (at most every 5 s)
	let last_focus = 0;
	$(window).on("focus", () => {
		const route = frappe.get_route ? frappe.get_route() : [];
		if (route[0] !== "Form" || !window.cur_frm || Date.now() - last_focus < 5000) return;
		last_focus = Date.now();
		MR.refresh(window.cur_frm, true);
	});
})();
