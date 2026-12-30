# ---------------------------------------------------------------------------------------------
# OH Field mobile app: sign the in-app Frappe page in with the manager's own app login
#
# Created 2026-12-28 (user: "clicking on complaint it is asking for login; it should already be
# logged in with the same login as the app").
#
# Why
#   The Area Manager opens a complaint's Frappe page inside the app (ComplaintWebScreen, a WebView).
#   The app's own requests carry the manager's Frappe session cookie, but on Android (Expo Go) the
#   WebView keeps its own cookie store, so the page showed Frappe's login screen.
#
# How
#   When the page lands on /login, the app (managerClient: the manager's session cookie, no API key)
#   asks get_web_login_key for a one-time key, then loads Frappe's own
#   /api/method/frappe.www.login.login_via_key?key=... in the WebView, which signs the page in as
#   the same user and deletes the key. The WebView then keeps that session (7 days, Frappe's
#   session_expiry), so a key is needed only now and then.
#
# Safety
#   - Only a user signed in with their own session gets a key, for themselves: no Guest, no request
#     authenticated with an API key / token (Authorization header), and never the app's shared API
#     user (role Mobile App API). So nobody gets a session they did not already have.
#   - The key works once and expires after 1 minute.
#   - Frappe's login_via_key keeps its own rate limit (System Settings > rate_limit_email_link_login,
#     5 per hour per IP by default).
#
# Upgrade note (checked on Frappe 16, 2026-12-28): uses frappe.www.login._generate_temporary_login_link,
# the helper behind Frappe's "login with email link". It is internal; if a Frappe update renames it,
# this method fails with a clear error and the page simply shows the normal login again.
#
# Change log
#   2026-12-30  open_page(key, to): the app's in-app page now starts at this one address, which signs in
#               with the key (or uses the session the page already has) and redirects to the complaint,
#               all on the server. Replaces the app spotting the login page and navigating to Frappe's
#               login_via_key, which still showed "invalid or expired" (403) on the phone. A used-up key
#               now leads to the normal login page, not a 403. Rate limit 30 per hour per IP.
#   2026-12-30  session_csrf_token(): the CSRF token of the caller's own session, if it has one. Once a desk page
#               (/desk, /app) has been opened with the app's session cookie, Frappe adds a CSRF token to that
#               session and refuses every POST / PUT / DELETE without it ("Invalid Request", CSRFTokenError).
#               The app asks for the token after such a refusal and sends it from then on. User's screenshot,
#               Area Manager Amar: "Punch Failed — Invalid Request".
# ---------------------------------------------------------------------------------------------
import re
from urllib.parse import parse_qs, quote, urlparse

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit

# The app's shared API login (role given to mobileapp@...): never turned into a desk session.
APP_API_ROLE = "Mobile App API"
KEY_MINUTES = 1


@frappe.whitelist(methods=["POST"])
def get_web_login_key():
	"""One-time key for the signed-in user's in-app Frappe page. Returns {"key": "..."}."""
	user = frappe.session.user
	if not user or user == "Guest":
		frappe.throw(_("Not signed in."), frappe.AuthenticationError)
	# A token / API-key request is not a sign-in of this person: refuse, so an API key can not be
	# turned into a browser session.
	if frappe.get_request_header("Authorization"):
		frappe.throw(_("Sign in with your own login to open this page."), frappe.PermissionError)
	if APP_API_ROLE in frappe.get_roles(user):
		frappe.throw(_("Not allowed for the app's shared login."), frappe.PermissionError)

	try:
		from frappe.www.login import _generate_temporary_login_link
	except ImportError:
		frappe.throw(_("One-time login is not available on this Frappe version."))

	# The helper returns a full URL built from the site's configured host, which can differ from the
	# address the phone uses (e.g. newsite.local vs 192.168.1.30:8005); only the key is returned and
	# the app builds the URL from its own server address.
	link = _generate_temporary_login_link(user, KEY_MINUTES)
	key = (parse_qs(urlparse(link).query).get("key") or [""])[0]
	if not key:
		frappe.throw(_("Could not create a login key."))
	return {"key": key}


# Date: 2026-12-30
@frappe.whitelist(methods=["GET"])
def session_csrf_token():
	"""{"csrf_token": ...} of the caller's own session, or None when the session has none.

	Never creates one (frappe.sessions.get_csrf_token would), so a session without a token stays free of
	the CSRF check. Only the caller's own session's value, the same one Frappe already puts in every desk
	page it serves to that session; other sites' pages can not read this answer (no CORS for them)."""
	if not frappe.session or frappe.session.user in (None, "Guest"):
		return {"csrf_token": None}
	return {"csrf_token": (frappe.session.data or {}).get("csrf_token")}


# Date: 2026-12-30
# Only desk pages of this site may be opened through open_page (no other host, no scheme, no "//").
SAFE_TARGET = re.compile(r"^/(app|desk)/[A-Za-z0-9_\-./%]*$")


# Date: 2026-12-30
@frappe.whitelist(allow_guest=True, methods=["GET"])
@rate_limit(limit=30, seconds=60 * 60)
def open_page(key=None, to=None):
	"""The in-app Frappe page's first address: sign in with the one-time key if needed, then go to `to`.

	User, 2026-12-30 (screenshot of "The link you trying to login is invalid or expired", 403): the
	2026-12-28 flow (the app spots Frappe's login page, then navigates the page to Frappe's own
	login_via_key) still failed on the phone; the server had the key unused while the page showed 403, so
	the page and the key went out of step. Now the app loads this one address once, and the server does
	the rest in a single response:
	  - the page already has a session (e.g. the phone shares the app's cookie) -> straight to `to`;
	  - else a valid key -> it is deleted (used once), the user is signed in, then `to`;
	  - else (key used up, expired or missing) -> Frappe's normal login page, which returns to `to`,
	    instead of a dead-end 403.
	The key is the same one get_web_login_key makes (Frappe's own one-time key, 1 minute)."""
	target = to if to and SAFE_TARGET.match(to) and "//" not in to else "/desk"
	cache_key = f"one_time_login_key:{key}" if key else None

	if frappe.session.user and frappe.session.user != "Guest":
		if cache_key:
			frappe.cache.delete_value(cache_key)  # not needed: never usable again
	else:
		email = frappe.cache.get_value(cache_key) if cache_key else None
		if email:
			frappe.cache.delete_value(cache_key)
			frappe.local.login_manager.login_as(email)
		else:
			target = f"/login?redirect-to={quote(target)}"

	frappe.local.response["type"] = "redirect"
	frappe.local.response["location"] = target
