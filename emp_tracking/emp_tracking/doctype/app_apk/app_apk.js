// Copyright (c) 2027, Softworld and contributors
// For license information, please see license.txt
//
// App APK form. Created 2027-01-02.
// "Upload APK" sends the file in parts to emp_tracking.app_apk.upload_chunk: the APK (about 80 MB) is over
// Frappe's 25 MB limit for one upload, and that limit stays as it is for everything else.

const APK_API = "/api/method/emp_tracking.app_apk.";
const APK_PART_SIZE = 8 * 1024 * 1024;

frappe.ui.form.on("App APK", {
	refresh(frm) {
		frm.set_intro("");
		if (!frm.doc.file_url) {
			frm.set_intro(__("No APK yet. Press \"Upload APK\"; the download buttons appear after that."), "orange");
		}
		if (frm.perm[0]?.write) {
			frm.add_custom_button(__("Upload APK"), () => apk_pick_file(frm)).addClass("btn-primary");
		}
		if (frm.doc.file_url) {
			frm.add_custom_button(__("Download"), () => window.open(`${APK_API}download`));
			frm.add_custom_button(__("Copy Link"), () =>
				frappe.utils.copy_to_clipboard(`${window.location.origin}${APK_API}download`)
			);
		}
	},
});

function apk_pick_file(frm) {
	const input = document.createElement("input");
	input.type = "file";
	input.accept = ".apk";
	input.onchange = () => {
		const file = input.files[0];
		if (!file) return;
		if (!file.name.toLowerCase().endsWith(".apk")) {
			frappe.msgprint(__("Please choose an .apk file."));
			return;
		}
		const send = () => apk_upload(frm, file);
		// the earlier APK is deleted from the site once the new one is in use
		if (frm.doc.file_url) {
			frappe.confirm(
				__("Replace version {0} with {1}? The old APK is removed from the site.", [
					frappe.utils.escape_html(frm.doc.version || "-"),
					frappe.utils.escape_html(file.name),
				]),
				send
			);
		} else {
			send();
		}
	};
	input.click();
}

async function apk_upload(frm, file) {
	const upload_id = frappe.utils.get_random(20).toLowerCase();
	const title = __("Uploading APK");
	try {
		for (let offset = 0; offset < file.size; offset += APK_PART_SIZE) {
			// the form's own bar, not frappe.show_progress: that pop-up stays open when it is closed
			// while still opening (an upload refused at once)
			frm.dashboard.show_progress(title, (offset * 100) / file.size, __("Keep this page open"));
			const body = new FormData();
			body.append("upload_id", upload_id);
			body.append("offset", offset);
			body.append("total_size", file.size);
			body.append("part", file.slice(offset, offset + APK_PART_SIZE), "part");
			const res = await fetch(`${APK_API}upload_chunk`, {
				method: "POST",
				headers: { "X-Frappe-CSRF-Token": frappe.csrf_token, Accept: "application/json" },
				body,
			});
			if (!res.ok) throw new Error(await apk_error_text(res));
		}
		frm.dashboard.hide_progress(title);
		await frm.reload_doc();
		frappe.show_alert({ message: __("APK uploaded. It can be downloaded now."), indicator: "green" });
	} catch (e) {
		frm.dashboard.hide_progress(title);
		frappe.msgprint({
			title: __("APK not uploaded"),
			message: frappe.utils.escape_html(e.message || __("The connection was lost. Please try again.")),
			indicator: "red",
		});
	}
}

// The server's own message (frappe.throw), or the HTTP status when there is none
async function apk_error_text(res) {
	try {
		const messages = JSON.parse((await res.json())._server_messages);
		return frappe.utils.html2text(JSON.parse(messages[0]).message);
	} catch {
		return __("Server error {0}. Please try again.", [res.status]);
	}
}
