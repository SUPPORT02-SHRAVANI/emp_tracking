# Copyright (c) 2027, Softworld and contributors
# For license information, please see license.txt
#
# app_apk.py: the Android app file (APK) kept on the site, and its download button. Created 2027-01-02.
# User: "can we add a button to download a apk" / "now add the download apk button".
#
# How it works
#   App APK (Single doctype)  a System Manager uploads the APK there; the newest upload replaces the old one.
#   download()                one fixed address (/api/method/emp_tracking.app_apk.download) that always gives the
#                             current APK. Signed-in users only.
#   Desk menu                 "Download Mobile App" (hooks.py standard_navbar_items, Frappe's Navbar Settings).
#   Pop-up after signing in   public/js/app_apk_popup.js. The same day it replaced a button on the login page
#                             (user: "after logging in as RKBG member then give this button and popup").
#
# Why not an ordinary Attach field: the APK is about 80 MB and Frappe refuses files over 25 MB unless the limit
# is raised for every upload by every user. So the form sends the APK in small parts to upload_chunk(), and the
# finished file is moved into the site's public files. It therefore has no File record (and is not in the File
# list); App APK holds its address.

import hashlib
import json
import os
import re
import time
import zipfile

import frappe
from frappe import _
from frappe.utils import cint, now_datetime

SETTINGS = "App APK"
DOWNLOAD_URL = "/api/method/emp_tracking.app_apk.download"
MAX_BYTES = 200 * 1024 * 1024
PART_PREFIX = "app-apk-upload-"


# Date: 2027-01-02
def _settings():
	return frappe.get_cached_doc(SETTINGS)


def _path(file_url):
	"""Disk path of an APK stored by this module. basename(): an address can never point outside public files."""
	return frappe.get_site_path("public", "files", os.path.basename(file_url))


def _available(doc):
	"""True when an APK is set and really on disk (a site restored without its files has only the record)."""
	return bool(doc.file_url and os.path.isfile(_path(doc.file_url)))


# ---------------------------------------------------------------------------------------------- download


@frappe.whitelist(methods=["GET"])
def download():
	"""Send the browser to the current APK. The web server sends the file itself, so no worker is held for 80 MB."""
	doc = _settings()
	if not _available(doc):
		frappe.throw(_("The mobile app is not uploaded yet. Please ask your administrator."), frappe.DoesNotExistError)
	frappe.local.response["type"] = "redirect"
	frappe.local.response["location"] = doc.file_url


def extend_bootinfo(bootinfo):
	"""hooks.py: tells the desk whether "Download Mobile App" is shown (the menu item's condition reads this), and
	gives the pop-up its version and a mark of this login ("login": a hash, never the session id itself), so it
	shows once per login. A problem here must never stop the desk from opening: on a fresh deploy the doctype may
	not exist yet."""
	bootinfo.app_apk_available = 0
	try:
		doc = _settings()
		if not _available(doc):
			return
		bootinfo.app_apk_available = cint(doc.show_in_menu)
		if cint(doc.show_popup):
			bootinfo.app_apk_popup = {
				"url": DOWNLOAD_URL,
				"version": doc.version or "",
				"login": hashlib.sha256(str(frappe.session.sid).encode()).hexdigest()[:12],
			}
	except Exception:
		pass


# ------------------------------------------------------------------------------------------------ upload


@frappe.whitelist(methods=["POST"])
def upload_chunk(upload_id: str, offset: int, total_size: int):
	"""One part of the APK (request file "part"). The last part checks the APK and puts it in use.
	Returns {"done": 0 | 1}. Parts are written at their offset, so a part sent twice does no harm."""
	frappe.get_doc(SETTINGS).check_permission("write")
	offset, total_size = cint(offset), cint(total_size)
	# the id becomes a file name: letters and digits only
	if not re.fullmatch(r"[a-z0-9]{8,40}", upload_id or ""):
		frappe.throw(_("Invalid upload"))
	if not 0 < total_size <= MAX_BYTES:
		frappe.throw(_("The APK must be smaller than {0} MB").format(MAX_BYTES // (1024 * 1024)))
	part = frappe.request.files.get("part")
	if not part:
		frappe.throw(_("No file received"))
	content = part.stream.read()

	# private files: a half-sent or refused file can never be downloaded
	path = frappe.get_site_path("private", "files", f"{PART_PREFIX}{upload_id}.part")
	if offset == 0:
		_remove_stale_parts()
	received = os.path.getsize(path) if os.path.exists(path) else 0
	if offset < 0 or offset > received or offset + len(content) > total_size:
		frappe.throw(_("The upload was interrupted. Please upload the APK again."))
	with open(path, "r+b" if received else "wb") as f:
		f.seek(offset)
		f.write(content)
	if offset + len(content) < total_size:
		return {"done": 0}

	try:
		_put_in_use(path, total_size)
	finally:
		if os.path.exists(path):
			os.remove(path)
	return {"done": 1}


def _remove_stale_parts():
	"""Parts of uploads given up more than a day ago (browser closed half way)."""
	folder = frappe.get_site_path("private", "files")
	for name in os.listdir(folder):
		path = os.path.join(folder, name)
		if name.startswith(PART_PREFIX) and time.time() - os.path.getmtime(path) > 86400:
			os.remove(path)


def read_apk(path):
	"""{app_name, version} of an APK; refuses anything that is not one. The name and version come from
	assets/app.config, which every Expo build carries (our app is one); empty for an APK without it."""
	try:
		with zipfile.ZipFile(path) as apk:
			names = set(apk.namelist())
			if "AndroidManifest.xml" not in names or "classes.dex" not in names:
				raise zipfile.BadZipFile
			config = {}
			if "assets/app.config" in names and apk.getinfo("assets/app.config").file_size < 1024 * 1024:
				try:
					config = json.loads(apk.read("assets/app.config"))
				except ValueError:
					pass
	except zipfile.BadZipFile:
		frappe.throw(_("This file is not an Android app (APK), or it is damaged."))
	if not isinstance(config, dict):
		config = {}
	return {"app_name": str(config.get("name") or "")[:100], "version": str(config.get("version") or "")[:20]}


def _put_in_use(path, size):
	"""Move the finished upload to the public files and record it; the APK it replaces is deleted after commit."""
	info = read_apk(path)
	doc = frappe.get_doc(SETTINGS)
	old_url = doc.file_url
	base = re.sub(r"[^A-Za-z0-9]+", "-", info["app_name"]).strip("-") or "Mobile-App"
	version = re.sub(r"[^A-Za-z0-9.]+", "-", info["version"]).strip("-.")
	# a new ending each time: phones and proxies never serve an older download under the same address
	file_name = "-".join(filter(None, [base, version, frappe.generate_hash(length=6)])) + ".apk"
	new_path = _path(file_name)
	os.replace(path, new_path)
	frappe.db.after_rollback.add(lambda: _delete(new_path))

	doc.update({
		"app_name": info["app_name"],
		"version": info["version"],
		"file_url": f"/files/{file_name}",
		"file_size": f"{size / (1024 * 1024):.1f} MB",
		"uploaded_on": now_datetime(),
		"uploaded_by": frappe.session.user,
	})
	doc.save()
	if old_url:
		frappe.db.after_commit.add(lambda: _delete(_path(old_url)))


def _delete(path):
	if path.endswith(".apk") and os.path.isfile(path):
		os.remove(path)
