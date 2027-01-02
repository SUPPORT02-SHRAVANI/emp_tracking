// app_apk_popup.js: "Install the mobile app" pop-up after signing in. Created 2027-01-02.
// User: "after logging in as RKBG member then give this button and popup to install apk" (it was first a button
// on the login page). Shown once per login until the person downloads the app or ticks "Do not show again"; a
// newer APK version shows it again. frappe.boot.app_apk_popup comes from emp_tracking.app_apk.extend_bootinfo
// and is missing when there is no APK or the pop-up is switched off in App APK.
//
// A web page cannot install an APK by itself: Android asks the person to open the downloaded file and allow it.

// After the first page is on screen, plus a moment: the desk closes every open dialog when it moves to a page, so
// a pop-up opened at "app_ready" was gone before anybody saw it.
$(document).one("page-change", () => setTimeout(rkbg_app_apk_popup, 1000));

function rkbg_app_apk_popup() {
	const info = frappe.boot.app_apk_popup;
	const ua = navigator.userAgent;
	// not inside the mobile app's own web view, and not on an iPhone / iPad (the app is Android only)
	if (!info || /; wv\)/.test(ua) || /iPhone|iPad|iPod/.test(ua)) return;

	// Remembered per user in this browser. Blocked storage only means the pop-up shows again.
	const key = `rkbg_app_apk:${frappe.session.user}`;
	const read = () => {
		try {
			return JSON.parse(localStorage.getItem(key)) || {};
		} catch {
			return {};
		}
	};
	const remember = (values) => {
		try {
			localStorage.setItem(key, JSON.stringify({ ...read(), ...values }));
		} catch {
			/* storage blocked */
		}
	};
	const seen = read();
	if (seen.done === info.version || seen.login === info.login) return;
	remember({ login: info.login });

	const on_android = /Android/.test(ua);
	const steps = on_android
		? [
				__("Press Download App and wait for the download to finish."),
				__("Open the downloaded file."),
				__("If the phone asks, allow installing from this browser, then press Install."),
		  ]
		: [
				__("The app is for Android phones. Sign in to this site on your phone to install it there."),
				__("Or download it here and send the file to your phone."),
		  ];
	const d = new frappe.ui.Dialog({
		title: __("Install the Mobile App"),
		fields: [
			{
				fieldtype: "HTML",
				fieldname: "steps",
				options: `<p>${__("Employee Tracker for Android, version {0}", [
					frappe.utils.escape_html(info.version || "-"),
				])}</p><ol style="padding-left: 18px">${steps.map((s) => `<li>${s}</li>`).join("")}</ol>`,
			},
			{ fieldtype: "Check", fieldname: "never", label: __("Do not show again") },
		],
		primary_action_label: __("Download App"),
		primary_action() {
			remember({ done: info.version });
			d.hide();
			window.location.href = info.url;
		},
		secondary_action_label: __("Later"),
		secondary_action: () => d.hide(),
	});
	d.onhide = () => {
		if (d.get_value("never")) remember({ done: info.version });
	};
	d.show();
}
