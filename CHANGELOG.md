# Changelog

Created 2026-10-21. Earlier changes are recorded in git history and in the change logs inside each file.

## 2027-01-02: One-time tool to move company SWSPL into RKBG IPTECH

- **Date:** 2027-01-02
- **Summary:** `company_move.run` (System Manager, POST) moves SWSPL's fiber register (Stock Entries, ledger, batches, balances), employees, attendance, shift assignments and the default company to RKBG IPTECH, deletes its 2 sample projects and 19 tasks, then the company. Without `apply=1` it is a trial: all done, checked and undone. One transaction; it undoes everything if a balance or count differs or anything still names SWSPL.
- **Reason:** User, 2027-01-02: "remove swspl company from main site", "move everything to RKBG IPTECH and delete SWSPL". Company and Warehouse of submitted stock entries cannot be changed from outside the app.
- **Files or modules affected:** `emp_tracking/company_move.py` (new).
- **Testing:** newsite, all undone afterwards: a sample SWSPL was given the local fiber register (1,567 entries, 1,705 ledger rows), 5 employees, a project and a task. The move took 10 seconds; balances of all 11 items were the same, a new receipt afterwards added up, a second run is refused. The sample had no attendance or shift assignments to move.
- **Pending items:** deploy, then trial and real run on the main site. The file can be removed after that.

## 2027-01-02: "Reset Password" button on the Employee form

- **Date:** 2027-01-02
- **Summary:** An employee who has a login shows **Reset Password** where "Create User" was. HR and System Managers type a new password twice; the person is signed out everywhere. HR (not System Manager) can do it only for logins whose every role HR could give: not for admin, HR, Management or Accounts Manager logins, nor their own. Each change is noted on the employee, without the password.
- **Reason:** User, 2027-01-02: "yes add the reset password button for both" (Prachi and Trushali). Frappe lets only a System Manager change passwords.
- **Files or modules affected:** `emp_tracking/employee_login.py` (`reset_password_info`, `reset_employee_password`), `emp_tracking/public/js/employee.js`.
- **Testing** (newsite): server rules run and rolled back: HR changes a splicer's password; refused for Management, HR, Administrator, a switched-off login, an employee without a login, a weak password, and when an Area Manager or a guest tries. Chrome as an HR login: two different passwords refused, change works, old session and old password stop working, new password signs in. Sample records removed.
- **Pending items:** deploy to the main site; not tried in the phone app.

## 2027-01-02: Field Staff clean-up, own module only in the menus, no e-mail when making a user

- **Date:** 2027-01-02
- **Summary:**
  - **Field Staff, done on the main site:** 87 junk records (site and company names, "Pending", "Own Site" ...) deleted, after emptying the field naming them on 88 FTTH Links (Supervisor) and 9 GIS Nodes (Company Engineer). The other 79 without an Employee made inactive; 45 active, all employees. Client Script "Field Staff: only real employees" opens the list with those only.
  - **Field Staff, with the next deploy:** patch `remove_status_note_riders` deletes the 25 status notes saved as Riders. Each note is kept as a comment on its work order. It writes the field directly, because saving an old work order recalculates its Status and Route Map. That happened to FTTH-32455, saved as a trial: Status Survey -> On Hold, route map redrawn.
  - **Menus, done on the main site:** Module Profiles "RKBG Staff" (Emp Tracking, FTTH) and "RKBG HR" (+ HR modules, Users, Core) set on 32 staff logins. System Manager accounts of the admins and the API users are not limited.
  - **Menus, with the next deploy:** `menu_access.py` takes ERPNext / Frappe HR off the Apps menu, and OverHead or NOC off the Modules menu of logins without that tile's roles. Logins made with Create User get the matching Module Profile (`employee_login.module_profile`).
  - **No e-mail when making a user:** on the main site the "Create User Email" button is off the User form (Client Script) and "Create User Automatically" is hidden on a new Employee (Property Setter). In code, the Create User pop-up no longer mentions the placeholder e-mail.
- **Reason:** User, 2027-01-02: "delete the 112 junk records", "i want only real employee to be shown in field staff", "dont show create user email account for prachi or anyone", "make sure no other module like hr, erp and all is visible to anyone except their own module".
- **Files or modules affected:** `emp_tracking/menu_access.py`, `emp_tracking/ftth/patches/remove_status_note_riders.py` (new); `patches.txt`, `hooks.py` (`extend_bootinfo`), `public/js/employee.js`.
- **Testing:**
  - Main: after each of the 95 saves on links and nodes only the one field had changed; roles of all 32 logins were the same after setting the profile. No login was tried in a browser there.
  - newsite: the patch run and rolled back (25 records, 43 work orders, 43 comments; Status and Modified unchanged; second run does nothing). Chrome as a Fiber Team login: only OverHead Project left, no script errors. "Create User Email" gone from the User form.
  - newsite: Create User and Change Password done once from start to end with a sample employee (removed again).
- **Pending items:** deploy; 13 logins with only the Employee role have no designation, so no module to show.

## 2027-01-02: "Download Mobile App" button (APK)

- **Date:** 2027-01-02
- **Summary:**
  - New page **Mobile App (APK)** (single doctype App APK), in OverHead Project > Settings and NOC > Settings, for System Managers: "Upload APK", "Download", "Copy Link", and two ticks for where the button is shown. Name and version are read from the APK. A new upload replaces the old file.
  - **Download Mobile App** in the desk menu (top left) and an **Install the Mobile App** pop-up after signing in, with a Download App button and the install steps. The pop-up shows once per login until the person downloads the app or ticks "Do not show again"; a new version shows it again. Both stay hidden until an APK is uploaded, and inside the mobile app itself; the pop-up also on iPhones.
  - A button on the login page was tried first and removed the same day (user: after logging in only).
  - One fixed download address for signed-in users: `/api/method/emp_tracking.app_apk.download`.
  - The APK (about 80 MB) is sent in 8 MB parts, so Frappe's 25 MB upload limit stays as it is for everything else.
- **Reason:** User, 2027-01-02: "can we add a button to download a apk?", "now add the download apk button", "after logging in as RKBG member then give this button and popup to install apk".
- **Files or modules affected:** `emp_tracking/app_apk.py`, `emp_tracking/emp_tracking/doctype/app_apk/`, `emp_tracking/public/js/app_apk_popup.js` (all new); `emp_tracking/hooks.py` (`app_include_js`, `standard_navbar_items`, `extend_bootinfo`); `page/workforce_dashboard/setup.py` (menu).
- **Testing** (newsite, Chrome, as Administrator): `py_compile` and `node --check` passed. A file that is not an APK is refused. The real 1.1.0 APK (79 MB) uploaded in about 10 seconds on the office network, and the downloaded file is identical (SHA-256). The desk menu item shows. Pop-up, as an ordinary employee (phone and computer view in Chrome): shows after signing in, not again after Later, again at the next login, never again after "Do not show again", not on an iPhone or in the app's web view; its button downloads the APK. The login page has no button. A guest can neither upload nor download (403). No full `bench migrate` was run (doctype, menu and Navbar Settings were synced by script), and it was not tried on a phone.
- **Pending items:** deploy to the main site, then upload the APK there (the file is not part of the code).

## 2027-01-02: Main site — HR only for Prachi Harshe and Trushali (settings on the site, no code)

- **Date:** 2027-01-02
- **Summary:** changed in Role Permissions Manager on rkbg-iptech.mymagicerp.com only:
  - the roles Employee, Employee Self Service and All removed from every HR and Payroll doctype (92 rules). The Employee role could read everybody's salary slips and salary structure assignments;
  - Employee records: only HR roles, System Manager and the app's API user can change them. Others keep read, because work orders and complaints pick people from it. The Employee role no longer reads level 1 (CTC);
  - the Frappe HR desk tiles show for HR Manager / HR User only;
  - Area Manager: read on Leave Application added (own team, `area_manager_access.py`), because the app's Approvals tab had it through the Employee role;
  - demo login Amit Sharma: Leave Approver, Expense Approver and Team Lead removed.
- **Reason:** User, 2027-01-02: "dont give access to anyone of HR on main site leaving prachi and truhsali".
- **Files or modules affected:** none (site settings). `setup.apply_access()` would give the Team Lead rules back if run by hand; migrate does not.
- **Testing:** Permission Inspector for 33 staff logins: none can read Salary Slip, Salary Structure Assignment or Expense Claim, none can write Employee. Prachi, Trushali and the app's API user keep their HR rights. No login was tried in a browser or on a phone.
- **Pending items:** Area Managers still read their own team's attendance, check-ins, shifts and leaves (the app's manager tabs need it). NOC Head still reads Attendance (Team Availability report). Not done: Prachi Harshe reached Employee Advance only through the removed Employee role and cannot open it now (HR User has no rule there; Trushali still can, as Expense Approver).

## 2027-01-02: Work orders — everyone sees their part from creation, edits only at their own stage

- **Date:** 2027-01-02
- **Summary:**
  - **Edit only at your stage (server + form):** a field role keeps its edit rights on a work order only while it is at one of that role's stages (`field_edit_rules.WO_STAGE_EDITORS`). At other stages its fields are read-only on the form, and a save changing them is refused with "You may not change X now: you can edit it only while the work order is at your stage (now: …)". The stages per role:
    - Area Manager / Operations Manager: Survey, Fiber Team Assignment, Splicer Assignment. At Splicing the Area Manager keeps only the two splicing photos.
    - Fiber Team: Fiber Work.
    - Splicing Team: Splicing.
    - Management (Senior O&M): AT & HOTO and Billing.
    - Accounts User / Manager: Billing.
    - B End Approval, Final Details and Closed: no field role.
  - **Who is not limited:** Project Head, FTTH Manager, FTTH User (`STAGE_FREE_ROLES`), System Manager, Administrator and the app's API user can still correct anything.
  - **Site Status & Issues** fields stay open at every open stage to the roles that may edit them. A site problem or a cancellation can come up at any step. They are locked when the work order is Closed.
  - **Form:**
    - a blue headline explains why your part is read-only now (`__onload.stage_lock_note`);
    - `field_edit_rules.js` lifts a lock again when the work order reaches your stage while the form stays open;
    - `ftth_work_order.js` `OWN_BLOCKS` shows each role's own tab or section from the work order's creation, besides the steps already reached: Area Manager Fiber & Splicing, Fiber Team its photos, Splicing Team the splicing photos, Project Head Distance & RFS, Management / Accounts Billing.
  - **Mobile app (`ftth/field_app.get_my_work_orders`):**
    - also lists the work orders of the person's Fiber Team (Fiber Team.team_login = the Employee's login), role "Fiber Team", view-only (no photos);
    - the limit went from 200 to 500 rows (Area Manager Amar Belapurkar has 342 open work orders on newsite, so older ones were cut off).
  - **Complaints:** not changed. Their workflow already lets each role edit only in its own states (`allow_edit` per state).
  - `EV_ASSET_VERSION` is now 20270102a, so browsers load the new `field_edit_rules.js`.
- **Reason:** User, 2027-01-02: "once the complaint or wo is created show everyone their part and just give right to create or edit when it is in their stage". The user chose: desk + app; their own part + the steps already done visible; read-only once their stage is over, with Project Head / FTTH Manager / System Manager still able to correct.
- **Files or modules affected:**
  - `emp_tracking/field_edit_rules.py` (`stage_locked_fields`, `locked_fields(stage=)`, `onload`, `before_validate`);
  - `emp_tracking/public/js/field_edit_rules.js`;
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`OWN_BLOCKS`, `show_stage_tabs`);
  - `emp_tracking/ftth/field_app.py`;
  - `emp_tracking/hooks.py` (asset version).
- **Testing** (newsite, nothing saved):
  - `py_compile` passed; `node --check` passed on both JS files.
  - `stage_locked_fields` per role × stage gave the table above. Project Head: nothing locked. Complaints: nothing locked.
  - `before_validate` on unsaved changes:
    - Area Manager amar.belapurkar: survey distance refused at AT & HOTO, allowed at Survey; issue detail allowed at AT & HOTO;
    - Fiber Team amrut.rathod: fiber ID refused at Survey, reading A refused at AT & HOTO;
    - Administrator: allowed.
  - `onload` gave the headline text and 136 locked fields for the Area Manager at AT & HOTO.
  - `get_my_work_orders`: Amrut (HR-EMP-00069) 14 rows, role Fiber Team, can_upload 0; Amar 342 rows; splicer RKBG-MID-00049 2 rows, unchanged.
  - newsite cache cleared; the new `field_edit_rules.js` is served.
  - **Not tested in a browser** (form locks, headline, own tabs) or on a phone.
- **Pending items:**
  - **Accounts' billing before the Billing stage:** Accounts can no longer fill PO / invoice / payment while a work order is at AT & HOTO. On newsite 1,406 work orders sit at AT & HOTO. If Accounts fill billing early, add AT & HOTO to their stages in `WO_STAGE_EDITORS`.
  - **Fiber Team before Fiber Work:** the Fiber Team can no longer upload its photos / Route Video at "Fiber Team Assignment" (the early upload added 2026-12-21). It must wait until the Area Manager sends the work order to Fiber Work.
  - Main gets this after a deploy, plus `bench --site <main> clear-cache`.

## 2027-01-02: Billing stage also tells the Senior O&M Manager

- **Date:** 2027-01-02
- **Summary:** When a work order reaches "Billing by Accounts", the Senior Operations & Maintenance Manager (Dasharath Yewale, found by Designation) is told as well as Accounts, and is named in the "Sent" message. Whoever presses Send is still left out. Editing the billing fields and closing already worked for the Management role; nothing changed there.
- **Reason:** User, 2027-01-02, screenshot of FTTH-40598 sent to Accounts only: "billing is also handled by dasharath".
- **Files or modules affected:** `emp_tracking/ftth_stages.py` (`stage_users`).
- **Testing:** `py_compile` passed. newsite (read-only): `stage_users` at Billing returns the Accounts logins plus dasharath.yewale.iptech; AT & HOTO still only him; Closed nobody; Payment Status is editable for his roles at Billing. No work order was sent and the form was not opened in a browser.
- **Pending items:** Main gets this after a deploy.

## 2027-01-02: Draw Route map: only the A end and B end, no nearby KMZ points

- **Date:** 2027-01-02
- **Summary:** The Draw Route map on a work order no longer draws the KMZ points nearby (ODF, encloser, pole, tree, code point), and the Index no longer lists them. The A / B ends, the route, the road route guide and the user's own checkpoints stay. A checkpoint can no longer be put on an existing KMZ point by clicking it; "Insert as ODF / Encloser" on a checkpoint still works, and checkpoints already linked keep their link.
- **Reason:** User, 2027-01-02, screenshot of the map: "in map dont show any other points just a end and b end".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js`.
- **Testing:** `node --check` passed on the bench server; newsite cache cleared. Not looked at in a browser.
- **Pending items:** Main gets this after a deploy. The server method `nearby_kmz_points` is kept but no longer called. Hospital and similar symbols that belong to the OpenStreetMap background remain.

## 2026-12-31: Complaint: NOC executives fill RFO to close; hint at Fiber Restored

- **Date:** 2026-12-31
- **Summary:**
  - The workflow's "Close" from Fiber Restored needs RFO and RFO Type (condition `doc.rfo and doc.rfo_type`). The field team gives RFO in the app only up to Confirmation Pending.
  - Until now, RFO was seen and edited only by the NOC Manager, so a complaint that reached Fiber Restored without one could not be closed by the NOC executives.
  - RFO is now visible and editable for the NOC Head role (the executives) as well (`field_edit_rules.py`).
  - On the form, at Fiber Restored with RFO or RFO Type missing, an orange note says what to fill and where (`close_hint` in `complaint_information.js`).
- **Reason:** User, 2026-12-31, screenshot of CMP-2612-41736 at Fiber Restored: "bro closed why nhi hua?" The complaint had neither RFO nor RFO Type. Chosen: "Let NOC executives fill RFO" (other choices offered: require RFO before Send for Confirmation, or a hint only).
- **Files or modules affected:** `emp_tracking/field_edit_rules.py`, `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js`.
- **Testing:**
  - `py_compile` and `node --check` passed on the bench server.
  - newsite: RFO and RFO Type are neither hidden nor locked for three NOC executives (e.g. nitesh.phatak.iptech) or for nocmanager@demo.local; the cache was cleared.
  - Not tested in a browser: the note and closing CMP-2612-41736.
- **Pending items:** Main gets this after a deploy. A saved Permission Settings grid would override this rule; main has none.

## 2026-12-31: Complaint form: photos and Fibre Pulling shown at Confirmation Pending

- **Date:** 2026-12-31
- **Summary:** The "Restoration & Closure" section (Closure & SLA tab: A / B End Photo, Photo, RFO) and the "Fibre Pulling" section (Assignment tab) also show at "Confirmation Pending". Their stage lists were written before that stage existed, so at Confirmation Pending the splicer's photos were hidden on the desk form, just when the NOC executive has to check them. If no RFO had been entered, the whole section was hidden.
- **Reason:** User, 2026-12-31, screenshot of CMP-2612-41736 (Confirmation Pending, as Rushikesh Angre): "why photos not visible". The complaint has both photos, and the field rules hide nothing from his roles.
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.json` (two section `depends_on`, modified bumped).
- **Testing:**
  - The JSON loads; the doctype was reloaded on newsite, the new condition was read back from the meta, and the cache was cleared.
  - Not looked at in a browser.
- **Pending items:** Main gets this with the complaint flow change after a deploy and migrate.

## 2026-12-31: Manager app: complaints awaiting the operator's confirmation are Open, not Restored

- **Date:** 2026-12-31
- **Summary:** `app_manager_complaints.DONE_STATES` no longer has "Awaiting Operator Confirmation". In the new complaint flow that stage comes before Fiber Restored. Such complaints, with the splicer's photos, now show in the Manager app's Open list and its open counts (Home, My Area), not only under "Restored".
- **Reason:** User, 2026-12-31: "why Manager is not able to see the splicer's photo". On main, CMP-2612-40594 (Area 6) has public A / B end photos and is at Awaiting Operator Confirmation. The server sends the photos, but the app listed the complaint as done.
- **Files or modules affected:** `emp_tracking/app_manager_complaints.py`.
- **Testing:**
  - `py_compile` passed on the bench server.
  - newsite, rolled back: CMP-2612-41736 set to Awaiting Operator Confirmation appeared in Vilas Gaikwad's Open list with both photo links, and not in Done.
  - Not checked on a phone.
- **Pending items:** Main gets this after a deploy. A phone needs an APK built after 2026-12-30 14:09 to show photos in the Manager's complaint details.

## 2026-12-31: Geotagged field-team photos; "Send for confirmation" by button

- **Date:** 2026-12-31
- **Summary:**
  - `field_job_photo()` takes `latitude`, `longitude` and `accuracy` (the phone's GPS fix) and prints a stamp along the bottom of the photo:
    - position and accuracy, with "(approx.)" over 100 m;
    - date-time from the server's clock;
    - complaint, photo name, person and place.
  - It uses Pillow, inside `_reencode_photo` (`_stamp_photo`, `_photo_stamp_lines`, `_gps_params`). A wrong or out-of-range position is refused.
  - New read-only Data fields **A End / B End / Photo Location** (`a_end_photo_location`, `b_end_photo_location`, `field_photo_location`) hold "lat, long". The comment on the complaint also has it.
  - Older app builds that send no position still upload. Their stamp says "Location not sent by the app".
  - The new fields go with the "Photos" row of the Mobile app grid (`app_visibility`) and are in `my_complaints()` for the Area Manager's app.
  - **Send for confirmation:**
    - new `field_job_send_for_confirmation()`, for the app's button;
    - the last photo or the Yes/No answer no longer moves the complaint to Confirmation Pending by itself;
    - it is refused before the photo set is complete, at another step, for a vendor complaint, or for anyone but the complaint's Splicer / Assistant Splicer.
- **Reason:** User, 2026-12-31:
  - "the photo which they are uploading, I want geolocation also in it" (chose stamp on the photo + saved coordinates, camera only);
  - "after uploading photos from splicer give button to send for confirmation".
- **Files or modules affected:**
  - `complaint_information.py`;
  - `complaint_information.json` (3 fields, modified);
  - `app_visibility.py`;
  - `app_manager_complaints.py`.
- **Testing:**
  - `py_compile` passed. The JSON parses.
  - `reload_doc` on newsite created the 3 columns.
  - The shared Mobile App API user can list the new fields.
  - Stamp rendered and looked at (1200×1600 and 900×1200 test images).
  - Out-of-range, zero and negative-accuracy values are refused.
  - newsite, rolled back, on CMP-2612-41533:
    - sending with no photo was refused;
    - the photo saved its location and did not move the complaint;
    - send gave Confirmation Pending;
    - a second send was refused.
  - Another employee's send was refused on CMP-2612-41736.
  - Not tried through the HTTP endpoint from a phone yet.
- **Pending items:**
  - Main needs `bench migrate` for the new fields **before** the new app build reaches phones, because the app's complaint list asks for them.
  - **Test damage on newsite:** CMP-2612-41736's A-end and B-end photo files were deleted from disk by a rolled-back test. Replacing a photo deletes the old File, and the rollback did not bring the files back. The database still points at them, so those two photos must be taken again.
- **Data fix, newsite only:** Field Staff "Sanket Khandare" (Area 3's Area Manager) was linked to Employee RKBG-MID-00015 (Sanket Sunil Kandhare, login sanket.kandhare.iptech@newsite.local), and CMP-2612-41732 was re-saved. It now has that Area Manager (Login) and shows in his app. Main may need the same link.

## 2026-12-31: NOC complaint form: section colours like the work order form

- **Date:** 2026-12-31
- **Summary:** Each section in the Complaint Information form's tabs gets a pale background and a coloured left edge, repeating blue, green, amber, violet, teal down the tab. Input boxes are white with a border in the section's colour, buttons are tinted and values are bold, the same look as the FTTH Work Order form. The styles come from `tint_sections` / `CI_TINT_CSS`, under the form's own class `ci-tint`. The list's row colours (Complaint List Colours) are unchanged.
- **Reason:** User, 2026-12-31: "add colors to noc complaint doctype too".
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js`.
- **Testing:**
  - `node --check` passed on the bench server and the newsite cache was cleared.
  - Not looked at in a browser, in light or dark theme.
- **Pending items:** The rules repeat the work order's (`WO_TINT_CSS`), because the two form scripts load separately; a shared stylesheet could replace both later. Main gets this after a deploy.

## 2026-12-31: Work order Final Distance from the Fiber Team's readings

- **Date:** 2026-12-31
- **Summary:**
  - On save, Final Distance takes Fiber Used = |Fiber Reading A End − Fiber Reading B End|, the Fiber Team's distance from the cable meter marks at the two ends (`set_final_distance_from_fiber`, before the Distances Used are worked out). With only one reading, that reading is used.
  - It fills an empty Final Distance and follows changed readings while the value is still the automatic one. A distance typed by hand is kept.
  - Distance Shared to Airtel is not touched: the office types it.
  - The Final Distance help text says where the value comes from.
  - Server side only: the Fiber Team may not edit Final Distance, and a value set in their form would make the field rules refuse their save.
- **Reason:** Pramod (EVISION), 2026-12-31, passed on by the user: "final distace fiber tema ch distance aal pahije" / "mag airtel shared distance me fill karel" (Final Distance should be the Fiber Team's distance; Airtel shared distance will be filled afterwards). On main, the Final Distances already typed match A − B (FTTH-31572: 2070 / 1900 → 170; FTTH-31589: 440 / 190 → 250; FTTH-31578: 130 / 0 → 130).
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py`, `ftth_work_order.json` (description, modified).
- **Testing:**
  - `py_compile` passed on the bench server.
  - newsite, rolled back, on FTTH-41733:
    - readings 2070 / 1900 gave Final 170;
    - changing B to 1800 gave 270;
    - 300 typed by hand was kept when B changed to 1700;
    - A 130 / B 0 with Final cleared gave 130.
    - Distance Shared stayed 566 throughout.
  - The doctype was reloaded on newsite.
  - Not tested in a browser. Final Distance appears after saving, not while typing.
- **Pending items:** Main gets this after a deploy. Saved work orders change only when saved again; no patch back-fills them.

## 2026-12-31: Work order AT & HOTO goes to the Senior Operations & Maintenance Manager

- **Date:** 2026-12-31
- **Summary:**
  - The stage "AT & HOTO by Accounts" is now **"AT & HOTO by Senior O&M Manager"**. Billing stays "Billing by Accounts".
  - **Who is told:** the logins of Active employees with designation "Senior Operations & Maintenance Manager" (`ftth_stages.senior_om_users`; Dasharath Yewale on main). They are found by designation because Shyam Morale has the same Operations Manager role. When none of them has a login, Management role users are told. Accounts are no longer told at AT & HOTO, only at Billing.
  - **Edit rights:** the step is filled through the Management role. That role already reads and writes the AT & HOTO / Billing levels (5 and 6), and the field sheet gives it to the "Dashrath Yewale" column. AT Status / AT Paper Status are now visible to Management: they were hidden from every sheet role.
  - The designation "Senior Operations & Maintenance Manager" now also ticks Management when a login is made (`employee_login.DESIGNATION_ROLES`).
  - **Form:** the Final Details button reads "Send to Senior O&M Manager" (it still fills the HO Date itself). The stage tracker shows "AT & HOTO / Senior O&M Manager", and the list shows the stage in pink.
  - **Changed behaviour:** AT & HOTO → Billing now changes hands, so it waits for "Send to Accounts" instead of moving on Save.
  - **Patch** `ftth/patches/at_hoto_to_senior_om`: renames saved work orders straight in the database. "modified" is unchanged and nobody is re-notified.
- **Reason:** User, 2026-12-31: "accounts ka stage should go to Senior Operations & Maintenance Manager". Chosen: AT & HOTO only; only the Senior O&M Manager is told.
- **Files or modules affected:** `emp_tracking/ftth/logic.py`, `emp_tracking/ftth_stages.py`, `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py`, `ftth_work_order.js`, `ftth_work_order.json` (stage options), `emp_tracking/public/js/ftth_work_order.js`, `emp_tracking/public/js/ftth_work_order_list.js`, `emp_tracking/field_edit_rules.py`, `emp_tracking/employee_login.py`, `emp_tracking/ftth/tests/test_logic.py`, `emp_tracking/ftth/patches/at_hoto_to_senior_om.py` (new), `emp_tracking/patches.txt`.
- **Testing:**
  - On the bench server: every changed Python file compiles, `node --check` passes on the three JS files and the JSON loads. `ftth.tests.test_logic` ran 22 tests, all OK; the `needs_send` assertions were updated.
  - newsite, committed: the doctype was reloaded, the patch ran (1,407 work orders renamed) and is recorded in Patch Log. Dasharath Yewale (dasharath.yewale.iptech@newsite.local) got the Management role.
  - newsite, rolled back with notifications stubbed (FTTH-41733 put at Final Details first):
    - Send went to AT & HOTO and told only Dasharath.
    - AT Done + HOTO Date then Save kept AT & HOTO, with next stage Billing.
    - Send went to Billing and told the Accounts users.
    - For Dasharath the AT / HOTO fields are neither hidden nor locked.
  - Main, read only: nobody has the Management role, and no saved Permission Settings grid.
  - Not tested in a browser.
- **Pending items:**
  - Main needs a deploy and migrate (the patch renames its 1,406 work orders).
  - Dasharath needs the Management role on main to edit AT & HOTO; he is told even without it. That grant waits for the user's go-ahead.

## 2026-12-31: Work order: Work Completed Date from the Area Manager's approval; Send to Accounts without the HO pop-up; duplicate distances hidden

- **Date:** 2026-12-31
- **Summary:**
  - **Work Completed Date** is set to the day the Area Manager sends the work order from Splicing to the Project Head (`send_to_next_stage`). That send is the Area Manager's approval of the splicing photos.
    - It is stamped after the save: a Work Completed Date counts as finished work in `logic.compute_stage`, so set earlier it would skip the Project Head.
    - An existing date (imported or typed) is kept. A comment records it.
  - **Approve KMZ** now keeps a Work Completed Date that is already set. Before, the KMZ approval day always became the Work Completed Date. The confirm and alert say which applies.
  - **Send to Accounts** (Final Details) no longer opens the HO Date pop-up. The HO Date becomes the Work Completed Date (else today), the work order is saved and sent. The HO Date stays editable on the form.
  - **Distances:** "Final Distance Used (m)" and "Shared Distance Used (m)" are hidden, since Final Distance and Distance Shared to Airtel are beside them. "Survey Distance Used" stays.
  - Removed a stray "t" in the Approve KMZ confirm call of `ftth_work_order.js`, which made the script a syntax error.
- **Reason:** User, 2026-12-31:
  - "when the splicer images are uploaded, and then the area manager approves it and send to project head, then that date should be automatically filled in work completed date";
  - "remove this because we already have that beside" (screenshot of the two Used distances);
  - "dont ask for this send to accounts" (screenshot of the HO Date pop-up).
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`send_to_next_stage`, `approve_kmz`), `ftth_work_order.js` (`approve_kmz`, `FINISH_STEPS`, `ask_value_and_send`), `ftth_work_order.json` (hidden fields, modified bumped).
- **Testing:**
  - `py_compile`, `node --check` and a JSON load all passed on the bench server.
  - newsite, rolled back (notifications stubbed): FTTH-41733 at Splicing with both photos was sent by Administrator. It moved to Final Details with Work Completed Date 2026-12-31, and the next save filled the HO Date with the same day. Sending again moved it to AT & HOTO.
  - newsite: the doctype was reloaded and the two fields are hidden; the cache was cleared. Main has no Property Setter on them.
  - Not tested in a browser: the pop-up-free Send to Accounts and the KMZ confirm text.
- **Pending items:** Main gets this after a deploy and migrate. Work orders already past Splicing keep an empty Work Completed Date until the KMZ approval, as before.

## 2026-12-31: Fiber Team logins and the "Fiber Team" designation (main site)

- **Date:** 2026-12-31
- **Summary:**
  - Data on the main site (rkbg-iptech.mymagicerp.com):
    - Designation "Fiber Team" created.
    - Logins `amrut.rathod.iptech` and `prakesh.rathod.iptech` created (role Fiber Team + Employee).
    - Each login is set as the Team Login of its Fiber Team (Amrut Rathod, Prakesh Rathod).
    - Employees HR-EMP-00063 Amrut Rathod and HR-EMP-00064 Prakesh Rathod created (designation Fiber Team, company RKBG IPTECH) and linked to the logins. Gender, date of birth (2000-01-01) and date of joining (2026-12-31) are placeholders: HR should correct them.
  - The same on newsite.local (user: "on local site too"): logins `amrut.rathod.iptech` / `prakesh.rathod.iptech` @newsite.local, Employees HR-EMP-00069 / HR-EMP-00070, same placeholders. Amrut Rathod's Team Login was the test login fiberteam@demo.local and is now the new login; the demo user itself is kept.
  - Code: `DESIGNATION_ROLES` maps "Fiber Team" to the Fiber Team role, so later logins made from an Employee with that designation get the role ticked.
  - Notifications (user: "notification to them too when complaint assigned"):
    - Fiber Teams are only on work orders: on main, no complaint names them (complaints go to TEAM 1–6 or a vendor).
    - A work order sent to "Fiber Work by Fiber Team" already told the team's Team Login, so with the logins set they now get it.
    - New in `ftth_stages.on_update`: when the Fiber Team is set or changed on a sent work order already at that stage, the new team gets the bell ("Fiber Work assigned to your team"), the phone push and the WhatsApp. Before, only a stage change told anyone.
- **Reason:** User, 2026-12-31: "make fiber team 2 login and designation should be fiber team" (Amrut Rathod, Prakesh Rathod). The user chose to create Employee records and set the password; the password is not recorded here.
- **Files or modules affected:** `emp_tracking/employee_login.py`, `emp_tracking/ftth_stages.py`; main-site records (Designation, User, Employee, Fiber Team).
- **Testing:**
  - A dry run on main was rolled back first, then the run was committed.
  - Read back: both Fiber Teams show their Team Login, and both Employees are Active and linked.
  - Sign-in with each username on main returned HTTP 200 "Logged In" (home page FTTH Work Order).
  - `employee_login.py` compiles on the bench server.
  - `ftth_stages.py` compiles. On newsite (rolled back, sends stubbed out), FTTH-41523 was put at Fiber Work and its team changed Amrut → Prakesh: bell + push to prakesh.rathod.iptech@newsite.local and the WhatsApp with "Fiber Team assigned". A second save with no change told nobody.
  - Not tested: the Fiber Team view after sign-in, in the browser or the mobile app.
- **Pending items:** Placeholder Employee details to be corrected by HR. The code change reaches main only after a deploy; the data is already there.

## 2026-12-31: Work order Manager (Login) / Area Manager (Login) filled on saved work orders

- **Summary:**
  - New `refill_logins()` fills an **empty** Manager (Login) / Area Manager (Login) on saved work orders, by the same rules as on save: Field Staff > Employee > User, else the one enabled user with that full name; for the Area Manager also the Team Area's login. A login picked by hand is kept. The work orders are not saved, so the modified date, stage and notifications are untouched.
  - It runs from a patch once for all work orders. It also runs when an Employee gets a User ID (Employee on_update) and when a Field Staff is linked to an Employee (Field Staff on_update), for that person's work orders, queued after the commit.
  - Fixed a stray space before `def validate` in `field_staff.py` (saved 2026-12-31 09:40), which would have broken the file.
  - On the form, before saving: the logins fill as soon as the work order is new, and again when the GIS, Manager or Area Manager changes (`fill_logins`, server `logins_for`, same rules as the save). A saved work order is not touched on opening, so it is not marked "Not Saved".
- **Reason:** User, 2026-12-31, screenshot of a work order with both logins empty: "this should be auto filled". The logins were only looked up on save, so work orders saved before a person got a login (or before the Field Staff was linked) stayed empty. Then "still not coming" on a new, unsaved work order (every saved 1GO work order on newsite was already filled).
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`refill_logins`, `refill_logins_for_employee`, `logins_for`), `ftth_work_order.js` (`fill_logins`), `emp_tracking/ftth/doctype/field_staff/field_staff.py` (`on_update`), `emp_tracking/hooks.py` (Employee on_update is now a list), `emp_tracking/ftth/patches/fill_manager_logins.py` (new), `emp_tracking/patches.txt`.
- **Testing:**
  - `py_compile` passed. On newsite.local `bench migrate` ran with no errors. Empty Manager logins went from 2,967 to 674 and empty Area Manager logins from 2,991 to 920; the 1GO work orders now show Shyam Morale's and Rahul Dilliwala's logins.
  - Checks on newsite, rolled back: a cleared login refilled for Shyam Morale, a hand-picked login was kept, Amol Jagdale (no login) got none, and the Employee hook queued the refill only when User ID changed.
  - `logins_for` on newsite: Shyam Morale / Rahul Dilliwala on 1GO gave both logins. Amol Jagdale gave none, and Akash Pardeshi on S9X gave the Team Area's login. `node --check` passed and the cache was cleared. The form itself was not opened in a browser.
  - Main, read only: 2,970 / 2,993 empty; 2,296 Manager and 1,606 Area Manager logins can be filled.
- **Pending items:**
  - Main gets the fill at the next deploy.
  - Sanket Khandare (945 work orders), Amol Jagdale (674), Akash Pardeshi (256) and Sachin Khude (183) have no login on main, so theirs stay empty until their Employee gets a User ID; that then fills them automatically.
  - Not checked in a browser.

## 2026-12-30: Work order: KMZ Done is read only

- **Summary:** KMZ Done can no longer be ticked by hand. It ticks itself when a KMZ File is uploaded, and when the Project Head clicks Approve KMZ. A short description says so. Ticks given by hand earlier stay as they are.
- **Reason:** User, 2026-12-30: "make kmz done read only". KMZ Done drives the KMZ pending bucket, a warning and the Master Data KMZ column, so a hand tick without a KMZ could hide a pending KMZ.
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (`kmz_done`: read_only 1, description), `ftth_work_order.py` (change history, `set_kmz_done_from_file` docstring).
- **Testing:**
  - JSON load and `py_compile` passed. On newsite.local `bench migrate` ran with no errors, and the field's meta now has read_only 1.
  - A KMZ File on FTTH-41728 still ticked KMZ Done on save (rolled back).
  - Approve KMZ sets the field on the server, which read only does not block (code read, not run).
  - Main has only a permlevel Property Setter on this field, none for read only.
- **Pending items:** Needs a deploy to main. Not checked in a browser.

## 2026-12-30: Default Shift no longer disappears on save

- **Summary:** The Employee save rule cleared Default Shift whenever Mode of Attendance was not "Mobile App" and the shift was one of the two app shifts (the only shifts on main). Now it clears it only when the mode changes from "Mobile App" to something else, so a shift HR picks for a Unolo / Biometric employee stays.
- **Reason:** User, 2026-12-30, screenshot of Amar Rajendra Belapurkar (main, Mode of Attendance Unolo): "on selected default shift and saving it is still disappearing".
- **Files or modules affected:** `emp_tracking/app_attendance.py` (`employee_before_save`, new `_left_mobile_app`).
- **Testing:** `py_compile` passed. On newsite.local (rolled back): an employee with a blank mode kept a picked Office shift after saving; switching to Mobile App kept it; switching Mobile App → Unolo cleared it.
- **Pending items:**
  - Needs a deploy to main.
  - HRMS's auto attendance covers every employee with a Default Shift. So a Unolo / Biometric employee given an app shift can be marked Absent on days without an app Checkin.
  - Not checked in a browser.

## 2026-12-30: Employee Type is the one Field / Office field (Work Type follows it)

- **Summary:**
  - Employee Type (Field Employee / Office Employee) stays on the Employee form, and the hidden Work Type (Field / Office) now copies it on every save: Field Employee → Field, Office Employee → Office.
  - A patch does the same once for existing employees. Employees with a blank Employee Type keep their Work Type.
  - The dashboard hours split, the Field Staff reports, the tracking watchdog and the mobile app still read Work Type, so they now all follow Employee Type without code changes.
- **Reason:** User, 2026-12-30: "employee type i mean field or office and work type means the same keep one".
- **Files or modules affected:** `emp_tracking/app_attendance.py` (`EMPLOYEE_TYPE_TO_WORK_TYPE`, `work_type_for`, `sync_work_type`, called from `employee_before_save`), `emp_tracking/patches/work_type_from_employee_type.py` (new), `emp_tracking/patches.txt`, `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (comment only).
- **Testing:**
  - `py_compile` passed. On newsite.local `bench migrate` ran the patch with no errors. Result: 98 Field Employee / Field and 26 Office Employee / Office; 3 with no Employee Type left as they were.
  - Switching an Office Employee to Field Employee and saving set Work Type to Field, and switching back set it to Office (rolled back).
  - Main data read only: all 118 active employees have an Employee Type (89 Field, 20 Office). Work Type was blank for 109 and conflicting for 1 (Office Employee with Work Type Field).
- **Pending items:**
  - On main, after deploy, the dashboard's GPS guess for those 109 is replaced by their Employee Type. The 1 conflicting employee becomes Office, which also stops the app's location-hours tracking for them unless their designation is a field one.
  - Not checked in a browser or on a phone.

## 2026-12-30: Fields hidden on the work order and Employee forms

- **Summary:**
  - Fields hidden on the form only. The fields and every value stay in the database, so the importers, reports and server logic keep working:
    - **Work order:** KMZ Route (drop-down) and KMZ Route Length; Re-work Required Date and Next Action / Suggestion (Site status & issues).
    - **Employee (custom fields):** Work Type and Photo Required at Punch. Work Type is also off the list's standard filters.
  - KMZ Route is still filled by the server's route match.
  - A Work Type already set still counts for the field / office hours (metrics.py).
- **Reason:** User, 2026-12-30, screenshots: KMZ Route drop-down "no need of this"; Re-work Required Date and Next Action marked "remove this"; Employee Work Type and Photo Required at Punch "no need of both".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (hidden: 1, descriptions), `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (CUSTOM_FIELDS Employee).
- **Testing:**
  - JSON load and `py_compile` passed. On newsite.local `bench migrate` ran: the four work order fields have hidden = 1, and the two Employee custom fields have hidden = 1.
  - Main has only permlevel Property Setters on these work order fields (none that would show them again).
  - Main data: Re-work date set on 33 work orders and Next Action on 2,704 (sheet import), all kept. Photo Required at Punch is unticked for all 118 active employees. Work Type is set for 9 (1 Field, 8 Office).
  - Not looked at in a browser.
- **Pending items:**
  - The 9 employees with a Work Type keep it while it is hidden; to be cleared only if the user says so.
  - Not committed or deployed. `setup.py` also holds the Assets Management lines that are never committed, so it needs partial staging.

## 2026-12-30: Work order: KMZ File upload in the KMZ section

- **Summary:** "KMZ File" (upload) and "KMZ Done" moved from the "Mail approval (Planning)" section to the **KMZ** section, next to KMZ Route. KMZ File got a description; the earlier files stay in the History tab. Behaviour unchanged: KMZ Done follows the upload; the old KMZ files stay listed.
- **Reason:** User, 2026-12-30, screenshot of the KMZ section (KMZ Route, length 0): "here give option to upload KMZ".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (field order, description).
- **Testing:**
  - JSON load passed. On newsite.local `bench migrate` ran; the order is now sb_kmz → kmz_file → kmz_done → approve_kmz → … kmz_route.
  - No field-order Property Setter on newsite or main, so the move will show after deploy.
  - Main keeps KMZ File / KMZ Done at permission level 1 (Property Setter), and Project Head, FTTH Manager / User and Operations Manager have write there.
  - Not looked at in a browser.
- **Pending items:** Not committed or deployed.

## 2026-12-30: "Use this vendor in master data too?" on work orders and complaints

- **Summary:**
  - After a work order is saved with a changed **Vendor** (ibd_team), if the site's **FTTH Master Data** row has another vendor or none, a box asks "Use vendor X for this site in FTTH Master Data (FMD-…) too? It has Y there now." Yes writes Vendor + Vendor No into that row. The row is found as close_sync does it: WO number, else RKBG Link ID, else End Location under the GIS.
  - After a complaint is saved with a changed **Mapped Vendor**, the same question is asked for its LINKID's **Network Link** (Mapped Vendor).
  - **Team (Vendor)** asks too, for the Master Data's **Team** column, where the sheet put the vendor names. This came after the user's screenshot of Team (Vendor) "A S Enterprises": "this is not asking if want to change in master also?". Both questions come one after the other. When the site has no Master Data row, or the complaint has no LINKID, a short orange note says so instead of staying silent.
  - The box comes 0.8 s after the save, so it follows the existing Send / mail questions.
  - New `emp_tracking/vendor_master.py`: `vendor_master_check`, `vendor_master_apply` (POST). Both read the vendor from the saved document, never from the browser, and need write access to it. The master gets only that field, plus a comment saying who changed it and from where.
  - **Also:** `ftth_work_order.js` had been overwritten at 11:35 by an old copy (all of today's Team (Vendor) form code gone, and a stray "oging " that broke the form on newsite). The code was restored from this session; `node --check` passes again.
- **Reason:** User, 2026-12-30, screenshot of FTTH Master Data with empty Vendors: "if someone enters the vendor name while filling the work order or NOC anything, and then it should ask, should we use the same vendor in master data or not"; chose both masters. On main, 9,604 of 9,730 Master Data rows have no Vendor, and 3,678 of 8,237 Network Links have no Mapped Vendor.
- **Files or modules affected:** `emp_tracking/vendor_master.py` (new), `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`ask_vendor_master`, restored `show_vendor_team` / `gis`), `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js` (`ask_vendor_master`).
- **Testing (newsite.local, bench execute, rolled back):**
  - FTTH-41728 (master FMD-09737 had EVISION TELEINFRA): the check asked for DSP CORPORATE; apply wrote it; the check then asked nothing.
  - CMP-2609-00005 → Network Link BLK-PUN-00001 (no vendor): asked, applied, and the comment was added.
  - A NOC Head without write on the work order was refused; another doctype was refused.
  - Team (Vendor) on FTTH-41728: asked to replace Team "Team 1" with RK TECHNOSMART NETWORKS; applied (Vendor column untouched); not asked again. A work order without a Master Data row (FTTH-01848) gave no_master.
  - `node --check` on both forms and `py_compile` passed.
  - **The boxes themselves were not tried in a browser.**
- **Pending items:**
  - Not committed or deployed.
  - Only asked when someone changes the field on the form. A value the server sets by itself on save (Team (Vendor) from the area) is not offered.
  - Master Data's Team column also holds "Team 1–6" (RKBG's own teams); the box shows the current value, so the user decides.

## 2026-12-30: Complaint: "Registered By" and "Closed By" without "(NOC Executive)"

- **Summary:** The labels "Registered By (NOC Executive)" and "Closed By (NOC Executive)" are now "Registered By" and "Closed By". The fields hold whoever did it, a NOC Head as well as an executive; each now has a description saying so. Data unchanged.
- **Reason:** User, 2026-12-30, screenshot of a complaint registered by Rushikesh Angre: "rushi is noc head why mention as noc executive".
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.json` (labels), `complaint_information.py` (comment only).
- **Testing:** JSON load and `py_compile` passed. On newsite.local `bench migrate` ran and the labels are the new ones. Main has no Property Setter or Translation for these labels, so the change will show after deploy. Not looked at in a browser.
- **Pending items:** Not committed or deployed. NOC Service Request has its own "NOC Executive" labels (another form, not changed).

## 2026-12-30: Permission Settings: "Mobile app" view — what the app shows, and to whom

- **Summary:**
  - The Permission Settings page (linked from OverHead Project > Settings and NOC > Settings) has a switch, **Desk fields / Mobile app**.
  - The Mobile app view has one row per thing the app shows on a work order (20) or a complaint (20), and one column each for **Splicer, Assistant Splicer and Area Manager**. Click a cell for ✓ (shown) or –, then Save; "Back to default" undoes it.
  - Defaults = what the app showed before (Fiber Team photos: Area Manager only), so nothing changes until someone edits it.
  - Saved in Field Permission Settings > `app_rules_json` (new field). Same editors as the desk grid: Project Head / FTTH Manager for work orders, NOC Manager for complaints, System Manager both.
  - Where it applies:
    - **work orders:** the server drops unticked fields per person (`get_my_work_orders` → `app_visibility.strip_row`). Unticked splicing photos also stop the upload button (can_upload 0), and the Fiber Team files follow their row.
    - **Area Manager's complaint list** (`app_manager_complaints.my_complaints`): the same stripping on the server.
    - **Field team's complaint details:** the app reads complaints straight from the REST API, so it asks `get_app_field_visibility` and hides unticked rows itself.
  - Migrate clears the app grid's cache.
- **Reason:** User, 2026-12-30: "in OH and NOC settings also add what to be shown on app and to whom"; chose "App tab in Permission Settings".
- **Files or modules affected:**
  - `emp_tracking/app_visibility.py` (new);
  - `emp_tracking/emp_tracking/doctype/field_permission_settings/` (.json app_rules_json, .py cache);
  - `emp_tracking/emp_tracking/page/permission_settings/` (.js mode switch and app grid, .css);
  - `emp_tracking/ftth/field_app.py`;
  - `emp_tracking/app_manager_complaints.py` (one block; the file was created today in another session and is not committed);
  - `emp_tracking/field_edit_rules.py` (`after_migrate`).
  - App: TicketsScreen, api.js (see the app's CHANGELOG).
- **Testing (newsite.local; `bench migrate` ran; bench execute rolled back, nothing left saved):**
  - The field exists, and the page keeps its 4 roles.
  - Defaults keep every work order field. The grid has 20 rows × 3 columns; Fiber Team files are ticked for the Area Manager only.
  - After unticking Team (Vendor) and the map for the Area Manager, their row lost vendor_team and latitude but kept hp.
  - The app call returns both grids. A NOC Head was refused for the work order grid, and an unknown item was refused.
  - Complaint RFO unticked for the Area Manager: rfo / rfo_type stripped, the rest kept. Reset restored the defaults.
  - `py_compile`, `node --check` and the JSON load passed. App: tsc 0 errors, npm test 94/94.
  - **Not tried in a browser (the page) or on a phone.**
- **Pending items:**
  - The Area Manager's complaint screen also shows whatever the app reads from other calls (History sheet); only the list rows follow the grid.
  - The field team's photo upload and RFO entry stay available whatever the grid says (they are work steps, not details).
  - Not committed or deployed; new APK needed for the complaint-details part.

## 2026-12-30: Area Manager sees the Fiber Team's photos and Route Video in the mobile app

- **Summary:**
  - The app's work order rows for the Area Manager carry `fiber_files`: how many of Fiber ID / Reading A / Reading B snap and Route Video are uploaded. The file paths are never sent.
  - New `work_order_fiber_files(work_order, employee)`: only for the work order's Area Manager. It returns links that work for 15 minutes without a login, served by the new guest method `work_order_file?key=…` (a 32-character random key kept in the cache). The files are private, and the app signs in as one shared API user, so an image in the app or the phone's browser could not open them otherwise. The file is sent inline.
  - Desk (main site): checked, no change needed. The Area Manager has read on the photo fields, and the 2026-12-29 change is live. The photos show once the Fiber Team uploads them. On main only FTTH-40596 (Rahul's) has them; Amar's demo FTTH-40597 is still at Survey with no Fiber Team.
- **Reason:** User, 2026-12-30: "fiber team ke photos area manager ko dikhna chahiye"; chose both the app and the desk.
- **Files or modules affected:** `emp_tracking/ftth/field_app.py` (FIBER_FILE_FIELDS, `get_my_work_orders`, `work_order_fiber_files`, `work_order_file`). App: `WorkOrdersSection.tsx`, `services/api.js`, en/hi/mr (see the app's CHANGELOG).
- **Testing (newsite.local, bench execute, rolled back):**
  - With two files set on FTTH-01847: its Area Manager's row had fiber_files 2 and no file path; `work_order_fiber_files` gave an image link and a video link.
  - `work_order_file` with that key sent image/jpeg inline, 20,985 bytes. A wrong key was refused, and over HTTP an unknown key gave 403.
  - Another employee was refused.
  - **Not tried on a phone.**
- **Pending items:** Not committed or deployed. The app needs a new build.

## 2026-12-30: Complaint: Fiber Restored only after the field team's photos; single photo visible to the Area Manager and NOC

- **Summary:**
  - `check_restore_photos()` in Complaint Information validate: moving to **Fiber Restored** is refused until the Splicer / Assistant Splicer's photos are in. Fibre pulling Yes needs the A end + B end photo; No needs the one photo. Fibre Pulling Required must be answered.
  - Only checked on the move itself, so complaints already at Fiber Restored still save. **Vendor complaints are left out**: they have no splicer to upload from the app.
  - `field_photo` (the one photo for fibre pulling No) was blank in every column of the sheet, so **no role** saw it. It is now visible to every complaint role, like the A / B end photos, so the Area Manager and the NOC executive can check it before "Inform Operator".
  - `after_migrate` now clears the cached field rules, so a changed fixed rule applies right after deploy.
  - The rest of the flow was already as the user described: Fiber Restored → NOC executive "Inform Operator" → Operator Confirmation → "Confirm Restored" → Resolved (or "Not Restored" → In Progress).
- **Reason:** User, 2026-12-30: "after the splicer and rider will upload the snap, the area manager and NOC executive will view the images and then send to operator. Then the operator will give confirmation…"; chose "Photos required + AM review".
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py` (`check_restore_photos`), `emp_tracking/field_edit_rules.py` (COMPLAINT_VIEW field_photo, `after_migrate`).
- **Testing (newsite.local, bench execute, rolled back):**
  - On CMP-2609-00005:
    - no answer, no photos: refused;
    - Yes with only the A photo: refused;
    - Yes with A + B: saved;
    - No with the one photo: saved.
  - A vendor complaint (CMP-2612-41731, Accepted) saved without photos; a re-save at Fiber Restored without photos also saved.
  - After clearing the cache, field_photo is no longer hidden for Amar (Area Manager) or Abhishek (NOC Head). `bench migrate` ran with no errors.
  - **Not tried in a browser.**
- **Pending items:**
  - Not committed or deployed.
  - Vendor complaints: nobody uploads photos for them. Decide whether the Area Manager should upload on the desk.
  - The mobile app already shows its own error message when the server refuses.

## 2026-12-30: Work order: Team (Vendor) is an OH Vendor, always visible, filled from the area, else chosen from a list

- **Summary:**
  - Team (Vendor) no longer disappears. The doctype had it read only, and Frappe hides read-only fields while they are empty: on a new work order, and wherever no vendor is mapped to the area. The doctype flag is gone; the form decides (`show_vendor_team`).
  - It now lists **OH Vendors** (the vendor master the IBD Team uses), not Fiber Teams. OH Vendor has a new **Team Area** field (Area 1–6, shown in its list and filter) that maps a vendor to an area.
  - It is a **drop-down** (Link; was Data with comma-joined Fiber Team names):
    - **one** active OH Vendor mapped to the GIS's Team Area: filled at once when the GIS is picked, and locked;
    - **several**: the user picks one; the list shows only those vendors; a pick outside them is cleared;
    - **none**: the user picks from all active OH Vendors, and the pick is kept.
    - A hint in the empty box says which case it is.
  - The server keeps to the same rule on save (`set_vendor_team`). `vendor_team_for_gis` gives the form the area's vendors. `refresh_vendor_team` writes only areas with exactly one vendor, so picks elsewhere stay. It runs when an OH Vendor's Team Area or Active flag changes, or the vendor is deleted (`oh_vendor.py`). Fiber Team no longer triggers it.
  - Patch `vendor_team_to_oh_vendor` clears the old Fiber Team names saved in the field, then fills single-vendor areas.
- **Reason:** User, 2026-12-30, screenshot of a new work order's GIS / Node section: "Here I told you to add a field name team in which the vendor will be displayed of that particular area"; then "if not picked automatically then at least give list of vendors"; then, with the drop-down showing Fiber Teams: "here vendor ke naam not fiber team" (chose OH Vendor over Maintenance Vendor).
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (vendor_team: Link to OH Vendor, not read only), `ftth_work_order.py` (`set_vendor_team`, `mapped_teams`, `vendor_team_of`, `vendor_team_for_gis`, `refresh_vendor_team`), `ftth_work_order.js` (`gis` trigger, `show_vendor_team`);
  - `ftth/doctype/oh_vendor/oh_vendor.json` (team_area), `oh_vendor.py` (on_update / after_delete);
  - `ftth/doctype/fiber_team/fiber_team.py` (re-fill removed);
  - `ftth/patches/vendor_team_to_oh_vendor.py` (new), `ftth/patches/fill_vendor_team.py` (reloads OH Vendor), `patches.txt`.
- **Testing (newsite.local):**
  - `py_compile`, `node --check` and the JSON loads passed.
  - `bench migrate` ran the patch: before, 258 × "Amrut Rathod" + 2757 empty; after, 3015 empty (no OH Vendor has an area yet).
  - The meta shows vendor_team as a Link to OH Vendor, and OH Vendor has team_area.
  - In `bench execute`, rolled back afterwards:
    - none mapped (Area 1): the pick A S Enterprises was kept;
    - a Fiber Team name (Amrut Rathod) was refused by the link check;
    - A S Comunication mapped to Area 1: the 258 Area 1 work orders were re-filled with it; a different pick gave A S Comunication back;
    - two vendors in Area 1: Abaso bhagat kept, A S Enterprises (not in the area) cleared;
    - Abaso bhagat set inactive: dropped from the area's list;
    - Area 6 (none): no vendor, empty list.
  - (Earlier the same day, the Fiber Team version passed the same kinds of checks; superseded.)
  - **Not tried in a browser** (the drop-down, the hint, the lock).
- **Pending items:**
  - On the main site no OH Vendor has a Team Area, so until Area 1–6 is set on the OH Vendors, every work order offers the full list of active OH Vendors.
  - When a vendor is taken out of an area, work orders keep the value they had (an earlier automatic value cannot be told apart from a pick).
  - Not committed or deployed.

## 2026-12-30: Permission Settings page: the sheet's E / V grid editable on the site

- **Summary:**
  - New page **Permission Settings** (`permission-settings`), linked in OverHead Project > Settings (next to OH Settings) and NOC > Settings.
    - It shows the grid of the user's sheet NOC_and_OH_Fields.xlsx: one row per field (in form order, grouped by tab) and one column per sheet column. The sheet's "Dashrath Yewale" column is named **Senior Operations & Maintenance Manager** (role Management; user: "instead of dashrath use this Senior Operations & Maintenance Manager"). A cell is **E** (edit), **V** (view only) or **–** (not shown to that role); clicking cycles E → V → –.
    - Buttons: Save; Back to sheet (drops the saved grid); search by field or tab.
    - The page says whether the form is "As in the sheet" or "Changed on this site".
  - Who may change which grid: Project Head / FTTH Manager the work order grid, NOC Manager the complaint grid, System Manager both. The server checks it again.
  - The grid is saved in the new Single doctype **Field Permission Settings** (JSON, Version history on).
  - `field_edit_rules.edit_rules()` / `view_rules()` give the rules in force: the fixed rules, with each saved field's sheet-column roles replaced by the grid. Roles outside the sheet's columns keep their fixed rules (e.g. Accounts' AT / HOTO / billing flow steps). The rules are cached until the next save.
  - `locked_fields`, `hidden_fields`, the save check (`before_validate`), `after_migrate` and the complaint's "Read Only Depends On" formulas (`apply_read_only_formulas`, rebuilt on every save) all use them, so the forms, the save check and Report Maker follow a change at once.
- **Reason:** User, 2026-12-30: "here add permission settings" (screenshot of OverHead Project > Settings with OH Settings, logged in as Pramod). Chosen: an E / V editor of the field rules.
- **Files or modules affected:**
  - `emp_tracking/field_edit_rules.py` (COLUMNS, GRID_EDITORS, `_effective`, `edit_rules`, `view_rules`, `get_permission_grid`, `save_permission_grid`, `reset_permission_grid`);
  - `emp_tracking/emp_tracking/doctype/field_permission_settings/` (new);
  - `emp_tracking/emp_tracking/page/permission_settings/` (new);
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (sidebar links).
- **Testing (newsite.local):**
  - `py_compile`, `node --check` and the JSON loads passed; `bench migrate` ran.
  - Page with roles FTTH Manager, NOC Manager, Project Head, System Manager; links in the RKBG, NOC Operations, OverHead Project and FTTH Tracker sidebars.
  - In `bench execute`, rolled back afterwards with the rules cache cleared:
    1. no saved grid → rules in force equal the fixed rules (both forms);
    2. Pramod (Project Head) gets only the work order grid (143 fields, 6 columns). Cells match today's rules, e.g. Team (Vendor) V for Area Manager, Fiber ID Snap E for Fiber Team;
    3. saving the grid unchanged → 0 fields with different edit roles;
    4. Area Manager set to – on WO Number and V on HP → WO Number hidden for Amar, HP shown but locked; Accounts User keeps its fixed edit rights;
    5. refused: NOC Manager on the work order grid, Area Manager, Project Head on the complaint grid; NOC Manager gets only the complaint grid;
    6. "Back to sheet" → fixed rules again;
    7. a value other than E / V / blank refused.
  - **The page was not opened in a browser.**
- **Pending items:**
  - A column stands for all its roles: "Project Manager" sets Project Head, FTTH Manager and FTTH User together. "Splicer / Assistant Splicer" sets Splicing Team and Maintenance Agent together.
  - Only the fields that have a rule are in the grid (the sheet's fields and those added since).
  - Field rules only: who may open which records (Area Manager / Fiber Team / splicer limits) is unchanged.
  - Not committed or deployed.

## 2026-12-29: Mobile app work orders: Area Managers get theirs; Team (Vendor), Vendor and Manager in the rows

- **Summary:** `ftth/field_app.get_my_work_orders` (the app's FTTH work order list) also returns the open work orders whose Area Manager (`area_manager`, Field Staff name) is the person, with `my_role` "Area Manager". `work_order_photo` lets that Area Manager add the splicing photos at Splicing, as on the desk. Every row also carries `vendor_team`, `ibd_team`, `ibd_team_no`, `manager` and `manager_no` for the app card.
- **Reason:** User, 2026-12-29: "area manager ke field mein hoga toh aana chahiye area manager ko bhi" (an Area Manager's app showed nothing for FTTH-40597); "show team vendor and manager in splicer app card too".
- **Files or modules affected:** `emp_tracking/ftth/field_app.py`. App: Location-Tracker-Mobile-App `src/components/WorkOrdersSection.tsx` and its locales.
- **Testing:** `py_compile` passed. On newsite (`bench execute`): Akash Pardeshi's Employee (RKBG-MID-00007) got 200 work orders as "Area Manager", e.g. FTTH-01808 with Team (Vendor) Amrut Rathod, Vendor PURPULE NETWORK, Manager Shyam Morale + phone, can_upload 0 at Survey. A splicer still got only his own work order (Splicer 1). **The photo upload as Area Manager was not tried.**
- **Pending items:** The list is capped at 200 (newest first within each phase). Main site needs a deploy (no migrate needed).

## 2026-12-29: Work order Details for the Area Manager: Vendor, Manager and their numbers; Team (Vendor) beside the Area Manager

- **Summary:**
  - Two new read-only fields on the Details tab:
    - **Vendor Number** (`ibd_team_no`), after Vendor: fetched from the OH Vendor's Contact No.
    - **Manager Number** (`manager_no`), after Manager: the Manager's Field Staff Contact No, else the mobile of that Field Staff's Employee (`number_of`, set on every save).
  - Patch `fill_contact_numbers` fills both on saved work orders (one UPDATE per vendor / manager; modified date untouched).
  - The Area Manager now views Vendor (IBD team, from "Hi <vendor> team," in the WO message), Vendor Number, Manager and Manager Number, all read only. Company Engineer + number were already his.
    - `field_edit_rules`: view rules for him.
    - `public/js/ftth_work_order.js`: AM_HIDDEN no longer hides Manager.
    - Fiber Team / Splicing Team still do not see them.
  - **Team (Vendor)** moved from after Team to beside the Area Manager (after Area Manager Number).
- **Reason:** User: "company person name and number, ibd team name and number, manager name and number should be visible in details tab of area manager"; "beside area manager add one team field which will have vendor mapped to that location".
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json`, `ftth_work_order.py` (`number_of`, validate);
  - `emp_tracking/ftth/patches/fill_contact_numbers.py` (new), `emp_tracking/patches.txt`;
  - `emp_tracking/field_edit_rules.py`, `emp_tracking/public/js/ftth_work_order.js`.
- **Testing (newsite.local):**
  - `py_compile`, `node --check` and the JSON check passed (field order complete, no duplicates).
  - `bench migrate` ran, including the patch: Manager Number on 2,294 of 2,968 work orders with a Manager (Shyam Morale has a number on newsite, Amol Jagdale none). Vendor Number on none, because no OH Vendor has a Contact No.
  - In `bench execute`, rolled back afterwards:
    - Employee fallback gave that Employee's mobile;
    - a save with a Vendor that has a number filled Vendor Number;
    - Area Manager: none of the 7 fields hidden; Vendor and Company Engineer locked by the rules, the rest read only on the doctype;
    - Fiber Team user: all 7 hidden.
  - **Not tested in a browser.**
- **Pending items:**
  - Numbers come only from the masters. On the main site no OH Vendor has a Contact No, and the Field Staff Shyam Morale and Amol Jagdale have neither a Contact No nor a linked Employee, so both numbers stay empty there until those are filled.
  - Committed and pushed 2026-12-29; not deployed on the main site yet (needs deploy + migrate for the new fields and the patch).

## 2026-12-29: Work order: Team (Vendor) field, no buildings on the Draw Route map, Fiber Team photos for the Area Manager

- **Summary:**
  - **Team (Vendor)**, a new read-only field on the work order's Details tab after Team. It shows the Fiber Team(s) whose Team Area (Fiber Team master) is the GIS Node's Team Area, comma separated, or nothing when none is mapped.
    - Filled on every save (`set_vendor_team`).
    - Re-filled on saved work orders when a Fiber Team's Team Area or name changes, or the team is deleted (`refresh_vendor_team`, `FiberTeam.on_update` / `after_delete`). This writes only that column: no modified date, stage or notifications.
    - Patch `fill_vendor_team` fills it on existing work orders at migrate.
    - Seen by Area Manager, Project Manager roles and Operations Manager; hidden from Fiber Team / Splicing Team (`field_edit_rules`).
  - **Draw Route map** (work order > KMZ > Draw Route on Map): no Building points.
    - Building is the "Everything else" pin type of KMZ Map Settings; ODF, Encloser / JC, Pole, Tree, Chamber and Code points stay.
    - Up to 12,000 nearby points are read before the filter, so buildings do not crowd out the rest.
    - The KMZ Map page is unchanged.
  - **Area Manager sees the Fiber Team's photos**: Fiber ID Snap, Reading A / B End Snap and Route Video Taken, view only (Route Video was already his).
    - The photos & Route Video section now also shows for him at Fiber Team Assignment once the chosen team has uploaded something there (before: only from Fiber Work).
  - **Fix to the Details tab change of the same day**: the Area Manager view in `public/js/ftth_work_order.js` (AM_HIDDEN, from 2026-12-02) still hid WO Number, WO ID, Status, Stage, Link ID, Team, Area Manager … on screen, so they stayed hidden. AM_HIDDEN now hides only WO Received Date, Received Via, Manager, Area Manager (Login), the paste section, Distance & RFS and Billing. The Fiber Team view keeps the old list (`FIBER_DETAILS_HIDDEN`), so it is unchanged.
- **Reason:** User: "add one more field named team in wo where vendor mapped to that area vendor name should come, no need of building to be shown on kmz map, fiber team snap and video should be seen by AM". Chosen: the Fiber Team's Team Area; the work order's map only.
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (new field `vendor_team`), `ftth_work_order.py` (`set_vendor_team`, `vendor_team_of`, `refresh_vendor_team`, `nearby_kmz_points`, `kmz_pin_types` catch_all), `ftth_work_order.js` (`show_stage_tabs`);
  - `emp_tracking/ftth/doctype/fiber_team/fiber_team.py`;
  - `emp_tracking/ftth/patches/fill_vendor_team.py` (new), `emp_tracking/patches.txt`;
  - `emp_tracking/field_edit_rules.py`; `emp_tracking/public/js/ftth_work_order.js`.
- **Testing (newsite.local):**
  - `py_compile`, `node --check` and the JSON load passed.
  - `bench migrate` ran, including the patch: 258 work orders filled (Amrut Rathod is mapped to Area 1 on newsite).
  - In `bench execute`, rolled back afterwards:
    - mapping Amrut Rathod to Area 2 filled all 737 work orders of that area; unmapping emptied them;
    - `set_vendor_team` on a work order gave the same value;
    - Draw Route points for FTTH-00546: Encloser / JC 24, ODF 4, Code point 12, Tree 5, Pole 5, no Building;
    - Area Manager user: none of the Fiber Team photos / Route Video Taken / Team (Vendor) hidden; the photos locked, Route Video Taken and Team (Vendor) read only on the doctype;
    - Fiber Team user: Team (Vendor) hidden.
  - **Not tested in a browser** (the Details tab on screen, the early photos section, the Draw Route map).
- **Pending items:**
  - On the main site the two Fiber Teams (Amrut Rathod, Prakesh Rathod) have no Team Area, so Team (Vendor) stays empty there until Area 1–6 is set on them.
  - Committed and pushed 2026-12-29; not deployed on the main site yet (needs deploy + migrate for the new field and the patch).

## 2026-12-29: Work order Details tab visible to the Area Manager (key fields, view only)

- **Summary:** The Area Manager may now view the work order's Details tab key fields: WO Number, WO ID, Airtel Unique ID, Status, Stage, WO Date, Segment, Building Type, RKBG Link ID, Link Register, City, Area, Team, Section Name, Company Engineer (+ number), Area Manager (+ number). All are read only for him. WO Message, Vendor, HP, Connect From, Cores Required, WO Received Date, Received Via and GIS stay hidden.
- **Reason:** User: the Area Manager does not see the Details tab. The OH Project sheet's Area Manager column is blank for every Details field, so since 2026-12-28 they were all hidden and Frappe dropped the empty tab. User's choice: "Key fields, view only".
- **Files or modules affected:** `emp_tracking/field_edit_rules.py` (`WORK_ORDER_VIEW`: new Area Manager group).
- **Testing:** On newsite.local (`bench execute`), for an Area Manager user (roles Area Manager + Employee): none of the 18 key fields hidden; 10 are locked by the rules, and the other 8 (WO ID, Status, Stage, WO Date, Segment, Building Type, Area, Team) are read only on the doctype itself; WO Message, Vendor and the other six still hidden; Project Head unchanged. `py_compile` passed. **Not tested in a browser.**
- **Pending items:** Committed and pushed 2026-12-29; not deployed on the main site yet (needs deploy; no migrate needed for this change, but harmless).

## 2026-12-30: app_web_login.open_page: in-app Frappe page signed in by the server in one step

- **Summary:** New `open_page(key, to)`: GET, guest allowed, rate limit 30 per hour per IP. It is the in-app page's first address.
  - If the page already has a session, it redirects to `to`.
  - Else it uses the one-time key once (`login_as`) and redirects to `to`.
  - Else (key used up, expired or missing) it redirects to `/login?redirect-to=<to>`, not a 403.
  - `to` must be a /app/ or /desk/ path of this site; anything else goes to /desk.
- **Reason:** User, 2026-12-30: screenshot of "The link you trying to login is invalid or expired" (403) on the phone. The phone's latest key was still unused on the server, so the app-side flow (spot the login page, then navigate to `login_via_key`) had gone out of step.
- **Files or modules affected:** `emp_tracking/app_web_login.py`.
- **Testing:** Over HTTP on newsite:
  - fresh page + key → 302 to `/app/complaint-information/CMP-2612-41731`, signed in as Amar, page 200;
  - same page with same key again → 302 to the complaint;
  - other page with the used key → login;
  - guest, no key → login;
  - `https://example.com/x` and `/app//example.com` → /desk.
- **Pending items:** Not on the main site until deployed.

## 2026-12-30: Area Manager's app Complaints tab; Area Manager Master Data = complaint-related only

- **Summary:**
  - **New `app_manager_complaints.py`:**
    - `my_complaints(status)`: the signed-in Area Manager's complaints. "open", or "done" = Fiber Restored or later in the last 30 days. Their own = Area Manager (Login) is them, or the 2nd Team Area is theirs. Read with `frappe.get_list` as that user, with people's names filled in, plus `show` for the app's tab.
    - `complaint_history(complaint)`: the same History as the field team's, after `doc.check_permission("read")`.
    - Both refuse Guest, API-key / token requests and the app's shared user (role Mobile App API).
  - **`complaint_information.py`:** the History data moved into `complaint_history_data(doc, api_user)`. `field_job_history` calls it, so there is no change for the field team.
  - **`master_access.py`:** a limited Area Manager no longer also gets the whole of their team areas in the Master Data lists. They see only the rows related to their complaints (and their own work orders and own records), like everyone else. Drop-downs stay open.
- **Reason:** User, 2026-12-30: "make area manager screen also like [the field team's]: agar uske complaint hogi toh usko bhi dikhegi and master data ka bhi vo complaint related data dikhega".
- **Files or modules affected:** `emp_tracking/app_manager_complaints.py` (new), `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py`, `emp_tracking/master_access.py`.
- **Testing (newsite.local, HTTP, each user's own login, read-only):**
  - `areamanager@demo.local`: open 4, done 1, History of CMP-2612-41533 works.
  - Amar: open 2, History of CMP-2612-41731 (1 earlier complaint).
  - Another manager's complaint CMP-2609-00005 → 403. Shared API key → 403. Guest → 403.
  - Field team `field_job_history` unchanged (4 steps, 1 earlier complaint; wrong employee → 403).
  - Master Data counts, desk `frappe.client.get_count`:

    | | Team Area | Area | GIS Node | Site | Network Link | Maint. Team | Vendor | RFO Type | Field Staff |
    |---|---|---|---|---|---|---|---|---|---|
    | areamanager | 4 | 3 (was 39) | 6 (was 208) | 30 (was 3,607) | 4 (was 3,122) | 2 | 1 | 0 | 4 |
    | Amar | 1 | 1 (was 13) | 49 (was 57) | 1,122 (was 1,141) | 2 (was 976) | 1 | 1 | 0 | 15 |

  - Amar's GIS Nodes and Sites come from the 345 FTTH work orders he can read, not from complaints.
- **Pending items:**
  - Whether work-order-linked Master Data should also be dropped for Area Managers (asked the user).
  - Not on the main site until deployed.

## 2026-12-29: History sheet: "restored by" on earlier complaints

- **Summary:** `complaint_information.field_job_history` gives each earlier complaint a new `restored_by`: the full name of the person who moved it to Fiber Restored (from the Version log). When that was Administrator / Guest / the app's API user, or there is no such step (imported complaints), it uses `closed_by` ("Closed By (NOC Executive)"). `closed_by` is now also read for the earlier complaints. No new field or doctype.
- **Reason:** User, 2026-12-29: "in history show previous complaint in it, rfo, photos and restored by" (the mobile app's History sheet).
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py` (`field_job_history`, change history in the file header).
- **Testing:**
  - On newsite.local, in-process, rolled back: an imported closed complaint placed on CMP-2612-41731's LINKID showed `restored_by` "Nitesh" (its `closed_by`), `restored_on`, and RFO "Own Fiber Issue". An earlier complaint not yet restored showed none.
  - Over HTTP with the app's API key: every earlier complaint carries `restored_by`.
  - The Version-log path (a real person moving a complaint to Fiber Restored) was not exercised. Only one such Version exists on newsite.
- **Pending items:** Not on the main site until deployed.

## 2026-12-29: Tracking watchdog, "Location tracking stopped" push

- **Summary:** New scheduled job `emp_tracking.tracking_watchdog.check_tracking` runs every 10 minutes (hooks `scheduler_events` cron). It finds tracked field staff (Employee Type Field Employee / Field / Field Staff, or a rider / splicer / maintenance designation, the same rule as `app_attendance`) who are punched in today and have not checked out, but whose newest Location Ping is more than 20 minutes old (or who have none since punching in). Each gets a phone push, "Location tracking stopped", with data `type: tracking_stopped`. The app opens Home and restarts tracking. Limits: at most once every 60 minutes, 4 per day, and only within 12 hours of punch in. The sent-log is kept with `frappe.db.set_global`. No new doctype or field.
- **Reason:** User, 2026-12-29: "yes do punch-in check and server watchdog". Phones (battery saving, OEM task killers) stop the app's background location, and the field hours are then lost without anyone noticing.
- **Files or modules affected:** `emp_tracking/tracking_watchdog.py` (new), `emp_tracking/hooks.py` (cron `*/10 * * * *`). Uses `app_push.send_push` (enqueued).
- **Testing:** In-process on newsite.local, rolled back, with the push enqueue mocked: a silent field employee got one alert with the right text; a field employee who pinged 2 minutes earlier got none; an office employee (HR-EMP-00001) got none; a second run straight after sent nothing. The Scheduled Job Type is synced on newsite (cron */10, not stopped). **A real push to a phone was not seen.**
- **Pending items:** Not on the main site (Frappe Cloud) until this app is deployed there. The thresholds are constants in the file, not settings.

## 2026-12-28: Report Maker for NOC and OH; "Set Reminder" on complaints and work orders

- **Summary:**
  - **Report Maker** (new page `report-maker`, in NOC > NOC Reports and OverHead Project > FTTH), modelled on the Underground site's Report Maker.
    - What you can do:
      - pick a list (complaints, edit requests, links, teams, vendors, RFO types, work orders, FTTH links, node sites, fiber teams, OH vendors, field staff, team areas, areas, GIS nodes, sites) or a ready NOC / OH report;
      - choose columns, filters, sort, group by (count + totals), pivot, total row and a chart (bar, horizontal, stacked, line, pie, donut);
      - preview 200 rows, and download Excel / PDF / Word / CSV;
      - save a report (own, or shared with everyone).
    - Who sees what:
      - each user sees only the sources they may read, and every row goes through their own permissions (an Area Manager's own complaints, the Master Data limit, a Fiber Team's own work orders);
      - fields their roles may not see on the form (the user's sheet) are not offered;
      - download needs Export permission on the source.
    - Page roles: System Manager, NOC Manager, Project Head, FTTH Manager / User, Operations Manager, Area Manager, Fiber Team, Accounts, Management. NOC executives (NOC Head only) are left out, as for the other NOC reports.
    - The chart and PDF helpers (`report_chart.py`, `pdf_table.py`) are copied unchanged from the Underground app.
  - **Set Reminder** on the complaint and work order forms:
    - choose when (in 1 hour, in 3 hours, tomorrow 10 AM, next Monday 10 AM, or a picked time), whom (yourself or any desk user) and a note;
    - when it is due, that person gets a bell on the record and a phone push (job every 5 minutes);
    - the form lists pending reminders with Cancel;
    - new doctype Record Reminder (REM-00001 …).
- **Reason:** User: "make a report generator like ug-report-maker for both NOC and OH project" (chosen: one page, data by role); "and also like this for creating a reminder" (chosen: a reminder on a record).
- **Files or modules affected:**
  - Report Maker:
    - `emp_tracking/report_maker.py`, `emp_tracking/report_chart.py`, `emp_tracking/pdf_table.py` (new);
    - `emp_tracking/emp_tracking/page/report_maker/` (new);
    - `emp_tracking/emp_tracking/doctype/report_maker_template/` (new);
    - `emp_tracking/area_manager_access.py` (`LIST_METHODS`);
    - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (sidebar links).
  - Reminders:
    - `emp_tracking/record_reminder.py`, `emp_tracking/public/js/record_reminder.js`, `emp_tracking/emp_tracking/doctype/record_reminder/` (new);
    - `emp_tracking/hooks.py` (`app_include_js`, `EV_ASSET_VERSION` 20261228b, `scheduler_events`).
- **Testing (newsite.local, migrated):**
  - `py_compile` and `node --check` passed.
  - Report Maker:
    - sources per role: Administrator 17 lists / 12 reports; Area Manager 15 / 11; Project Head 13 / 2; Fiber Team 13 / 1;
    - Fiber Team refused complaints;
    - Amar: 2 own complaints, grouped by Status with total and pie chart; GIS Nodes 58 of 610 (Master Data limit);
    - Project Head: work orders grouped by stage; pivot (operator × status) with stacked chart;
    - ready report "NOC SLA TAT Summary" ran;
    - Excel, CSV, PDF and Word files made;
    - template saved and listed;
    - Paste Message (hidden for Area Managers) not offered to Amar.
  - Reminders:
    - set for self and for another user;
    - refused for a complaint the user cannot open, a past time, and another doctype;
    - cancel worked;
    - when due, the bell was created and the reminder marked Sent;
    - the job is registered (cron `*/5`). Rolled back afterwards.
  - Not tested:
    - the page, the reminder button and their dialogs in a browser;
    - a real phone push (no app token on newsite);
    - an HTTP login as Amar (his newsite password is no longer the demo one; not reset).
- **Pending items:** Committed and pushed 2026-12-29; not deployed on the main site yet (needs deploy + migrate).

## 2026-12-28: Complaint: add a building that is not in the Site master

- **Summary:**
  - Under Society / Building on the complaint form, a link "Building not in the list? Add it" opens a dialog: building name, and Node (defaults to the complaint's node).
  - The building is added to the Site master on that node and filled in on the complaint.
  - A building of the same name on the same node is reused, not duplicated.
  - A Master Data Reminder is left so its other details (ETIPL code, B Location …) are filled and checked later.
  - NOC executives have read-only Master Data, so the server adds it with `ignore_permissions`. Anyone who may create complaints may use it, as with new localities (`area.create_locality`).
- **Reason:** User: a complaint's building is not in our data, what can we do? Chosen: add it from the form. Before, an Airtel FTTH complaint could not be saved, because Society / Building is mandatory and executives cannot create Sites.
- **Files or modules affected:** `emp_tracking/doctype/site/site.py` (`create_from_complaint`), `emp_tracking/doctype/complaint_information/complaint_information.js` (`setup_new_building`, `ask_new_building`)
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed.
  - As a NOC executive (who cannot create a Site directly):
    - the building was added (SITE-41732) with an open reminder;
    - the same name in other case / spacing returned the same Site;
    - an empty name, no node or an unknown node were refused;
    - Guest was refused.
  - Rolled back afterwards.
  - Not tested: the link and dialog in a browser.
- **Pending items:** Not committed or deployed.

## 2026-12-28: In-app Frappe page signed in with the app's own login (one-time key)

- **Summary:** New `emp_tracking/app_web_login.py` with `get_web_login_key` (whitelisted, POST). For the user signed in with their own session it creates a one-time key (1 minute, single use) through Frappe's own "login with email link" helper; the app loads `frappe.www.login.login_via_key?key=…` in its WebView, which signs the page in as the same user. Refused for Guest, for any request with an Authorization header (API key / token) and for users with the role Mobile App API (the app's shared login).
- **Reason:** User, 2026-12-28: tapping a complaint in the Area Manager's Areas tab showed Frappe's login screen although the manager is signed in to the app. On Android (Expo Go) the WebView does not get the app's session cookie.
- **Files or modules affected:** `emp_tracking/app_web_login.py` (new). Mobile app: `ComplaintWebScreen.tsx`, `services/managerAuth.ts`.
- **Testing (newsite, over HTTP):** manager session (areamanager@demo.local) → key (56 chars); key in a separate cookie jar → 302 to /desk, then signed in as areamanager@demo.local; same key again → 403; with the app's API key → PermissionError; as Guest → PermissionError; GET instead of POST → PermissionError. **Not tried on a phone.**
- **Pending items:** Uses Frappe's internal `_generate_temporary_login_link` (checked on Frappe 16); re-check after a Frappe update. Frappe's `login_via_key` rate limit (5 per hour per IP by default, System Settings) applies; the app asks for a key only when the page lands on the login screen. Not deployed to the main site.

## 2026-12-28: FTTH project masters limited to each user's own work orders / complaints; splicers see only their complaints

- **Summary:**
  - The 2026-12-22 Master Data rule now also covers Field Staff, Fiber Team, FTTH Link, KMZ Point / Route / Polygon, Node Site and OH Vendor. Everyone except NOC Head, NOC Manager, Project Head and System Manager sees only the rows linked to the complaints or work orders they can see.
  - What counts as their own, besides those links:
    - Field Staff: their own record;
    - Fiber Team: the team they log in as;
    - RKBG Team: a team they are a member of.
  - Area Managers' work orders now count too: since 2026-12-24 `ftth_access` limits them to their own, so the old "skip work orders for Area Managers" step was dropped. They keep their whole team areas as before.
  - As before, only lists, reports, exports and opening a record are limited. Drop-downs and fetches on forms stay open, and the mobile app's API user is exempt.
  - Splicers (Maintenance Agent with no wider role) see and open only the complaints they are on (Splicer, Assistant Splicer or the 2nd ones); their Master Data follows. The mobile app is not affected.
- **Reason:** User: "in Area Manager login and Fiber Team and all, leaving NOC Head and Project Head, only show required data from master related to their project or complaint". For splicers the user chose "only their complaints".
- **Files or modules affected:** `emp_tracking/master_access.py` (`WO_FIELDS`, `_own_rows`, `related_sql`, `MASTERS`), `emp_tracking/area_manager_access.py` (`is_field_limited`, `complaint_conditions`, `complaint_permission`), `emp_tracking/hooks.py` (`_AM_MASTERS`)
- **Testing (newsite.local):**
  - `py_compile` passed.
  - List counts as real logins:
    - Area Manager (Amar): Field Staff 15/203, FTTH Link 302/16,995, KMZ Point 270/27,901, GIS Node 58/610, OH Vendor 15/209, Teams 1/7;
    - Fiber Team login: Field Staff 6, FTTH Link 16, GIS Node 3, OH Vendor 7;
    - Splicer: Field Staff 7, FTTH masters 0;
    - Project Head and NOC Head: everything.
  - The link search as the splicer still listed all 203 Field Staff.
  - Splicer limit, as rameshwar.kyadarkunte.iptech:
    - the complaint list showed 1,137 of 28,671, the same as the number of complaints he is on;
    - he can open his own complaint but not another's;
    - masters: GIS Node 0, Field Staff 7, Teams 6 (he worked complaints of 6 teams over time).
  - Unchanged: the Area Manager, the NOC executive (15, Resolved / Closed hidden as before) and the mobile app's API user.
  - Not tested: the desk lists in a browser.
- **Pending items:**
  - Not limited: FTTH Master Data, Fiber Pulling Team, KMZ Upload, Staff Monthly Performance, Team Monthly Cable.
  - Not deployed.

## 2026-12-28: Complaint: notification at every stage; History tab shows who worked and earlier complaints

- **Summary:**
  - Every stage change of a complaint now notifies the people concerned with it:
    - the NOC user who logged it, its Area Manager (login) and its field team (Splicer, Assistant Splicer, 2nd ones);
    - each gets a desk bell, plus a phone push when they have the app;
    - the person who made the change is not told;
    - a comment records who was told.
  - Stages covered: NOC Verification, Accepted, Rejected, In Progress, Fiber Restored, Awaiting Operator Confirmation, Resolved, Closed. "Assigned to Area Manager" and "Assigned to Maintenance Team" keep their own, more detailed alerts.
  - History tab:
    - **Who worked on it**: registered by, Area Manager, team or vendor, and splicers by name.
    - **Earlier complaints**: complaints registered before this one on the same LINKID (else the same Society / Building, else the same node), with stage, INC, team, Area Manager, people, RFO, closing time and remarks; at most 20, each opens its complaint.
    - When there are earlier complaints, an orange headline on the form gives their count.
- **Reason:** User: "notification after every stage to that particular concerned people"; "in complaint show complaint history … who worked on it, and if that complaint came before, its information".
- **Files or modules affected:** `emp_tracking/complaint_push.py` (`notify_stage_change`, `stage_people`, `send_stage_alert`), `emp_tracking/doctype/complaint_edit_request/complaint_edit_request.py` (`get_complaint_background`), `emp_tracking/doctype/complaint_information/complaint_information.js` (`render_history`, `background_html`)
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed.
  - Stage alert, with push and bell stubbed, on CMP-2612-41533:
    - the bell went to the NOC user, Splicer and Assistant Splicer, not to the Area Manager who made the change;
    - a stage change is queued, while an unchanged stage and the two own-alert stages are not;
    - a job whose stage has moved on sends nothing;
    - the comment was written. Rolled back afterwards.
  - Background:
    - CMP-2609-00005 found its 1 earlier complaint on LINKID BLK-PUN-00001;
    - CMP-2612-41533 listed who worked on it (names shown);
    - an Area Manager is refused for a complaint that is not theirs.
  - Not tested: a real phone push, and the History tab and headline in a browser.
- **Pending items:** Not yet deployed to the main site.

## 2026-12-28: Complaint form: team follows the Area Manager; one person per people field; names shown

- **Summary:**
  - Picking an Area Manager on a complaint selects their team (Amar Belapurkar → Area 6 → TEAM 6). New whitelisted `area.team_of_manager(staff)`. A vendor complaint keeps its vendor.
  - Splicer, Assistant Splicer, 2nd Splicer, 2nd Assistant Splicer: a person picked in one field is no longer offered in the other three.
  - Team members show by name in those fields, not by code. Before, a limited user (e.g. an Area Manager) saw `RKBG-MID-00088`, because Frappe's name lookup needs read access to that Employee. The names now come from the team's member rows.
  - Changing the team takes off people who are not in the new team.
- **Reason:** User requests on the main site: "show name", "Amar is area manager of team 6 then automatically team 6 should be selected", "Akash already selected, don't show his name again in 2nd Splicer".
- **Files or modules affected:** `emp_tracking/doctype/area/area.py`, `emp_tracking/doctype/complaint_information/complaint_information.js`
- **Testing (newsite.local):**
  - `node --check` on the form script passed.
  - `team_of_manager` on the bench console returned TEAM 1–6 for the six managers, and None for an unknown or empty name.
  - Not tested: the form in a browser (team auto-fill, the filtered lists, names shown).
- **Pending items:** Not yet deployed to the main site.

## 2026-12-28: Fields with no E or V in the sheet are hidden for that role

- **Summary:**
  - In the user's sheet `NOC_and_OH_Fields (1).xlsx`, a blank cell now means the field is **hidden** from that role on the complaint and work order forms (it was view only). E = edit, V = view.
  - Built from the sheet's e / v marks with the 2026-12-26 column-to-role mapping (`COMPLAINT_VIEW`, `WORK_ORDER_VIEW`).
  - A field a role may edit, including the flow steps kept on 2026-12-26 (Area Manager's Team / Splicer / Rider, Fiber Team's readings and photos, splicing photos, Accounts' billing), always stays visible to it.
  - Who is limited:
    - users with a role the sheet has a column for; with several roles, a field shows if any of them may see it;
    - not System Manager or Administrator;
    - not roles outside the sheet (e.g. Accounts on work orders).
  - The server sends the list in `__onload.hidden_fields`, and `field_edit_rules.js` hides those fields. The values still travel with the record: this hides fields on the form, it is not access security.
- **Reason:** User: "where there is no e or v that field dont show for that particular role".
- **Files or modules affected:** `emp_tracking/field_edit_rules.py` (`COMPLAINT_VIEW`, `WORK_ORDER_VIEW`, `SHEET_ROLES`, `hidden_fields`, `onload`), `emp_tracking/public/js/field_edit_rules.js`, `emp_tracking/hooks.py` (`EV_ASSET_VERSION` 20261228a)
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed. All 72 complaint and 139 work order field names in the sheet exist on the forms.
  - Hidden counts on the complaint form:
    - NOC Head (executive) 11;
    - NOC Manager 5;
    - Area Manager 22;
    - Operations Manager 19;
    - Splicer 32.
  - Hidden counts on the work order form:
    - Area Manager 111;
    - Project Head 27;
    - Fiber Team 120;
    - Splicer 124.
  - Administrator: 0.
  - Headless browser as `amar.belapurkar.iptech` (Area Manager) on CMP-2611-34943:
    - Paste Message, Complaint Details and Registered By were hidden;
    - Area Manager, Team, Splicer and Link Status were shown.
  - Not tested: the other roles in a browser, and the main site.
- **Pending items:**
  - Not committed.
  - Hidden for every role because the sheet's row is blank everywhere: complaint Operator (`operatorcustomer`), Link As Reported, Closure Remarks, Field Photo, Delay Remarks; work order GIS, Manager (Login), Customer Person Name, AT Status, AT Paper Status, Is Billed.
  - The Area Manager no longer sees the work order's WO Number, Stage, Status or Area on the form (blank in the sheet).

## 2026-12-28: Everyone assigned a task gets a bell

- **Summary:**
  - **Complaints:** the field team put on a complaint (Splicer, Assistant Splicer, 2nd Splicer, 2nd Assistant Splicer) now also gets a desk bell, "Complaint … assigned to you", on their own login (their Employee's User ID). Before, they only got the phone push, so anyone without the app was not told. The complaint's comment lists who got the bell.
  - **Work orders:** at "Splicing by Splicing Team" the bell goes to the splicers / riders put on the work order (Field Staff > Employee > User ID, `login_of`). Before, it went to every Splicing Team user. Everyone with the role is told only when none of the people has a login.
  - The other stages already go to the person or team assigned:
    - Area Manager: the node's manager login;
    - Fiber Team: the team's login;
    - Project Head and Accounts: their roles;
    - complaint "Assigned to Area Manager": the manager picked (2026-12-26).
  - The splicing field list is shared by the bell and the WhatsApp (`SPLICING_PEOPLE`).
- **Reason:** User: "not only area manager but anyone who has assigned a task should be notified". Also, on the main site CMP-2612-40587 told nobody: its comment read "Area Manager not reachable (no phone app or login): Amar Belapurkar (Area 6)".
- **Files or modules affected:** `emp_tracking/complaint_push.py` (`send_assignment_push`), `emp_tracking/ftth_stages.py` (`stage_users`, `SPLICING_PEOPLE`)
- **Testing (newsite.local):**
  - `py_compile` passed.
  - Complaint, rolled back, with the push and bell stubbed: assigning RKBG-MID-00129 (Splicer) and HR-EMP-00031 (Assistant Splicer) gave a bell to `alok.pandagale.iptech` and `pratap.kachave.iptech`. The comment read "bell sent to … ; no phone app registered for …".
  - Work order FTTH-41528 at Splicing: the bell goes to its two splicers' logins only. With Alok Dilip Pandagale as splicer, it goes to `alok.pandagale.iptech` only.
  - Not tested: real bells and pushes, and the main site.
- **Main site data (2026-12-28, Administrator API key, user-approved "link all six area managers"):**
  - Field Staff "Amar Belapurkar" was linked to Employee HR-EMP-00024, and "Sanket Khandare" to RKBG-MID-00015 ("Sanket Sunil Kandhare", O&M Area Manager). Akash, Rahul, Sachin and Vilas were already linked.
  - CMP-2612-40587 was re-saved, and its Area Manager (Login) became Amar's login.
  - The missed bell "Complaint CMP-2612-40587 needs a team" was created for him.
- **Pending items:**
  - Not committed.
  - On the main site the Area Managers of Areas 1-5 (Akash, Rahul, Sanket, Sachin, Vilas) have **no login**: they cannot see complaints or get bells until logins are made (Employee list > Create Users).
  - The field staff on the main site also need logins to get bells.

## 2026-12-26: Complaint goes to the Area Manager picked, without choosing a login

- **Summary:**
  - On a complaint, NOC only picks the **Area Manager** (Field Staff). "Area Manager (Login)" is filled from that person:
    - on the form as soon as the person is picked;
    - again on every save, through `login_of_manager`. That uses the login of a Team Area the person manages, else their Employee's User ID, else the one User with the same full name.
  - When the person changes, the login changes with them. A person with no login leaves it empty, rather than keeping the previous manager's.
  - The field's old fetch from the locality (`area.area_manager`) is removed.
  - **"Send to Area Manager"** notifies the person picked on the complaint (bell on their login + app push). Before, it notified the team area's usual manager, and nobody when the complaint had no team area. The 2nd Team Area's manager is still told.
- **Reason:** User: "no need to select login when selected area manager and clicked send to area manager it should go to area manager" (Amar saw no notification on the main site).
- **Files or modules affected:** `complaint_information.py` (`set_login_from_manager`), `complaint_information.js` (`area_manager_staff`), `complaint_information.json` (`area_manager`: no fetch_from, new description), `emp_tracking/doctype/area/area.py` (`login_of_manager`, `manager_login`), `emp_tracking/complaint_push.py` (`notify_area_managers`, `send_area_manager_alert`)
- **Testing (newsite.local):**
  - `py_compile`, `node --check` and migrate passed.
  - `login_of_manager`: Amar Belapurkar gives `amar.belapurkar.iptech`, Akash Pardeshi gives `areamanager@demo.local` (his Team Area's login), Sanket Khandare gives none.
  - On CMP-2611-34942 (team area Area 1, manager Akash), rolled back:
    - picking Amar and saving set the login to `amar.belapurkar.iptech`;
    - at "Assigned to Area Manager" the bell went to Amar only. The comment said "Area Manager notified: Amar Belapurkar (Area 1)". There was no push: Amar has no app token on newsite.
    - The complaint is in Amar's list.
  - The push and the bell were stubbed in the test; nothing real was sent.
  - Not tested: the form in a browser, the real workflow button, and the main site.
- **Pending items:** Not committed. The main site needs a deploy + migrate.

## 2026-12-26: Area Managers: NOC tile, assigned complaints and notifications

- **Summary:**
  - **NOC Operations tile:** now shown to Area Manager and Operations Manager too (`NOC_TILE_ROLES`). On the main site an Area Manager saw only OverHead Project and Frappe HR.
  - **Assigned complaints and notifications:** a complaint's Area Manager login comes from its Team Area.
    - Before: only the Team Area's "Area Manager (Login)" field, or a User whose full name exactly matched the Field Staff name. The logins made by Create User are linked through Field Staff > Employee > User ID, and the full names differ ("Amar Belapurkar" vs "Amar Rajendra Belapurkar"). So complaints got no Area Manager: the manager could not see them and got no bell or push.
    - Now `area_managers()` follows the Employee link (`staff_login`) before the full-name match. This covers new assignments, the "Assigned to Area Manager" bell / push and the complaint form.
    - `team_areas_of()` counts a Team Area as the user's own by the same link. This covers the 2nd-area alerts and the Master Data lists.
  - **Patch `complaint_area_manager_login`:** open complaints (not Resolved / Closed) with no Area Manager login get their team area's manager. A manager picked by hand is never replaced, and no notification is sent for these.
- **Reason:** User (main site): an Area Manager could not see NOC, assigned complaints or notifications.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`NOC_TILE_ROLES`), `emp_tracking/emp_tracking/doctype/area/area.py`, `emp_tracking/area_manager_access.py`, `emp_tracking/patches/complaint_area_manager_login.py` (new), `emp_tracking/patches.txt`
- **Testing (newsite.local):**
  - `py_compile` passed and migrate ran without errors.
  - Tile: the NOC Operations tile now has Area Manager and Operations Manager. From the boot data, areamanager@demo.local, amar.belapurkar.iptech and opsmanager@demo.local get "NOC Operations".
  - `area_managers`: Area 2 gives `rahul.dilliwala.iptech`, Area 6 gives `amar.belapurkar.iptech`, Area 1 still gives its own login `areamanager@demo.local`. Area 3 (Sanket Khandare) gives none: his Field Staff has no Employee.
  - `team_areas_of(amar)` is `["Area 6"]`.
  - The patch filled 6 of 9 open complaints without a manager.
  - As Amar, the complaint list shows his Area 6 complaint CMP-2611-34943.
  - Not tested: a real bell / push (none sent), the pages in a browser, and the main site.
- **Pending items:**
  - Not committed.
  - Sanket Khandare (Area 3) has no Employee on his Field Staff, so Area 3 complaints still get no login. Link his Field Staff to his Employee, or set the Team Area's Area Manager (Login).
  - Check the same on the main site's Team Areas after deploy.

## 2026-12-26: Username editable on the Employee form

- **Summary:**
  - System Manager, HR Manager and HR User can type over "Username" on the Employee form. Saving renames the linked User's login; the password stays the same.
  - For everyone else the field stays read-only (`read_only_depends_on`), and the server refuses a change too.
  - Checks before renaming:
    - only letters, digits, `.`, `-` and `_`;
    - not a username another User already has. Frappe itself would silently blank a taken username, so it is checked first.
  - A field left as it was, or emptied, shows the linked User's username, also after another User ID is linked. With no User ID the field is cleared.
  - The field is no longer fetched automatically (`fetch_from` removed); the code keeps it in step.
- **Reason:** User: "make it editable on employee form" (Amar Belapurkar's login on the main site is still `IPT-0030`).
- **Files or modules affected:** `emp_tracking/employee_login.py` (`employee_validate`), `emp_tracking/hooks.py` (Employee `validate`), `emp_tracking/fixtures/custom_field.json`
- **Testing (newsite.local):**
  - `py_compile` and the JSON parse passed. Migrate applied the field change: read_only 0, no fetch_from, role formula set.
  - On RKBG-MID-00030, each case rolled back:
    - renaming to `amar.b.iptech` changed the User's username;
    - `shital.kadam.iptech` was refused as already used;
    - `amar b!` was refused;
    - a save with the field untouched, and one with it emptied, kept `amar.belapurkar.iptech`;
    - a rename attempted as splicer@demo.local was refused (PermissionError).
  - Afterwards the User was still `amar.belapurkar.iptech`.
  - Not tested: signing in with a renamed username, the form in a browser, and the main site.
- **Pending items:** Not committed. The main site needs a deploy + migrate.

## 2026-12-26: "Username" shown on the Employee form

- **Summary:**
  - New read-only field "Username" (`custom_username`) on Employee, under Employee Full Name. It shows only when the employee has a User ID.
  - It is fetched from the linked User (`user_id.username`) on save, and set directly when a login is made with Create User / Create Users.
  - Each migrate copies the linked User's username to every employee where it differs. Most logins were linked without a save, so the fetch alone would have left them empty.
- **Reason:** User (Employee form screenshot): "here show username also".
- **Files or modules affected:** `emp_tracking/fixtures/custom_field.json`, `emp_tracking/employee_login.py` (`after_migrate`, `_make_login`), `emp_tracking/hooks.py` (`after_migrate`)
- **Testing (newsite.local):**
  - `py_compile` and the JSON parse passed. `bench migrate` added the field after `employee_name`, read-only, fetched from `user_id.username`.
  - The username is filled for 125 of the 126 employees with a login, e.g. Shital Kadam: `shital.kadam.iptech`, RKBG-MID-00080: `RKBG-MID-00080`.
  - The one left empty is HR-EMP-00006 Sunil Kale, linked to `pune.team@example.com`, a user with no username.
  - Not tested: the form in a browser, and the main site.
- **Pending items:** Not committed. The main site gets it with the next deploy + migrate.

## 2026-12-26: Employee logins as first.last.iptech

- **Summary:**
  - New logins are now made from the Employee Name as `first.last.iptech`, both on the Employee form's Create User and in the Employee list's bulk create. The bulk action is renamed "Create Users".
  - How the name is turned into a login:
    - notes in brackets are dropped, e.g. "Arjun Govind Rathod (Middle name different in PAN & Aadhar)" gives `arjun.rathod.iptech`;
    - a middle name is left out;
    - a one-word name gives `shreya.iptech`;
    - only lower-case letters and digits are kept.
  - A taken login gets a number: `jyoti.dalvi2.iptech`.
  - In bulk, the ending ("iptech") can be changed, and Employee Code / Employee ID are still offered. On the form, the login can still be typed over, for example with the code.
  - When Frappe's limit on new users per hour stops a run (60 by default, site config `throttle_user_limit`), those employees are listed as skipped with that reason instead of "Throttled".
- **Reason:** User: "lets try to create username na for all employee like name.lastname.iptech".
- **Files or modules affected:** `emp_tracking/employee_login.py` (`name_login`), `emp_tracking/public/js/employee.js`, `emp_tracking/public/js/employee_list.js`
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed.
  - `name_login` gave the expected logins for the bracketed, one-word and apostrophe names.
  - Bulk over all 116 active employees without a login, as Administrator, rolled back:
    - 61 logins were made, e.g. `shital.kadam.iptech`, plus `jyoti.dalvi2.iptech` for the second Jyoti Dalvi.
    - The other 55 were stopped by Frappe's 60-users-an-hour limit.
    - Each User row had the username as login and the placeholder e-mail.
  - The friendlier "limit" reason was compile-checked only, not run.
  - Not tested: the pop-ups in a browser, and the main site.
- **Pending items:**
  - Not committed.
  - No logins were actually created on newsite (the test was rolled back).
  - Creating logins for everyone means two runs an hour apart, or raising `throttle_user_limit` in site config.

## 2026-12-26: Patch noc_manager_role restored (was an empty file)

- **Summary:**
  - `patches/noc_manager_role.py` is listed in `patches.txt`, but it was a 0-byte file. It had been truncated on 2026-12-19 and was committed empty in a8fc3f5.
  - Its code is back, unchanged from the version that ran on newsite on 2026-12-17. It creates the NOC Manager role and gives it rights:
    - full rights on the NOC Master Data, with NOC Head made read-only there;
    - rights on the NOC settings, which only managers may now read;
    - full rights on Complaint Information;
    - the complaint edit approver gets the role.
- **Reason:** User asked to deploy main to the main site and migrate. A site that has not run this patch yet would stop the migrate on it, because an empty module has no `execute()`. The main site would also miss the NOC Manager rights.
- **Files or modules affected:** `emp_tracking/patches/noc_manager_role.py`
- **Testing (newsite.local):**
  - `py_compile` passed.
  - `execute()` ran without error (rolled back; on newsite the patch had already run).
  - A search for other 0-byte `.py` files found only `page/manager_dashboard/manager_dashboard.py`, which has been empty since it was created on 2026-09-18 and is not called.
- **Pending items:**
  - Not committed.
  - Not run on the main site; it runs there with the next migrate if it has not run before.

## 2026-12-26: Pending complaints and work orders first in their lists

- **Summary:**
  - The Complaint Information and FTTH Work Order lists show pending records first; the sort chosen in the list still orders each group.
  - Pending means:
    - for a complaint, not Resolved or Closed;
    - for a work order, stage not Closed or Cancelled, and status not Cancelled.
  - How it works:
    - A hidden, indexed "Pending" Check (`is_pending`) on both doctypes is set on every save (`before_save` hook, after the work order's stage is worked out in `validate`).
    - Each `after_migrate` sets it on every row, in one query per table. This fills it the first time and repairs rows changed without a save.
    - The NOC import also sets it when it closes imported rows directly.
    - The list scripts put `is_pending desc` in front of the chosen sort (`evision.pending_first`).
- **Reason:** User: "whichever complain or wo is pending keep it up in list".
- **Files or modules affected:**
  - `emp_tracking/list_pending.py` (new)
  - `emp_tracking/hooks.py` (`before_save` for both doctypes, `after_migrate`, `EV_ASSET_VERSION` 20261226c)
  - `complaint_information.json`, `ftth_work_order.json` (field `is_pending`)
  - `emp_tracking/public/js/evision.js` (`pending_first`)
  - `complaint_information_list.js`, `public/js/ftth_work_order_list.js`
  - `emp_tracking/noc_complaint_import.py`
- **Testing (newsite.local):**
  - `node --check`, JSON parse and `py_compile` passed. `bench migrate` ran without errors and the column has its index.
  - After migrate:
    - Complaints: 15 pending, 28,656 done.
    - Work orders: 2,986 pending, 30 done. Most are old work orders still at Survey or AT & HOTO.
  - With the flag forced to 0, a normal save set it back to 1 on FTTH-41526 and CMP-2612-41533 (rolled back).
  - The list's server call (`frappe.desk.reportview.get`) with the new order_by:
    - as nocmanager@demo.local, 20 complaints, open states first and Closed last;
    - as Administrator, work orders pending first.
  - Not tested: the list pages in a browser (the test password is not stored on this PC), and the main site.
- **Pending items:**
  - Not committed.
  - The main site needs a deploy and a migrate; the migrate adds and fills the field.

## 2026-12-26: "Create User" on the Employee form: login by employee code, no e-mail

- **Summary:** A System Manager or HR (HR Manager / HR User) can create a login from an Employee.
  - **Button:** "Create User" shows on a saved employee that has no User ID yet. It replaces ERPNext's own "Create User" button, which always asks for an e-mail (user: "it is compulsory asking email which i dont want to use, i want to use username"). ERPNext's "Create User Permission" option is not offered: it would limit a manager to their own Employee record.
  - **Pop-up:**
    - the login name, filled with the Employee Code (e.g. IPT-0080), else the Employee ID;
    - the password, typed twice;
    - the roles to give, ticked from the app's working roles.
  - **The new User:**
    - its Username is the code, so the person signs in with it;
    - it gets the placeholder e-mail `<code>@<site name>`, because Frappe needs one, and no welcome mail is sent;
    - it gets the ticked roles plus Employee, and is linked as the Employee's User ID.
  - **Settings:** System Settings "Allow Login using User Name" is turned on if it was off.
  - **Who may give which roles:** HR, Management and Accounts Manager roles can be given by a System Manager only.
  - **Bulk** (Employee list, selected rows): Actions > "Create Users (employee code)".
    - One first password (same for all) and the roles for everyone selected; the login name is the Employee Code (else the ID) or the Employee ID.
    - Employees that already have a login, or whose login name is taken or not allowed, are skipped; the others are still made (one savepoint each).
    - A result table lists who got which login, with which roles, and who was skipped and why. At most 200 at a time.
  - **Roles by designation** (`DESIGNATION_ROLES` in `employee_login.py`):
    - The form pop-up ticks the roles of the employee's Designation; they can still be changed.
    - In bulk, "Give each employee the roles of their designation" (on by default) gives each person their own designation's roles. Roles ticked in the bulk pop-up are added for everyone.
    - The mapping:
      - Splicer, Assistant to the Splicer, Rider: Maintenance Agent + Splicing Team.
      - Operations & Maintenance Area Manager: Area Manager.
      - (Senior) Operations & Maintenance Manager: Operations Manager.
      - Network Operations Center Executive / NOC Executive: NOC Head.
      - Network Operations Center Head: NOC Manager + NOC Head.
      - Project Manager: Project Head.
      - (Senior) Accounts Manager: Accounts Manager + Accounts User.
      - Account Executive: Accounts User.
    - Other designations (e.g. Driver) get no roles ticked, only Employee.
- **Reason:** User: "i want to create user using emp code and not email id". Chosen: a button on the Employee form, with the password typed in the pop-up. Then: "yes add bulk create for selected employees", and "in roles select as per their designation".
- **Files or modules affected:**
  - `emp_tracking/employee_login.py` (new; `create_employee_logins`, shared `_make_login`)
  - `emp_tracking/public/js/employee.js`
  - `emp_tracking/public/js/employee_list.js` (new)
  - `emp_tracking/hooks.py` (`doctype_list_js` Employee)
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed.
  - As Administrator, with each run rolled back, a login QA-LOGIN-01 for HR-EMP-00002:
    - username was QA-LOGIN-01;
    - roles were NOC Head + Employee;
    - no welcome mail was sent;
    - the password checked out;
    - it was linked to the employee.
  - Refused as expected:
    - a duplicate login;
    - a login name with a space and "!";
    - a Splicing Team user (PermissionError).
  - The Employee role first went missing: ERPNext removes it from a user no Employee points to. It is now added after linking, and the retest passed.
  - Bulk, rolled back:
    - HR-EMP-00001 and HR-EMP-00002 were created (login = ID, Maintenance Agent + Employee); RKBG-MID-00080 was skipped as "already has a login".
    - An employee whose Employee Code was an existing login was skipped with "A login HR-EMP-00001 already exists." The other employee in the same run was still created, and the skipped one was left without a User.
  - Roles by designation, bulk run as Administrator with FTTH User ticked, rolled back:
    - Driver RKBG-MID-00009 got FTTH User + Employee.
    - Area Manager RKBG-MID-00002 got FTTH User + Area Manager + Employee.
    - Splicer HR-EMP-00048 got Maintenance Agent + Splicing Team + FTTH User + Employee.
  - Not tested: the buttons, pop-ups and result table in a browser (no test login with HR / System Manager), signing in with a login made this way, and the main site.
- **Pending items:** Not committed. The main site needs a deploy.

## 2026-12-26: Work order and complaint list rows coloured by status

- **Summary:** Each row of the FTTH Work Order list and the Complaint Information list has a light background and a stripe on the left in its status colour.
  - **Work orders:** the Stage pill's colour. Closed is green and Cancelled red; open stages take the colour of who acts (Area Manager orange, Project Head blue, Fiber Team yellow, Splicing purple, Accounts cyan).
  - **Complaints:** the Status colour from the Complaint List Colours page (Closed is grey there by default). A state with no colour gets a built-in default.
  - **Shared helper:** `evision.tint_list_rows()` uses Frappe's colour variables, so the dark theme follows. "Light Blue" maps to blue.
- **Reason:** User: "for closed project and noc complaint show ... with coloured row". Chosen: colour by status.
- **Files or modules affected:**
  - `emp_tracking/public/js/evision.js`
  - `emp_tracking/public/css/evision.css` (section 7)
  - `emp_tracking/public/js/ftth_work_order_list.js`
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information_list.js`
  - `emp_tracking/hooks.py` (`EV_ASSET_VERSION` 20261226b)
- **Testing (newsite.local):**
  - `node --check` passed.
  - In headless Chrome, all 20 rows were tinted on both lists: as nocmanager@demo.local on complaints and as RKBG-MID-00080 on work orders. Screenshots were checked.
  - The "Accepted" (Light Blue) complaint row was plain at first; it was fixed and rechecked.
  - Not tested: the dark theme, and the main site.
- **Pending items:** Not committed. Closed complaints are grey because that is the Colours page's Status colour; change it there to make them green.

## 2026-12-26: Field edit rights for NOC complaints and OverHead work orders from the user's sheet

- **Summary:**
  - New module `field_edit_rules.py` sets, field by field, which roles may edit a Complaint Information and an FTTH Work Order. The rules come from the user's sheet `NOC_and_OH_Fields.xlsx`: E = edit, V or an empty cell = view only.
  - **On the form:** fields the user's roles may only view are read only. The server sends them in `__onload.locked_fields`; the new `public/js/field_edit_rules.js` applies them on refresh.
  - **On save** (`before_validate`): a change to such a field is refused with "You may not change …". This also covers the API.
  - Not checked on save:
    - new records, imports, patches and `ignore_permissions` saves;
    - System Manager, Administrator and Mobile App API;
    - fields nobody may edit (filled by Extract & Fill, the paste message or the server).
  - **Sheet columns mapped to roles** (user's answers):
    - NOC sheet: "NOC Head" → NOC Manager; "NOC" → NOC Head; "Manager: Operations & Field" → new role **Operations Manager**; Splicer / Assistant Splicer → Splicing Team + Maintenance Agent.
    - OH sheet: "Dashrath Yewale" → Management; "Project Manager" → Project Head + FTTH Manager / User; Fiber Team (Vendor) → Fiber Team; Splicer → Splicing Team.
  - **Flow steps kept** (user: "Keep flow steps"):
    - Work order: the Area Manager keeps Survey Distance, A / B End Permission and Fiber Team. The Fiber Team keeps Fiber ID, readings and their photos. Splicing Team keeps the splicing photos. Accounts keep AT / HOTO / billing.
    - Complaint: the Area Manager keeps Team, Vendor, Splicer, Rider and Assignment Remarks, for the workflow's "Assign Maintenance Team" step.
  - **Work order permission levels** (`ftth_stages.LEVEL_WRITERS`):
    - Area Manager, Fiber Team, Splicing Team and Operations Manager now write all work levels (1–4). The field rules do the locking; the old levels would have blocked fields the sheet gives them, such as B End for the Fiber Team.
    - Management joins the Billing roles: it sees and edits the Billing tab. `BILLING_ROLES` was changed in `ftth_stages.py` and in the form script.
  - **New role Operations Manager** (fixture):
    - rights on complaints and work orders (read / write / report / export / print, no create);
    - select / read on the records its editable fields link to (`after_migrate`);
    - Allow Edit in the complaint workflow at Assigned to Area Manager, Assigned to Maintenance Team, Accepted, Rejected and In Progress.
  - **Work order form:** `lock_fiber_team` and `lock_stopped_entry` no longer unlock a field the rules lock.
  - **Fix (same day):** "Splicing Snaps A & B" is no longer checked on save (`SAVE_UNCHECKED`). It ticks itself once both splicing photos are in, so the Assistant Splicer's Snap B upload was refused in the Playwright run (FTTH-41528). It stays read only on the form for everyone but the Area Manager.
  - **Fix (same day):** `apply_read_only_formulas()` (after_migrate) adds Property Setters so a complaint field's own "Read Only Depends On" follows the rules. Frappe re-evaluates that formula on every refresh, so it overrode the form lock: Team / Vendor / Splicer / Rider / Assignment Remarks were Area Manager only, and the NOC Playwright run found the Vendor read only for the NOC Head and editable for the Area Manager.
    - Role-based formulas are replaced by the rule's roles; the workflow's Allow Edit still decides in which states.
    - Other formulas (the state rule for Evision / Company Closed On, 2nd Splicer / Rider) are kept, and roles outside the rule are added.
    - The work order has no such formulas.
- **Reason:** User: "see E means edit and V means view soo make changes according of permission". Answers: empty cell = view only; keep flow steps; new Operations Manager role; Dashrath = Management.
- **Files or modules affected:**
  - `emp_tracking/field_edit_rules.py` (new)
  - `emp_tracking/public/js/field_edit_rules.js` (new)
  - `emp_tracking/hooks.py`: doc_events onload / before_validate, app_include_js, after_migrate, Role fixture filter, `EV_ASSET_VERSION` 20261226a
  - `emp_tracking/ftth_stages.py` (`LEVEL_WRITERS`, `BILLING_ROLES`)
  - `emp_tracking/fixtures/role.json`
  - `emp_tracking/fixtures/workflow.json`
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js`
  - `emp_tracking/public/js/ftth_work_order.js`
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js`
- **Testing (newsite.local):**
  - `py_compile`, JSON parse and `node --check` passed for every changed file.
  - `sync_fixtures` passed, the role exists, and the workflow now has 19 state rows.
  - Both after_migrate functions ran. Operations Manager / Management permission rows were checked.
  - Locked field counts per login:
    - RKBG-MID-00080 (Project Head + NOC Head): 44 on work orders / 16 on complaints
    - RKBG-MID-00007 (Area Manager): 77 / 40
    - fiberteam@demo.local: 90 / 47
    - RKBG-MID-00049 (Splicing Team): 94 / 45
    - RKBG-MID-00006 (Accounts User): 84 / 47
  - Server saves as the real users, each rolled back:

    | User | Change | Result |
    |---|---|---|
    | Area Manager, FTTH-41526 | WO Number, Remarks | refused |
    | Area Manager, FTTH-41526 | Next Action | saved |
    | Project Head | Remarks, GIS | saved |
    | Project Head | Area Manager (Login) | refused |
    | Administrator | Area Manager (Login) | saved |
    | NOC Head, CMP-2610-02728 | RFO, Team | refused |

  - Playwright, work order flow (`D:\Playright\wo_flow_test.py`):
    - "yes" scenario passed to Closed on FTTH-41529 (after the Splicing Snaps fix), masters created at HOTO.
    - "a_no" failed on a test-script number clash (the HHMMSS suffix matched real WO FTTH-31697), not the app.
    - "b_no" and "cancel" were not run (stopped by the user).
  - Playwright, NOC complaint flow (`D:\Playright\noc_flow_test.py`), demo logins with the test password, and new test login opsmanager@demo.local (newsite only, user-approved): best run 75 passed, 2 failed.
    - Edit / view-only fields matched the sheet for NOC Head, Area Manager, Operations Manager and Maintenance Agent.
    - The server refused every view-only change tried (RFO for the NOC Head; Complaint Details for the Area Manager, Operations Manager and splicer).
    - In-house complaint CMP-2612-41533 reached In Progress. The run stopped at the A End Photo, which shows only with Fibre Pulling Required = Yes (test data, fixed in the script).
    - Vendor complaint CMP-2612-41534 reached Resolved (Area Manager Accept / Fiber Restored). The browser closed before the NOC Manager step.
  - Not tested:
    - NOC Manager entering RFO and Close;
    - the splicer's photo upload and Fiber Restored on an in-house complaint;
    - the mobile app;
    - a Management login;
    - the main site.
- **Pending items:**
  - Finish the two untested NOC steps and the remaining work order scenarios.
  - Give the Operations Manager role to the right users.
  - Deploy + migrate on the main site.
  - A vendor complaint is accepted by the Area Manager only when its LINKID's Maintenance Responsibility is "Vendor"; a vendor picked by hand without such a LINKID cannot be accepted by the Area Manager (unchanged).
  - Test records on newsite: FTTH-41528 / 41529, CMP-2612-41532 / 41533 / 41534.
  - The sheet's billing columns show "view" for other roles, but the Billing tab stays hidden from them (earlier instruction "dont show billing tab to anyone except accounts").
  - The sheet makes GIS, Evisions Link ID and Area Manager (Login) view-only for the Project Head on the form. Extract & Fill still fills GIS, and the server still works out the Area Manager (Login).

## 2026-12-24: NOC Head may edit a complaint at "Assigned to Maintenance Team", "Accepted" and "In Progress"

- **Summary:** The complaint workflow "OHP Maintenance Workflow" (Complaint Information) gets a second state row with Allow Edit = **NOC Head** for "Assigned to Maintenance Team", "Accepted" and "In Progress" (Frappe allows several edit roles per state). Maintenance Agent keeps its edit right; transitions are unchanged. Each new row has the same update field / value as the existing row of that state and Send Email off, so no extra mail is sent. "Rejected" stays Area Manager only.
- **Reason:** User, on CMP-2612-41527 (Assigned to Maintenance Team, vendor SPINE TELICOM): "This form is not editable due to a Workflow" - "give permission to edit, it should go to noc head"; then "also give NOC Head edit in Accepted and In Progress". Only Maintenance Agent could edit at those states.
- **Files or modules affected:** `emp_tracking/fixtures/workflow.json` (OHP Maintenance Workflow: 3 new state rows, modified set to 2026-12-24 14:45 so the sync applies it).
- **Testing (newsite.local):** JSON valid; `sync_fixtures` for emp_tracking applied it (14 states, 17 transitions; the three states list Maintenance Agent and NOC Head). In a headless browser as RKBG-MID-00080 (NOC Head): CMP-2612-41527 (Assigned to Maintenance Team) and CMP-2611-40796 (Accepted) open editable (`frappe.workflow.is_read_only` false, no "not editable" message). Not tested: In Progress (no complaint in that state on newsite), saving a change, other NOC Head logins, the main site.
- **Pending items:** Main site needs a deploy + migrate (fixtures sync on migrate).

## 2026-12-24: Work orders limited to their own for Area Managers and splicers; splicing photos only at Splicing; Employee Type values fixed

- **Summary:**
  - **Work order lists and records** (`ftth_access.py`): besides Fiber Team logins (since 2026-12-02), an **Area Manager** now sees only work orders whose Area Manager (Login) is them or whose Area Manager is the Field Staff linked to their Employee, and a **Splicing Team** login only those where their Field Staff is a Splicer / Assistant Splicer. Project Head, FTTH Manager / User, Accounts, Management and System Manager still see all. The EVision Settings "Demo Area Manager" login sees all (as for complaints). A user with several field roles sees the union.
  - **Splicing photos** (`FTTHWorkOrder.check_splicing_photo_stage`): a Splicing Team desk login may change Snap A / B or the Splicing Snaps tick only while the work order is at Splicing, as the mobile app already required. Area Manager, Project Head and office roles are not limited.
  - **Employee Type**: the fixture now has the same options as `workforce_dashboard/setup.py` ("Field Employee" / "Office Employee", in the standard filter, after Photos Needed?); before, the fixture's "Office" / "Field" and the setup code overwrote each other on every migrate. New patch `employee_type_new_names` turns stored "Office" / "Field" into the new names.
  - Removed a stray "d" at the start of `self.set_billing_values()` in `FTTHWorkOrder.validate` (saved at 10:31 today, not part of these changes), which made `ftth_work_order.py` a syntax error.
- **Reason:** A test with real employee logins (user: "fix all three") found: every Area Manager / splicer login could list all 3,017 work orders; splicer Aakash saved a splicing photo while the work order was at Survey; 26 employees (24 "Office", 2 "Field") could not be saved ("Employee Type cannot be Office"), which also blocked linking their logins.
- **Files or modules affected:** `emp_tracking/ftth_access.py`, `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py`, `emp_tracking/fixtures/custom_field.json` (Employee-custom_employee_type), `emp_tracking/patches/employee_type_new_names.py` (new), `emp_tracking/patches.txt`.
- **Testing (newsite.local):**
  - `compileall` of the whole app OK; `bench --site newsite.local migrate` OK and ran the patch. After it: Employee Type options "Field Employee / Office Employee" (fixture and setup agree), employees 99 Field Employee, 25 Office Employee, 3 blank; RKBG-MID-00005 (was "Office") saves.
  - Over HTTP with the real employee logins (login by employee code): Aakash (Splicing Team) lists 7 work orders = the 7 he is on; Akash (Area Manager) 263 = his; Trushali (Accounts) and Rushikesh (Project Head) all 3,018. Both got HTTP 403 opening FTTH-31589 (not theirs) and 200 on their own FTTH-41511. In-process: fiberteam@demo.local 19 (its team, unchanged), areamanager@demo.local 5, pune.areamanager@example.com (Demo Area Manager) 3,018, splicing@demo.local 0.
  - Aakash saving Snap A at Survey: HTTP 417 "Splicing photos can be added only at the Splicing stage"; at Splicing: saved. Akash (Area Manager) at Survey: saved (allowed).
  - Not tested: the browser screens, the mobile app (it uses its own checks and a shared login without Splicing Team, so it is not affected), the main site.
- **Pending items:**
  - splicing@demo.local is linked to no Employee, so it now sees no work orders; link it to a Field Staff's Employee if it is still needed for demos.
  - Area Managers no longer see work orders of other areas; if an Area Manager covers for another, give the login a role that sees all or set them as the work order's Area Manager (Login).
  - Main site: needs a deploy and `bench migrate` (runs the patch).
  - The first line of this file reads "d# Changelog" (already so in git); not changed here.

## 2026-12-24: Area Manager (Login) from the Team Area when the Area Manager has no login

- **Summary:** `FTTHWorkOrder.set_area_manager_user` now falls back to `team_area_login()`: when the work order's Area Manager has no login of their own (`login_of` finds none), the Area Manager (Login) set on the GIS Node's Team Area is used, but only when the work order's Area Manager is that Team Area's Area Manager (`field_manager`) and the user is enabled.
- **Reason:** User: "fix the Area Manager login for S9X". GIS Node S9X (Team Area "Area 1") has Area Manager Akash Pardeshi, whose Employee RKBG-MID-00007 has no User ID, so new work orders got no Area Manager (Login) and Send went to every Area Manager user (4 people). Team Area "Area 1" already had the login areamanager@demo.local. Setting S9X's Area Manager by hand would not last: `GISNode.validate` always takes it from the Team Area. The user chose this fix over moving S9X to its own Team Area or filling logins by hand.
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`set_area_manager_user`, new `team_area_login`).
- **Testing (newsite.local):** `py_compile` OK. In-process, rolled back: a new work order on S9X got areamanager@demo.local and its Send went only to Demo Area Manager; an Area Manager typed as Sanket Khandare (not Area 1's) got no login; a new work order on node IOW (Area 2, Team Area without a login) got none. Committed: FTTH-41501 and FTTH-41500 saved and now have areamanager@demo.local.
  - Over real HTTP on the running bench (port 8005) as the demo logins, with temporary API keys removed afterwards: new work order FTTH-41504 on S9X created through the form save by projecthead (Area Manager login filled), Send went only to Demo Area Manager, then Survey, Fiber Team, Fiber Work, Splicers, Splicing photos, Area Manager send, Final Details, AT, HOTO Date (Network Link, Link Register, FMD-09733, SITE-41505, SITE-41506 created) and Close all went through. Blocked as expected: Fiber Team opening the work order at Survey (403), Splicing Team sending on (403); fields outside a role's part (Area Manager's WO Number, Project Head's AT status) were not kept.
  - Not tested: clicking through the browser form itself, the main site.
- **Pending items:**
  - Other existing Area 1 work orders without a login (about 256 on newsite) get it on their next save; none were saved in bulk.
  - Areas 2-6 have no Area Manager (Login) on their Team Area on newsite, so their work orders still get none unless the person has a login.
  - The main site needs a deploy, and its Team Areas need their Area Manager (Login) filled for the fallback to do anything.

## 2026-12-24: close_sync.py restored (HOTO Date and Close crashed, nothing reached the masters)

- **Summary:** `emp_tracking/ftth/close_sync.py` had been emptied to 0 bytes (about 15:03 on 2026-12-23; the file was not in git yet). It was restored unchanged from the 2026-12-23 edit history, with a header note about the restore. No logic changed.
- **Reason:** Found while testing the FTTH Work Order flow with the demo logins: `ftth_stages.on_update` imports `on_closed` / `push_to_masters` from this file, so entering a HOTO Date, closing a work order, or the "Create Network Link" button failed with `ImportError`, and no work order data reached Network Link, Link Register, FTTH Master Data, Node Site, Site or the KMZ map.
- **Files or modules affected:** `emp_tracking/ftth/close_sync.py`.
- **Testing (newsite.local, as the demo logins):**
  - Before restoring, the rebuilt file was compared with the compiled copy of 14:57 on 2026-12-23: all 16 functions had the same bytecode, constants and docstrings (comments cannot be checked this way). After the restore the module imports with `on_closed` and `push_to_masters`.
  - New QA work order FTTH-41500 taken from creation (projecthead) → Survey and Fiber Team (areamanager) → Fiber Work (fiberteam) → Splicer Assignment (areamanager) → Splicing photos (splicing) → Area Manager sends → Final Details (projecthead) → AT & HOTO (accounts). Before the restore the HOTO Date save failed with the ImportError.
  - After the restore, as accounts@demo.local: HOTO Date saved and the handover created Network Link, Link Register (+ HOTO row), FTTH Master Data FMD-09732, Node Site SITE-41502 and Site SITE-41503 (Area "Salunke Vihar" already existed); Payment Fully Received + Send → stage Closed, final closure date 2026-12-24. No Error Log entries. KMZ map step not tested (the QA work order has no KMZ file).
  - Not tested: the browser form, the main site.
- **Pending items:**
  - Add `close_sync.py` to git so it cannot be lost again; it reaches the main site only with a deploy.
  - Restart the newsite bench processes if a worker or web process still has the empty module loaded.
  - New work orders on GIS Node S9X get no Area Manager (Login): its Area Manager "Akash Pardeshi" has no login on newsite, so a Send to the Area Manager goes to every Area Manager user (3,013 of 3,014 work orders on newsite have no login).
  - The "fiberteam@demo.local does not have access to FTTH Master Data" message seen when the Fiber Team saved the Route Video was explained later the same day: the test reused a private video already attached to FMD-09731, and Frappe's own File check (`validate_private_file_access`) looks at that record. A newly uploaded video does not trigger it; no change made.
  - QA records on newsite to delete after review: FTTH-41500 (Closed) with Network Link / FTTH Link QA-TEST-LINK-2412, FMD-09732, SITE-41502, SITE-41503; FTTH-41501 (at Fiber Work).

## 2026-12-23: Security fixes: home location approval on the server; Master Data limits also on the APIs

- **Summary:**
  - **Employee Home Location** now checks approval on the server (`validate`):
    - only HR Manager, HR User, System Manager, Area Manager or Leave Approver may set Approved / Rejected; never the app's shared API user (role Mobile App API) and never the employee themselves;
    - a new record from anyone else starts as Pending;
    - moving the location (latitude, longitude, radius) sends it back to Pending unless the person saving may decide;
    - `approved_by` / `approved_on` are set by the server from the real login and time.
  - **Master Data and Area Manager master limits** now also apply to `frappe.client.get_list` / `get_count` / `get` and REST reads (`/api/resource`, `/api/v2/document`, `/api/v2/doctype/<dt>/count`), not only the desk screens. Link search, link-and-fetch and `frappe.client.get_value` stay open (drop-downs and fetches on forms). The app's shared API user is exempt by role (Mobile App API), so the app is unchanged.
- **Reason:** Security review 2026-12-23. (1) Anyone who can edit the record (Employee role, the shared API key inside the app) could approve their own home or move an approved one; since today only an Approved home gives Home Hours. (2) A limited user got all 610 GIS Nodes through REST while the desk list showed 0. User: "yes fix both".
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/employee_home_location/employee_home_location.py`, `emp_tracking/area_manager_access.py` (`DOC_METHODS`, `_rest_read`, `is_list_request`, `is_doc_request`; list methods widened), `emp_tracking/master_access.py` (uses them; Mobile App API exempt).
- **Testing (newsite.local):**
  - In-process, rolled back. GIS Nodes seen:

    | User | desk list | client.get_list | REST | link search | server code |
    |---|---|---|---|---|---|
    | fieldsupervisor | 0 | 0 | 0 | 610 | 610 |
    | vendor | 6 | 6 | 6 | 610 | 610 |
    | areamanager (demo) | 151 | 151 | 151 | 610 | 610 |
    | mobileapp (app) | 610 | 610 | 610 | 610 | 610 |

    A node outside the vendor's: form, `frappe.client.get` and REST read refused; `get_value` allowed (by design).
  - Home location (in-process, rolled back): shared app user sets Approved → refused; HR approves → saved, `approved_by` = hr@demo.local (the sent value "fake" ignored); Leave Approver amit rejects → saved; app user moves an Approved home → Pending; app user inserts a new one as Approved → saved as Pending.
  - Real HTTP on the running bench with the app's key: Maintenance Team list 7 rows and GIS Node list 610 (app unaffected); PUT approval_status=Approved on RKBG-MID-00048 → HTTP 403 "Only the approver can approve or reject a home location."; record still Pending.
  - `py_compile` OK on the three files. Not tested with a real employee's own desk login, or on a phone.
- **Pending items:**
  - `frappe.client.get_value` and custom whitelisted methods can still return single master fields to limited users (kept open for form fetches).
  - areamanager@demo.local has no write permission on Employee Home Location (Area Manager role: read only, no Employee role), so it cannot approve from the app; that was already so.
  - The app shows a home location with no status as Approved, while the server (since today) counts only Approved; on newsite RKBG-MID-00005 and HR-EMP-00001 have no status.
  - The shared API key in the app (earlier finding) is still the bigger risk; the employee ID trust remains.

## 2026-12-23: Location hours: approved home only, check-in to check-out only

- **Summary:**
  - Only an **Approved** Employee Home Location counts as home. Pending, Rejected or blank ones are ignored, so that time becomes field / other instead. This applies everywhere location hours are counted (Employee Checkin, Field Staff Location Hours report, NOC sheets, staff dashboard).
  - Office / Home / Field Hours on the Employee Checkin day entry now count only from the day's check-in until its check-out. Before check-out they count up to now. Time before check-in or after check-out (e.g. at home in the evening) is no longer added.
- **Reason:** User, 2026-12-23, after a location test showed both: "only count approved home and till checkout".
- **Files or modules affected:** `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py` (`add_location_hours` home filter), `emp_tracking/checkin_merge.py` (`location_split` start / end, `set_location_hours` passes check-in / check-out).
- **Testing (newsite.local, in-process, rolled back):**
  - Synthetic day for RKBG-MID-00072 (Team 6), pings every 5 min, check-in 08:00 as the app user: 07–08 home (before check-in), 08–09 office, 09–10 home, 10–11 own area, 11–12 outside all areas, 12–13 at an accepted Area 4 complaint, check-out 13:00, 13–15 home.
  - Before check-out: Office 1h 00m, Home 1h 00m, Field 2h 00m. After check-out: same, Hours Worked 5h 00m; the 07–08 and 13–15 home time is not counted. ✅
  - Home location Pending / Rejected / blank: Home 0h 00m. ✅ (Before the change both cases were counted.)
  - Real rows: of the 2 day entries with hours, RKBG-MID-00011 (2026-11-23) is unchanged; RKBG-MID-00003 (2026-12-01) would go from Home 1h 45m to 1h 39m (6 min before check-in).
  - `py_compile` on both files OK.
- **Pending items:**
  - Stored rows are recomputed only for today / yesterday (hourly job) or when a punch of that day is saved, so older rows keep their old values (on newsite: the RKBG-MID-00003 row above).
  - Home locations with no status (RKBG-MID-00005, HR-EMP-00001 on newsite) and Pending ones (RKBG-MID-00048) no longer give home hours until approved.
  - The background worker may run the hourly refresh with the old code until the bench is restarted; not checked.
  - The time between check-in and the first ping, and between the last ping and check-out, is not counted (at most one ping interval each), as before.

## 2026-12-23: Masters filled at the handover (Network Link), + FTTH Master Data

- **Summary:**
  - The masters are now filled as soon as the **Network Link** is made, not only at Close. That happens when the HOTO Date is entered or with the form's **Create Network Link** button.
  - The order is: Network Link first, then FTTH Master Data, Link Register, Area, Node Site, Site and the KMZ map.
  - If the Network Link cannot be made (details missing), the other masters wait.
  - At Close the same runs again and fills whatever was added since. A save that does both runs it once.
  - **FTTH Master Data** is new in this flow:
    - The site's row is found by WO number, else by RKBG Link ID, else by End Location + GIS Node.
    - An existing row is only filled where empty.
    - Otherwise a new row is created with the WO, site, survey, approval, fiber, splicing, distances, KMZ, RFS and Link ID, noted "From work order FTTH-…".
- **Reason:** User: "after creating link network it should also get the data into FTTH master data, then link register, KMZ file, area master data, ... node site."
- **Files or modules affected:**
  - `emp_tracking/ftth/close_sync.py` (`push_to_masters`, `sync_master_data`, `find_master_row`)
  - `emp_tracking/ftth_stages.py` (`on_update`, `create_network_link`)
- **Testing (newsite.local):**
  - FTTH-41496, rolled back:
    - The button and a HOTO Date save each gave: Network Link 12345 updated, Link Register 12345 created, FTTH Master Data FMD-09731 created, Node Site and Site created.
  - FTTH-32500: the existing Link Register / FTTH Master Data rows were filled, none created.
  - Then, on purpose and committed: FTTH-41496 pushed once, because its link was made earlier with the old code.
    - Created: FTTH Link 12345, FMD-09731, Node Site SITE-41498, Site SITE-41499.
    - No Error Log.
- **Pending items:**
  - No browser test of the button's message.
  - The KMZ part was not re-run here: FTTH-41496 has no KMZ File.
  - Other work orders whose Network Link was made earlier get their masters only at Close (no bulk run).
  - The main site needs a deploy.

## 2026-12-23: Payments Received (how much paid, how much pending)

- **Summary:** On the work order's Billing tab:
  - A new **Payments Received** table (new child DocType **FTTH Payment**). Each row is one payment: Received On, Amount, Mode, Reference No, Remark, and Entered By (set automatically).
  - **Amount Received** (the total of the rows) and **Amount Pending** (Final Amount − received, never below 0) are shown under Final Amount.
  - With rows, **Payment Status** follows them:
    - part paid → Partially Received;
    - all paid → Fully Received;
    - "Cancelled/ Written Off" is kept;
    - all rows deleted → Awaiting Payment.
  - Old work orders without rows keep their status.
  - Paying more than the Final Amount is allowed, with a warning.
  - **Final Amount** is now worked out on the form as Base and GST are entered (it showed ₹0.00 until saved).
  - The **History** tab lists each payment added, changed or removed (amount, date, mode, reference), with who and when.
  - Amounts Frappe stores as a bare "0.0" now show as "₹ 0.00".
  - Permissions follow the Billing levels: the table is on level 5 (Accounts edit), the totals on level 6. Project Head sees neither, in the form or in the History.
- **Reason:** User: "we should get history of this too like how much paid how much remaining".
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_payment/` (new)
  - `ftth_work_order.json` (`amount_received`, `amount_pending`, `sb_payments`, `payments`)
  - `ftth_work_order.py` (`set_payment_totals`)
  - `ftth_work_order.js` (`update_payment_totals`, triggers)
  - `ftth/logic.py` (`payment_totals`)
  - `ftth/wo_history.py` (`payment_changes`)
  - `ftth_stages.py` (`FIELD_LEVELS`)
- **Testing (newsite.local):**
  - `bench migrate` OK; the new fields have levels 5 / 6.
  - `payment_totals` was checked on 5 cases.
  - FTTH-32652 as Demo Accounts (rolled back):
    - 61,000 with 20,000 paid → 41,000 pending, Partially Received.
    - A 2nd payment → 0 pending, Fully Received.
    - A row edited and then removed: the History shows "Payment received", "Payment 1: Amount ₹ 20,000.00 → ₹ 25,000.00" and "Payment removed".
    - Removing all rows → Awaiting Payment.
    - Project Head's History shows no payment lines.
    - An old Fully Received work order without rows kept its status.
  - In headless Chrome as Demo Accounts, the totals and status updated while entering amounts, without saving.
  - `test_logic`: 22 tests OK; py_compile and node syntax checks OK.
- **Pending items:**
  - Amounts update when the user leaves the field, not on every keystroke.
  - No payment report across work orders yet.
  - The main site needs a deploy + migrate.

## 2026-12-23: Network Link no longer blocked by an Area spelling

- **Summary:**
  - `make_network_link` (run when the HOTO Date is entered) now uses the GIS Node's Team Area when the work order's Area text matches no Area record.
  - The "close → masters" Area match also accepts a spelling one letter off, so it does not create a duplicate Area.
- **Reason:** On FTTH-41496 (Scenario Apartment) the message "Please fill: Area (must match an Area record)" came up. Its GIS Node S9X says "Salunkhe Vihar" and the Area master says "Salunke Vihar". The Network Link only keeps the Team Area (Area 1), which the node has.
- **Files or modules affected:**
  - `emp_tracking/ftth_stages.py` (`make_network_link`)
  - `emp_tracking/ftth/close_sync.py` (`match_area`)
- **Testing (newsite.local, rolled back):**
  - FTTH-41496 → Network Link 12345 created with Area 1, location Scenario Apartment and its work order.
  - `match_area("Salunkhe Vihar")` → Salunke Vihar.
- **Pending items:**
  - The GIS Node's spelling itself was not changed.
  - FTTH-41496 still has no Network Link on newsite; it is made on its next save that changes the HOTO Date, or with the form's "Create Network Link" button.

## 2026-12-23: Billing Year filled by default

- **Summary:** Billing Year (FTTH Work Order, Billing tab) is filled by default:
  - It takes the financial year (April–March) of the **HOTO Date**, e.g. 01-03-2023 → 2022-23 and 01-04-2026 → 2026-27.
  - On the form this happens as soon as the HOTO Date is picked; the server does the same on save.
  - The default also shows as soon as the form is opened (user: "still did not came"). It is put into the form without marking it "Not Saved", and the next save stores it. Checked in headless Chrome as Demo Accounts on FTTH-33926: it showed 2026-27 and the form was not marked dirty.
  - With no HOTO Date yet, a save at AT & HOTO / Billing / Closed fills in the current financial year.
  - A changed HOTO Date moves the year on, unless Accounts typed a different year, which is kept.
- **Reason:** User: "should come default". Every billed work order on the sheet follows the financial year of its HOTO Date.
- **Files or modules affected:**
  - `emp_tracking/ftth/logic.py` (`financial_year`)
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`set_billing_year`)
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`financial_year`, `hoto_date` trigger)
- **Testing (newsite.local, rolled back):**
  - FTTH-33926 at AT & HOTO with no HOTO Date: 2026-27.
  - HOTO 2026-03-15: 2025-26.
  - HOTO changed to 2026-05-02: 2026-27.
  - A typed 2025-26 was kept when the HOTO Date changed.
  - A work order at Survey stayed empty.
  - JS and Python `financial_year` were checked on sample dates.
  - `test_logic`: 22 tests OK.
  - `node --check` OK.
- **Pending items:**
  - Not clicked through in a browser.
  - Existing work orders are filled only when next saved; no bulk fill.
  - The main site needs a deploy.

## 2026-12-23: A closed work order goes into the masters

- **Summary:** When an FTTH Work Order's stage becomes **Closed**, its data is pushed into the masters:
  - **Area:** the work order's Area is matched to an Area record. If none matches, a new Area is created, in its GIS Node's team area.
  - **Link Register (FTTH Link):**
    - The record with the RKBG Link ID is created, or filled only where empty, and gets the work order's HOTO row.
    - The work order's Link Register field is set.
  - **Network Link:** it is made, or an existing one is linked, as at the HOTO Date. Then its empty Work Order, node and lat-long fields are filled.
  - **Node Site:** the work order's Node Site is linked or created.
  - **Site:** a Site with the End Location under the GIS Node is created when missing (B location, vendor / team, RFS month). The ETIPL code is left blank.
  - **KMZ map:**
    - The work order's KMZ File goes through the KMZ map's own import, in the background.
    - Routes and pins it cannot place get the work order's GIS Node.
    - The work order gets the route as its KMZ Route when it had none.
  - **GIS Node / Vendors:** nothing new is created. Their Connections already list the work order and the new Link Register / Node Site rows.
  - Existing master values are never overwritten.
  - Each part runs on its own savepoint. If one fails, it is logged and the close goes on.
  - What was done is shown to the user and kept as a comment on the work order.
- **Reason:** User: "after closing the wo the data should be there in link registers, KMZ map, areas, GIS node, sites, network links, and vendors". The user's choices:
  - create missing records;
  - both Site masters;
  - import the KMZ into the map;
  - only for work orders closed from now on.
- **Files or modules affected:**
  - `emp_tracking/ftth/close_sync.py` (new)
  - `emp_tracking/ftth_stages.py` (`on_update`)
- **Testing (newsite.local):**
  - FTTH-32652, rolled back:
    - Closed.
    - Link Register updated with its HOTO row.
    - The existing Network Link was linked and its Work Order filled.
    - The existing Node Site was found by work order.
    - A Site was created.
    - Resaving the closed work order pushed nothing again.
  - FTTH-32500, rolled back; it has no RKBG Link ID and its GIS Node was given a test locality:
    - The Area was created in Area 2.
    - Link Register and Network Link were skipped, with a message.
    - A Site was created.
    - No Error Log.
  - KMZ: a test KML on FTTH-32652 was imported:
    - 1 route and 1 pin, both on GIS Node KBE.
    - The work order's KMZ Route was set.
    - A second run did not import it again.
    - All test rows and files were deleted afterwards, and the work order's values restored.
  - py_compile passed.
- **Pending items:**
  - No browser test of the Close button with the summary message.
  - The background KMZ job was run directly in the test, not through the worker queue.
  - Areas come from the GIS Node's area, which has spelling variants ("Kondhawa", "wadgaonsheri"). Closing such a work order creates that variant as a new Area.
  - Work orders already closed or at AT & HOTO / Billing are not pushed (user's choice).
  - Maintenance Vendor is not filled (the work order has no maintenance vendor).
  - The main site needs a deploy.

## 2026-12-23: Old KMZ files kept and listed in the History tab

- **Summary:**
  - Clearing a work order's **KMZ File** (to upload a new one) no longer deletes the old file. It stays attached, is marked as an old version, and a comment is added on the work order.
  - The **History** tab now starts with a **KMZ files** list: every KMZ file, newest first, marked **Current** or **Old**, with a download link, the upload date and the uploader.
  - Every other attachment is deleted by Frappe's own function, as before.
  - Deleting a whole work order still removes all its files.
- **Reason:** User: "keep old in history tab". In Frappe 16, the **Clear** on an Attach field calls `frappe.desk.form.utils.remove_attach`, which deleted the old KMZ File.
- **Files or modules affected:**
  - `emp_tracking/ftth/kmz_versions.py` (new)
  - `emp_tracking/hooks.py` (`override_whitelisted_methods`)
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`render_wo_history`, `kmz_files_html`)
- **Testing (newsite.local, all rolled back):**
  - The override is used for `remove_attach`.
  - A cleared KMZ File was kept (`attached_to_field` = `kmz_file_old`).
  - The list showed the new file as current and the old one as old.
  - A non-KMZ attachment was still deleted.
  - No test files were left behind.
  - Node and py_compile syntax checks passed.
- **Pending items:**
  - The History tab list was not checked in a browser: no work order on newsite has a KMZ File yet.
  - Frappe's confirm box still says "delete the attachment?" when the KMZ is cleared.
  - The main site needs a deploy and `bench clear-cache` (hooks).

## 2026-12-23: KMZ File and KMZ Done moved to "Mail approval (Planning)"

- **Summary:** On the FTTH Work Order, **KMZ File** and **KMZ Done** moved from the KMZ section (Distance & RFS tab) to the **Mail approval (Planning)** section (Location & Survey tab), after "KMZ Sent with Mail".
  - Approve KMZ, KMZ Approved Date / By, KMZ Route, its length and Route Via stay in the KMZ section.
  - Layout only: the fields, their data, permission level (Project Head) and the automatic KMZ Done tick are unchanged.
  - The Mail approval section stays hidden from Area Managers who hold no mail role (`hide_mail_approval`), as before.
- **Reason:** User, 2026-12-23, on a screenshot of the KMZ File / KMZ Done fields: "this give in mail planning tab".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (`field_order`, `fields`).
- **Testing (newsite):**
  - The JSON parses; `migrate` OK.
  - In the live meta the Mail approval section reads: Mail to Planning Date, Site Approved Date, Approval Snap, KMZ Sent with Mail, KMZ File, KMZ Done.
  - `clear-cache` run. Not opened in a browser.
- **Pending items:** Needs a deploy and a migrate on the main site.

## 2026-12-23: KMZ Done ticked automatically when a KMZ File is uploaded

- **Summary:** On the FTTH Work Order, uploading a **KMZ File** ticks **KMZ Done**: at once in the form (`kmz_file` trigger) and again on save (`set_kmz_done_from_file`, before the KMZ bucket is worked out).
  - Removing the KMZ File unticks it.
  - A tick given by hand or by Approve KMZ without a file is left alone.
  - KMZ Done decides whether a finished site is "KMZ Pending" or "AT / HOTO & Billing Pending" on the dashboards and reports.
- **Reason:** User, 2026-12-23: "After uploading the KMZ file, the KMZ done field should be get ticked automatically."
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py`, `ftth_work_order.js`.
- **Testing (newsite):**
  - `py_compile` / `node --check` OK.
  - On FTTH-00449, rolled back:
    - file attached → ticked;
    - file removed → unticked;
    - ticked by hand without a file → stays ticked.
  - No existing work order has a KMZ File, so no stored data needs fixing.
  - Not opened in a browser.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: Billing: "Close Work Order" button for Accounts

- **Summary:** At Billing, Accounts get **"Close Work Order"** even before the payment is marked done. Before this, the button appeared only once the Payment Status was saved as Fully Received or Cancelled/ Written Off.
  - The button asks for the Payment Status (those two; Fully Received by default), saves it and closes the work order. The Project Heads get the closing WhatsApp, as before.
  - With the payment already done, the button only confirms, as before.
  - Shown to whoever may edit the Payment Status (permission level 5: Accounts User / Manager, System Manager).
  - The Final Details "Send to Accounts" box (entry below) and this one now share one piece of code (`FINISH_STEPS`, `finish_step`, `ask_value_and_send`).
- **Reason:** User, 2026-12-23: "same for accounts give button to close after billing".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js`.
- **Testing (newsite):**
  - `node --check` OK.
  - Server, as finance@demo.local on FTTH-32500 (Billing, payment blank), rolled back with notifications captured: saving "Fully Received" kept Billing; Close moved it to Closed (WhatsApp only).
  - Headless Chrome:
    - finance@demo.local on FTTH-32500: "Close Work Order" shown, and the box offers Fully Received / Cancelled/ Written Off.
    - projecthead@demo.local on FTTH-41496: "Send to Accounts" still shown, with the HO Date box.
    - Both cancelled; FTTH-32500 and FTTH-41496 are unchanged.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: Final Details: "Send to Accounts" button for the Project Head

- **Summary:** At Final Details the Project Head gets **"Send to Accounts"**.
  - **HO Date already filled:** the button was named "Mark RFS Done" before; it now asks to confirm and sends, as before.
  - **HO Date empty:** before, there was no button at all. Now a box asks for the Handover (HO) Date (today by default; it is also the RFS date), saves it and sends the work order to **AT & HOTO by Accounts**. The Accounts people get the bell, WhatsApp and push.
  - Shown to whoever may fill that date (permission level 1: Project Head, FTTH Manager / User, System Manager).
  - Also fixed: at the Accounts stages a user holding both Accounts User and Accounts Manager was notified twice (`stage_users` lists each person once now).
- **Reason:** User, 2026-12-23 (screenshot of the stage tracker at Final Details): "once checked by project head give button to send to accounts".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`send_label`, `set_send_button`, `final_details_ready_to_send`, `ask_handover_and_send`), `emp_tracking/ftth_stages.py` (`stage_users`).
- **Testing (newsite):**
  - `node --check` / `py_compile` OK.
  - Server, as projecthead@demo.local on FTTH-41496, rolled back with notifications captured: saving the HO Date kept Final Details (RFS Date 2026-12-23), and the send moved it to AT & HOTO by Accounts. That run showed the double Accounts notification, which was then fixed (not re-run).
  - Headless Chrome as projecthead@demo.local on FTTH-41496:
    - "Send to Accounts" is shown.
    - Clicking it opens "Send to Accounts?" with Handover (HO) Date = today.
    - Cancel leaves the work order unchanged (still Final Details, no HO Date).
  - The full click-through send in the browser was not done, to keep FTTH-41496 at Final Details.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: Area Manager checks the splicing photos, then sends to the Project Head

- **Summary:** The second splicing photo from the mobile app no longer sends the work order to the Project Head. It stays at **Splicing**, and its Area Manager (the work order's Area Manager login, else every Area Manager) gets a bell + phone push: "splicing photos uploaded, check them and send to Project Head".
  - The form shows a note at Splicing once both photos are in.
  - The Area Manager presses the existing **"Send to Project Head"** button, which tells the Project Heads as before.
  - From Splicing only the Area Manager, Project Head, FTTH Manager / User or System Manager may send. The Splicing Team gets no button, and the server refuses it (`send_to_next_stage`).
  - Photos added on the desk were already a plain save (no send) and now wait for the same check.
  - The app's answer has a new `waiting: "Area Manager"`; `sent` stays 0.
- **Reason:** User, 2026-12-23: "bro where is button from area manager to send to Project Head on Final details tab" (FTTH-41496 had moved to Final Details by itself when the splicer's second photo came in), then "yes area manager should check photos and send to project head".
- **Files or modules affected:**
  - `emp_tracking/ftth/field_app.py` (`work_order_photo`).
  - `emp_tracking/ftth_stages.py` (`notify_splicing_photos`).
  - `ftth/doctype/ftth_work_order/ftth_work_order.py` (`send_to_next_stage`, `SPLICING_CHECK_ROLES`).
  - `ftth_work_order.js` (`splicing_check_notice`, `set_send_button`).
- **Testing (newsite):**
  - `py_compile` / `node --check` OK.
  - On FTTH-41496, set back to Splicing inside a rolled-back transaction, with the notifications replaced by stand-ins so nothing went out:
    - A plain save with both photos kept Splicing.
    - The Area Manager notice went to areamanager@demo.local.
    - splicer@demo.local's send was refused (PermissionError).
    - areamanager@demo.local's send moved it to Final Details, telling the three Project Heads (bell + WhatsApp).
  - FTTH-41496 is unchanged afterwards (Final Details), and the testing switch is still on.
  - Not tested: a real upload from the mobile app; the form note and button in a browser.
- **Pending items:**
  - While the testing switch is on, the Area Manager notice is not sent either (like every automatic notice).
  - The mobile app may still say "sent" after the second photo if it reads only `stage` (not checked: the app code is not in this repo).
  - Needs a deploy on the main site.

## 2026-12-23: "Work Status / Issue" has its own master (FTTH Work Status)

- **Summary:** The FTTH Work Order's Work Status / Issue was a fixed drop-down. It now links to a new master, **FTTH Work Status** (OverHead Project > FTTH > "Work Statuses").
  - Each record has: Puts the work on hold (Status "On Hold"), Enabled, Order (position in the drop-down) and Description.
  - The 16 old values are created on migrate when missing (`ensure_defaults`, in `after_migrate`), with the same on-hold ticks as before.
  - The status rules read the "on hold" ticks from the master (`logic.is_on_hold`, cached). `BLOCKING_ISSUES` is only the fallback when the master cannot be read.
  - Completed, WIP, Yet to Start and Cancelled are named in code (Status, buckets, Sites Dashboard). They cannot be deleted or disabled and never put work on hold. Records cannot be renamed.
  - The work order offers only enabled values.
  - Rights: System Manager / FTTH Manager full; Project Head adds and edits; FTTH User reads; Area Manager, Fiber Team and Splicing Team pick (LINKED_DOCTYPES).
- **Reason:** User, 2026-12-23, on the field's drop-down: "make its master".
- **Files or modules affected:**
  - New: `emp_tracking/ftth/doctype/ftth_work_status/` (`.json`, `.py`, `.js`, `__init__.py`).
  - `ftth/doctype/ftth_work_order/ftth_work_order.json` (`issue_type` Select → Link) and `ftth_work_order.js` (only enabled values).
  - `ftth/logic.py` (`is_on_hold`).
  - `ftth_stages.py` (LINKED_DOCTYPES).
  - `hooks.py` (`after_migrate`).
  - `emp_tracking/page/workforce_dashboard/setup.py` (menu link).
- **Testing (newsite):**
  - `py_compile` / `node --check` OK; `migrate` OK.
  - Master: 16 records; the on-hold set equals the old `BLOCKING_ISSUES`.
  - Every value stored on work orders exists in the master.
  - All 3,012 work orders recomputed: Status unchanged for every one.
  - Refused: disabling Completed, putting WIP on hold, deleting Cancelled.
  - A new "Electricity Issue" (on hold) gave FTTH-33934 Status On Hold (rolled back, not kept).
  - `bench run-tests --module emp_tracking.ftth.tests.test_logic`: 22 tests OK.
  - `clear-cache` run. Not opened in a browser.
- **Pending items:**
  - The importer (`logic.classify_issue`) still only recognises the old values in sheet remarks.
  - Needs a deploy and a migrate on the main site; migrate creates the 16 values there.

## 2026-12-23: FTTH Work Order: no Work Status / Issue for a Clear Site

- **Summary:** With Site Status "Clear Site" the Work Status / Issue field is hidden (`depends_on`). When the Site Status is changed to Clear Site (or a new work order is saved as one), the field is emptied, in the form and on the server (`clear_issue_type_on_clear_site`, before the Status is worked out).
  - "Completed" and "Cancelled" are kept, hidden (`KEEP_ON_CLEAR_SITE`): they are outcomes that set the Status. In the first version, emptying "Completed" turned FTTH-34046 from RFS Done back to New (seen in the test, then fixed).
  - Work orders that are already Clear Site keep their stored value until their Site Status changes, so their Status and the dashboards stay as they are. On newsite that is ~950 Clear Sites with a value, e.g. 116 "Yet to Start", 140 "WIP", 30 "OLT Pending".
  - Imports keep the sheet's value.
  - The 2026-12-22 limit (Clear Site → only Completed / WIP / Yet to Start / Cancelled) is gone; the drop-down is the full list for the other site statuses.
- **Effects (the user chose "hide it fully"):**
  - On the Sites Dashboard a Clear Site with no value counts as "Work in progress", not "Yet to Start".
  - To cancel, set Site Status to Issue Site (or blank) and Work Status "Cancelled".
- **Reason:** User, 2026-12-23 (screenshot: Site Status Clear Site, empty Work Status / Issue): "if clear site then no need of work issue field".
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (`issue_type` depends_on and description).
  - `ftth_work_order.py` (`clear_issue_type_on_clear_site`, `KEEP_ON_CLEAR_SITE`).
  - `ftth_work_order.js` (`set_issue_type_options`).
- **Testing (newsite):**
  - `py_compile` / `node --check` OK.
  - `migrate` OK: the field's depends_on is live; no Property Setter overrides it.
  - Saves, rolled back:
    - Completed → Clear Site: kept, RFS Done.
    - OLT Pending → Clear Site: emptied, On Hold → Survey.
    - Yet to Start → Clear Site: emptied.
    - An existing Clear Site saved again: value kept.
  - `clear-cache` run. Not opened in a browser.
- **Pending items:**
  - An existing Clear Site that still holds a blocking value (e.g. 30 "OLT Pending" on newsite) stays On Hold, with the reason now hidden, until someone changes its Site Status. Clearing them in bulk was not done (needs a decision).
  - Needs a deploy and a migrate on the main site.

## 2026-12-23: FTTH Work Order: Fiber Team also sees the splicer info

- **Summary:** The Fiber Team's view now reaches up to Splicing (`ROLE_LAST_STAGE`, was Fiber Work). On the Fiber & Splicing tab they also see the "Splicing teams" section (from Splicer Assignment) and the splicing photos (from Splicing), with the rule that completed stages stay visible.
  - View only: the Fiber Team reads levels 0–4 and writes only 0 and 3. The splicers are level 2 and the splicing photos level 4, so they cannot change them.
  - Distance & RFS and Billing stay hidden from them.
- **Reason:** User, 2026-12-23: "same for fiber team show splicer info also".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`ROLE_LAST_STAGE`).
- **Testing:**
  - `node --check` OK (local).
  - On newsite, fiberteam@demo.local on FTTH-41496: read levels [0, 1, 2, 3, 4], write [0, 3].
  - A Node simulation of `show_stage_tabs` for the Fiber Team: Splicer Assignment → + Splicing teams; Splicing onwards → + splicing photos.
  - Not opened in a browser.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: FTTH Work Order: completed stages stay visible (Project Head, Area Manager, Fiber Team)

- **Summary:** In the strict stage view a tab / section now shows once the work order reaches its stage and stays visible after that stage is done; only later stages stay hidden. Before this (same day), only the current stage's tab showed (`BLOCK_UNTIL`, removed).
  - **Project Head:** e.g. at Final Details, Fiber & Splicing (fiber team, fiber photos, splicers, splicing photos) + Distance & RFS. The Billing tab still follows its own rule (`hide_billing_tab`).
  - **Area Manager:** the same, up to their own last step (Splicing): no Distance & RFS or Billing.
  - **Fiber Team:** the fiber tab with its own photos, never the splicing sections.
  - A later stage's tab never opens early, even when it holds imported data.

  This replaces the "past their own last step" rule of the entry below.
- **Reason:** User, 2026-12-23: "same for project head show fiber and splicer info i mean after completing that stage it should be visible na".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`show_stage_tabs`; `BLOCK_UNTIL` removed).
- **Testing (local):**
  - `node --check` OK.
  - A Node simulation of `show_stage_tabs` (code taken from the file) for Project Head, Area Manager and Fiber Team at every stage gave the results above.
  - Not opened in a browser.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: FTTH Work Order: Area Manager sees Fiber & Splicing again once the work order is past Splicing

- **Summary:** The Area Manager and the Fiber Team see only the current stage's tab (strict view, same day). That left nothing current for them once a work order was past their own last step (Area Manager: Splicing; Fiber Team: Fiber Work), so the Fiber & Splicing tab vanished.
  - From then on they see all of their own steps' parts again, as information:
    - **Area Manager:** fiber team, fiber photos, splicers and splicing photos.
    - **Fiber Team:** the fiber tab with its own photos only.
  - While the work is in progress the strict view is unchanged.
  - Later steps (Distance & RFS, Billing) stay hidden from them, and the Project Head is unchanged.
- **Reason:** User, 2026-12-23, as Area Manager on a "Splicing Done" work order whose tabs were only Details, Location & Survey, Site Status & Issues and History: "where is fiber team and splicer info tab in area manager?".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`show_stage_tabs`).
- **Testing (local):**
  - `node --check` OK.
  - A Node simulation of `show_stage_tabs` (code taken from the file) for Area Manager, Fiber Team and Project Head at every stage:
    - Area Manager, Final Details through Closed → Fiber & Splicing with all four parts.
    - Fiber Team after Fiber Work → the fiber tab + its photos.
    - Project Head as before.
  - Not opened in a browser as the Area Manager.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: Testing box: choose Employees (for staff with no e-mail)

- **Summary:** The testing "who should be notified?" box (after a send while OH Settings → Testing is on) gets an **Employees** picker, searched by name, next to the email addresses. Either one is enough.
  - Each chosen employee gets whatever they can receive:
    - the bell, if linked to a login;
    - the app notification, if their Employee has an app token;
    - WhatsApp on their mobile, only while WhatsApp Settings is enabled.
  - The result lists each employee with what reached them, or "nothing (no login, app or mobile)" in red.
- **Reason:** User, 2026-12-23: "and some emp dont have email id". On newsite, 103 of 126 active employees have no e-mail at all and 121 have no login.
- **Files or modules affected:** `emp_tracking/ftth_stages.py` (`notify_test`: new `employees` argument), `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`ask_test_notify`).
- **Testing (newsite):**
  - `py_compile` / `node --check` OK.
  - `notify_test` as projecthead@demo.local on FTTH-41496 with three employees (rolled back):
    - Sneha Kulkarni → bell + "WhatsApp (off)".
    - Dasharath Namdeo Yewale (mobile only) → "WhatsApp (off)".
    - An employee with no login or mobile → nothing.
    - Nothing chosen → refused; an unknown employee → refused.
  - Headless Chrome: the same picker field in a dialog; typing "Dasha" listed "Dasharath Namdeo Yewale" with RKBG-MID-00001, and clicking selected it.
  - Employee search works for the Project Head, Area Manager, Fiber Team and Splicer demo logins. The Area Manager sees only the employees of their own team (5), by the 2026-12-18 data scope.
  - Not tested: the full box after a real send in the browser, with an employee chosen. The app push to an employee token (no employee without a login has a token on newsite). WhatsApp (disabled on newsite).
- **Pending items:**
  - WhatsApp reaches people only once WhatsApp Settings is enabled.
  - Needs a deploy on the main site.

## 2026-12-23: FTTH Work Order: Fiber Used and the Distance Used values shown while typing

- **Summary:** These values are now worked out while the numbers are typed. Before this they only appeared after Save:
  - **Fiber Used (A−B):** |A − B| when both readings are filled, blank otherwise. Same rule as `logic.derive`.
  - **Survey / Final / Shared Distance Used:** a blank or 0 distance counts as the one before it (Survey ← Planning, Final ← Survey, Shared ← Final). Same rule as `logic.effective_distances`.

  How it works:
  - Float boxes in Frappe 16 only report a change when the cursor leaves them, so the boxes' typing is watched directly (`live_fiber_used`, `set_eff_distances`).
  - A change by paste or by code (Extract & Fill, the Survey Distance default) goes through the field triggers.
  - The server still recalculates all of them on save.
- **Reason:** User, 2026-12-23 (screenshot: A 67, B 89, Fiber Used 0): "while typing only show distance not after save", then "same for survey distance show while typing".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js`.
- **Testing (newsite):**
  - `node --check` OK.
  - Headless Chrome as Administrator on a new, unsaved work order, typing into the boxes:
    - A 67 then B 89 → Fiber Used 22; B changed to 8 → 59; A cleared → blank.
    - Planning 140 → Used 140 / 140 / 140.
    - Survey typed 15 then 150 → 15, then 150 for all three.
    - Final 170 → 150 / 170 / 170; Shared 160 → 150 / 170 / 160.
    - Survey cleared → Survey Used back to 140.
  - Nothing was saved, and the temporary login sessions were deleted.
  - Not checked: whether the old number stays on screen after a value is cleared (the value itself is right, and Save sets it again).
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: Fix: "Send to ..." on the FTTH Work Order did nothing

- **Summary:** Clicking "Send to Area Manager" (any "Send to ..." step) and confirming did not send the work order. Nobody was notified and no "Sent" message appeared.
  - **Cause:** the form called `frappe.xcall(method, args, { freeze: true })`. In Frappe 16 the third argument is the HTTP method, so jQuery threw `type.toUpperCase is not a function` and no request reached the server.
  - **Fix:** `"POST"` goes third and the options fourth. Three other calls had the same mistake and failed the same way; they are fixed too: the testing "who should be notified?" box, Save Route (Draw Route on Map) and Approve KMZ.
  - With the testing switch on, the box after a send now starts with "✔ Work order … was sent to …" and "Now at: …".
- **Reason:** User, 2026-12-23: "why it is not going to area manager even after clicking sent to area manager and even if sent then it should show na ki sent" (FTTH-41496, made by the Project Head on newsite, stayed unsent).
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`send_work_order`, `ask_test_notify`, the Draw Route dialog, `approve_kmz`).
- **Testing (newsite):**
  - `node --check` OK; `clear-cache` run.
  - Reproduced the fault in headless Chrome, logged in as projecthead@demo.local on FTTH-41496: the confirm click threw the error above and `stage_sent` stayed 0.
  - After the fix, the same steps sent the work order (`stage_sent` 1). The box showed "was sent to Demo Area Manager". Typing areamanager@demo.local and clicking Notify gave "Test notification sent".
  - Afterwards FTTH-41496 was set back to unsent, and the test notification, comment, versions and the temporary login session were deleted.
  - Save Route and Approve KMZ were not clicked in the browser; they have the same one-argument fix.
- **Pending items:**
  - Needs a deploy on the main site.
  - The testing switch is still on on newsite (OH Settings → Testing), so a send notifies nobody until it is unticked.

## 2026-12-23: OverHead sidebar: Pending / Done Work Orders tried, back to one "Work Orders"

- **Summary:** For one day the OverHead Project sidebar's single "Work Orders" link was split into "Pending Work Orders" and "Done Work Orders". Pending was tried three ways: a filtered list, a Script Report, then a "pending mode" of the list. The user then asked for one Work Orders list as before, so everything was taken back out:
  - The sidebar has the one "Work Orders" link again.
  - The Pending Work Orders report was removed, both its files and the Report record on newsite.
  - The pending-mode code was taken out of the list script.

  Nothing from this trial is left in the code.
- **Reason:** User, 2026-12-23, in order: "make two work order like done wo make another list and pending wo should be in another", "make 2 sidebar items of it", "for pending dont just apply filter make another list only", "not like this same as wo", and finally "dont make separate make one wo only like before".
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`oh_menu` and the history note).
  - `emp_tracking/public/js/ftth_work_order_list.js` (pending mode added, then removed again).
  - `emp_tracking/ftth/report/pending_work_orders/` (created, then deleted).
- **Testing (newsite):**
  - `py_compile` OK.
  - The Report "Pending Work Orders" was deleted; it no longer exists.
  - `migrate` OK. The desk's boot data for projecthead@demo.local and Administrator has a single "Work Orders" link with no filter.
  - `clear-cache` run.
  - `git diff` shows no change left from the trial in `ftth_work_order_list.js`.
  - Not opened in a browser.
- **Pending items:** None for this trial. The main site never had it.

## 2026-12-23: FTTH Work Order: after Save, "Send to Area Manager?" confirmation

- **Summary:** After a Save that leaves the work order ready for the Area Manager (where the "Send to Area Manager" button would show), a confirmation opens at once: "Send to Area Manager?". Examples: a new work order from the Project Head, or the Project Head filling the B End approval. "Send to Area Manager" sends it as the button does: the Area Manager is notified, or the testing box opens while FTTH Settings testing is on. "Cancel" leaves it unsent, and the button stays. On a first save the new work order mail question comes after this one. Other hand-overs are unchanged (their button, or the automatic sends on Save).
- **Reason:** User, 2026-12-23: "automatically send to area manager after asking confirmation alert", after FTTH-41495 was saved but never sent, so the Area Manager got no notification.
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`offer_send_to_area_manager`, `confirm_send(after)`, `after_save`).
- **Testing (newsite):** `node --check` OK. `send_label` simulated in Node:
  - Project Head saving a new unsent work order at Survey → asked.
  - Saving again after it was sent → not asked.
  - Area Manager saving an unsent one → not asked (it is theirs).
  - Project Head filling the B End approval → asked.

  `clear-cache` run. Not checked in a browser.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-23: FTTH Work Order: testing switch, "who should be notified?" box after a send

- **Summary:** FTTH Settings has a new section, "Testing", with the tick "Testing: ask who to notify on Send" (`test_notify`, default off). While it is ticked:
  - A sent work order (Send button, or the automatic sends on Save) tells nobody of the usual flow: no bell, phone push or WhatsApp.
  - The form instead opens "Testing: who should be notified?" with an email box, showing who it would normally go to.
  - `ftth_stages.notify_test` sends to the typed address(es). A login gets the bell ("[Test] ...") and, if signed in to the app, the phone push. Any other address gets an e-mail. A wrong address is refused, and a comment on the work order records who was notified.

  Unticked, everything goes by the normal flow and the box never shows.
- **Reason:** User, 2026-12-23: "for testing after sending give me email ka box, i will type ki kisko jayega toh unko notify kardo, just for testing ha; once done then flow ke hisaab se jana chahiye". This followed "i assigned a wo from project head to area manager why no notification?": FTTH-41495 was saved but never sent (stage_sent 0).
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_settings/ftth_settings.json` / `.py`, `emp_tracking/ftth_stages.py` (`test_notify_on`, `notify_test`, `on_update`), `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`onload`, `on_update`), `ftth_work_order.js` (`ask_test_notify`, `send_work_order`, `before_save` / `after_save`).
- **Testing (newsite):** `migrate` OK; `py_compile` / `node --check` OK. With bells, pushes and mails captured instead of sent (rolled back, checked afterwards: FTTH-41495 still unsent, no comment left):
  - Switch off: `notify_test` is refused.
  - Switch on: "Send" as Project Head on FTTH-41495 gives no flow notification.
  - "not-an-address" is refused.
  - "areamanager@demo.local" + "someone@example.com": a bell to the login and an e-mail to the other address; the login has no app token, so no push.

  Then the switch was turned **on** on newsite for the user's testing, and `clear-cache` was run. The box itself was not checked in a browser.
- **Pending items:** Untick the switch on newsite when testing is done. On the main site it stays off after the deploy unless ticked there. E-mail to other addresses needs an outgoing email account on the site.

## 2026-12-23: FTTH Work Order: New B End Lat, Long; Survey Distance defaults to the Planning Distance

- **Summary:**
  - New field **New B End Lat, Long** (`new_b_end_lat_long`) under New B End Location, shown and required when "B End Issue? (Yes)" is ticked. The server refuses the save without it when the tick, the new location or the coordinates change in that save (`validate_new_b_end_lat_long`; imports and older work orders not blocked). Its format is checked like the other Lat, Long fields. With the tick on, these coordinates become the B end of the Route Map and the distances (`logic.derive`, and at once in the form). Area Manager level (2).
  - Survey Distance takes the Planning Distance by default: when the Planning Distance is entered (also by Extract & Fill), when Distance Issue is unticked, and when a work order at Survey with an empty Survey Distance is opened by someone who may edit it (the form then shows "Not Saved"). Ticking Distance Issue sets it to 0, so the existing check asks the Area Manager for the real distance before saving.
- **Reason:** User, 2026-12-23: "if new B end location then ask for new B end lat long too" and "get this by default as survey as planning distance and if distance issue ticked then make it 0".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (new field), `ftth_work_order.py` (`validate_new_b_end_lat_long`), `ftth_work_order.js` (`set_b_end_coordinates`, `default_survey_distance`, triggers), `emp_tracking/ftth/logic.py` (`derive`, `compute_warnings`), `emp_tracking/ftth_stages.py` (`FIELD_LEVELS` 2), `emp_tracking/field_validation.py` (`LATLONG_FIELDS`).
- **Testing (newsite):** `migrate` OK (column created, permission level 2, required when ticked). `derive`: with the tick the new coordinates are used, without it the old ones; a wrong format gives a warning. As the Area Manager on FTTH-41495 (all rolled back):
  - Saving with the tick but no coordinates is refused.
  - Saving with coordinates works and moves the B end to them.
  - "abc" is refused by the field validation.

  `node --check` / `py_compile` OK; `clear-cache` run. The Survey Distance default was not run in a browser.
- **Pending items:** Survey Distance filled from the Planning Distance counts as surveyed. New work orders still wait at Survey for the A End permission "Yes", but older ones (before 2026-12-02) would move on to Fiber Team Assignment once saved. Needs a deploy and a migrate on the main site.

## 2026-12-23: FTTH Work Order: stage tabs really hidden now; light colour per section

- **Summary:**
  - Fix: whole tabs (Fiber & Splicing, Distance & RFS, Billing) were never hidden by the stage rules, only the sections inside them. Frappe 16 keeps tabs out of `frm.fields_dict`, so `set_df_property` on a Tab Break did nothing. `set_block_hidden` / `layout_tab` now hide the tab itself; when the open tab is hidden, the first visible tab opens. `hide_billing_tab` uses the same helper; until now the Billing tab was hidden only because its fields are on levels the user may not read.
  - Each section inside a tab has a light background and a coloured left edge (blue, green, amber, violet, teal, repeating). This form only (class `wo-tint`); other forms are unchanged. On top of that, input boxes are white with a light border and a focus ring in the section's colour, and the buttons (Attach, Extract & Fill) are tinted to match. The values are bold (read-only values and box contents; user: "make data look bold").
  - The Fiber Team also sees only the current stage's tab: Fiber & Splicing at Fiber Team Assignment (with its photos / Route Video once its team is chosen) and at Fiber Work; at no other stage. A tab's window now also ends at the role's own last step. The Fiber Team view (`public/js/ftth_work_order.js`) no longer opens Fiber & Splicing when the stage rule hides it, which would have left a blank page.
- **Reason:** User, 2026-12-23, as Project Head on a new work order: "in project head login still seeing all tabs"; then "can you add light colors to subtabs" (screenshot of the Location & Survey sections), "same for fiber team show only current stage tab" and "box is looking dull".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`set_block_hidden`, `layout_tab`, `show_stage_tabs`, `strict_stage`, `hide_billing_tab`, `tint_sections`, `WO_TINT_CSS`), `emp_tracking/public/js/ftth_work_order.js` (`wo_fiber_team_view`).
- **Testing (newsite):** `node --check` OK. Checked in Frappe 16's own code: tabs are only in `frm.layout.tabs`, and `Tab.refresh` reads `df.hidden`. Simulated in Node with tabs outside `fields_dict`: Project Head on a new work order now sees Details / Location & Survey / Site Status & Issues / History (Distance & RFS was open and is closed); at Final Details + Distance & RFS. Area Manager at Fiber Work: + Fiber & Splicing. FTTH Manager: all reached tabs. Every stage was simulated for Fiber Team / Area Manager / Project Head: Fiber Team sees Fiber & Splicing only at Fiber Team Assignment and Fiber Work. `clear-cache` run. The user's screenshot showed the section colours working; the box and button styling and the Fiber Team hiding were not checked in a browser.
- **Pending items:** Browser check on newsite (Ctrl+Shift+R). Needs a deploy on the main site.

## 2026-12-23: FTTH Work Order: later steps hidden per person; Area Manager may upload the splicing photos

- **Summary:**
  - Area Manager, Fiber Team and Splicing Team no longer see the tabs or sections of steps after their own last step, whatever the stage and even when those parts already hold data. Area Manager sees up to Splicing; Fiber Team up to Fiber Work (no splicer or splicing sections, Distance & RFS or Billing); Splicing Team up to Splicing (no Distance & RFS or Billing).
  - Office roles (System Manager, Project Head, FTTH Manager / User, Accounts) and Administrator see as before: a tab shows once the work order reaches its stage. Billing stays Accounts-only.
  - The Area Manager may now upload Splicing Snap A / B (and the Splicing Snaps tick): write on permission level 4, like the Splicing Team.
  - Project Head sees only the current stage's tab or section (`strict_stage`, `BLOCK_UNTIL`). Neither later nor earlier stages show, even when they hold data:
    - Fiber Team Assignment → Fiber & Splicing (team section only).
    - Fiber Work → + the fiber photos.
    - Splicer Assignment → the splicer section.
    - Splicing → the splicing photos.
    - Final Details → Distance & RFS only.
    - AT & HOTO / Billing / Closed → none (Billing stays Accounts-only).
    - Cancelled → the filled parts.
    - Details, Location & Survey, Site Status & Issues and History always show. System Manager and Administrator are unchanged.
  - The Area Manager follows the same current-stage rule (user: "same for area manager show only current stage tab"), never past Splicing. Survey → none of these tabs; Fiber Team Assignment through Splicing → that step's part of Fiber & Splicing; Final Details onward → none. An Area Manager who also has FTTH Manager / FTTH User sees as before.
- **Reason:** User, 2026-12-23: "if it is on a particular stage, the next stage tab or the information should not be visible to a particular person" (chose "per person"), "for area manager give option to upload splicers photos", and "even to project head dont show stagewise tab". After the user saw Fiber & Splicing and Distance & RFS as Project Head on newsite, they chose "only current stage's tab".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`view_limit`, `ROLE_LAST_STAGE`, `FULL_VIEW_ROLES`, `show_stage_tabs`), `emp_tracking/ftth_stages.py` (`LEVEL_WRITERS` Area Manager → levels 2 and 4).
- **Testing (newsite):** `node --check` and `py_compile` OK. `apply_field_levels` was run on newsite: the Area Manager now has read + write on level 4. The Area Manager saved a splicing photo on FTTH-41494 (rolled back). The Fiber Team still has no write on level 4. `clear-cache` run. The tab rule was simulated in Node with a mocked form, using data in the later tabs. Every stage was checked for Project Head, with the results listed above. FTTH Manager at Survey still sees the tabs that hold data. Area Manager / Fiber Team stop at their own steps. Not checked in a browser.
- **Pending items:** The hiding is on the form only; a user can still read those fields through the API or reports (field levels still give read). The main site needs a deploy and a migrate (the migrate applies the level-4 permission).

## 2026-12-23: FTTH Work Order: choosing the Fiber Team sends it on Save

- **Summary:** When the Area Manager chooses the Fiber Team on a work order at "Fiber Team Assignment" and presses Save, it moves straight to "Fiber Work by Fiber Team" and is marked sent, without the "Send to Fiber Team" button. The Fiber Team gets the bell, the WhatsApp and the phone push, and the Area Manager sees "Fiber Team assigned: work order ... was sent to ...". This is the same as the splicer step (2026-12-21). A Save without a team changes nothing.
- **Reason:** User, 2026-12-23: "yes send fiber team automatically on save". On FTTH-41494 the team was chosen and saved but never sent, so the Fiber Team was never told.
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`auto_send_splicer`, `on_update` message).
- **Testing (newsite):** `py_compile` OK. FTTH-41494 was put back at Fiber Team Assignment inside the test (WhatsApp and push stubbed out), saved as the Area Manager, then rolled back. A plain Save stayed at Fiber Team Assignment. Choosing the team moved it to Fiber Work: sent = 1, push to the Fiber Team login, "Fiber Team assigned" message. Not checked in a browser.
- **Pending items:** Needs a deploy and a restart on the main site.

## 2026-12-23: FTTH Work Order: phone push for every stage, not only Splicing

- **Summary:** When a work order is sent on (the "Send to ..." button, or the automatic sends), whoever it goes to now also gets a phone push on the EmployeeTracker app: Area Manager, Fiber Team, Project Head, Splicing Team, Accounts. These are the same people who get the desk bell (`stage_users`, never the sender). The push goes to their login's app token and to the Employee linked to that login. At Splicing the splicers' phones are added, so one phone gets one push. Title "FTTH work order sent to you: <step>"; body: end location, WO ID, area, stage. The bell and the WhatsApp are unchanged.
- **Reason:** User, 2026-12-23: "add notification for everyone like if sent to area manager or fiber team or project head". Before this, only the splicing team got a phone push (2026-12-21).
- **Files or modules affected:** `emp_tracking/ftth_stages.py` (`push_stage`, `STAGE_TITLES`, `on_update`), `emp_tracking/ftth/field_app.py` (`push_to_splicers` → `splicer_tokens`).
- **Testing (newsite):** `py_compile` OK. `push_stage` was run for Survey, Fiber Work, Final Details, Splicing, Billing and Closed on FTTH-41494 with the send step stubbed out. With a test token on the Area Manager login, one push with the right title was queued. Nothing goes to the sender's own phone, and none is sent at Closed. The test was rolled back, and no Error Log entries were made. No user or employee on newsite has an app token, so no real phone push was sent.
- **Pending items:** A real push needs that person signed in to the EmployeeTracker app. Tapping the push opens the work order only where the app already handles `ftth_work_order` (the splicers' list); the app is not changed here. When the Area Manager picks a Fiber Team and only presses Save (not "Send to Fiber Team"), nobody is told, as before. Needs a deploy and a restart on the main site.

## 2026-12-22: Admin Dashboard: Areas tab with maintenance figures per team area

- **Summary:** New "Areas" tab (orange) for RKBG IPTECH, one row per team area (Area 1-6) plus a Total row and a "(no team area)" row when data has no area. It shows:
  - Right now: cable under maintenance (KMZ Route length), cable laid (Final Distance of RFS Done work orders; "new" = RFS Date in the period), geographical sq km (from the Team Area boundary), teams available (active RKBG Teams; crews free / busy today).
  - In period: calls received; restored calls Within / Out of SLA; Out of SLA with a valid reason ("Reason for Delay" filled); maintenance cable laid (Fibre Pulled on restored complaints).
  - Workforce: working, field and office hours (Employee Checkin day entries); leaves without approval (Leave Applications still Open); Absent days without a leave application. Staff are counted in the area of their active RKBG Team.
  - The Out of SLA calls by reason, and the area-wise table.
- **Reason:** User, 2026-12-22: "in dashboard consider these parameters too" (12 parameters: cable km under maintenance, total / new cable laid, sq km, teams, maintenance cable, calls, within / out of SLA, working / field / office hrs, leaves without approval, valid reasoning for out-of-SLA calls).
- **Files or modules affected:** `emp_tracking/emp_tracking/page/admin_dashboard/admin_dashboard.py` (`areas_section`, `boundary_sq_km`, `parse_hours`), `admin_dashboard.js` (Areas tab, `area_table`, generic strips).
- **Testing (newsite):** `py_compile` and `node --check` OK; `areas_section` run as Administrator and as the demo admin, same figures: 6654.3 km under maintenance, 184.4 km laid, 357.2 sq km, 7 teams; 2026 so far: 14452 calls, 8575 within / 5865 out of SLA, 0 with a reason. `clear-cache` run. Not checked in a browser.
- **Pending items:** Data gaps on newsite, so these show 0: no delay reasons on Out of SLA calls, no Fibre Pulled rows, no check-in day entries or absences in December. 2311 km of routes and one team have no team area. The sq km is a flat-map estimate. Needs a deploy on the main site.

## 2026-12-22: Admin Dashboard: demo admin login with a company picker

- **Summary:** New role "Demo Admin" (home page `desk/admin-dashboard`), made by `admin_dashboard.after_migrate`, which also adds the role to the page. The dashboard first asks for the company: RKBG IPTECH (OverHead + NOC tabs), RKBG INFRATECH (Underground tab), RKBG AUTOTECH ("no dashboard yet"). The choice is kept for the browser session; "Change company" shows the picker again. On newsite a demo user with the Demo Admin role was created (data only, no password in code or docs).
- **Reason:** User, 2026-12-22: "create one demo admin login in which give 3 options IPtech, infratech or autotech"; chosen: IPtech = OH + NOC, Infratech = UG, newsite first.
- **Files or modules affected:** `admin_dashboard.py` (`DEMO_ROLE`, `after_migrate`), `admin_dashboard.js` (COMPANIES, picker), `hooks.py` (after_migrate).
- **Testing (newsite):** migrate OK; the demo user's home page is `desk/admin-dashboard` and `get_overview` gives it the same figures as Administrator. Not checked in a browser.
- **Pending items:** Autotech has no dashboard yet. The main site needs a deploy, a migrate and its own demo user.

## 2026-12-22: NOC Dashboard: "Employee sheet" tab removed

- **Summary:** The NOC Dashboard's tabs are now Performance and Map. The Employee sheet tab is gone from the tab bar; its pane stays hidden and is never loaded (same approach as the Live complaints tab on 2026-11-28). A browser that remembered that tab opens on the Map. The server method `get_employee_sheet` is kept.
- **Reason:** User, 2026-12-22: "remove employee sheet in noc dashboard".
- **Files or modules affected:** `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.js`.
- **Testing (newsite):** `node --check` OK; `clear-cache` run. Not checked in a browser.
- **Pending items:** Needs a deploy on the main site.

## 2026-12-22: Admin Dashboard: OverHead, NOC and Underground on one page

- **Summary:**
  - New Desk page **Admin Dashboard** (`/app/admin-dashboard`), for System Manager and (added the same day) Management. It has three sections, each reusing the code of that project's own dashboard, so the numbers match:
    - **OverHead Project:** Total / Pending / Completed / RFS sites (the Sites Dashboard boxes), where pending sites are (Yet to Start, Work in progress, A / B / OLT End, Planning Approval and Other issue), received and RFS in the period, On Hold, Home Passes, and the Billing Dashboard's main figures.
    - **NOC:** open complaints now (Need to assign / WIP / Out of SLA, unique cuts), open complaints per team area, received and restored in the period, % within SLA, average MTTR, and today's crews (free / busy / without a partner).
    - **Underground:** the UG Dashboard's own figures (`underground.dashboard.get_data`): total / active / completed sites, stage overdue, trenching km, ROW pending, punch points, money (if UG Settings allows it) and active sites per stage.
  - The three sections are tabs (user, same day: "give in tabs"): OverHead Project / NOC / Underground Project. The last tab opened is remembered in the browser, and a red dot marks a tab whose section failed or is not connected.
  - From / To date pickers beside the period buttons (user, same day: "give option to select date"). A button fills in its dates; picking dates loads that range (`get_overview(from_date, to_date)`; a missing To = today, a missing From = that month's first day, reversed dates are swapped).
  - UI redo (user, same day: "make all dashboard ui better"):
    - One card per project at the top, which is also its tab. Each card shows a headline figure (OH: pending sites; NOC: open now; UG: active) and the figure needing attention (completed / out of SLA / stage overdue).
    - Figures are grouped as "Right now", "In period (dates)" and "Billing". The big figures have share bars, and the "where" lists show %.
    - Side panel: a progress ring (OH: sites completed; UG: trenching km; the server now sends `progress`) or a crews bar (NOC).
    - Also: loading placeholders, a proper failed / not-connected panel, and full-dashboard links as buttons.
  - Colour per tab (user, same day: "give colour according to tabs"): OverHead blue, NOC violet (was orange, the same as the warning figures), Underground teal.
    - The colour is on the tab cards only (user: "for tabs, not for module"). Each card is always tinted in its own colour with a coloured top edge, and the open card is filled solid with white text.
    - The tab's content keeps its normal colours. The first version, which tinted the whole tab content, was removed the same day.
  - Period buttons (Today / This week / This month) change the "in period" figures; Refresh re-reads everything. Clicking a figure opens the matching list; each section links to its full dashboard.
  - Underground source: if the `underground` app is installed on the same site it is called directly. Otherwise it is read from the UG site's REST API, using the new **RKBG Settings > Underground** tab (Underground Site URL, API Key, API Secret; System Manager only, permlevel 1). The answer is cached for 5 minutes. With neither, the section says "not connected".
  - A failure in one section is shown in that section only (and logged); the other two still load.
  - "Admin" section with the page on top of the OverHead Project and NOC Operations sidebars (only users who can open the page see it).
  - Management role added (user: "add Management role too"). Management has no read on FTTH Work Order or Complaint Information, so:
    - Work orders and complaints are counted with `get_all`; the page's role check stands in for record permissions, as `operations_api.py` does.
    - A figure opens its list only for users who can read that doctype.
    - A "full dashboard" link shows only when the user's roles open that page.
    - OH billing figures stay Accounts / System Manager only (Billing Dashboard rule).
    - `ftth/dashboards.get_sites` got an optional `list_fn` argument; its default (`get_list`) is unchanged.
- **Reason:** User, 2026-12-22: "make a Admin dashboard where he will see overall of OH, NOC and from underground project from app of support03", then "add Management role too".
- **Files or modules affected:** `emp_tracking/emp_tracking/page/admin_dashboard/` (new: `admin_dashboard.py`, `admin_dashboard.js`, `admin_dashboard.json`, `__init__.py`), `emp_tracking/emp_tracking/doctype/evision_settings/evision_settings.json` and `evision_settings.py` (header only), `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (menu), `emp_tracking/ftth/dashboards.py` (`get_sites` argument).
- **Testing (newsite):**
  - `py_compile`, JSON load and `node --check` OK; `bench migrate` and `clear-cache` run.
  - `get_overview` as Administrator: OH 2984 sites, 1577 pending (the breakdown adds up to 1577), 1407 completed, 1239 RFS. NOC 12 open, 10 need to assign, 11 out of SLA, crews 2 busy. Underground "not connected" (the app is not on newsite).
  - A NOC Head user without System Manager is refused.
  - As a Management-only user (Desk User, Management, Projects User): the same OH and NOC totals as Administrator; no billing figures, no clickable figures; links "Sites Dashboard" and "NOC Summary" only.
  - UG summary tested with sample data shaped like `get_data` (with and without money / stages). The remote call was tested against newsite with a fake key ("refused the API key (HTTP 401)") and against a closed port ("could not reach"). Both messages show in the section.
  - Tabs: `node --check` OK, `clear-cache` run.
  - UI redo: `node --check` / `py_compile` OK. Every icon used exists in Frappe's icon set (`alert-triangle` was swapped for `triangle-alert`). `progress` checked (OH 1407 of 2984; UG sample 12.34 of 50 km). The look was not checked in a browser.
  - Dates: server tested with Nov 2026 (OH 1 received; NOC 5 received), reversed dates (swapped to 2026-10-01 – 2026-12-20), only To, and only From (2026-01-01 – today: OH 1848 received / 1167 RFS; NOC 14452 received / 14447 restored). The pickers were not tried in a browser.
  - Not tested: the page in a browser (including the tabs); real Underground figures (not on this bench; support03's `ug.local` was not touched); the main site.
- **Pending items:**
  - Find out whether the main site has the `underground` app installed. If not, make an API key on the UG site and enter it in RKBG Settings > Underground.
  - Needs a deploy plus `bench migrate` on the main site.
  - For Management the "Sites Dashboard" link opens a page that lists only work orders they can read (none today).
  - With Underground on the same site, Management sees only what UG's own permissions allow.

## 2026-12-22: Master Data only for NOC Head and Project Head; others see what their work touches

- **Summary:**
  - New `emp_tracking/master_access.py`. The Master Data hooks in `hooks.py` now point to it, and RFO Type is added to them.
  - Who still sees everything: NOC Head (including NOC Manager and the NOC executives), Project Head and System Manager.
  - Everyone else sees, in the lists of Team Area, Area, GIS Node, Site, Network Link, RKBG Teams, Vendors and RFO Types, only the rows linked to the complaints or FTTH work orders they can see themselves:
    - The complaint links are area, team area, 2nd team area, node, site, link ID, team, vendor and RFO type.
    - The work order links are its GIS Node, that node's Team Area and Sites, and its Network Link.
    - "Can see" is the user's own list query (`frappe.get_list(run=0)`), so existing rules count: Fiber Team work orders and Area Manager complaints.
  - A limited Area Manager keeps the 2026-12-18 rule (their whole team areas). Work orders are not used for them, because that role reads every work order.
  - Opening an unrelated record in the form is refused.
  - As before, only desk lists, reports, counts, exports and form opening are limited. Drop-downs, field fetches, server code and the mobile app stay open, so any node, team, vendor or RFO type can still be picked on a form.
- **Reason:** User, 2026-12-22: "dont show master data to everyone except noc head and project head and for rest of them show data only related to their complaint or poject".
- **Files or modules affected:** `emp_tracking/master_access.py` (new), `emp_tracking/hooks.py`. `area_manager_access.py` was not changed; `master_conditions` / `master_permission` there are no longer registered.
- **Testing (newsite):**
  - `py_compile` OK; `bench clear-cache` run.
  - Tested as a desk list request, as each user (rows seen / total):

    | User | Area | Team Area | GIS Node | Site | Network Link | Teams | Vendors | RFO Types |
    |---|---|---|---|---|---|---|---|---|
    | NOC Head | 177/177 | 6/6 | 610/610 | 9682/9682 | 8238/8238 | 7/7 | 63/63 | 47/47 |
    | Project Head | 177 | 6 | 610 | 9682 | 8238 | 7 | 63 | no read (role permission, unchanged) |
    | Demo Area Manager (Area 1 + 5) | 25 | 2 | 151 | 2463 | 2296 | 2 | 17 | 0 |
    | Pune Area Manager | 2 | 1 | 1 | 1 | 1 | 3 | 0 | 0 |
    | Fiber Team | 0 | 3 | 3 | 19 | 0 | 0 | 0 | — |
    | Management | 0 (reads no complaints or work orders) | | | | | | | |

  - Drop-down search for GIS Node still gives all 610 for each user.
  - Opening one's own GIS Node is allowed; opening an unrelated one (DEMO-NODE) is refused.
  - Not checked in a browser.
- **Pending items:**
  - Management sees no Master Data, because that role reads no complaints or work orders. Add it to the exempt roles if they should see everything.
  - The demo Area Manager now sees the Master Data of every complaint it sees (all complaints with an Area Manager).
  - REST `/api/resource` reads are not limited (same as the 2026-12-18 rule).
  - Main site: takes effect on deploy (no migrate needed).

## 2026-12-22: Field value checks on every form of the app

- **Summary:** One shared check runs on save for every document of the Emp Tracking and FTTH modules, including their table rows. It covers the desk form, Data Import, the API and the mobile app. All problems of one save are listed in one message.
  - **Phone numbers** (Customer Contact No, Vendor No, Company Engineer No, Area Manager No, Contact No / Number, WhatsApp test number): a 10-digit Indian number, optionally with 0 / 91 / +91 in front. Spaces and dashes are allowed, and several numbers can be separated by , / ;.
  - **Pincode:** 6 digits.
  - **"Lat, Long" text fields:** two numbers in range.
  - **Distances / HP typed as text** (FTTH Master Data, Trip Stop speed): a number, optionally followed by m or km.
  - **E-mail lists** (FTTH Settings): every address must be valid.
  - **Vehicle Number:** an Indian plate.
  - **Every Int / Float / Currency / Percent field:**
    - latitude -90..90, longitude -180..180;
    - percent 0..100, opacity 0..1, year 1990..2100;
    - everything else not negative, except leaderboard points (`pts_*`), which may be negative penalties.
  - **Only new or changed values are checked**, so older records with untidy values still save until that field is edited.
  - **Not checked:**
    - imports (Data Import, FTTH Import);
    - patches and migrate;
    - records the system writes itself (Location Ping, Trip 2, Trip Stop, Employee Timeline, Staff Monthly Performance, Team Monthly Cable, Salary Formula Viewer).
  - Fields that already have Frappe's own Phone / Email check keep it.
- **Reason:** User, 2026-12-22: "apply validation everywhere ... like number hoga toh number field ka validation and all to all fields".
- **Files or modules affected:**
  - `emp_tracking/field_validation.py` (new).
  - `emp_tracking/hooks.py` (`doc_events["*"]["validate"]`).
- **Testing (newsite.local):**
  - `py_compile` OK. The hook is registered.
  - Phone checker on 10 samples: valid forms accepted; `12345`, `abc`, `1234567890` and `+1 …` refused.
  - FTTH-41492, validator called directly, nothing saved:
    - unchanged record: OK;
    - good phone / pincode / lat-long / distance: OK;
    - bad phone, pincode, lat-long, negative distance and amount: refused, all listed together.
  - Negative leaderboard points: OK. Location Ping with speed -1: skipped.
  - **Not checked in the browser** (the message as shown on Save, the mobile app).
- **Pending items:**
  - All 84 FTTH Work Orders on newsite with a Pincode hold ODF / building names from the October sheet imports (e.g. "ODF Riya Avenue", "G5M"), not pincodes. They save until that field is edited; the values need cleaning.
  - Identifier fields (WO Number, HOTO / PO / Invoice No, Airtel INC No) have no fixed format and are not checked.
  - Main site needs a deploy.

## 2026-12-22: FTTH Work Order "Issue Type" shown as "Work Status / Issue"; Clear Site gets only progress choices

- **Summary:**
  - The field `issue_type` is labelled **Work Status / Issue**. Its hint now reads "Progress of the site (Completed / WIP / Yet to Start), or what is holding it". Fieldname, options and stored values are unchanged, so status, stage and dashboard logic are unaffected.
  - With Site Status **Clear Site**, the drop-down offers only Completed / WIP / Yet to Start / Cancelled. Changing Site Status to Clear Site clears a blocking value. A record opened with a saved blocking value keeps it.
- **Reason:** User, 2026-12-22, on a Clear Site showing "Issue Type: Completed": "if cleared site why site issue". The field carries the site's progress as well as its blocking issue (from the tracker's Suggestion column), so the old label read wrongly.
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (label, description).
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`set_issue_type_options`, `PROGRESS_ISSUE_TYPES`, `site_status` trigger).
- **Testing (newsite.local):**
  - `node --check` OK.
  - Doctype reloaded: the label reads "Work Status / Issue". The field's Property Setters are only permlevel / in_list_view, so none overrides the label.
  - The drop-down filter was **not checked in the browser**.
- **Pending items:**
  - 121 Clear Site work orders on newsite hold a blocking value from the import (43 Permission Issue A End, 30 Mail Approval Required, 30 OLT Pending, 17 Permission Issue B End, 13 Other, 11 B End Not RKBG, …). They are left as they are. Either their Site Status should be Issue Site, or the value should change, which is a decision for the user.
  - The Excel export column (`dashboards.py`) and the report column "Issue" keep their old names.
  - Main site needs a deploy and migrate.

## 2026-12-22: Demo Area Manager sees every Area Manager's complaints

- **Summary:** New setting **EVision Settings > Complaints & SLA > Demo Area Manager** (a User). That login sees every complaint that has an Area Manager (Login), whoever it is, plus any it created, in lists, reports and NOC dashboards, and can open them. Every other Area Manager still sees only their own complaints (2026-12-18 rule). Master Data lists are not widened.
- **Reason:** User, 2026-12-22: "in complaint if assign to any area manager also show that in demo area manager".
- **Files or modules affected:**
  - `emp_tracking/area_manager_access.py` (new `is_demo_manager`; `complaint_conditions`, `complaint_permission`).
  - `emp_tracking/emp_tracking/doctype/evision_settings/evision_settings.json` (new field `demo_area_manager`).
  - `emp_tracking/emp_tracking/doctype/evision_settings/evision_settings.py` (`DEFAULTS`).
- **Testing (newsite.local):**
  - `py_compile` and JSON load OK.
  - Doctype reloaded, and Demo Area Manager set to `areamanager@demo.local` (left set). Complaints seen by that login: 1 before, 3 after (all 3 complaints with an Area Manager). `pune.areamanager@example.com` still sees only their own 1. Opening another manager's complaint as the demo login is allowed.
  - Not checked in the browser.
- **Pending items:**
  - Main site: deploy and migrate, then set Demo Area Manager to `test.areamanager@example.com`.
  - On newsite only 3 of 28,667 complaints have an Area Manager (Login), so the demo login sees only those. A complaint with no Area Manager set is not shown.

## 2026-12-22: "Download KMZ" on the FTTH Work Order

- **Summary:** A **Download KMZ** button on the work order form, and another on the Route Map beside "Edit KMZ route". Both download the saved Route Map as a `.kmz` file: A end and B end pins, the planned / road route and the work order's KMZ Route, in the form's colours. The file is named `<work order> <A end> to <B end>.kmz`. The buttons show on saved work orders that have a Route Map, to anyone who can open the work order. With unsaved changes, the user is asked to save first.
- **Reason:** User, 2026-12-22: "give option to download kmz".
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (new `download_kmz`, `KML_LINE_STYLES`).
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`ftth.download_kmz`, the Route Map button in `ftth.route_edit_button`, the form button).
- **Testing (newsite.local):**
  - `node --check` OK.
  - Server script: FTTH-33881 gave `FTTH-33881_Platinum_Square_to_I9H.kmz` (zip with `doc.kml`), and the KML parses: 2 pins, 2 lines. A work order with no Route Map is refused with a message.
  - **Not checked in the browser** (button placement, the actual download, opening the file in Google Earth).
- **Pending items:** Hard refresh, then try it on a work order. To reach the main site it needs a deploy.

## 2026-12-21: Fiber Team can upload the Route Video before the Area Manager sends the work order

- **Summary:**
  - The "Fiber Team photos & route video" section shows as soon as a Fiber Team is chosen. Before, it waited for the Fiber Work stage (same day's stage-tabs change).
  - Uploading the Route Video at **Fiber Team Assignment** now also saves at once and sends the work order to the Area Manager (Splicer Assignment, or Splicing with a Splicer chosen), as at Fiber Work. At Fiber Team Assignment the next step has the same owner, so the stage used to move on silently while the work order stayed unsent and nobody was told. Now it is marked sent.
- **Reason:** User, 2026-12-21, logged in as Fiber Team: "why not able to upload video?". FTTH-41492 was still at Fiber Team Assignment: the Area Manager chose the team (Amrut Rathod) but never sent it, so the video section was hidden.
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`BLOCK_ALSO_WHEN`, `show_stage_tabs`, `route_video` trigger).
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`auto_send_splicer`).
- **Testing (newsite.local):**
  - `py_compile` and `node --check` OK.
  - As fiberteam@demo.local, with bell / WhatsApp stubbed, then rolled back: FTTH-41492 with the Route Video saved → Splicer Assignment by Area Manager, stage sent 1, bell to areamanager@demo.local, WhatsApp, and the "Sent" message. After the rollback it is unchanged (Fiber Team Assignment, no video).
  - The upload itself in the browser was not tried.
- **Pending items:**
  - Hard refresh, then upload on FTTH-41492 as the Fiber Team.
  - Two "Error Attaching File" entries in the Error Log (17:39 / 17:40, Administrator, `test-route.mp4`) came from the earlier rolled-back test script, which used a file path that does not exist. They are not real errors.

## 2026-12-21: Fiber Team "Contacts & site files" card removed

- **Summary:** The card added earlier the same day at the top of the Fiber & Splicing tab is removed (`wo_fiber_info_card`). It showed WO Received Date, the contacts, Vendor number, A / B End photos and KMZ.
  - The Fiber Team still sees on the Details tab: contact person name / number (GIS / Node), Area Manager name / number, Company Engineer name / number, and the Vendor.
  - The work order's "Created" date and time stays in the header for everyone.
- **Reason:** User, 2026-12-21: "remove this" on a screenshot of the card; asked what to remove, chose "Whole card".
- **Files or modules affected:** `emp_tracking/public/js/ftth_work_order.js`.
- **Testing:** `node --check` OK. Nothing else in the code calls the card function. **Not checked in the browser.**
- **Pending items:**
  - The Fiber Team view no longer shows the A / B End photos, the KMZ or the Vendor's phone number. Those were only in the card, because Location & Survey and Distance & RFS stay hidden for the Fiber Team.
  - Hard refresh.

## 2026-12-21: Route Video sends the work order back to the Area Manager; "Created" date and time for everyone

- **Summary:**
  - **Route Video → Area Manager:**
    - At Fiber Work, uploading the Route Video saves the work order at once (form).
    - On that save the server sends it on, like the Send button: to Splicer Assignment (Area Manager), or to Splicing if a Splicer is already chosen.
    - It only does so when the fiber work is complete (Fiber ID or both reading snaps, plus the video).
    - The Area Manager(s) get the bell / WhatsApp, and the Fiber Team sees "Sent: Route Video uploaded … was sent to …".
    - Without the video, a Save keeps the work order at Fiber Work, as before.
  - **"Created <date time>"** of the work order is shown in the form header for every user (was only on the Fiber Team card, whose row is removed).
- **Reason:** User, 2026-12-21: "give Fiber team to upload the video, and once they will upload the video, send it back to area manager. that created on date should be for everyone."
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`auto_send_splicer`, `on_update` message).
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`route_video` trigger).
  - `emp_tracking/public/js/ftth_work_order.js` (`wo_hero`, `wo_fiber_info_card`).
- **Testing (newsite.local):**
  - `py_compile` and `node --check` OK.
  - Script with bell / WhatsApp stubbed, then rolled back. FTTH-33928 was taken to Fiber Work with a Fiber ID:
    - a Save without the video kept it at Fiber Work, and nobody was told;
    - with the Route Video, a Save moved it to Splicer Assignment by Area Manager (stage sent 1), with a bell to the three Area Manager logins, the WhatsApp and the "Sent" message.
  - The automatic save on upload, the header date and the Fiber Team's upload itself were **not checked in the browser**.
- **Pending items:**
  - Hard refresh.
  - Check with fiberteam@demo.local on a work order at Fiber Work. None is at that stage on newsite now.
  - Deploy on the main site.

## 2026-12-21: Mobile app lists the splicing team's work orders at every open stage

- **Summary:**
  - `ftth/field_app.get_my_work_orders` now returns the person's work orders at every stage except Closed and Cancelled, not only Splicing.
  - Each row has `phase`:
    - `now`: Splicing, photos can be added;
    - `upcoming`: before Splicing;
    - `done`: past Splicing.
  - Each row also has `can_upload` (Splicing only).
  - Order: Splicing first, then upcoming, then done; newest first within each. Limit 200.
  - `work_order_photo` still refuses photos outside Splicing (unchanged).
  - The phone push is still sent only when a work order reaches Splicing.
  - App side: see the app's CHANGELOG.
- **Reason:** User, 2026-12-21 (in another Claude session, handed over here): "iss mein i also want wo ka splicer assign kia hua task" and "show all stages". On newsite RKBG-MID-00049 is Splicer 1 on FTTH-33697, which is at Survey, so the app showed nothing.
- **Files or modules affected:** `emp_tracking/ftth/field_app.py`.
- **Testing (newsite.local):**
  - `py_compile` OK.
  - RKBG-MID-00049: 1 work order, FTTH-33697 (Survey, upcoming, can_upload 0).
  - RKBG-MID-00056: 9 work orders, all at AT & HOTO by Accounts (done).
  - RKBG-MID-00048: none.
  - Not run on the main site.
- **Pending items:**
  - FTTH-41270, used in this morning's tests, was deleted on newsite at 2026-12-21 16:08:17 as Administrator (Deleted Document 3vvnjkb1ls; logs/worker.log shows the delete_dynamic_links job that follows a delete). Not by these changes or their test scripts, which only saved and rolled back. A restore was tried and refused: WO 158410 had been made again as FTTH-41492 (16:24, projecthead@demo.local). User's decision, same day: keep FTTH-41492, do not restore FTTH-41270.
  - Work orders with no stage are not listed.
- **Later the same day:** the list also returns `creation`, so the app shows when each work order was made in the system (date and time; see the app's CHANGELOG).

## 2026-12-21: Contact person name and number in the GIS / Node section

- **Summary:** Customer Person Name and Customer Contact No (the MWO's site contact person) moved from the "End location (A end)" section (Location & Survey tab) to the **GIS / Node** section on the first tab, middle column under Manager (Login). Same fields, values and permissions. Only their place on the form changed.
- **Reason:** User, 2026-12-21, on a screenshot of GIS / Node: "here add na contact person name and number".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json` (field_order, modified).
- **Testing (newsite.local):** JSON parses. `bench reload-doctype "FTTH Work Order"` ran; DocField order is now manager_user (33), customer_person_name (34), customer_contact_no (35), cb_gis2 (36). No Customize Form Property Setter overrides the order. **Not looked at in the browser.**
- **Pending items:** the main site gets it on migrate after deploy.

## 2026-12-21: Fiber Team sees the Details tab, contacts, A / B photos, KMZ and WO dates

- **Summary:**
  - The Fiber Team view (a user whose only work role is Fiber Team) now also shows the **Details** tab, as the Area Manager sees it, and additionally the Area Manager's name and number. The Area Manager (Login) field stays hidden.
  - New **"Contacts & site files"** card at the top of the Fiber & Splicing tab, read-only:
    - when the work order was created (and its WO Received Date, when filled in);
    - contact person (Customer Person Name / Contact No);
    - Area Manager, Vendor (OH Vendor, number from its record) and Company Engineer, each with a tap-to-call number;
    - the A End / B End photos (open full size);
    - the KMZ file and KMZ Route (with length).
  - These fields sit on tabs the Fiber Team view hides (Location & Survey, Distance & RFS), so they are shown in the card instead of opening those tabs.
- **Reason:** User, 2026-12-21:
  - "fiber team show details tab ka info jo area manager ko dikh raha tha";
  - "for fiber team, show name and mobile number of contact person, area manager, IBD team and engineer person. Also show them A and B photo and KMZ";
  - "wo kab create kiya uski bhi date chahiye".
- **Files or modules affected:** `emp_tracking/public/js/ftth_work_order.js` (`wo_fiber_team_view`, `FIBER_SHOWN`, `wo_fiber_info_card`).
- **Testing:**
  - `node --check` OK.
  - Read access checked in `ftth_stages.py`: the Fiber Team reads field levels 0–4 (all fields used here are on levels 0–2) and has read on OH Vendor (LINKED_DOCTYPES).
  - **Not checked in the browser** with a Fiber Team login.
- **Pending items:**
  - Hard refresh (Ctrl+Shift+R).
  - Check as fiberteam@demo.local.
  - Deploy on the main site.

## 2026-12-21: FTTH work order form shows a stage's tabs only once the work order gets there

- **Summary:**
  - **Fiber & Splicing** tab: from Fiber Team Assignment.
    - Fiber Team photos & route video: from Fiber Work.
    - Splicing teams: from Splicer Assignment.
    - Splicing photos: from Splicing.
  - **Distance & RFS** tab: from Final Details.
  - **Billing** tab: from AT & HOTO, and still for Accounts only.
  - **Always shown:** Location & Survey, Site Status & Issues, History.
  - **Data always shows:** a tab or section that already has data a person entered shows at any stage (old imported rows, cancelled work orders), so filled-in data is never hidden. KMZ Route and Fiber Type are filled in automatically, so they don't count.
  - The Area Manager / Fiber Team views in `public/js/ftth_work_order.js` still hide their tabs on top of this (that script runs after the doctype script).
  - Screen-only, like the existing role views.
- **Reason:** User, 2026-12-21: "next tabs should not be visible if it is not needed or needed in next stage".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`STAGE_BLOCKS`, `AUTO_FILLED`, `block_has_data`, `show_stage_tabs`, `refresh`).
- **Testing (newsite.local):**
  - `node --check` OK.
  - The same rule run in Python over every work order on newsite: before Final Details, Distance & RFS still shows on 103 work orders at Survey (old rows with a Final Distance) and on 2 cancelled ones. Fiber & Splicing shows on 29 at Survey (old rows with splicers). Billing shows on 2 at Survey (AT Status set).
  - Without the auto-filled exclusion, Distance & RFS would have shown on 373 work orders at Survey.
  - **Not checked in the browser**, for any role.
- **Pending items:**
  - Hard refresh (Ctrl+Shift+R).
  - Check on the form as Area Manager, Fiber Team, Splicing Team, Project Head and Accounts.
  - Deploy on the main site.

## 2026-12-21: FTTH work order: no "Send to ...?" popup after Save; the Send button asks instead

- **Summary:**
  - Saving a work order no longer opens the "Saved — Send to Area Manager now?" popup that came in on 2026-12-17.
  - Clicking the **Send to … / Move to …** button now asks first ("Send to Area Manager? Work order FTTH-… will move to: …") with **Send to …** / **Cancel**. Cancel leaves the work order unsent, and the button stays.
  - The mail question after the first save of a new work order is unchanged.
  - Saving with a Splicer still sends automatically (same day's change).
- **Reason:** User, 2026-12-21, on the popup for FTTH-41492: "it should not ask for it but when clicked on send to area manager then ask confirmation".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`confirm_send` replaces `ask_send_after_save`; `after_save`).
- **Testing:** `node --check` OK. No references to the removed function are left in the code. **Not checked in the browser.**
- **Pending items:**
  - A hard refresh (Ctrl+Shift+R) may be needed for the browser to load the new form script.
  - Deploy on the main site.

## 2026-12-21: FTTH work orders in the mobile app for the splicing team

- **Summary:**
  - New `ftth/field_app.py`, used by the EmployeeTracker app:
    - `get_my_work_orders(employee)`: work orders at "Splicing by Splicing Team" where the employee is on the splicing team (Splicer 1-4, Assistant Splicer 1-4 or the sheet's Assistant Splicer). The person is found through Field Staff → Employee.
    - `work_order_photo(work_order, employee, end)`: Splicing Snap A or B End from the phone. The person and the stage are checked first, and the photo is re-encoded like the complaint photos. Once both photos are in, the work order is sent on to Final Details, as the Send button would, and the Project Heads are told.
    - `push_to_splicers(doc)`: phone push to the team's employees when a work order reaches Splicing. Called from `ftth_stages.on_update`, next to the WhatsApp.
  - App side (list on the Complaints tab, photo sheet, badge, push tap): see the app's CHANGELOG.
- **Reason:** User, 2026-12-21: "see assign to them but it is not showing on app" (FTTH-41270, Splicer Aakash Babu Nawadi, Assistant Splicer Aditya Manjare). The app only listed complaints. The user chose "list + upload photos".
- **Files or modules affected:** new `emp_tracking/ftth/field_app.py`; `emp_tracking/ftth_stages.py` (`on_update`).
- **Testing (newsite.local):**
  - `py_compile` OK.
  - Script with bell / WhatsApp / push stubbed, then rolled back (the test photo files were removed from disk):
    - FTTH-41270 saved to Splicing.
    - The list gives it to RKBG-MID-00049 as "Splicer 1" and to RKBG-MID-00056 as "Assistant Splicer 1", and nothing to RKBG-MID-00048.
    - A photo from RKBG-MID-00048 is refused.
    - Photo A keeps the stage. Photo B moves it to Final Details by Project Head and the Project Heads get the bell.
    - Both uploads leave a comment.
  - Over HTTP as the app's API user (mobileapp@newsite.local), `get_my_work_orders` answers: 0 rows, as FTTH-41270 is not at Splicing yet.
  - Push: neither employee has an app token on newsite, so no real push was tried.
  - Not run on the main site.
- **Pending items:**
  - Deploy and migrate on the main site, plus a new app build (see the app's CHANGELOG).
  - Someone added to the team while the work order is already at Splicing gets no push. They see it in the app list on the next refresh.
  - Splicing photos uploaded from the app are public files, like the complaint photos, so the app can show them without a login.

## 2026-12-21: Splicer assignment is sent on Save

- **Summary:**
  - A work order at "Splicer Assignment by Area Manager" moves to "Splicing by Splicing Team" as soon as it is saved with a Splicer, and is marked sent. No "Send to Splicing Team" click is needed.
  - The same people are told as with the button: the Splicing Team login(s) in the bell, and the splicers on WhatsApp.
  - A "Sent" message after the Save says who it went to.
  - Every other hand-over still waits for the Send button. A work order that would jump past Splicing (splicing photos already in) is not sent automatically either.
- **Reason:** User, 2026-12-21: "I assigned a complaint to a splicer but he did not get assigned" (it was work order FTTH-41270, saved with a Splicer but never sent), then "make splicer assignment send automatically on save".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`auto_send_splicer`, `on_update`).
- **Testing (newsite.local):**
  - `py_compile` OK.
  - Saved FTTH-41270 as Administrator in a script, with WhatsApp and bell notifications replaced by stubs, then rolled back. Result: stage → Splicing by Splicing Team, stage sent = 1, a bell for splicing@demo.local, WhatsApp to the two splicers' numbers, and the "Sent" message.
  - A second Save sent nothing more. After the rollback the work order is unchanged.
  - Not checked in the browser. Not run on the main site.
- **Pending items:**
  - FTTH-41270 on newsite is still at Splicer Assignment: one Save (or the Send button) now sends it.
  - Deploy on the main site.

## 2026-12-21: FTTH Status follows the same rules as Stage

- **Summary:**
  - Status "Fiber Laid" now uses the same check as the Stage's Fiber Work step: a Fiber ID **or** both reading snaps. Work orders created since 2026-12-04 also need the Route Video. Before, Status needed a Fiber ID.
  - Status "Splicing Done" uses the same check as the Splicing step: both splicing photos (older work orders: the tick).
  - Saved work orders are recalculated by a one-time patch. Only the status column is written; "modified" is not changed and nobody is notified.
- **Reason:** User, 2026-12-21: "why the status is still on survey then?" FTTH-41270 had both reading snaps and the Route Video but no Fiber ID, so Stage had moved to Splicer while Status stayed on Survey.
- **Files or modules affected:** `emp_tracking/ftth/logic.py` (`compute_status`), new `emp_tracking/ftth/patches/recalc_status.py`, `emp_tracking/patches.txt`, `emp_tracking/ftth/tests/test_logic.py`.
- **Testing (newsite.local):**
  - `py_compile` OK. `python -m unittest emp_tracking.ftth.tests.test_logic`: 22 tests OK, including new cases for FTTH-41270 (reading snaps + video → Fiber Laid), Fiber ID without video on a new work order (→ Survey) and an old work order with Fiber ID only (→ Fiber Laid).
  - A dry run over 3013 work orders found 1 change: FTTH-41270, Survey → Fiber Laid. `bench run-patch` changed that 1 row; it now shows Fiber Laid / Splicer Assignment by Area Manager, and the patch is in the Patch Log.
  - Not checked in the browser. Not run on the main site.
- **Pending items:**
  - Deploy and migrate on the main site; the patch runs there on migrate. A read-only preview through the main site's API (new `compute_status` run locally on its 3013 work orders) found 0 statuses to change, so there the fix only affects work orders saved from now on.
  - A new work order with a Fiber ID but no Route Video now shows Survey, not Fiber Laid, matching its Fiber Work stage. None on newsite are affected.

## 2026-12-21: noc_access.py restored (complaint lists were failing)

- **Summary:** `emp_tracking/noc_access.py` was empty (0 bytes, last changed 2026-12-19 17:25, cause unknown). Its content was put back unchanged from the last known copy (read 2026-12-19), with a change-log line in the file.
- **Reason:** hooks.py calls `noc_access.complaint_conditions` for every Complaint Information list. With the file empty, every list failed with "module 'emp_tracking.noc_access' has no attribute 'complaint_conditions'". The user found it as "complaint assigned to RKBG-MID-00049 not showing in app": the app's Complaints tab got this error. NOC Summary and Team Map (`block_noc_executive`) were affected too.
- **Files or modules affected:** `emp_tracking/noc_access.py`.
- **Testing (newsite):**
  - `py_compile` OK.
  - The app's own call with the app's API user returns CMP-2611-34943 (Assigned to Maintenance Team) for RKBG-MID-00049; before the fix it gave the error above.
  - Not checked on the phone or in the desk.
- **Pending items:**
  - The file is not in git (untracked), so the next accident has no copy to restore from. Commit it when committing is wanted.
  - The cause of the emptying was not found.

## 2026-12-19: MP4 uploads allowed

- **Summary:**
  - MP4 is added to System Settings → Allowed File Extensions, so the work order's Route Video (and any other attachment) can be an .mp4.
  - Done by a patch, so the main site gets it on migrate. An empty list (all types allowed) is left alone.
- **Reason:** User, 2026-12-19: "allow mp4 in video". The list had only images, PDF, Office files, KMZ/KML, TXT, JSON and ZIP.
- **Files or modules affected:** new `patches/allow_mp4_upload.py`, `patches.txt`.
- **Testing (newsite.local):** `py_compile` passed. `bench run-patch` ran and logged in Patch Log; the setting now ends with MP4. No video was uploaded through the browser.
- **Pending items:**
  - Upload size is still 25 MB (Frappe's default, as System Settings Max File Size is empty); nginx allows 50 MB. Longer route videos may be refused.
  - Other video types (e.g. .mov from iPhones) are not added.
  - Deploy and migrate on the main site.

## 2026-12-19: "Move to Fiber Work" instead of "Send to Fiber Team" for the Fiber Team

- **Summary:**
  - When the person who owns the next stage opens a work order that has not been sent to them yet, the button and the popup after Save now say "Move to <step>" (e.g. "Move to Fiber Work") instead of "Send to <themselves>".
  - Example: FTTH-41270. The Area Manager filled the Survey Distance at 17:12 but did not press Send, and the Fiber Team login (fiberteam@demo.local, team Amrut Rathod) then saved it.
  - The work order can still move on, so it does not stay stuck if the sender forgot.
  - The confirmation leaves out the person who pressed it, and is titled "Moved" when nobody else is told.
- **Reason:** User, 2026-12-19: "im logged in as fiber team why it is asking like this?"
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.js` (`send_label`, `send_work_order` title), `ftth_work_order.py` (`send_to_next_stage` "to" without the sender).
- **Testing:** `node --check` and `py_compile` passed. Not browser-tested; no Send run (it notifies and WhatsApps).
- **Follow-up, same day (user: "yes skip the whatsapp when team moves it"):**
  - `ftth_stages.stage_mobiles` leaves out the sender: their own login's mobile, any number matching it (compared by the last 10 digits, new `digits_tail`), and the Fiber Team's Contact No when the sender is that team's login.
  - So the team gets no WhatsApp when it moves the work order itself. Others are still told as before.
  - Tested on newsite with a dummy team number, rolled back, no message sent: FTTH-41270 at Fiber Work gives no number when moved by fiberteam@demo.local, and the team number when moved by areamanager@demo.local. `py_compile` passed.
- **Pending items:** Deploy to the main site.

## 2026-12-19: Route Video Taken cannot be ticked by hand

- **Summary:**
  - "Route Video Taken" on the OverHead work order is now read-only. It still ticks itself when the Route Video is uploaded (form trigger and `logic.derive`).
  - Imports still fill it from the sheet, since read-only only affects the form.
  - A hand tick never moved the stage (only the uploaded video does), and on new work orders the server already cleared a tick without a video.
- **Reason:** User, 2026-12-19: "if get ticked automatically then why able to tick by user?"
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.json` (route_video_done `read_only`, modified bumped).
- **Testing:** JSON parse and `reload_doc` on newsite; the DocField reads back read_only = 1. The only Property Setter on the field is permlevel 3, which does not conflict. Not browser-tested.
- **Follow-up, same day:**
  - "Splicing Snaps A & B" is read-only on new work orders too (created from 2026-12-04, not imported; `proof_files_required`). There it ticks itself only from both splicing photos, as `logic.derive` already enforced on save.
  - Older and imported work orders keep the hand tick, which alone finishes Splicing there.
  - User: "yes lock splicing snaps for new work orders".
  - File: `ftth_work_order.js` (`lock_stopped_entry`).
  - Testing: `node --check` passed and the 22 logic unit tests passed. Not browser-tested.
- **Pending items:** Deploy to the main site.

## 2026-12-19: Survey Distance required before choosing the Fiber Team

- **Summary:**
  - **Form:** On the OverHead work order, Fiber Team stays locked until Survey Distance (m) is filled. It opens as soon as a distance is typed. Its description now reads "Opens once the Survey Distance is filled."
  - **Server:** Setting or changing a Fiber Team without a Survey Distance is refused ("Fill the Survey Distance (m) first, then choose the Fiber Team.").
  - **Existing work orders:** those that already have a team but no distance (e.g. FTTH-41270, imports) still save as they are, and their team can still be changed once a distance is given. Imports are not checked.
- **Reason:** User, 2026-12-19: "make survey distance required before choosing fiber team". Without the distance the work order stays at Survey and cannot be sent to the team.
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.py` (`validate_fiber_team_after_survey`), `ftth_work_order.js` (`lock_fiber_team`, `survey_distance` trigger, call in `lock_stopped_entry`), `ftth_work_order.json` (fiber_team description, modified bumped).
- **Testing (newsite.local, rolled back):** on FTTH-41270:
  - re-saving unchanged (team, no distance) saved;
  - changing the team with no distance was refused with the message above;
  - Survey Distance 120 + team saved (stays at Survey, unsent, until Send).
  - Syntax checks and `reload_doc` passed. Lock not browser-tested.
- **Pending items:** Deploy to the main site.

## 2026-12-19: Notice when Survey Distance is missing

- **Summary:**
  - A work order stays at "Survey by Area Manager" until Survey Distance is filled, even with a Fiber Team chosen, so no "Send to Fiber Team" button shows.
  - The form now says so in an orange notice at Survey ("Fill the Survey Distance (m) ... then you can send it to the Fiber Team").
  - The Survey Distance description now also says it is needed to finish the Survey; it used to mention only the Distance Issue case.
  - The workflow rule itself is unchanged.
- **Reason:** User, 2026-12-19: "why no button to send to fiber team?" On FTTH-41270 the Area Manager had chosen Fiber Team Amrut Rathod, but Survey Distance was 0.
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.js` (`survey_distance_notice`, called in refresh), `ftth_work_order.json` (survey_distance description, modified bumped).
- **Testing:** `node --check` and JSON parse passed; `reload_doc` on newsite, and the new description reads back from DocField. Not browser-tested.
- **Pending items:** Deploy to the main site.

## 2026-12-19: First Save asks "Send to Area Manager?" before the mail

- **Summary:**
  - The first Save of a new work order now opens the "Send to Area Manager?" popup first.
  - Once that step is over (sent and the "Sent" confirmation closed, Later, or closed), the "Send this work order by mail?" question follows.
  - Before, the first Save asked only about the mail. The Project Head never got the Send step there, so the work order stayed unsent and no "Sent" confirmation came. Example: FTTH-41269, created by projecthead@demo.local, still unsent at Survey by Area Manager.
- **Reason:** User, 2026-12-19: "why no confirmation after sending to area manager from project head?"
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.js` (`after_save`, `ask_send_after_save(frm, on_done)`, `send_work_order` returns its message dialog).
- **Testing:** `node --check` passed; confirmed that Frappe 16's `frappe.msgprint` returns its dialog. Not browser-tested; no Send was run (it notifies and WhatsApps people).
- **Pending items:** FTTH-41269 is still unsent; its "Send to Area Manager" button is still there for the Project Head. Deploy to the main site.

## 2026-12-19: No "Send to Area Manager" for the Area Manager

- **Summary:**
  - A work order saved but never sent (e.g. FTTH-41268, created by the Project Head without pressing Send) offered "Send to Area Manager" to whoever opened it, including the Area Manager.
  - Now that first-send button, and the popup after Save, are hidden from the people the Send would notify: the work order's own Area Manager login (or any Area Manager when none is set). The same applies to the other stage owners (Project Head, Fiber Team, Splicing Team, Accounts).
  - Buttons that move the work order to someone else (e.g. "Send to Fiber Team") are unchanged. Administrator still sees the button.
- **Reason:** User, 2026-12-19: "i logged in as area manager still it is asking should i send to area manager?"
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.js` (`send_label`, new `is_stage_owner` / `OWNER_ROLES`).
- **Testing:** `node --check` passed. On newsite, FTTH-41268's Area Manager login is areamanager@demo.local, so the rule hides the button for that user. Not browser-tested.
- **Pending items:**
  - The work order stays marked unsent until its next Send (e.g. to the Fiber Team); nobody gets a notification meanwhile, which is right, as the Area Manager already has it open.
  - Deploy to the main site.

## 2026-12-19: Work order splicers from Employees by Designation

- **Summary:**
  - **Drop-downs:**
    - Splicer 1–4 now list only Field Staff whose linked Employee has Designation **Splicer**.
    - Assistant Splicer 1–4 list only **Assistant to the Splicer** (or "Assistant Splicer").
    - Only active Employees and active Field Staff are listed (`field_staff_sync.splicer_query`).
    - Before, they listed any Field Staff whose Role was Splicer / Assistant Splicer / Rider, so an Assistant Splicer could be picked as Splicer.
    - Each person shows their Employee ID (e.g. RKBG-MID-00049) under the name instead of the Field Staff STF number, and can be searched by Employee ID or full Employee name (user asked the same day: "it is actual employee code"). Tested on newsite: the list shows RKBG-MID IDs; "00049" finds Aakash Babu Nawadi and "Chaitanya" finds Chetan Kadam.
  - **Field Staff kept from Employees (new `emp_tracking/field_staff_sync.py`):**
    - Every active Employee with one of those designations has a Field Staff linked to them. The sync takes the first of these that applies: the one already linked, an unlinked one with exactly the same name, or a new record.
    - Role follows the designation, and Contact No is filled when empty.
    - A leaving Employee's Field Staff becomes inactive.
    - Runs on every Employee save (hooks.py `on_update`) and once for everyone (patch `field_staff_from_employees`).
- **Reason:** User, 2026-12-19: "it should take employee only whose designation is splicer". Asked, the user chose "Employees with Designation Splicer". On the main site only 3 of the 18 Splicer Employees had a Field Staff record, so the sync is needed to fill the list.
- **Files or modules affected:**
  - New `field_staff_sync.py` and `patches/field_staff_from_employees.py` (+ `patches.txt`).
  - `hooks.py` (Employee `on_update`), `ftth/doctype/ftth_work_order/ftth_work_order.js`.
- **Testing (newsite.local):**
  - Backup taken; `py_compile` and `node --check` passed; `bench migrate` ran the patch with no errors.
  - All 35 active Splicer / Assistant to the Splicer Employees now have a linked Field Staff: 6 linked to existing records by name, 29 new.
  - The Splicer drop-down gives 18 people and the Assistant drop-down 17. Aditya Manjare (Assistant to the Splicer) is no longer in the Splicer list.
  - No sync errors in the Error Log.
  - Not browser-tested.
- **Pending items:**
  - Deploy to the main site and run `bench migrate` there; the patch creates its Field Staff for that site's Employees. The data clean-up below was a one-off on newsite and must be repeated on main after checking its records.
- **Data clean-up (newsite.local only, same day, user approved "merge them and deactivate the junk ones"):**
  - Backup taken first (`20261219_163726-newsite_local-database.sql.gz`).
  - Merged five old short-name Field Staff into the Employee-linked ones with Frappe's merge (all links moved, old record removed): Akash navadi → Aakash Babu Nawadi, Akshay Chavan → Akshay Rajesh Chavan, Gaurav Thorat → Gaurav Makarand Thorat, Shambhuraj Khilare → Shambhuraj Shamrav Khilare, Shekar Charhate → Shekhar Suresh Charhate. Work-order counts were unchanged by each merge (1, 3, 3, 8, 5).
  - Set 30 junk Field Staff inactive: 25 import status texts used as "Riders" (e.g. "Permission issue A end", "WIP", "Completed") and 5 vendor names (DM ENTERPRISES, EVISION TELEINFRA, NILAM ENTERPRISES, OM ENTERPRISES, RJ TELECOM). Not deleted, so existing work orders still show them.
  - Abhishek Ghodkhe (real name, no Employee link) was left active.
  - Then, after the user confirmed they are the same person, merged Rutvik Kakade → Rutik Nana Kakade (backup `20261219_163903-newsite_local-database.sql.gz` first). Its 1 work order now shows Rutik Nana Kakade.

## 2026-12-19: Billing Dashboard for Accounts only

- **Summary:**
  - The OverHead Billing Dashboard now opens only for System Manager, Accounts User and Accounts Manager. Before, it was open to everyone allowed except Project Head.
  - Three places enforce it:
    - the page's own roles (`oh_billing_dashboard.json`), which also drops it from everyone else's sidebar;
    - the server (`dashboards.billing_denied()` now allows only `BILLING_ROLES`, so the board's data and Excel are refused);
    - the page script, which shows "The Billing Dashboard is for Accounts only." and opens the Sites Dashboard instead.
  - Taken away from FTTH Manager, FTTH User, Area Manager and Management.
- **Reason:** User, 2026-12-19: "make billing dashboard accounts only too", following the work order's Billing tab.
- **Files or modules affected:** `ftth/dashboards.py`, `ftth/page/oh_billing_dashboard/oh_billing_dashboard.json`, `oh_billing_dashboard.js`.
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed.
  - `bench migrate` synced the page roles (System Manager, Accounts Manager, Accounts User); no "Role Permission for Page" record adds others.
  - Checked users:
    - projecthead@demo.local and seniormanager@demo.local (Project Head + FTTH Manager): page not permitted, data refused;
    - finance@demo.local (Accounts User) and Administrator: allowed.
  - Not browser-tested.
- **Pending items:** Deploy to the main site and run `bench migrate` there.

## 2026-12-19: AT & HOTO stage goes to Accounts; Survey Distance with Distance Issue

- **Summary:**
  - **AT & HOTO stage:**
    - The stage "AT & HOTO by Project Head" is now **"AT & HOTO by Accounts"**, and its owner is Accounts.
    - `stage_users` notifies Accounts User / Accounts Manager instead of Project Heads, by bell and WhatsApp.
    - Final Details → AT & HOTO now needs Send, because the work order goes to someone else. AT & HOTO → Billing stays with Accounts, so it moves on Save.
    - Renamed in the Stage options, `logic.STAGE_AT_HOTO` / `STAGE_OWNERS`, `ftth_stages`, the form's `STAGE_OWNERS` / `get_next_stage` / `KMZ_APPROVAL_STAGES`, the stage tracker, the list colours (now cyan, like Billing) and the unit tests.
    - The patch `ftth/patches/at_hoto_to_accounts` renames the stage on saved work orders.
  - **Survey Distance with Distance Issue:**
    - Survey Distance (m) now sits right under Distance Issue (Final B End took its old place) and is marked required when Distance Issue is ticked (`mandatory_depends_on`).
    - The server refuses the save as well (`validate_distance_issue`). It only does so when the tick or the distance is being changed, and not on imports, so older ticked work orders without a distance still save.
- **Reason:** User, 2026-12-19: "yes send AT & HOTO stage to accounts" (answer to the question left open in the Billing change), and "if Distance Issue ticked then give Area manager Distance option". Asked, the user chose to use the existing Survey Distance instead of a new field.
- **Files or modules affected:**
  - `ftth/logic.py`, `ftth_stages.py`, `ftth/tests/test_logic.py`, new `ftth/patches/at_hoto_to_accounts.py` (+ `patches.txt`).
  - `ftth/doctype/ftth_work_order/ftth_work_order.json`, `ftth_work_order.py`, `ftth_work_order.js`.
  - `public/js/ftth_work_order.js`, `public/js/ftth_work_order_list.js`.
- **Testing (newsite.local):**
  - `py_compile`, `node --check` (3 scripts) and JSON parse passed.
  - `bench migrate` ran the patch: 1,406 work orders moved from "AT & HOTO by Project Head" to "AT & HOTO by Accounts", and no Number Card, Report or Property Setter still names the old stage.
  - `emp_tracking.ftth.tests.test_logic`: 22 tests OK.
  - FTTH-33926 (AT & HOTO) notifies 5 users, all with an Accounts role.
  - A save with Distance Issue ticked and no Survey Distance was refused with "Distance Issue is ticked: please enter the Survey Distance (m)" (rolled back).
  - Not browser-tested.
- **Pending items:**
  - Deploy to the main site and run `bench migrate` there.
  - The WhatsApp stage template shows the new stage name.
  - Reports or saved filters people made by hand on the main site were not checked for the old name.

## 2026-12-19: OverHead work order: History tab, cores, send confirmation, Billing for Accounts only, B end section

- **Summary:**
  - **History tab:**
    - A new History tab shows, by day, who did what and when: created, each Stage move (old → new), and every change, such as Vendor / Fiber Team / Splicer 1–4 / Assistant Splicer 1–4 assigned or reassigned.
    - Built from Frappe's Version log by `ftth/wo_history.get_work_order_history`.
    - Fields the system fills by itself are left out: route map, warnings, agings, effective distances, RFS year / month and the coordinate copies.
    - Fields the user may not read are left out too, so billing changes never show to non-Accounts.
    - Logins show as people's names.
  - **Connect From and Cores Required:**
    - Connect From (Primary / Secondary) is read from the MWO lines `Connect From Primary:- Y` / `Connect From Secondary:- Y`, by Extract & Fill and on save when empty.
    - Cores Required (read-only) is worked out on every save:
      - Primary: up to 64 HP = 1, 65–128 = 2, above 128 = 3;
      - Secondary: 1 core per 8 HP.
    - Rules in `logic.connect_from_message` / `logic.cores_required`.
  - **Send confirmation:** after "Send to …", a box says who it was sent to (the people `ftth_stages.stage_users` notifies) and the stage it is at now. `send_to_next_stage` returns `{stage, sent, to}`; before this, there was only a short toast.
  - **Billing tab for Accounts only:**
    - Levels 5 and 6 (the whole Billing tab, including AT & HOTO) are read and written only by System Manager / Accounts User / Accounts Manager (`BILLING_ROLES`, `read_denied`).
    - FTTH Manager / FTTH User lost them, as did everyone else.
    - The form hides the tab for anyone without one of those roles.
  - **B end section:**
    - B End Issue (tick = Yes) and New B End Location (shown only when ticked) moved from the Survey section into "B end (from Planning)".
    - The "Mail approval (Planning)" section is hidden from Area Managers who hold no Project Head / FTTH / System Manager role (form only).
- **Reason:** User requests of 2026-12-19:
  - "make history tab for overhead work order too";
  - the primary / secondary core rule ("if it is said connect from primary is yes, ... 64 home passes ... 1 core"; "If secondary yes, then 8 home passes is equal to 1 core"; above 128 = 3, chosen when asked);
  - "after clicking on sent to area manager it should give acknowledgement";
  - "dont show billing tab to anyone except accounts";
  - "here only give B end issue yes or no, if yes then new b end and dont show mail approval thing to area manager".
- **Files or modules affected:**
  - `ftth/wo_history.py` (new), `ftth/logic.py`, `ftth_stages.py`.
  - `ftth/doctype/ftth_work_order/ftth_work_order.json` (connect_from, cores_required, tab_history, history_html, field order, B End Issue label), `ftth_work_order.py`, `ftth_work_order.js`.
- **Testing (newsite.local):**
  - Backup taken, then `bench migrate` ran with no errors.
  - `py_compile`, `node --check` and JSON parse passed.
  - Rules: Primary 64 → 1, 65 → 2, 128 → 2, 129 → 3, 300 → 3; Secondary 8 → 1, 9 → 2, 17 → 3, 64 → 8; none / both marked → empty.
  - The sample MWO text from the main site gives Secondary.
  - A work order saved with that text and HP 100 got Secondary / 13 cores, and Primary / 2 (rolled back).
  - Permissions on levels 5 / 6:
    - Project Head, FTTH Manager, FTTH User, Area Manager and Fiber Team have read 0 / write 0;
    - Accounts User, Accounts Manager and System Manager have read 1 / write 1.
  - History: FTTH-01601 shows 6 events. The admin's history includes billing fields; projecthead@demo.local's does not.
  - `stage_users` gives names for the send confirmation.
  - Not run: an actual Send, since it would notify people and send WhatsApp messages.
  - Nothing was browser-tested.
- **Pending items:**
  - The "AT & HOTO by Project Head" stage still notifies Project Heads, who can no longer see AT & HOTO. Who should get that stage now?
  - The Billing Dashboard is still closed only to Project Head, not to everyone but Accounts.
  - B End Issue is still a tick box, not a Yes / No drop-down: 13 places use it as 0 / 1.
  - Older work orders get Connect From / Cores Required only when next saved, and only if their MWO text has the lines.
  - Deploy to the main site and run `bench migrate` there.

## 2026-12-19: No grey on the KMZ Map and NOC Map

- **Summary:**
  - **KMZ Map:**
    - Node colour palette: slate grey `#334155` is replaced by amber `#b45309`. Only the nodes that drew that grey change colour.
    - "Pole / Light" pins: grey `#64748b` → brown `#92400e`, both in the code defaults (`KM_PIN_TYPES`, `DEFAULT_PIN_TYPES`) and in the saved KMZ Map Settings row. The patch `kmz_no_grey` changes that row only if it still holds the old grey, so a colour someone chose is kept.
  - **NOC Map:**
    - "Closed late" complaint pins and their Index swatch: grey `#94a3b8` → pink `#be185d` (`NOC_CLOSED_LATE`, EVision Settings `MAP_INDEX`).
    - The patch `noc_map_no_grey` moves a saved EVision Settings > Maps row still on the grey. Without it, the old grey would count as a hand-picked colour, since it no longer matches the default.
- **Reason:** User, 2026-12-19: "dont use grey color", then "change the noc map grey too".
- **Files or modules affected:**
  - `emp_tracking/page/kmz_map/kmz_map.js`, `emp_tracking/doctype/kmz_map_settings/kmz_map_settings.py`.
  - `emp_tracking/page/noc_dashboard/noc_dashboard.js`, `emp_tracking/doctype/evision_settings/evision_settings.py`.
  - New `patches/kmz_no_grey.py` and `patches/noc_map_no_grey.py` (+ `patches.txt`).
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed.
  - `bench migrate` ran both patches with no errors. Pole / Light reads `#92400e`, and the NOC Map closed_late row reads `#be185d`.
  - Not browser-tested.
- **Pending items:**
  - Deploy to the main site and run `bench migrate` there.
  - Still grey on the NOC Map on purpose: people / crews not punched in (`#9ca3af`, meaning "inactive").
  - Still grey elsewhere: a status tone in `oh_tools.js` (not a map).

## 2026-12-19: Employee tracking screens switched off for now

- **Summary:**
  - New switch `EMP_TRACKING_OFF = True` in `workforce_dashboard/setup.py`, applied after every migrate by `apply_emp_tracking_switch()`. While it is on:
    - the Workforce Dashboard, Employee Performance and Employee Roster pages open for System Manager only, so they also drop out of everyone else's sidebar;
    - the WorkForce workspace is hidden;
    - Employee, Team Lead, HR Manager, HR User, Finance Manager and Management land on the desk home (`desk`) after login instead of the Workforce Dashboard. An empty home page would send them to the Helpdesk portal.
  - `make_home_pages()` follows the switch.
  - NOC Operations and OverHead Project share the "Emp Tracking" module and are untouched, as are the mobile app's APIs: no code checks these pages' permissions.
  - To bring the screens back, set the flag to `False` and migrate. The pages then reload their own roles from their JSON files.
  - Also fixed a stray `\` before `def after_migrate()` that had appeared in setup.py and would have stopped every migrate.
- **Reason:** User, 2026-12-19: "for now disable emp Tracking module". Asked, the user chose the employee tracking screens only, not the whole module, which would also block NOC and OverHead.
- **Files or modules affected:** `emp_tracking/page/workforce_dashboard/setup.py`.
- **Testing (newsite.local):**
  - `py_compile` passed.
  - The switch was run off, then on, in a rolled-back script:
    - off: the three pages have System Manager only and a non-System-Manager HR user is not permitted; WorkForce is hidden; the six roles go to `desk`;
    - on: the original roles, workspace and home pages all come back.
  - Then applied for real on newsite with `bench execute`.
  - Not browser-tested.
  - Not applied to the main site.
- **Pending items:** Deploy to the main site and run `bench migrate`.

## 2026-12-19: KMZ Map "Hide All" option and clearer lines on satellite

- **Summary:**
  - **Satellite view:**
    - Lines and pins get a thin white halo, so dark KMZ colours (e.g. navy routes) stand out on the photo. Their colours are unchanged.
    - Routes are drawn 1.8x thicker there (`KM_SAT_WEIGHT`: 3 → 5.4 px, down / affected 6 → 10.8 px), re-set when the base map changes (user: "make the satellite lines thicker too").
    - Node pins are 1.6x bigger there (`KM_SAT_NODE`: radius 8 → 12.8 px, with open complaints 11 → 17.6 px). All other pins are 1.5x bigger there (`KM_SAT_PIN`: radius 5 → 7.5 px, down / affected 6 → 9 px). User: "make the node pins bigger on satellite too", then "make the other pins bigger on satellite too".
    - Node labels (GIS code, "⚠ … open") are 15px bold there, raised above the bigger pin (user: "make the node labels bigger on satellite too").
    - The chosen base map (Street / Satellite) is remembered per browser.
  - **Hide All:**
    - The KMZ Map has a **Hide All / Show All** button, and the same link sits above "Map contents" (on the Group by row). Hide All takes every line, shape and pin off the map.
    - Each GIS node or KMZ folder then comes back with its eye icon, or by clicking its name, which also zooms to it.
    - While Hide All is on, items loaded later by a filter change stay hidden until shown.
    - Show All brings everything back, except pin types switched off in the Index.
    - The choice is not remembered after the page is reopened.
- **Reason:**
  - User, 2026-12-19: "give hide all nodes option in kmz map", then: "hide all means everything will be hidden and only when clicked on one particular node to unhide or clicked on unhide icon then show". An earlier version from the same day hid only node pins; it was replaced before release.
  - User, 2026-12-19: "when shifted to satellite view the lines are not visible properly".
- **Files or modules affected:** `emp_tracking/page/kmz_map/kmz_map.js`.
- **Testing:**
  - `node --check` passed.
  - Not browser-tested.
- **Pending items:** Check on the page in a browser; deploy to the main site. It is a page script, so it needs no migrate or asset build.

## 2026-12-19: Billing tab and data hidden from Project Head

- **Summary:**
  - FTTH Work Order's AT & HOTO and billing fields move to a new permission level 6:
    - at_status, at_paper_status, hoto_no, hoto_date, hoto_signature_status, hoto_distance, billing_year, is_billed, billing_section_name_view, final_amount;
    - the custom field custom_network_link.
  - Project Head is denied read on levels 5 and 6 (`LEVEL_READ_DENIED` in `ftth_stages.py`), and now writes levels 1–4 only.
  - The form hides the Billing tab for Project Head (unless the user is also System Manager), since rights from another role, such as FTTH Manager, would still let the fields be read.
  - Project Head can no longer fill AT & HOTO. FTTH Manager / FTTH User still can.
- **Reason:** User, 2026-12-19: "dont show billing data and tab to project head".
- **Files or modules affected:**
  - `ftth/ftth_stages.py`: FIELD_LEVELS, LEVEL_WRITERS, LEVEL_READ_DENIED, apply_field_levels, custom field permlevel.
  - `ftth/doctype/ftth_work_order/ftth_work_order.js`: `hide_billing_tab`.
- **Testing (newsite.local):**
  - `bench migrate` ran with no errors.
  - Project Head's DocPerms show levels 5 and 6 with read 0 / write 0.
  - As projecthead@demo.local:
    - the user reads levels 0–4;
    - hoto_date and final_amount come back empty, while rfs_date is visible;
    - a save leaves the billing values unchanged (rolled back).
  - seniormanager@demo.local (Project Head + FTTH Manager) still reads levels 5 and 6 server-side; only the form hides the tab from that user.
  - Not browser-tested.
  - The FTTH unit tests were not run.
- **Pending items:**
  - Users who hold Project Head and another FTTH role can still reach the billing fields through the API or reports.
  - Deploy to the main site and run `bench migrate` there.

## 2026-12-19: IBD Team master renamed to "OH Vendor"

- **Summary:**
  - The DocType "IBD Team" is now **OH Vendor** (`ftth/doctype/oh_vendor`; `ftth/doctype/ibd_team` removed). Its "Team Name" field is labelled "Vendor Name".
  - The records and their names are unchanged.
  - The work order's Vendor field and FTTH Link's Vendor point to it, as do:
    - the Sites / Billing Dashboard and FTTH GIS Summary / Site Pending Summary filters (relabelled "Vendor");
    - Extract & Fill's vendor lookup and "create it now?";
    - the FTTH importer;
    - the Performance Leaderboard's Vendor rank;
    - the FTTH Tracker workspace link;
    - the OverHead role grants.
  - FTTH Master Data "IBD Team" / "IBD Team No" read "Vendor" / "Vendor No". The FTTH Settings field reads "Vendor Contact No".
  - The importer's messages about the sheet's "IBD Team" column are unchanged; they name a column of the uploaded file.
  - Patch `ftth/patches/rename_ibd_team`, in `[pre_model_sync]`, runs `frappe.rename_doc("DocType", "IBD Team", "OH Vendor")` before the sync. It must run first: otherwise Frappe would drop the old doctype as an orphan.
- **Reason:** User, 2026-12-19: "rename IBD Team master to Vendor too". Asked, the user chose "OH Vendor": the NOC already has a "Vendors" list (Maintenance Vendor, 63 records), so exactly "Vendor" would have clashed.
- **Files or modules affected:**
  - New: `ftth/doctype/oh_vendor/` (`oh_vendor.json`, `oh_vendor.py`) and `ftth/patches/rename_ibd_team.py` (+ `patches.txt`).
  - Removed: `ftth/doctype/ibd_team/`.
  - Doctype JSON: `ftth_link.json`, `ftth_work_order.json`, `ftth_master_data.json`, `ftth_settings.json`.
  - JS: `ftth_work_order.js`, `oh_sites_dashboard.js`, `oh_billing_dashboard.js`, `ftth_gis_summary.js`, `ftth_site_pending_summary.js`, `performance_leaderboard.js`.
  - Python: `test_ftth_work_order.py`, `ftth/importer/run.py`, `ftth_stages.py`, `performance_leaderboard.py`.
  - Workspace: `ftth/workspace/ftth_tracker/ftth_tracker.json`.
- **Testing (newsite.local):**
  - Backup taken, then `bench migrate` ran the patch with no errors.
  - Result:
    - "IBD Team" is gone and "OH Vendor" has the 209 records.
    - All 3,012 work orders with a vendor still find it.
    - Work order and FTTH Link options point to OH Vendor.
    - No Custom DocPerm, Property Setter, field option or report left pointing at "IBD Team".
  - Permissions carried over (FTTH Manager, FTTH User, Project Head create / write, Area Manager / Fiber / Splicing Team read).
  - Rolled back afterwards: a work order saves with its vendor; a new OH Vendor can be made and set on a work order.
  - `py_compile`, `node --check` and JSON parse pass.
  - The FTTH Work Order unit tests were not run.
- **Pending items:**
  - Main site needs a deploy and `bench migrate`. The patch must run there before the sync, which `[pre_model_sync]` ensures.
  - Not checked in a browser.
  - Saved list or report views that someone stored with "IBD Team" in their filters may need re-saving.

## 2026-12-19: "IBD Team / Vendor" shown as "Vendor"

- **Summary:** The work order's `ibd_team` field and every place that names it now say **Vendor** instead of "IBD Team / Vendor":
  - the work order form;
  - the Sites and Billing Dashboards' filter, grouping and table headings, and their Excel export;
  - the work order email;
  - the "Vendor missing." warning;
  - the "not in the master" prompt in Extract & Fill.

  Only labels changed. The field name and its IBD Team master are the same, so the data is untouched.
- **Reason:** User, 2026-12-19: "IBD Team / Vendor it should be vendor only and not ibd team".
- **Files or modules affected:**
  - `ftth/doctype/ftth_work_order/ftth_work_order.json`, `ftth_work_order.js`
  - `ftth/dashboards.py`, `ftth/logic.py`, `ftth_mail.py`
  - `ftth/page/oh_sites_dashboard/oh_sites_dashboard.js`, `ftth/page/oh_billing_dashboard/oh_billing_dashboard.js`
- **Testing (newsite.local):**
  - After `bench migrate`, the field's label reads "Vendor" and `compute_warnings` gives "Vendor missing.".
  - No Property Setter overrides the label; the only one sets permlevel.
  - `py_compile`, `node --check` and JSON parse pass.
- **Pending items:**
  - Main site needs a deploy and `bench migrate`.
  - Not checked in a browser.
  - The master's own name ("IBD Team" list / doctype) is unchanged; say if that should read "Vendor" too.

## 2026-12-19: Area Code is always the Series No; pincodes in a new Pincode field

- **Summary:**
  - New Area field **Pincode** (6 digits, in the list and filters, searchable).
  - **Area Code** is now read-only and always equals the Area's Series No (ARE-00001 …), on insert and on every save.
  - A pincode sent as the code by an older caller goes to Pincode.
  - The GIS Node "Create new area?" dialog asks for Pincode instead of Area Code.
  - Patch `area_code_pincode`:
    - every Area Code is set to the Series No;
    - a 6-digit code moves to Pincode;
    - any other old code is kept as a comment on its Area ("Old Area Code: …").
- **Reason:** User, 2026-12-19, about the mixed Area Code column (ARE-00138 next to 411060): "make all series, move pincode to new field". This replaces the earlier same-day rule that kept pincodes as codes.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/area/area.json` (Pincode field; Area Code read-only; search fields).
  - `area.py` (`before_insert`, `validate`, `PINCODE_RE`; `is_made_up_code` removed).
  - `emp_tracking/public/js/gis_node.js` (`ask_create_area`).
  - New patch `emp_tracking/patches/area_code_pincode.py` and `patches.txt`.
- **Testing (newsite.local):**
  - `bench migrate` ran the patch with no errors.
  - All 177 Areas now have Area Code = Series No, and 119 have a Pincode (e.g. Warje ARE-00119 / 411058).
  - Bund Garden (A-swspl-001) and shewalwadi (A-swspl-002) keep their old codes as comments.
  - Rolled-back inserts:
    - code "411099" → ARE-00184 with Pincode 411099;
    - Pincode 411001 → ARE-00185;
    - blank → ARE-00186;
    - Pincode "41A" refused.
  - Editing Warje's code is reset to ARE-00119 on save.
  - `py_compile`, `node --check` and JSON parse pass.
- **Pending items:**
  - Main site needs a deploy and `bench migrate`; its 119 pincode codes will move the same way.
  - Not checked in a browser.

## 2026-12-19: Area 1–6 are their own master, "Team Area"

- **Summary:**
  - New doctype **Team Area** (Area 1–6). Each record holds:
    - the Area Manager, its number and its login;
    - the Operations Manager;
    - the status and the boundary;
    - an "Areas" table listing its localities, with "Add row".
  - The names stay "Area 1" … "Area 6", so values already stored keep working.
  - **Area** now holds only localities. It is a plain list: the tree and "Team view" are gone, and so are the "RKBG Team Area" tick, the boundary and the Operations Manager. Area Manager and its number are read-only, copied from the locality's Team Area.
  - These fields now link to Team Area:
    - Area → Team Area
    - Complaint → Team Area and 2nd Team Area
    - GIS Node → Team Area
    - Fiber Team → Team Area
    - Maintenance Team → Area (relabelled **Team Area**)
    - Network Link → Area (relabelled **Team Area**, no longer mandatory)
  - Code that read "Area with RKBG Team Area ticked" now reads Team Area:
    - area helpers: boundaries, managers, the team area of a node or locality, adding localities;
    - complaint form, Network Link, GIS Node, Maintenance and Fiber Team;
    - KMZ Map, Team Map, NOC Summary filter, NOC Dashboard, RKBG Settings "Areas" tab;
    - the mobile app's Areas tab (`operations_api`);
    - Area Manager list limits (+ Team Area list);
    - FTTH handover link.
  - Sidebar Master Data: new "Team Areas" link after "Areas".
  - Patch `move_team_areas`:
    - copies Area 1–6 into Team Area;
    - gives a Network Link that held a locality that locality's Team Area, and moves the locality name into Location when Location was empty;
    - links still without a team area get their GIS Node's, else the one their position lies in;
    - a Maintenance Team holding a locality gets its Team Area;
    - complaints whose locality (Area) was "Area N" have it cleared, keeping their Team Area;
    - deletes the old Area 1–6 records.
- **Reason:** User, 2026-12-19: "make Area 1 to 6 different master". Asked, the user chose a new Team Area master over only a separate list view.
- **Files or modules affected:**
  - New: `emp_tracking/emp_tracking/doctype/team_area/` (`team_area.json`, `.py`, `.js`) and `emp_tracking/patches/move_team_areas.py` (+ `patches.txt`).
  - Area: `area.json`, `area.py` (Document instead of NestedSet; `get_tree_children` removed; helpers read Team Area), `area_list.js`; `area_tree.js` deleted.
  - JSON (Link options → Team Area): `complaint_information.json`, `network_link.json`, `maintenance_team.json`, `ftth/doctype/gis_node/gis_node.json`, `ftth/doctype/fiber_team/fiber_team.json`.
  - Python:
    - `complaint_information.py`, `network_link.py`, `maintenance_team.py`
    - `gis_node.py`, `fiber_team.py`, `ftth_stages.py`
    - `kmz_map.py`, `team_map.py`, `noc_dashboard.py`, `operations_api.py`
    - `area_manager_access.py`, `hooks.py` (`_AM_MASTERS` + Team Area; `EV_ASSET_VERSION` 20261219c)
    - `workforce_dashboard/setup.py`
  - JS: `complaint_information.js`, `public/js/evision.js`, `public/js/gis_node.js`, `fiber_team.js`, `evision_settings.js`, `noc_summary.js`, `team_map.js`.
- **Testing (newsite.local):**
  - Backup taken, then `bench migrate` ran with no errors.
  - Data after the patch:
    - 6 Team Areas with managers, logins, Operations Managers and boundaries; no "Area N" left in Area (177 localities).
    - Every linked value is a team area: complaints 15,358, Network Links 7,655, GIS Nodes 565, localities 80, teams 6, Fiber Team 1.
    - Links: 583 had a locality with no team area. The node / position step filled 502; **81 have none** (no node team and no position inside a boundary).
    - "Pune Fiber Team" held the locality "Pune", which has no Team Area, so its Area is now empty.
  - Behaviour, all rolled back afterwards:
    - a locality takes its Team Area's manager;
    - a Team Area's new manager reaches its localities;
    - a new link from its node gets Area 4 and TEAM 4;
    - a complaint's Team Area / manager recomputes (Area 6 / Amar Belapurkar);
    - 2nd Team Area manager filled on validate;
    - GIS Node, Maintenance Team and Fiber Team save;
    - `add_to_team_area` works and refuses a locality as team area;
    - `create_locality` on node 1I2 → Area 6;
    - `find_area("Area 3")`, `locality_from_text`, `other_team_area_near` work.
  - Pages: Team Map 6 teams; KMZ Map draws the Area 1 boundary; mobile Areas scope and Operations Managers (Amol: Areas 1, 2, 6; Shyam: 4, 5).
  - Area Manager limits: SQL for all 7 Master Data doctypes runs; areamanager@demo.local → Area 1.
  - Team Area read for Area Manager, NOC Head, Project Head, Maintenance Agent and Management; write only for NOC Manager.
  - "Team Areas" link is in the Master Data section of the sidebars.
  - `py_compile`, `node --check` and JSON parse pass for every changed file.
- **Pending items:**
  - **Main site:** nothing deployed yet. It needs a deploy and `bench migrate`. Read-only check of main: same 6 team areas, 1,135 links holding a locality, 8 complaints with "Area N" as locality, 1 team holding a locality.
  - Not checked in a browser (forms, list, sidebar, the mobile app's Areas tab).
  - 81 links on newsite have no Team Area; they can be set on the link or by giving their node a Team Area.
  - Old patches that read `Area.is_team_area` (already run on both sites) were left as they are.

## 2026-12-19: Area Code from the Series No instead of "NOC-<NAME>"

- **Summary:**
  - Areas whose Area Code was made up from the name ("NOC-YEWALEWADI") now have their own Series No as Area Code (ARE-00175 …).
  - A new Area with no code or a "NOC-…" code also gets its Series No as code. This applies to all three ways an Area is made: the complaint form's new locality, the NOC import, and the GIS Node form's "Create new area?".
  - A pincode or other code typed in is kept. The 119 pincode codes and A1–A6 are unchanged.
  - Area Code is no longer required; blank means the Series No.
- **Reason:** User, 2026-12-19: "have series in area code". Asked, the user chose to replace only the made-up NOC codes and keep pincodes. Series No (ARE-00001 …, master_series.py) already existed on every Area.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/area/area.py` (`before_insert`, `is_made_up_code`, `MADE_UP_CODE_PREFIX`; `create_locality` sends no code).
  - `area.json` (Area Code not required, description).
  - `emp_tracking/noc_complaint_import.py` (`ensure_areas`).
  - `emp_tracking/public/js/gis_node.js` (`ask_create_area`).
  - New patch `emp_tracking/patches/area_code_series.py` and `patches.txt`.
- **Testing (newsite.local):**
  - `py_compile` and `node --check` pass; the JSON parses.
  - Patch run on its own: 56 "NOC-" codes → 0 (e.g. Yewalewadi NOC-YEWALEWADI → ARE-00175, its Series No). 119 pincode codes untouched; every ARE- code equals its Series No.
  - New Areas, rolled back afterwards: blank code → ARE-00184; "NOC-TEST-PLACE" → ARE-00185; pincode 411099 kept (Series No ARE-00186); `create_locality` → ARE-00187 = its Series No.
- **Pending items:**
  - Main site (56 NOC codes there too, checked read-only) needs a deploy and `bench migrate` to run the patch.
  - Not checked in a browser.

## 2026-12-19: Area Manager may read KMZ Polygons (KMZ Map)

- **Summary:** Project Head, Area Manager, Fiber Team and Splicing Team now get select + read on **KMZ Polygon** (the KMZ's shapes: area / DSA / cluster boundaries), as they already had on KMZ Route and KMZ Point. It is applied on every migrate through Custom DocPerm (`ftth_stages.grant_permissions`); the doctype file is not edited.
- **Reason:** User's report, 2026-12-19: an Area Manager got "Insufficient Permission for KMZ Polygon". The KMZ Map reads KMZ Polygons with the user's permissions, and KMZ Polygon (added 2026-11-27) never joined `LINKED_DOCTYPES`, the list that gives these roles read on what the work order and map use.
- **Files or modules affected:** `emp_tracking/ftth_stages.py` (`LINKED_DOCTYPES`; header history).
- **Testing (newsite.local, areamanager@demo.local):**
  - Before: the KMZ Polygon list and `kmz_map.get_map_data()` were both refused (the reported error reproduced).
  - Ran `grant_permissions()` (the step migrate runs) and cleared the doctype cache.
  - After: the list returns 600 shapes and the KMZ Map data call returns 600 polygons. The four roles have read + select, no write.
  - `py_compile` passes.
- **Follow-up, same day: "Insufficient Permission for Complaint Information" on the KMZ Map.**
  - **Cause:** the map's fault layer (open complaints, down sites) reads Complaint Information with the user's rights. Project Head, Fiber Team, Splicing Team and FTTH Manager cannot read complaints, so the whole map failed for them. Area Manager can read complaints, so it was not affected.
  - **Fix:** `kmz_map.fault_overlay()` and `network_topology.open_faults()` return no faults for a user without complaint read; the rest of the map / topology still shows. Complaint rights are not widened.
  - **Files:** `emp_tracking/emp_tracking/page/kmz_map/kmz_map.py`, `emp_tracking/emp_tracking/page/network_topology/network_topology.py` (header histories).
  - **Testing (newsite.local):**
    - Before: `get_map_data` and `fault_overlay` were refused for seniormanager (Project Head), fiberteam and splicing.
    - After: all four roles get the map. Users without complaint read get 0 fault markers. Administrator still gets 13. The test Area Manager gets 0 because it has no complaints of its own (2026-12-18 rule).
    - `py_compile` passes.
- **Follow-up, same day: the same error on the Team Map** (user's screenshot, a map behind it).
  - **Cause:** Team Map (OverHead > Network) may be opened by Project Head, but `team_map.get_team_map()` read complaints and failed for anyone who cannot read them.
  - **Fix:** that complaint read is skipped for those users; teams, areas, nodes and links still show.
  - **Files:** `emp_tracking/emp_tracking/page/team_map/team_map.py`.
  - **Testing (newsite.local):**
    - Before: projecthead, seniormanager (Project Head + FTTH Manager), fiberteam and splicing were refused.
    - After: all of them get the KMZ Map and the Team Map. Project Head sees 6 teams, 8,183 links, 228 nodes and 0 complaints; Administrator sees the same plus 5 complaints.
    - `py_compile` passes.
- **Pending items:** Main site checked read-only: KMZ Polygon has only FTTH Manager, FTTH User, NOC Head and System Manager. Area Managers there are blocked until a deploy + `bench migrate`, or until the four read rows are added there directly. Not checked in a browser.

## 2026-12-19: Fiber sections off the OverHead Project menu

- **Summary:** The OverHead Project sidebar no longer has the **Fiber Store** section (Fiber Dashboard, Cable Inward / Outward) or the **Teams** section (Fiber Teams). It now shows FTTH, Network, Master Data and Settings. Nothing else changed: the Fiber Store dashboard, stock entries, the Fiber Team doctype and the work order's Fiber fields and stages stay, and still open from the search bar or URL.
- **Reason:** User, 2026-12-19: "remove everything of fiber from the overhead project". Asked to choose, the user picked the sidebar menu only, not the work order's fiber part.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`module_menus` OverHead Project; header history).
- **Testing (newsite.local):**
  - `py_compile` passes.
  - Menu rebuilt with `setup.after_migrate()` under the migrate flag (the same step a migrate runs), then cache cleared. No error logged.
  - The OverHead Project sidebar's sections are now FTTH, Network, Master Data, Settings, with no fiber rows.
- **Pending items:**
  - Main site needs a deploy and `bench migrate`. Until then its OverHead Project sidebar still shows Fiber Store, Fiber Dashboard and Fiber Teams (checked read-only).
  - Not checked in a browser.
- **Follow-up, same day: "Upload KMZ" off the menu too** (user: "upload KMZ also remove").
  - Removed from OverHead Project > Network. The KMZ Upload doctype and its uploads stay, and open from the search bar.
  - Checked on newsite after a menu rebuild (`setup.after_migrate()` under the migrate flag):
    - The menu is now FTTH (Sites Dashboard, Billing Dashboard, Work Orders, FTTH Imports, FTTH Master Data), Network (Link Register, KMZ Map, Team Map), Master Data, and Settings (OH Settings).
    - No "Upload KMZ" row in any sidebar; no error logged.
  - Main site: after deploy + migrate.
- **Follow-up, same day: old "FTTH Tracker (Custom)" sidebar deleted on both sites** (user: "delete the FTTH Tracker (Custom) sidebar").
  - It was a leftover from the Frappe 16 sidebar migration (last changed 2026-11-02). Its 18 rows still listed Fiber Store and long-removed items, and its module was the removed ftth_tracker app.
  - The only thing pointing to it was a pin on the dock `4mmo4h5c7b` (owner Administrator). The pin was removed first on each site, so no dead shortcut is left. The "FTTH Tracker" desk icon (hidden, no sidebar set) did not use it.
  - newsite.local: deleted with `frappe.delete_doc` under the migrate flag; cache cleared.
  - Main site: deleted through the admin API (dock pin removed with a Dock update, then the Sidebar deleted). This is a data change on the live site, done on the user's request.
  - Checked on both sites: the sidebar, its items and the dock pin are gone; the OverHead Project sidebar is still there.
  - No code change; nothing in the app recreates it, because the Frappe patch that made it runs once.

## 2026-12-19: Sites Dashboard drill-down, Home Passes total, no Billing Dashboard for Project Head

- **Summary:**
  - **Billing Dashboard removed for Project Head.** It is gone from the sidebar and the page sends him to the Sites Dashboard. The server refuses its data and Excel export. This holds even when the user has another role that opens it; the one Project Head on the main site is also FTTH Manager. System Managers keep it.
  - **Home Passes** column in the Sites Dashboard table: the HP of each row's sites (cancelled left out), with the total in the bottom row.
  - **Sites Dashboard drill-down.** Four boxes replace the old big cards: **Total, Pending, Completed and RFS sites**. A click opens the next level in place, with a path back up, and the last level opens the Work Order list:
    - Pending → **Clear sites** (Yet to Start / Work in progress) or **Issue sites**.
    - Issue sites → **A End / B End / OLT End / Planning Approval issue**, each with its reasons, plus "Other issue".
    - Completed → **RFS Pending / RFS Done**.
    - On Hold moved to the small figures.
  - **Two charts hidden for now** (user: "disable for now from the dashboard"): "Where pending work is stuck" and "Who has to act". To show one again, remove its key from `SITES_HIDDEN_CHARTS` in `ftth/dashboards.py`. Checked on newsite: the board now sends only the status bar and the monthly chart.
  - **"Sites by status" and "Received vs RFS done, per month" hidden too** (user: "hide this too"): added to `SITES_HIDDEN_CHARTS`. The Sites Dashboard page now shows only the four drill-down boxes and the table. Checked on newsite: no charts and no small figures sent; drill-down and table (478 rows) still there.
  - **Table "Pending" now matches the Pending sites box** (user: "change pending to match the box"). Pending = not RFS Done; it was "stage not Closed", which equalled Total on every row because no work order is Closed yet. "Oldest pending (days)" and the row order (most pending first) follow the new count, and a Pending cell opens the same sites. Checked on newsite: table Pending total 1,580 = Pending box 1,580; all 478 rows' Pending cells open the same number of sites; V0N is now 113 total / 63 pending / 50 RFS Done.
  - **Small figures strip hidden for now** (user: "disable this too"): On Hold, Received this month, RFS this month, Not closed yet, Avg pending age and Cancelled are not sent to the page. Set `SITES_SHOW_FIGURES = True` in `ftth/dashboards.py` to show them again. The Excel export still lists them on its Summary sheet. Checked on newsite: the page gets no small figures, while the export's board still has all six.
  - **Rules (agreed with the user):**
    - Total = not cancelled.
    - Completed = status RFS Done; Pending = the rest.
    - Issue site = Site Status "Issue Site"; anything else counts as a Clear site.
    - Yet to Start = Issue Type "Yet to Start"; everything else in Clear sites is Work in progress.
    - RFS Done and the RFS box = the RFS (Handover) Date is entered; RFS Pending = completed but no RFS Date yet.
  - **New work order fields** on Site Status & Issues: **Issue At** (A End / B End / OLT End / Planning Approval) and **Issue Reason**. The reason choices follow Issue At:
    - A End: Permission, Customer Not Available.
    - B End: Permission, Splitter Point, Terrace Key.
    - OLT End: Port Availability, Permission.
    - Planning Approval: Distance, End Issue.
    - The server refuses any other pair.
  - **Patch `ftth_issue_at`** maps old Issue Types once, on Issue Sites whose Issue At is empty:
    - Permission Issue A End → A End / Permission.
    - Permission Issue B End → B End / Permission.
    - OLT Pending → OLT End / Port Availability.
    - Mail Approval Required → Planning Approval, with no reason.
- **Reason:** User, 2026-12-19: "In project head, remove billing dashboard", "add home passes at the bottom of the dashboard table", and the drill-down request (total / pending / completed / RFS, clear or issue site, the issue tree, RFS pending or done). The user chose two new fields, mapping only the clear old issue types, the box rules above and the in-place drill-down. The proposed "Completed = Issue Type Completed or Work Completed Date" was changed to status RFS Done and split by the RFS Date. compute_status already marks all three as RFS Done, so the first rule would have left RFS Pending always at 0.
- **Files or modules affected:**
  - `ftth/dashboards.py`: `billing_denied`, `check_billing_access`, Home Passes column, `build_drill` / `drill_node`; big cards replaced.
  - `ftth/page/oh_billing_dashboard/oh_billing_dashboard.json` (Project Head role removed) and `.js` (turned away on show).
  - `public/js/evision.js`: `SIDEBAR_DENIED`, `drop_denied_sidebar_links`.
  - `public/js/oh_tools.js`: `render_drill` and its styles.
  - `ftth/logic.py`: `ISSUE_REASONS`, `OLD_ISSUE_MAP`, `issue_reason_allowed`.
  - `ftth/doctype/ftth_work_order/`: `.json` (`issue_at`, `issue_reason`), `.py` (`validate_issue_reason`, STOPPED_OPEN_FIELDS), `.js` (reason drop-down, STOPPED_OPEN_FIELDS).
  - `ftth/patches/ftth_issue_at.py` (new) and `patches.txt`.
  - `hooks.py`: EV_ASSET_VERSION 20261219b.
- **Testing (newsite.local; the new patch run on its own, not a full migrate; cache cleared):**
  - `py_compile` passes on the changed Python; `node --check` passes on the changed JS; the JSON files parse.
  - Billing: `billing_board` and `export_board("billing")` are refused for two Project Head users, one of them also FTTH Manager. The Administrator gets the board.
  - The sidebar filter was run in node with stubbed roles: Project Head + FTTH Manager has no Billing link; FTTH Manager alone and Project Head + System Manager keep it.
  - Home Passes total 110,615 = SQL sum of HP over non-cancelled work orders.
  - Patch mapped 296 A End, 100 B End, 57 OLT End and 189 Planning Approval work orders, and touched no Clear Site.
  - Drill-down: every box's count equals the Work Order list count for its filters (0 mismatches). Each level adds up to its parent, and Pending + Completed = Total. Figures: Total 2,988; Pending 1,580 (Clear 294 / Issue 1,286); Completed 1,408 (RFS Pending 168 / RFS Done 1,240).
  - Issue Reason rule: B End / Terrace Key accepted; B End / Customer Not Available and a reason without Issue At refused.
- **Pending items:**
  - Not checked in a browser: sidebar, drill-down clicks and look, Issue Reason drop-down on the form.
  - Main site needs a deploy and `bench migrate`, which runs the `ftth_issue_at` patch there.
  - The small "Not closed yet" figure (stage not Closed) is a different count from the new "Pending sites" (not RFS Done).
  - The Excel export of the Sites Dashboard does not include the drill-down boxes yet.
  - No one records Customer Not Available, Splitter Point, Terrace Key, Distance or End Issue yet, so those boxes show 0 until the team fills Issue At / Issue Reason.

## 2026-12-19: Extract & Fill takes the customer person and contact (FTTH Work Order / OH Project)

- **Summary:** FTTH Work Order has two new fields in the A End section, under End Lat, Long: **Customer Person Name** and **Customer Contact No**. "Extract & Fill" now fills them from the MWO message lines "Site Contact Person:- ..." and "Site Contact No:- ...". The spellings "Customer Name", "Customer Contact Person", "Contact Person", "Customer Contact (No / Number)" and "Contact No" are accepted too.
- **Reason:** User, 2026-12-19: "In OH project, also extract customer person name and customer contact." The labels were taken from the one pasted MWO message on the main site (FTTH-40579).
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.json`: fields `customer_person_name`, `customer_contact_no` (Data).
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js`: `MESSAGE_FIELD_MAP` entries; header history updated.
- **Testing:**
  - JSON parses; `node --check` passes on the JS.
  - Node run of `parse_message` + `MESSAGE_FIELD_MAP` on the FTTH-40579 message gives `customer_person_name: "Gupta Sir"` and `customer_contact_no: "9860680769"`.
  - newsite.local: the doctype was reloaded (`reload_doc`, force) and the cache cleared. Both columns now exist in `tabFTTH Work Order`.
- **Pending items:** Main site needs a deploy and migrate. Not checked in a browser yet (Extract & Fill click, field placement). Existing work orders are not back-filled from their stored WO Message.


## 2026-12-18: Area Manager sees only their own area's Master Data

- **Summary:** An Area Manager login (the same limit as below) now sees only its own team areas in the lists of **Areas, GIS Nodes, Sites, Network Links, RKBG Teams and Vendors**, and can open only those records.
  - **Its team areas** are the areas whose Area Manager (Login) is the user, plus the Team Area of every complaint assigned to them. So a manager NOC picks by hand still sees that complaint's area.
  - **How each master is matched:**
    - Area: the team area itself or a locality of it.
    - GIS Node: by its Team Area.
    - Site: through its GIS Node.
    - Network Link: by its Area (team area or locality) or its RKBG Team.
    - RKBG Team: by its Area.
    - Vendor: vendors carry no area on the site data, so a vendor shows when it is named on that area's Network Links or complaints.
  - **RFO Types** are not limited.
  - **Drop-downs stay open:** link search, field fetches and `frappe.db.get_value` still show everything, so a manager can assign any team or vendor and fill FTTH forms. The rule runs only for the desk list / report view / count / sidebar / export requests and for opening a record in the form. These are told apart by the request's method (`frappe.form_dict.cmd`), because Frappe 16 runs drop-downs through the same permission query.
- **Reason:** User, 2026-12-18: "also master data related to assigned complaint". The user chose two options: limit the lists only and keep drop-downs open, and use the whole of his team area rather than only the records named on complaints.
- **Files or modules affected:**
  - `emp_tracking/area_manager_access.py`: new `master_areas`, `master_conditions`, `master_permission`, `_master_sql`, `LIST_METHODS`; header history updated.
  - `emp_tracking/hooks.py`: `permission_query_conditions` and `has_permission` added for the six masters.
- **Testing (newsite.local only, read-only script, cache cleared; list = `reportview.get_count`, drop-down = `search_widget`, open = `has_permission` in a getdoc request):**
  - `areamanager@demo.local` (Area 1, plus Area 6 from an assigned complaint):
    - Area 30/183, GIS Node 130/610, Site 2,170/9,682, Network Link 1,735/8,238, Team 2/7, Vendor 18/63, RFO Type 47/47.
    - Drop-downs show everything.
    - Opening a record inside the list is allowed; opening one outside it is refused.
  - `pune.areamanager@example.com` (Pune):
    - Area 1, GIS Node 0, Site 0, Network Link 491, Team 1, Vendor 11.
    - No GIS Node has the team area Pune.
  - `fieldsupervisor@demo.local` (no area, no complaints): 0 in every list except RFO Types.
  - `nocmanager@demo.local`: unchanged, sees everything.
  - Not checked: the desk in a browser, and the main site.
- **Pending items:**
  - Not on the main site until deployed.
  - The Area tree view ("Team view") and other map / network pages that read these masters are not limited.
  - Vendors with no link or complaint in the area do not show in the list, but can still be picked.

## 2026-12-18: Area Manager sees only their own complaints

- **Summary:** An Area Manager login now sees only its own complaints in Complaint Information. This means a login with the Area Manager role and none of HR, NOC Head, Management or System Manager, the same rule as the team limit of 2026-12-16. Its own complaints are:
  - complaints whose **Area Manager (Login)** is the user;
  - complaints whose **2nd Team Area** is one of the user's team areas. These are complaints between two areas, where both managers are alerted.
  - The rule covers lists, reports, the NOC Dashboard, the NOC Summary and opening a complaint by URL, because they all read through `frappe.get_list` or the permission check. New, unsaved complaints stay allowed, as the Area Manager role may create complaints. Everyone else sees the same as before.
- **Reason:** User, 2026-12-18: "area manager demo wala should see only his complaints", while testing the NOC flow with `test.areamanager@example.com`.
- **Files or modules affected:**
  - `emp_tracking/area_manager_access.py`: new `team_areas_of`, `complaint_conditions` and `complaint_permission`; `team_employees` now uses `team_areas_of`; change history added to the header.
  - `emp_tracking/hooks.py`: Complaint Information now has two list rules, the NOC executive rule and this one, which Frappe joins with AND, plus a `has_permission` rule.
- **Testing (newsite.local only, read-only script, cache cleared):**
  - Both hooks are registered.
  - `areamanager@demo.local` (Area 1) sees 0 of 28,668 complaints, `fieldsupervisor@demo.local` (no area) sees 0, and `pune.areamanager@example.com` sees 1, its own. None of them sees anyone else's complaint.
  - Opening another manager's complaint is refused; opening their own is allowed; a new complaint is allowed.
  - NOC Head logins are unchanged: `nocmanager@demo.local` sees 28,668, and `nochead@demo.local` sees 13 because of the executive rule.
  - Not checked: the desk UI in a browser, a workflow action by the Area Manager, and the main site.
- **Pending items:**
  - Not on the main site until deployed.
  - On the main site, `test.areamanager@example.com` is the Area Manager of no Area, so it sees only complaints where NOC picked it in Area Manager (Login).
  - If NOC changes Area Manager (Login) to someone else, the earlier manager stops seeing that complaint.

## 2026-12-17: Field hours: own area always, another area's complaint from acceptance

- **Summary:** `add_location_hours` (NOC dashboard) now decides each phone ping in this order:
  1. At an open complaint's site: field.
  2. At home: home.
  3. At the office: office.
  4. A complaint of theirs is accepted and not yet restored: **field, wherever they are**. This includes travel to and work in another area. The time counts for that complaint's team.
  5. Inside their **own team area** (the area of their Maintenance Team, e.g. Area 2 for a TEAM 2 splicer): **field**, with or without a complaint.
  6. Otherwise: other.
  - Before this, field time was only time inside an open complaint's area.
  - It applies to the splicer / assistant splicer app dashboard (`get_staff_dashboard`), the NOC Dashboard Employee sheet and the Field Staff Location Hours report, which share this function.
- **Reason:** The user said: "if he is in area 2, that should be counted as field hours; if he gets a complaint of area 3, his field hours should be counted from the time he accepted the complaint".
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py` (`add_location_hours`, header);
  - `emp_tracking/field_staff_api.py` (header note only).
- **Testing (newsite):**
  - `py_compile` OK.
  - Made-up day with temporary pings for TEAM 2 member RKBG-MID-00110, rolled back afterwards:
    - 09–11 in Area 2, 11–12 in Area 5 after accepting an Area 3 complaint, 12–14 in Area 3, then 14–15 in Area 5 after it was restored.
    - Result: field 5.0 h, other 1.0 h, TEAM 3 field 3.0 h.
    - The same pings with no complaint: field 2.0 h (own area), other 4.0 h.
  - `get_staff_dashboard` runs for that member; there are no real December pings, so all zeros.
  - The real pings on newsite belong to people who are in no team, so their numbers did not change.
  - Not checked in the app or desk.
- **Pending items:**
  - A complaint left open for days (not restored) counts all time away from home / office as field until it is restored.
  - A person in no team has no own area, so only the complaint rule applies to them.

## 2026-12-17: FTTH Work Order asks "Send to …" right after Save

- **Summary:** After a Save that makes the work order ready for someone else, a popup ("Saved", with the next step) offers the same action as the "Send to …" button: **Send to Fiber Team**, **Send to Project Head**, **Mark RFS Done**, **Close Work Order** and so on, or **Later**. Later keeps the button on the form. It uses the button's own rule and label (`send_label`), so no popup shows when nothing can be sent yet (e.g. Survey Distance missing, A End Permission not Yes) or when the next step is the same person's (Survey → Fiber Team Assignment). A new work order's first save keeps its "Send by mail?" popup instead, so only one popup shows.
- **Reason:** User, 2026-12-17 (FTTH-33928 screenshot): after assigning the fiber team the Send button was not noticed / did not appear; "at least give a popup: send to this person". FTTH-33928 itself has no Survey Distance, so it stays at Survey and cannot be sent yet.
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.js` (`ask_send_after_save`, `after_save`).
- **Testing (newsite.local only):**
  - `node --check` OK; test site cache cleared.
  - `send_label` / `get_next_stage` run in Node on sample work orders: no Survey Distance → no popup; distance without A End Yes (new work order) → no popup; distance + A End Yes + Fiber Team → "Send to Fiber Team"; old FTTH-33928-style work order with distance + team → "Send to Fiber Team". The server keeps a plain Save at Survey in that case (`logic.needs_send`), so the popup reads the same stage.
  - Not tested: the popup in a real browser (the demo Area Manager's password had been changed, and opening a test session for that user was not allowed), and the main site.
- **Pending items:** Try it in the browser as an Area Manager; deploy to the main site once the cloud update works again.

## 2026-12-17: NOC executives: no reports or settings, Master Data read only, open complaints only

- **Summary:**
  - New role **NOC Manager**, for Rishi and the NOC managers, given **together with NOC Head**. A NOC executive is still a NOC Head user who is not the Complaint edit approver and not a System Manager. From now on, a NOC Manager is not an executive either (`is_noc_executive`).
  - **Menu:** a NOC executive's NOC Operations sidebar shows only Complaints and Master Data. **NOC Reports**, **Performance & Teams** and **Settings** are gone. Their reports and pages (the 8 NOC reports, Field Staff Location Hours, NOC Summary, Team Map) now have the role NOC Manager instead of NOC Head. Frappe's sidebar lists a report or page only for its roles, and a doctype only when it can be read. A heading left with no links is no longer drawn (`evision.drop_empty_sidebar_sections`).
  - **Blocked, not only hidden:** opening those reports or pages by URL is refused. NOC Summary's data (`noc_reports.summary_board`) and Team Map's data (`get_team_map`) refuse executives (`noc_access.block_noc_executive`).
  - **Master Data** (Area, GIS Node, Site, Network Link, Maintenance Team, Maintenance Vendor, RFO Type, Field Staff): NOC Head keeps read / report / export / print only. NOC Manager gets full rights. "Create new Area" from the complaint form still works, because `area.create_locality` inserts with `ignore_permissions`.
  - **Settings** (EVision Settings, Complaint List Colours): the NOC Head and "All" read rules are removed and NOC Manager gets read / write. The app reads these settings on the server without permission checks, so the complaint form, list colours and maps keep working.
  - **Complaints:** an executive's complaint lists and reports leave out **Resolved** and **Closed** (`noc_access.complaint_conditions`, `permission_query_conditions`). A single complaint still opens by its link, so the form still reloads after "Confirm Restored".
  - The Complaint edit approver, when set, gets NOC Manager in the patch.
- **Reason:** User, 2026-12-17 (NOC sidebar screenshot): "don't show this to NOC executive", "only complaints which are open and not restored". The user chose: hide only Resolved and Closed; hide NOC Reports, Performance & Teams and Settings; hide and block. Then: "for NOC executive FULL MASTER DATA should show, not editable".
- **Files or modules affected:**
  - New: `emp_tracking/noc_access.py`, `emp_tracking/patches/noc_manager_role.py` (+ `patches.txt`).
  - Changed: `hooks.py` (`permission_query_conditions`, Role fixture, `EV_ASSET_VERSION` 20261217a), `fixtures/role.json`, `complaint_edit_request.py` (`is_noc_executive`), `noc_reports.py` (`summary_board`), `page/team_map/team_map.py`, `page/workforce_dashboard/setup.py` (`NOC_TILE_ROLES`), `public/js/evision.js`.
  - Role lists (NOC Head → NOC Manager): `report/noc_*` (8), `report/field_staff_location_hours`, `page/noc_summary`, `page/team_map` JSON.
- **Testing (newsite.local only):**
  - `py_compile`, `node --check` and JSON parse OK. `bench migrate` OK and the patch ran.
  - As `nochead@demo.local` (executive):
    - The sidebar after the new heading filter (the server's rows run through the JS function in Node) shows Complaints and Master Data only.
    - Area read yes, write no. EVision Settings no read.
    - SLA TAT report and NOC Summary / Team Map pages not permitted. Over HTTP: summary_board 403, SLA TAT report 403, Area edit 403, Area read 200.
    - Complaint list: 13, with no Resolved or Closed; a Closed complaint still opens directly.
  - As the new `nocmanager@demo.local` (NOC Head + NOC Manager): every section shows, 28,668 complaints in the list, Area and settings writable.
  - Not tested: the main site, the browser view of the sidebar, and the workflow buttons after the change.
- **Pending items:**
  - Give **NOC Manager** to Rishi and the other NOC managers on the main site, together with NOC Head. Otherwise they become executives there.
  - With Resolved hidden, the **Resolved → Close** step on a complaint is done by a NOC Manager (or the executive by the complaint's direct link).
  - The main site needs the 2026-12-16 release and this one deployed (`bench migrate`).

## 2026-12-17: "Request Edit" button inside the complaint lock banner

- **Summary:** On a complaint that is locked for a NOC executive, the orange "Locked for editing" banner now has its own **Request Edit** button, which opens the same request dialog. The toolbar button stays. When the executive's request is already waiting, the banner shows no button, as before.
- **Reason:** User, 2026-12-17 (screenshot of the banner): "give request button here".
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js` (`setup_edit_lock`).
- **Testing:** `node --check` OK; `bench clear-cache` on newsite.local. Not yet tested in the browser.
- **Pending items:** The main site does not have the 2026-12-16 edit-lock release yet (no Complaint Edit Request doctype there, checked 2026-12-17), so this needs that deploy too.

## 2026-12-16: Operations Overview moved from the web to the mobile app

- **Summary:**
  - The web page **Operations Overview** (`/app/operations-overview`) and its NOC sidebar link are removed. Migrate deletes the page record ("Removing orphan Pages").
  - Its server code moved unchanged to **`emp_tracking/operations_api.py`**. It serves the mobile app's new **Areas** tab: `get_overview` (same data and same area rules) and new `has_areas()`. `has_areas` tells the app whether the login has any area; it never throws and leaves no error message behind.
  - Area "Operations Manager" help text and code comments now point to the app's Areas tab. The field and its patch stay.
- **Reason:** User, 2026-12-16: "I don't want overview on web, it is very confusing; make it simple for the Android view."
- **Files or modules affected:**
  - Removed: `emp_tracking/emp_tracking/page/operations_overview/`.
  - New: `emp_tracking/operations_api.py` (moved from that folder).
  - Changed: `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`, `emp_tracking/emp_tracking/doctype/area/area.json` / `area.py`, `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py` (comments).
  - App: Location-Tracker-Mobile-App CHANGELOG (Areas tab).
- **Testing (newsite.local only):**
  - `py_compile` OK; `bench migrate` OK. The page record and sidebar links are gone.
  - `has_areas`: Administrator → ok "All areas"; Area Manager demo login → ok; a login with no area → not ok, no message left.
  - `get_overview` as the Area Manager → Area 1, 2 open complaints.
  - Not tested: the main site.
- **Pending items:** the same as the entry "Operations Overview for the Operations Managers" below (Area 3's manager; logins for Amol and Shyam on the main site). They also need to sign in with **Manager login** in the app.

## 2026-12-16: Area Manager sees only their own team

- **Summary:**
  - New `emp_tracking/area_manager_access.py`, registered in `hooks.py` as `permission_query_conditions` (lists, reports, link search) and `has_permission` (single records). It covers Employee, Employee Checkin, Attendance, Location Ping, Shift Assignment, Employee Regularization Request, Employee Home Location and Leave Application.
  - Who is limited: a login with the **Area Manager** role and none of System Manager, HR Manager, HR User, NOC Head or Management. Nobody else is affected, including the app's API user.
  - Their team:
    1. The Areas whose Area Manager (Login) is the user give the team areas.
    2. The Maintenance Teams of those areas give the people: members and team leader.
    3. The manager's own Employee record is added.
    4. A manager with no area set sees nobody.
  - Leave Application also shows a leave whose Leave Approver is the user, even from outside the team.
- **Reason:** The user asked to "limit area managers to their own team". The permission patch from earlier today let them read every employee.
- **Files or modules affected:** `emp_tracking/area_manager_access.py` (new), `emp_tracking/hooks.py`.
- **Testing (newsite, in-process, `get_list` / `has_permission` as each user):**
  - `py_compile` OK; `bench clear-cache` run.
  - `areamanager@demo.local` (Area 1, TEAM 1): 5 people (4 members + itself).
    - Employee 5/124, Employee Checkin 6/500, Attendance 56/1011, none outside the team.
    - Opening an outside Employee is refused; their own is allowed.
  - `pune.areamanager@example.com` (Pune team, no members): only its own Employee and its 6 Shift Assignments.
  - `fieldsupervisor@demo.local` (no area set): sees nothing.
  - Administrator still sees all 124 employees.
  - Not checked in the app or desk browser.
- **Pending items:**
  - In the desk, an Area Manager login picking a Rider / Splicer on a complaint will only find their own team's people (Employee link search follows the same rule). This affects work given to another team or a 2nd team area.
  - Real area managers (Field Staff) have no logins, and Area.area_manager is set only for the demo users. Each real manager needs a login set on their Area before this applies to them.
  - Main site: takes effect on deploy (no migrate needed; clear cache / restart).

## 2026-12-16: Area Manager can open the app's manager tabs (403 fixed)

- **Summary:**
  - New patch `area_manager_app_permissions` gives the **Area Manager** role read + report (Custom DocPerm, no write) on:
    - Employee Checkin (with level 1, where its `time` field is), Shift Assignment, Shift Type and Location Ping (Team tab);
    - Attendance (Report tab);
    - Employee Regularization Request and Employee Home Location (Approvals tab).
  - It uses `grant()` from `noc_head_permissions`. Rights the role already has are kept; nothing is removed.
- **Reason:**
  - The user logged in to the app's manager login as `areamanager@demo.local`. The Report tab showed "Request failed with status code 403", and `fetchPendingRegularizationRequests` failed too.
  - The manager tabs read through the manager's own Frappe login. Before this patch, Area Manager could read only Employee, Leave Application and Complaint Information.
- **Files or modules affected:** `emp_tracking/patches/area_manager_app_permissions.py` (new), `emp_tracking/patches.txt`.
- **Testing:**
  - On newsite: `bench run-patch` (run again with `--force` after the level-1 rule was added).
  - `has_permission`: all seven doctypes readable, none writable.
  - As `areamanager@demo.local`, `get_list` with the tabs' filters and fields worked for Employee Checkin (by time), Location Ping, Shift Assignment / Type, Leave Application, Attendance (4 rows in December), Regularization, Home Location (4) and Employee (123).
  - Not checked in the app after the fix.
- **Pending items:**
  - The approve / reject buttons write through the app's API user, so they don't depend on this.
  - Area Manager now reads **all** employees' attendance, check-ins and locations (no per-team limit), like NOC Head. *(Later the same day: limited to their own team, see "Area Manager sees only their own team".)*
  - Main site: runs with the next `bench migrate`.

## 2026-12-16: Operations Overview for the Operations Managers; NOC Summary Excel download

- **Summary:**
  - **Operations Overview page** (`/app/operations-overview`, NOC sidebar > Complaints). It shows the areas of the managers over the Area Managers (Amol Jagdale, Shyam Morale):
    - Tiles: open complaints (to assign / in work), open Out of SLA (older than the SLA hours), received and restored in the chosen dates, In SLA %, average MTTR (HH:MM:SS), and crews free / busy / without a partner.
    - One card per area: Area Manager and number, teams, the same figures and an SLA bar. Clicking a card narrows the tables below to that area.
    - Crews today (1 Splicer + 1 Assistant Splicer, as on the NOC map): status and the complaint a busy crew is on. Open complaints are listed Out of SLA first, then oldest, linked to the form.
    - Scope:
      - The person set as **Operations Manager** on a team Area sees only those areas (through their login, Employee.user_id).
      - NOC Head, Management and System Manager see all areas and can pick a manager.
      - An Area Manager sees the areas they are the login of.
      - Nobody else gets any data.
      - Complaints are read without the user's own permissions after this check, so a manager with only the Management role still sees their areas.
    - A complaint counts in an area by its Team Area, 2nd Team Area or its team's area. Totals count it once. The page refreshes every 2 minutes.
  - **Area: "Operations Manager"** (Link Employee) and its name, on team areas.
    - Patch `area_operations_managers` fills them by name, only where empty and only when the Area Manager is the expected person:
      - Amol Jagdale → Area 1, 2, 6;
      - Shyam Morale → Area 4, 5 (as in the leave-approval list).
    - Area 3 is left empty.
  - `noc_dashboard.get_team_availability`: its body moved to `team_availability(day, list_fn)` so the new page can reuse it. The NOC map gets the same result as before.
  - **NOC Summary: "Download Excel"** (button on the table's title bar and in the menu). New `noc_reports.export_summary_xlsx` writes two sheets in the app's usual Excel format:
    - **Summary:** the filters, then the table as shown (chosen columns and sort) with its Total row; numbers stay numbers and hours read HH:MM:SS.
    - **Details:** every unique cut / SR of each row with name, received, closed, SLA, closed by and complaints.
    - The CSV download is still in the menu.
- **Reason:** User's requests of 2026-12-16:
  - "A view for Amol and Shyam covering all their areas: complaints, SLA and crews free or busy" (hierarchy: crew → TEAM 1-6 → Area Manager → Amol / Shyam).
  - "Also give export excel option for noc summary dashboard."
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/operations_overview/` (new: `.json`, `.py`, `.js`)
  - `emp_tracking/emp_tracking/doctype/area/area.json`, `area.py` (header only)
  - `emp_tracking/patches/area_operations_managers.py` (new), `patches.txt`
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py`
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`
  - `emp_tracking/noc_reports.py`, `emp_tracking/emp_tracking/page/noc_summary/noc_summary.js`
- **Testing (newsite.local only):**
  - `py_compile` and `node --check` OK; the JSON files parse; `bench migrate` OK.
  - The patch set Area 1, 2, 6 to Amol (RKBG-MID-00008) and Area 4, 5 to Shyam (RKBG-MID-00020); Area 3 stays empty.
  - `get_overview` scopes (test logins rolled back):
    - Administrator: all 6 areas, plus the picker list.
    - Picking Shyam: Area 4, 5.
    - A temporary Management-only login linked to Amol: Area 1, 2, 6, even when it asked for Shyam's areas. That login has no complaint permission.
    - Area Manager demo login: Area 1.
    - A login with no area is refused, and a range over 366 days is refused.
  - Figures for September 2026 match direct SQL for Area 3: 342 restored, 221 In / 120 Out, the same average MTTR. The whole page call takes about 1 s.
  - Excel export, built from real `summary_board` rows for November: 107-line Summary sheet with the Total row and a Details sheet; it opens in openpyxl. An empty table is refused.
  - **Not tested:**
    - the two pages in a browser (layout, picker, card click, the downloaded file in Excel);
    - the main site;
    - real logins for Amol and Shyam (they have none on newsite).
- **Pending items:**
  - Area 3 (Sanket): which Operations Manager? Set it on the Area once known.
  - On the main site:
    - Amol and Shyam need logins linked on their Employee (User ID) and the Management role.
    - Deploy and migrate, then check the patch's output: it skips a manager whose name matches no Employee, or more than one.

## 2026-12-16: Field hours counted in the accepted complaint's area; field staff dashboard API

- **Summary:**
  - **Field hours rule** (`noc_dashboard.add_location_hours`, new `field_windows`). This rule is used by the Field Staff Location Hours report, the NOC Employee sheet, the app's Home card and the new dashboard.
    - Each complaint a person is on (Splicer, Assistant Splicer or their 2nd) has a window. It runs from the first time the complaint reached Accepted / In Progress (Version log), else the team-assigned time for imported complaints. It ends at RKBG SR Closed On (Fiber Restored), else the first restored step, else now.
    - Inside a window, time in that complaint's team area or 2nd team area counts as **field**, whichever team the person is in (an Area 1 splicer on an Area 2 complaint is field).
    - Order of checks: at the complaint's own site in its window → field; home; office; in the complaint's area in its window → field; else other. Home and office come before the area, so a night at home inside the area during a long open complaint is not field.
    - **Changed from before:** time near an assigned complaint's site used to count as field at any time. Now it counts only inside that complaint's window, so field hours can drop for days outside a complaint.
  - **`emp_tracking.field_staff_api.get_staff_dashboard(employee, from_date, to_date)`** (new module) for the app's My Work tab, at most 92 days. It returns:
    - calls taken (by team-assigned day), open / restored, In / Out of SLA, average RKBG MTTR;
    - hours by place;
    - calls and field hours for teams the person is not a member of (Maintenance Team Member);
    - the latest 30 calls.
    - Like the other app methods, it trusts the employee sent by the app's shared API user, after checking it is an Employee and that the caller can read complaints.
- **Reason:** User's requests of 2026-12-16:
  - The Rider / Splicer dashboard (calls, In / Out SLA, MTTR, field / office / home hours, work for another team).
  - "Field location will be counted when he accepts the complaint: if he is in that complaint's area it is field, also when an Area 1 splicer works an Area 2 complaint."
- **Files or modules affected:** `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py`, `emp_tracking/field_staff_api.py` (new). App: Location-Tracker-Mobile-App CHANGELOG.
- **Testing (newsite only):**
  - `py_compile` OK.
  - `get_staff_dashboard` on the two employees with recent pings: OK in under 1 s. An unknown employee and a 350-day range are refused.
  - Controlled case, rolled back: a TEAM 4 splicer on a TEAM 2 complaint in Area 2, accepted at 11:00 (Version) and restored at 14:00, with pings 10:30–15:03 and 30 minutes at home. Result: field 2.5 h, home 0.5 h, other 1.5 h (before accepting and after restoring), 1 call In SLA, MTTR 3 h, other teams = TEAM 2: 1 call, 2.5 h.
  - **Not tested:** the main site; how much existing report numbers change on real data (newsite has almost no recent pings).
- **Pending items:**
  - Deploy with the app update. Review Field Staff Location Hours numbers after the deploy, because of the field-rule change above.
  - Complaints with no 2nd / team area and no position get field time only at their site's KMZ pins.

## 2026-12-16: Photos follow Fibre Pulling (A/B end or one photo), complaint history for the field team, SLA times as HH:MM:SS

- **Summary:**
  - **Photos follow "Fibre Pulling Required?" (Complaint Information):**
    - **Yes:** A End Photo + B End Photo.
    - **No:** one normal **Photo**. This is the new field `field_photo` (Attach Image, after B End Photo).
    - On the form each photo field shows only for its answer, or while it already has a photo.
    - `field_job_photo` takes end `P` for the one photo. It refuses any photo until Yes / No is answered, and refuses the wrong kind for the answer.
    - New `field_job_fibre_pulling` lets the Splicer / Assistant Splicer answer Yes / No from the app. It uses the same person and step checks as the RFO (Accepted / In Progress / Fiber Restored), and a comment records who answered.
    - When the photos for the answer are complete, the complaint's **Area Manager (Login)** gets a bell notification with the photos, plus a phone push if their login has an app token (`_notify_area_manager_photos`). A failure here goes to the Error Log and never fails the upload.
  - **History made simple, later the same day** (user, on the app screenshot: "too much info, make it look simple"):
    - The new `_simple_events` turns this complaint's history into one plain line per step: `{on, title, by}`.
    - App actions read "Accepted / Rejected: reason / A End photo added / RFO: … / Fibre pulling: …" with the employee's name.
    - Assignment Status, system notices (e.g. "no phone app registered") and IDs are left out. "Administrator" and the API user are not shown as the author. The stage line is skipped when the app's Accept / Reject comment already says it.
    - Tested on CMP-2611-40575: 7 lines (assigned Splicer, stage, Assistant Splicer, Accepted · name, A / B photos added · name, RFO).
  - **`field_job_history` (new, for the app's History sheet):** only for the complaint's Splicer / Assistant Splicer / 2nd ones. It returns:
    - **This complaint's own events, oldest first:** assignments with employee names, stage changes, rejection reason, RFO, Fibre Pulling and remarks from the Version log, plus Info / Comment comments (the app's actions).
    - **Up to 10 earlier complaints on the same route** (LINKID, else section, building or node, the same order as the app's route history), each with:
      - the team (names);
      - when it was accepted and restored (Version log), and the working time: accepted → Fiber Restored, else assigned → RKBG closed;
      - RKBG MTTR / SLA, RFO, remarks and rejection reason;
      - where the fault was: location, coordinates and the Fibre Pulled rows (team, core, length, coordinates);
      - the photos.
  - **SLA times as HH:MM:SS:**
    - **Complaint form and list:** RKBG MTTR, Company MTTR, Aging, Waiting for Confirmation and Delay in Aligning the Team read HH:MM:SS, with hours past 24 (e.g. `52:10:00`). This uses the docfield formatter `frappe.format` reads (checked on Frappe 16.54).
    - **NOC Summary:** Avg MTTR, MTTR Out of SLA, Day / Night MTTR and Pending aging read HH:MM:SS in tiles, table, footer and the CSV download. The "(h)" was dropped from the column names.
    - `summary_board` now sends those hours with 4 decimals (`HOURS_PRECISION`) instead of 1, so the seconds are right.
    - **NOC Performance and NOC SLA TAT Summary** (later the same day; user: "also convert NOC Performance and SLA TAT reports to HH:MM:SS"):
      - Avg MTTR reads HH:MM:SS in the table and the tiles; "(h)" was dropped from the column name.
      - The column is text, zero-padded, so it sorts correctly up to 99 hours.
      - In SLA TAT Summary the column is `avg_mttr_hms`; `avg_mttr` keeps the hours that the tile is worked out from.
      - `noc_reports.sla_tat_summary` and `figures` round MTTR to `HOURS_PRECISION` (was 2 and 1 decimals). The new `noc_reports.hours_hms()` does the formatting.
- **Reason:** User's requests of 2026-12-16:
  - Show the rider / splicer the earlier history of the complaint: who worked on it, for how long, where the fault was, photos and issues.
  - A / B end photos go to the Area Manager only when fibre pulling is Yes; with No, one normal photo.
  - The SLA format should be HH:MM:SS.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py` (photo rule, `field_job_fibre_pulling`, `field_job_history`, area-manager notification, header).
  - `complaint_information.json` (`field_photo`; depends_on on the A / B photos; modified 2026-12-16 14:00).
  - `complaint_information.js` and `complaint_information_list.js` (HH:MM:SS).
  - `noc_reports.py` (`HOURS_PRECISION`, `hours_hms`).
  - `emp_tracking/page/noc_summary/noc_summary.js`.
  - `emp_tracking/report/noc_performance/noc_performance.py` and `emp_tracking/report/noc_sla_tat_summary/noc_sla_tat_summary.py`.
- **Testing:**
  - `bench --site newsite.local migrate` ran; the `field_photo` column exists. `py_compile` passed for both Python files; `node --check` passed for the three JS files.
  - **In-process on newsite, rolled back:**
    - `field_job_history` returned the earlier complaint on LINKID BLK-PUN-00001 and 5 events with employee names. A wrong employee was refused.
    - **Photo rule:** before the Yes / No answer, an A photo was refused. With Yes, P was refused and A passed the checks (it stopped only at "Photo is required", since no file was sent). With No, B was refused and P passed the checks. "Maybe" was refused.
  - **HTTP on newsite, with the app's API key:** `field_job_history` returned the same data, and a wrong employee got HTTP 403.
  - `summary_board` (2026-09-01 → 2026-12-16) returned hours with 4 decimals (e.g. MTTR 7.4902 h = 07:29:25).
  - Both reports ran on newsite (2026-09-01 → 2026-12-16; `py_compile` passed):
    - NOC Performance, September 2026: 07:13:30 overall, day 06:41:30, night 09:46:42; the tiles match.
    - SLA TAT Summary, Team 1, September: 6.6172 h = 06:37:02; Avg MTTR tile 07:13:30.
    - `hours_hms`: 52.1667 h = 52:10:00, and None gives "".
- **Not tested:**
  - A real photo upload with the new rule.
  - The Area Manager notification: no upload completed a set, and the push needs a manager login with an app token.
  - The desk form / list and the NOC Summary page in a browser (cache cleared; not looked at).
- **Pending items:**
  - **Main site:** deploy together with the app change, and run `bench migrate` for `field_photo`.
  - Existing complaints with A / B photos and no Fibre Pulling answer still show the photos (the fields show while they have a value).
  - Performance Leaderboard still shows Avg MTTR in Frappe's Duration format ("7h 13m").
  - An MTTR of 100 hours or more sorts out of order in the two reports (the column sorts as text).
  - The two reports were not looked at in a browser.

## 2026-12-16: NOC executives' edit lock, complaint History tab, Registered On, Next-tab buttons, crews on the NOC map, RFO Type master

- **Summary:**
  - **Edit lock for NOC executives (Complaint Information):**
    - Who counts as a NOC executive: a user with the NOC Head role who is not the new EVision Settings field **Complaint edit approver** (meant for Rishi) and not a System Manager. There is no separate NOC Executive role.
    - For them a complaint is locked once it is restored (Fiber Restored, Awaiting Operator Confirmation, Resolved, Closed), or once it is from an earlier day. The day runs midnight to midnight and counts from when the complaint was created.
    - **Workflow actions are never held up.** Frappe reloads the complaint for a workflow action, so it changes only the stage.
    - Empty RFO / RFO Type / Remarks / closed-on times can still be filled in, because Close needs them.
    - Any other change is refused on the server (`check_edit_lock`). On the form the fields become read only, with a **Request Edit** button.
    - New doctype **Complaint Edit Request**. The approver gets a bell notification and an **Edit Requests** button on the complaint to approve or reject.
    - An approval lets that executive edit that complaint until midnight. Requests and decisions are added as comments on the complaint.
  - **History tab** on the complaint, grouped by day: registered, each stage change (from → to) and each edit, with who and when, plus edit requests and decisions. Built from Frappe's Version log (`get_complaint_history`).
  - **Registered On** (`registered_on`): the creation time. Shown in the complaint list and its filters. Patch `complaint_registered_on` fills existing complaints and adds the column after Operator in the list's saved columns.
  - **"Next" button** at the bottom of every complaint tab, opening the next visible tab.
  - **NOC map, team availability team-wise:**
    - One crew = 1 Splicer + 1 Assistant Splicer (`make_crews`).
    - Partners on the same open complaint pair first. Free splicers and free assistants then pair in member order. Anyone left over is "without partner".
    - Chips show crews free / busy / without partner. The roster shows the same line.
    - The map draws one two-person pin per crew instead of one per person. People who are not punched in and not on a job are left off the map, but stay in the roster.
  - **RFO Type master** (new doctype **RFO Type**: name, Enabled, Description; NOC Head can add and rename):
    - RFO Type and Reason for Delay in Aligning the Team link to it. The form offers only enabled types.
    - The mobile app's RFO list (`field_job_rfo_options`) and the NOC sheet import read the master.
    - Patch `rfo_type_master` loads the old dropdown (47 types, same order), any Customize Form options, and every value already on complaints, then removes those Property Setters.
    - In Master Data as "RFO Types".
- **Reason:** User's requests of 2026-12-16:
  - NOC executive cannot edit restored complaints; changes go to Rishi for permission; they edit only today's complaints, counted from midnight to midnight (user's choice). Complaint flow stages must still move on without waiting for permission.
  - The created date visible in the list.
  - Complaint history: who solved it the next day, and so on.
  - A Next button on every tab.
  - On the map, team availability team-wise (1 splicer + 1 rider = 1 team).
  - An RFO Type master so more types can be added.
- **Upgrade safety:** only the emp_tracking app changed: own doctypes, patches and documented form / layout APIs. The Next button uses `frm.layout.tabs` (checked on Frappe 16.54) and is guarded so it never breaks the form.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/complaint_edit_request/` (new: json, py)
  - `emp_tracking/emp_tracking/doctype/rfo_type/` (new: json, py)
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.{py,js,json}`
  - `emp_tracking/emp_tracking/doctype/evision_settings/evision_settings.{py,json}`
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.{py,js}`
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`
  - `emp_tracking/noc_complaint_import.py`
  - `emp_tracking/patches/complaint_registered_on.py`, `rfo_type_master.py` (new) and `delay_reason_to_remarks.py` (falls back to the master); `emp_tracking/patches.txt`
- **Testing (newsite.local only):**
  - `py_compile` on all changed Python files and `node --check` on both JS files: OK. JSON files parse.
  - `bench --site newsite.local migrate`: OK.
    - `complaint_registered_on` filled 28,668 complaints, all equal to their creation time, and added the list column.
    - `rfo_type_master` added 47 RFO Types. No complaint value is missing from the master, and no Property Setters are left.
  - Edit lock, with temporary users (an executive and an approver), everything rolled back — 13 of 13 checks passed:
    - The executive's edit was refused on an earlier-day complaint and on a restored one, and allowed on today's open one.
    - Filling an empty RFO and the Start Verification workflow action went through on a locked complaint.
    - Requesting is refused for non-executives and repeats return the same request. Only the approver can decide.
    - After approval the edit is allowed (valid till 2026-12-17 00:00). A rejected request stays locked. The approver and Administrator are not locked.
  - The first run found that Area Manager (Login) (filled automatically from the Area Manager) counted as an edit and blocked workflow actions. Fixed by skipping auto-fetched fields, then re-tested.
  - History of a test complaint listed registered, the stage change, the request, the approval and the edits, with names and times.
  - Crews: `get_team_availability` on newsite gave busy crews for the pairs on open complaints (nobody punched in today). A made-up team checked the pairing rules (busy pair, free pair, one without partner; an absent assistant and a Team Leader left out).
  - RFO master (rolled back): the app list has 47 types in the old order. A new type is named with single spaces and offered to the app; a disabled one is not offered; a duplicate is refused. A Closed complaint with an RFO Type still saves. A spacing bug in new type names was found and fixed in `autoname`.
  - **Not tested:**
    - In a browser: the form lock look, Request Edit / Edit Requests dialogs, History tab, Next buttons, crew pins and chips.
    - Logging in as a real NOC executive.
    - The main site (no code deployed there, no data changed).
- **Pending items:**
  - Main site: deploy and migrate, then set EVision Settings > Complaint edit approver to Rishi's login. Until it is set, Rishi (NOC Head) is treated as an executive, and requests are refused with a message to set it.
  - Users with both NOC Head and Area Manager roles would also be locked as executives. Not checked on the main site.
  - Browser check of the new form and map parts.

## 2026-12-15: Complaint photos re-encoded with Pillow; no shared URLs from de-duplication

- **Summary:** `field_job_photo` re-encodes every photo with Pillow (`_reencode_photo`, replacing `_photo_extension`) before storing it:
  - Only the picture is kept. Data appended to the file (an HTML "polyglot") and EXIF metadata (GPS position, phone model) are dropped. The picture is first turned upright, since EXIF held its orientation.
  - PNG stays PNG (transparency kept); JPEG and WEBP are stored as JPEG at quality 85.
  - A unique image comment (complaint, end, random part) makes each upload's bytes unique. Frappe's File de-duplication by content hash therefore never gives the photo another file's URL. Every photo gets its own `/files/<complaint>-<A|B>-end….jpg`.
- **Reason:**
  - User's request ("fix the photo dedupe and re-encode with Pillow"), after field-flow re-test #2.
  - A photo with the same bytes as an existing public file got that file's URL.
  - Images with extra data appended were accepted.
- **Upgrade safety:** Frappe core is not changed. `File.save_file` has no switch to skip de-duplication, so the content is made unique instead.
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py`. No app change.
- **Testing:**
  - `py_compile` OK.
  - `_reencode_photo` on newsite with sample images, no database writes:
    - A JPEG with EXIF (GPS and orientation) and HTML appended came out rotated upright, with no EXIF and no HTML.
    - The same input twice gave different bytes.
    - PNG kept RGBA, and WEBP became JPEG.
    - HTML, GIF, cut-off JPEG and empty files were refused.
  - Over HTTP on CMP-2611-40796 as its Splicer, the same JPEG was sent three times (A, A again, B), the first time with the phone name `p.html`. Each got its own URL: `CMP-2611-40796-A-end.jpg`, then `…-A-endbb7671.jpg`, then `…-B-end.jpg`. The replaced A file was deleted.
  - Cleanup: test Files, comments and Deleted Document rows deleted; fields and `modified` restored. The snapshot matched the one taken before.
  - Field-flow-tester re-test #3 on newsite, 16:10–16:33:
    - Dedupe fixed: four uploads of identical bytes got four separate URLs, and no other file's disk file was removed.
    - Re-encode fixed: EXIF / GPS removed and the photo upright; appended HTML / ZIP removed; WEBP to JPEG; transparent PNG kept; CMYK to RGB.
    - A 400-megapixel "bomb" PNG was refused in under 0.1 s, and the server stayed responsive.
    - All earlier fixes still hold. Cleanup was verified against a snapshot.
  - Not tested: a phone.
- **Pending items:**
  - Deploy to the main site with the other changes of today.
  - Found in re-test #3, not fixed yet:
    - **R3-1:** a cut-off JPEG is accepted and stored, padded with grey. `frappe/utils/image.py` sets Pillow's `LOAD_TRUNCATED_IMAGES = True` for the whole web worker.
    - **R3-2:** images between Pillow's warning and error limits (about 90–179 megapixels) are fully decoded, which costs up to about 0.7 GB of memory each.
    - **R3-3:** MPO JPEGs (a multi-picture format some phone cameras write) are refused.

## 2026-12-15: Complaint photos uploaded in one request; upload file types limited (newsite)

- **Summary:**
  - **`field_job_photo(complaint, employee, end)`** is now one multipart POST with the image in `file`, replacing the File-name version from earlier today.
    - It checks end, person and step first.
    - It reads the image (10 MB max) and detects the format from the content with Pillow: JPEG / PNG / WEBP only.
    - It creates the File itself (`<complaint>-<A|B>-end.<ext>`) attached to the complaint and field.
    - It deletes the earlier photo(s) of that end. `_check_photo_file()` is removed.
  - An invalid RFO value is shortened to 60 characters in the refusal message.
  - **newsite.local only, a setting (not code):** System Settings → Allowed File Extensions was empty (any type), now JPG, JPEG, PNG, WEBP, GIF, PDF, XLS, XLSX, CSV, KMZ, KML, DOC, DOCX, TXT, JSON, ZIP. That covers images plus the types already stored on the site (xls / xlsx / kmz) and common office / data files. HTML, SVG and JS uploads are refused.
- **Reason:** Re-test findings:
  - any recent unattached image of the shared API user, such as a punch photo, could be claimed as a complaint photo (N4);
  - replaced photos stayed attached (N2);
  - an over-long RFO was echoed whole (N3);
  - HTML / SVG uploads were served from the site's address (F8).
- **Not changed:** Error Log rows on refusals (N1). Frappe's `handle_exception` logs every exception while `developer_mode` is on (as on newsite) and only 500s otherwise.
- **Files or modules affected:** `complaint_information.py`. Site setting: newsite System Settings. App side: EmployeeTracker app CHANGELOG, 2026-12-15.
- **Testing:**
  - `py_compile` OK; the dev server reloaded at 15:44.
  - App `tsc` 0 errors; unit tests 94/94.
  - Field-flow-tester re-test #2 on newsite, about 15:45–16:05:
    - All four fixed: photo checked by content and old photo deleted (N2), RFO message shortened (N3), other uploads can't be claimed (N4), HTML / SVG / JS uploads refused while xlsx / kmz / png still work (F8).
    - The earlier fixes still hold.
    - Photos: JPEG / PNG / WEBP stored and served; HTML / SVG / text / GIF / HEIC / empty / cut-off refused; 11 MB refused; a wrong person or step creates no File.
    - Cleanup verified against a snapshot. That included Workflow Action and Error Log rows left by the earlier run.
- **Pending items:**
  - Main site: set the same Allowed File Extensions there too, after checking which types it stores.
  - Low, found in re-test #2:
    - When a photo's bytes match an existing public file, Frappe re-uses that file's URL (content de-duplication), so the stored URL can show another file's name. Deleting stays safe.
    - Images with extra bytes appended are accepted; re-encoding with Pillow would remove that and strip EXIF / GPS.
  - Deploy the server and app changes together.

## 2026-12-15: Complaint Information: field-job methods hardened after the test run

- **Summary:** fixes in `complaint_information.py` for findings of the field-flow test run on newsite.
  - **Empty employee:** `_field_job_doc()` is now the single person check for `field_job_action`, `field_job_rfo` and `field_job_photo`. An empty or null employee no longer matches an empty 2nd Rider / 2nd Splicer slot. Before, `employee=null` could save the RFO or Accept, and the comment read "by None".
  - **Bad parameters:** `_clean_param()` handles them. All parameters default to `None`. A missing, list / dict or over-long (over 140 characters) complaint / employee / end / file is refused with a message. Before, these gave a 500 (TypeError or ProgrammingError, with a filter reaching `db.get_value`). Free text (reject reason) and the RFO values have no length cap; the RFO values must still be dropdown options.
  - **`field_job_photo(complaint, employee, end, file)`:** takes the File **name** from `upload_file`, not its URL. `_check_photo_file()` accepts only:
    - a File created by the same API user within 30 minutes;
    - not attached elsewhere;
    - .jpg / .jpeg / .png / .webp by both name and stored URL (HEIC dropped);
    - with real image content (Pillow `verify`);
    - whose bytes are not already attached to another document.
  - The response and comment use the cleaned end (A / B).
- **Reason:** The test run could:
  - attach the site logo, a re-upload of another complaint's photo, or an HTML file named `.heic` as a photo;
  - act with a null employee;
  - get 500s from bad input.
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py` (no doctype or schema change). App side: EmployeeTracker app CHANGELOG, 2026-12-15 (sends the File name).
- **Testing:**
  - `py_compile` OK. The newsite dev server reloaded the file at 15:26.
  - Full re-test by the field-flow-tester agent on newsite, 15:29–15:37:
    - All five items are fixed (photo files, empty employee, In Progress / Fiber Restored, bad parameters, cleaned end).
    - Over HTTP: null / empty / missing employee → 417; list or dict values → 417 "must be text"; over-long → 417 without echo.
    - Photos: the logo file, an old file, a file attached elsewhere, a copy of another complaint's photo, HEIC / GIF / HTML / SVG and HTML bytes named .png were all refused. A fresh PNG / JPG / JPEG / WEBP for A and B was accepted.
    - In Progress / Fiber Restored were tested in-process with rollback; no complaint is at those steps on newsite.
    - The final snapshot matched the before-snapshot. Two accidental HTTP writes (Accept on CMP-2611-34943, RFO on CMP-2611-40796) were restored, and the restore was verified.
  - New low findings, not fixed yet:
    - each refusal can write an Error Log row;
    - replaced photos stay attached;
    - an invalid RFO is echoed in full;
    - any fresh unattached image from the shared API user (for example a punch photo) can be claimed if its File name is known.
- **Pending items:**
  - Main site: deploy with the app update. The old app sends `file_url` and will get "File is required" until it is updated; the photo feature isn't released yet.
  - Not fixed here, by decision:
    - the shared API user's broad permissions and key (F1);
    - public photo files (F7);
    - no `allowed_file_extensions` (F8);
    - 500s raised inside Frappe's own `upload_file` (core, not changed).

## 2026-12-15: Complaint Information: A End / B End photos from the mobile app

- **Summary:**
  - Two new **Attach Image** fields in "Restoration & Closure", under Remarks: **A End Photo** (`a_end_photo`) and **B End Photo** (`b_end_photo`).
  - New whitelisted `field_job_photo(complaint, employee, end, file_url)` in `complaint_information.py`, for the EmployeeTracker app. It checks the same things as `field_job_rfo`:
    - the employee is the Splicer / Assistant Splicer / 2nd on the complaint;
    - the step is Accepted / In Progress / Fiber Restored;
    - the file exists, is an image, and isn't attached to another document.
  - It then attaches the File to the complaint (`attached_to_field`), sets the field with `db_set`, and adds an Info comment.
- **Reason:** The user's request: "give option to them to upload A end and B end photo".
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.json` and `complaint_information.py`. App side: EmployeeTracker app CHANGELOG, 2026-12-15.
- **Note on `modified`:** the doctype JSON's `modified` is now `2026-12-15 16:31:00`.
  - It was already `16:30` from an earlier change today, later than the actual time (about 14:25 on the server).
  - Migrate re-reads the doctype only when this value is newer than the database's, so it had to be raised above 16:30.
- **Testing:**
  - newsite.local: `frappe.reload_doc` for the doctype; columns `a_end_photo` / `b_end_photo` exist.
  - Script with rollback (test files removed):
    - It set the A photo on an Accepted complaint and attached the File.
    - It refused a wrong employee, end "C", a missing file, a non-image, a complaint at "Assigned to Maintenance Team", and the photo of another complaint.
  - End to end over HTTP as `mobileapp@newsite.local`: upload, then `field_job_photo`; the field and the image URL worked. Cleaned up afterwards.
  - Not done: a full `bench migrate`, the desk form in a browser, the main site.
- **Pending items:**
  - Main site: deploy, then `bench migrate` (adds the two fields) and restart.

## 2026-12-15: Complaint Information: cleared vendor stays cleared; later-stage fields locked until their stage

- **Summary:**
  - **Assigned Vendor:** filled from the LINKID's Network Link only when the LINKID is set or changed (server `fill_from_link` and the form's `linkid` handler). The field's `fetch_from: linkid.mapped_vendor` + `fetch_if_empty` was removed. It refilled the vendor on every save after NOC had cleared it.
  - **Stage locks** on the form (doctype `depends_on` / `read_only_depends_on`):
    - Team, Assigned Vendor, Splicer / Assistant Splicer and their 2nd, Assignment Remarks: locked at New and NOC Verification, editable from Assigned to Area Manager. The role rule on Team / Vendor / Splicers stays.
    - Fibre Pulling and Restoration & Closure (RFO, RFO Type, Remarks): shown from Accepted (before: from Assigned to Area Manager / Assigned to Maintenance Team). They stay shown on a complaint that already has data there.
    - RKBG SR Closed On: editable from Fiber Restored. Company SR Closed On: from Awaiting Operator Confirmation. A time typed early was kept by the server's stamping and made MTTR / SLA wrong.
    - Reason for Delay / Delay Remarks: shown once the call was assigned to a team (or when already filled).
- **Reason:** The user reported "i selected no vendor still again it is applying vendor", then "in noc complaint we are able to enter info of further stage before hand that too without moving stage to next stage".
- **Files or modules affected:** `emp_tracking/doctype/complaint_information/complaint_information.json`, `complaint_information.py`, `complaint_information.js`.
- **Testing:**
  - newsite.local migrated; the new rules are in DocField, and no Property Setter overrides them.
  - Vendor logic tested on newsite without saving (rolled back), on CMP-2611-34940:
    - cleared vendor on the same LINKID stays empty;
    - a changed LINKID gives its vendor (J R COMUNICATION);
    - a new complaint gets its LINKID's vendor.
  - The new field rules were evaluated in Node for all 11 workflow states, with the Area Manager role; the table matched the stages above.
  - `node --check` and the JSON parse passed.
  - Not tested: the form in a browser, and the main site. INC000263055443 is not on newsite.
- **Pending items:**
  - Form-level only. The mobile app and API keep their own server checks: RFO from the app is already limited to Accepted / In Progress / Fiber Restored.
  - Main site needs a deploy and migrate.

## 2026-12-15: Blue form buttons kept readable on hover

- **Summary:** The blue top-right buttons drop Frappe's grey `btn-default` class when made blue: "Send to Area Manager" / "Send to …" (FTTH Work Order), "Match & Import" (KMZ Upload), "Start Import" / "Run Again" (FTTH Import) and "Mark Present" (Employee Checkin).
- **Reason:** The user asked why "Send to Area Manager" looked blank on hover. `add_custom_button` makes a `btn-default` button. Adding `btn-primary` left both classes, so on hover the light grey background showed under the white text.
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.js`, `emp_tracking/doctype/kmz_upload/kmz_upload.js`, `ftth/doctype/ftth_import/ftth_import.js`, `public/js/employee_checkin.js`.
- **Testing:** `node --check` passed on all four. Not tested: the hover in a browser.
- **Pending items:** Hard refresh (Ctrl+Shift+R) to see it. The main site needs a deploy.

## 2026-12-15: FTTH Work Order: "Edit KMZ route" button on the Route Map

- **Summary:** The Route Map on the Location & Survey tab now has an **✏️ Edit KMZ route** button at its top left, under the zoom buttons.
  - It opens the same route drawing map as "Draw Route on Map" in the KMZ section of the Distance & RFS tab: A / B ends pinned, click to add checkpoints, ODF / Encloser insert.
  - After saving, the form reloads and the Route Map shows the new route.
  - The button follows the same rule as that one: it shows for a saved work order whose A End Permission is not "No", and only to users who may edit the work order.
  - Then the old "Draw Route on Map" button (field `draw_kmz_route`) was removed from the KMZ section of the Distance & RFS tab, with its click handler. A End Permission changes now show / hide the Route Map button instead.
- **Reason:** The user asked: "here only give option to edit kmz file instead of in another tab", then "remove the draw route button from the other tab".
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`ftth.route_edit_button`, called from refresh and `lock_stopped_entry`), `ftth_work_order.json` (field `draw_kmz_route` removed, `modified` bumped).
- **Testing:** `node --check` passed and the JSON parses. newsite.local migrated: the `draw_kmz_route` field is gone from FTTH Work Order (DocField count 0). Not tested: the form in a browser, or on the main site.
- **Pending items:** Check in a browser after a hard refresh (Ctrl+Shift+R). The main site needs this deployed first.

## 2026-12-15: HR-EMP employees merged into their RKBG employee records (newsite only, data)

- **Summary:** newsite.local, data only. 44 HR-EMP-… Employee records were merged into the RKBG-MID-… record of the same person, with Frappe's rename-with-merge (`frappe.rename_doc(..., merge=True)`).
  - Every link moved and the HR record was removed. The links covered team members, complaints' splicer / assistant splicer and their 2nd, attendance, check-ins, location pings, Field Staff, team leaders and monthly performance.
  - 30,000+ links moved. No merge failed, and no link is left on a merged HR id.
  - The matching was by name, with the user's choices:
    - 38 clear matches, plus 5 likely ones: Malik Arjun Talwar → Mallikarjun Viranna Talawar, Ajay Hinge → Ajay Bojappa Shinge, Chetan Kadam → Chaitanya Kishor Kadam, Gaurav → Gaurav Makarand Thorat, Deepak → Dipak Madhukar Lad.
    - Tejas (HR-EMP-00035) → Tejas Gangadhar Chavan (RKBG-MID-00085).
    - Skipped: Abhishek (HR-EMP-00063) and Pratap Kachave (HR-EMP-00031). No RKBG match: Hemant Chaudhari, Ram Jamadar, Demo Shift Employee and the old test employees HR-EMP-00001–00012. These 16 HR-EMP records stay.
  - Copied names refreshed to the RKBG spelling (278 rows): Maintenance Team Member, Attendance, Employee Checkin, Staff Monthly Performance and Maintenance Team leader names.
- **Reason:** The user asked: "replace all HR id person with matching RKBG id". The team member lists used HR-EMP records with no app login, so punches and phone locations from the app (RKBG-MID records) never showed on the NOC map.
- **Files or modules affected:** none (data on newsite.local). Full database backup taken first: `sites/newsite.local/private/backups/20261215_115820-newsite_local-database.sql.gz`.
- **Testing:**
  - Merge tested first on one person (Dhammadeep Jondhale: 1,074 links moved; RKBG-MID-00003 went from 131 to 1,205), then the other 43. For each, links left on the old id = 0 and the old record is gone.
  - Afterwards all 27 active team members are RKBG ids. `get_team_availability` places Dhammdip Jondhale at his phone location (none before), and 2026-12-01 shows 2 present (1 before).
  - 1,485 complaints still name an HR id; these belong to the skipped / unmatched people.
  - Not tested: screens in a browser.
- **Pending items:**
  - Decide Abhishek, Pratap Kachave, Ram Jamadar and Hemant Chaudhari (most of the 1,485 complaints).
  - Main site not touched: it needs the same check, once its API key works.

## 2026-12-15: Demo logins for testing the OverHead (FTTH Work Order) flow (newsite only, data)

- **Summary:** newsite.local, data only. The user asked for a login demo to test the OverHead project flow.
  - New demo users: `projecthead@demo.local` (role Project Head) and `splicing@demo.local` (role Splicing Team).
  - With the existing `areamanager@demo.local` (Area Manager, Area 1), `fiberteam@demo.local` (Fiber Team "Amrut Rathod") and `finance@demo.local` (Accounts User), every stage owner now has a login.
  - All five use the same demo password, the one already in `workforce_dashboard/demo.py`. The password of the three existing users was reset to it. It is not written here.
- **Reason:** The user asked: "did you made login demo? i want to test the flow". The user chose "Overhead Project Flow".
- **Files or modules affected:** none (users and roles on newsite.local only).
- **Testing:** All five were logged in over HTTP on the bench server.
  - Each login returns "Logged In".
  - Work orders visible: Project Head, Area Manager, Splicing Team and Accounts 3,013; Fiber Team 14 (only its own team's).
  - Fiber Team and Splicing Team land on the work order list. Project Head and Area Manager land on Helpdesk, as these roles have no home page; Accounts lands on the Workforce dashboard.
  - Not tested: walking a work order through the stages in a browser.
- **Pending items:**
  - Project Head and Area Manager open Helpdesk after login. The work order list must be opened by hand, or a home page set for those roles.
  - Main site untouched.
- **Follow-up, same day:** the user asked for logins matching `Roles_Responsibility_Overhead.docx` and chose "quick logins": one demo login per document role, on the closest existing role. All use the same demo password (`management@demo.local` reset to it too). Missing roles (Project Manager, Field Supervisor, Stock In-charge, Senior Manager, NOC, Splicer, Rider, Assistant Splicer, Maintenance Vendor) were not created.
  - `projectmanager@` → Project Head; `seniormanager@` → Project Head + FTTH Manager.
  - `fieldsupervisor@` → Area Manager; `stock@` → Stock User + Stock Manager.
  - `nochead@` → NOC Head.
  - `noc@`, `splicer@`, `rider@`, `asstsplicer@`, `vendor@` → Maintenance Agent.
  - Testing: all 16 demo logins were logged in over HTTP and the visible records counted.
    - Work orders 3,013 (Fiber Team 14), complaints 28,667, stock entries 1,567, each only for the roles that have access.
    - Management sees neither work orders nor complaints, although the document gives it view of all.
  - Limits of the quick logins:
    - Splicer, Rider, Assistant Splicer and Maintenance Vendor see all complaints, and Field Supervisor all work orders, not only their assigned ones.
    - Most land on Helpdesk after login.

## 2026-12-15: NOC Map: team availability today

- **Summary:**
  - The NOC Dashboard's Map tab has a **Teams today** strip above the map, one chip per maintenance team: present / members, how many are free and how many busy.
    - Hovering a chip lists every member with their state.
    - Clicking a chip shows only that team's complaints and people; clicking it again shows all.
  - What the states mean:
    - **Present:** punched in today (any Employee Checkin) or a submitted Attendance of Present / Half Day / Work From Home. Punches count because attendance marking is paused on the main site until 2027-01-01.
    - **Busy:** put on a complaint that is open now, as splicer, assistant splicer or their 2nd. **Free:** present and not busy.
  - **People on the map:** each member's last phone location today (Location Ping) as a pin with their initials and a border in the team colour.
    - The pin is green when free, orange when busy, grey when not punched in, and faded when the location is over an hour old.
    - Hovering shows name, role, team, state and the time of the location. "People on map" hides the pins.
  - **What a busy person is working on:**
    - Clicking a person pin opens a person card in the side panel: state, where the pin's position comes from, and each open complaint they are on (building, ID, status, how long open, their role on it, e.g. Splicer / 2nd Assistant Splicer).
    - Dashed lines join the person to those complaints, and clicking a complaint shows it as a pin click does.
    - Clicking a team chip opens the team roster: busy first, then free, then not punched in, with their complaints and where each one is on the map.
    - Pin and chip hovers name the building and status, not just the ID.
  - **Every team member on the map**, not only those with a location today:
    - Without a location today, the pin uses the last location of an earlier day, else sits beside the complaint they are on, else at their saved home location (⌂).
    - These pins are faded, and the hover, card and roster say which position is used. Members with none of these show "not on map" in the roster.
    - Pins on the same spot are spread so each can be clicked.
  - **Employee symbol:** a map pin with a white person inside (a house when shown at home). The inside is the state colour and the outline the team colour; it replaces the round initials pin.
    - Its class is now `noc-emp-pin`. The first version's `noc-person` pin style also applied to the Employee Sheet's header, which uses that class name; that clash is gone.
- **Reason:** The user asked: "show team availability on noc map", then "how we can display information like if occupied then working on which complaint and all", then "also show team members on the noc map", then "give another symbol for employee".
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py` (new `get_team_availability`, with `work` details, `JOB_ROLES` and position `source`)
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.js` (strip, people pins, styles: `renderTeams`, `teamTitle`, `drawPeople`, `personStatus`, `workRows`, `bindWorkRows`, `showPerson`, `showTeamRoster`, `clearJobLines`, `placeOf`, `whereText`)
- **Testing:**
  - Local: `node --check` passed.
  - newsite.local, today: 6 teams, 27 members, 0 present. That is correct: newsite has no punches or locations today. Runs took 0.05–0.4 s.
  - newsite.local, 2026-12-01: present matches a direct count of that day's punches (1: Omkar Chavan, TEAM 5, busy on CMP-2611-40575). Busy members show their open complaints.
  - Person card, roster, chip hover and pin placement were rendered in Node from newsite's real data.
    - Omkar Chavan's card reads: "Busy · Working on (1) Lunkad Daffodils CMP-2611-40575 · Assigned to Maintenance Team · as Splicer · 16d".
    - Today, 4 of 27 members can be placed (beside their complaints); 23 show "not on map".
  - Not tested:
    - The page in a browser (strip, chips, pins, lines). Location-based pins could not be tried with data: no team member has ever sent a location on newsite.
    - The function as a non-admin NOC user (no NOC Head user on newsite), and the main site.
- **Pending items:**
  - Main site: needs a deploy and a browser hard refresh (no migrate needed).
  - Presence, busy and pins are only as good as the team member lists and the app's punches / location pings.
  - Data issue found on newsite: all 27 team members point to HR-EMP-… Employee records with no app login, while the app is used by RKBG-MID-… records. Example: TEAM 4's "Dhammadeep Jondhale" is HR-EMP-00042, but the locations come from RKBG-MID-00003 "Dhammdip Dhondiba Jondhale". Such members never show as present or at a phone location. The main site's member lists need the same check; it could not be done (main-site API key returned 401).

## 2026-12-15: Complaint push with the app's alert tone; RFO from the mobile app

- **Summary:**
  - **Alert tone:** the "new complaint" push to the Splicer / Assistant Splicer (`complaint_push.build_message`) and the System Manager test push (`send_test_push`) changed from channel/sound "default" to Android channel `complaints` and sound `complaint_alert.wav`. The app creates that channel from version 1.1.0 on. An older app still shows the push on its fallback channel with the phone's normal sound.
  - **RFO from the app** (`complaint_information.py`):
    - `field_job_rfo_options()` returns the RFO and RFO Type Select options from the doctype meta, so the app shows the same dropdowns as the desk.
    - `field_job_rfo(complaint, employee, rfo, rfo_type)` saves both. It checks the same things as `field_job_action`: the employee is the Splicer / Assistant Splicer / 2nd on the complaint, the step is Accepted / In Progress / Fiber Restored, and both values are valid options. It saves with `db_set` and adds an Info comment naming who set it.
- **Reason:** The user's request: the assigned Splicer / Assistant Splicer get the new-complaint notification with sound, and give the RFO with the existing dropdowns.
- **Files or modules affected:** `emp_tracking/complaint_push.py`, `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py`. App side: EmployeeTracker app CHANGELOG, 2026-12-15.
- **Testing:**
  - `py_compile` passed for both files.
  - newsite.local, a script with rollback (nothing kept):
    - The options call returned 4 RFO and 47 RFO Type choices.
    - On Accepted complaint CMP-2611-40796 the save stored "Own Fiber Issue" / "PMC MSEB ACTIVITY".
    - It refused a wrong employee (PermissionError), an invalid RFO, a missing RFO Type and a complaint at "Assigned to Maintenance Team".
    - `build_message` gives channel `complaints`, sound `complaint_alert.wav`.
  - After that test, `db_set` gets a copy of the values, so the method returns only rfo / rfo_type; not re-run after this one-line change.
  - Not done: bench restart (running workers still have the old code), the HTTP call from the app, the main site.
- **Pending items:**
  - Deploy to the main site and restart the bench.
  - The tone plays only in an app APK of version 1.1.0 or later; pushes with the app closed need Firebase for the APK.

## 2026-12-15: NOC Summary: MTTR of complaints closed Out of SLA, and aging of Pending

- **Summary:**
  - New **Pending aging** column, right after Pending: the average age of the complaints / cuts still pending at the end of that row's last day (up to now when the row ends today). Hover shows the oldest one. Ages of a day or more read like "3d 4h".
  - New **Pending aging** tile for the end of the range, with "N pending · oldest …" underneath. The footer shows the same figure.
  - New **MTTR Out of SLA (h)** column in the SLA group of the summary table: the average received → closed hours of the complaints / unique cuts closed Out of SLA in that row. "–" when none were.
  - Its footer shows the whole range's figure.
  - New **MTTR Out of SLA** tile, with the number closed out of SLA underneath.
  - Both are on by default. Views saved earlier get them switched on once, and Customize can hide them.
- **Reason:** The user asked: "In NOC summary, add MTTR for close complaint which are out of SLA", then "And for pending complete also, so aging time".
- **Files or modules affected:**
  - `emp_tracking/noc_reports.py` (`avg_hours`, `pending_aging`, `summary_board`: row and tile `out_mttr`, `pending_aging`, `pending_oldest`)
  - `emp_tracking/emp_tracking/page/noc_summary/noc_summary.js` (`ns_age`, tiles, columns, groups, cells, footer, NS_ADDED)
- **Testing:**
  - Local: `node --check` passed.
  - newsite.local: `summary_board` for November 2025 was run 4 ways (SRs / Unique cuts × all days / busiest days only).
    - The tile gives 23.1 h out-of-SLA MTTR against 13.1 h overall (304 closed out of SLA). Busiest days: 13.5 h against 6.1 h.
    - In all 176 rows, a row has the figure exactly when it has closures out of SLA.
  - Pending aging on newsite.local, 4 runs: November 2025 by day / busiest days / month (all teams), and 2026-11-15 to today by week. Each took 0.5 s or less.
    - The aged count equals the Pending tile each time (7 / 7, 9 / 9).
    - Every row with Pending has an aging, and rows without Pending have none.
    - November 2025: average 88.5 h, oldest 540.4 h. The range up to today: average 979.8 h, oldest 1917.2 h.
  - Not tested: the page in a browser, and the main site.
- **Pending items:** Main site: needs a deploy and a browser hard refresh (no migrate needed).

## 2026-12-15: Complaint: Reason for Delay in Aligning the Team is the RFO Type dropdown

- **Summary:**
  - "Reason for Delay in Aligning the Team" changed from free text to a dropdown with the same choices as **RFO Type**.
  - Old typed reasons that are not one of those choices were moved into the complaint's **Remarks** as "Delay reason: <text>", and the field was cleared. Otherwise those complaints would fail to save.
  - The NOC sheet import does the same: a sheet value matching an RFO Type is used, other text goes to Remarks.
  - New **Delay Remarks** field (Small Text) beside the dropdown. The two now sit on their own two-column row under Time & SLA: Reason on the left, Delay Remarks on the right.
- **Reason:** The user asked: "in Reason for Delay in Aligning the Team it should be same dropdown as RFO". The user chose the RFO Type list, and Remarks for the old text. Then: "also at side give remark option".
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.json` (`delay_reason`: Select, RFO Type options; new `sec_delay`, `cb_delay`, `delay_remarks`)
  - `emp_tracking/patches/delay_reason_to_remarks.py` (new, pre_model_sync) and `emp_tracking/patches.txt`
  - `emp_tracking/noc_complaint_import.py` (`build`)
- **Testing:**
  - newsite.local: `py_compile` and `bench --site newsite.local migrate` passed.
    - The patch is logged, and the field is a Select with the same options as RFO Type (column varchar 140).
    - The 96 complaints that had typed reasons now have them in Remarks, and none still holds free text.
    - A migrated complaint passes the Select check with "NORMAL CUT".
    - After the Delay Remarks change, a second migrate passed (exit 0). The `delay_remarks` column exists, and the field order is sec_delay, delay_reason, cb_delay, delay_remarks.
  - Not tested: the form in a browser, a re-run of the NOC import, and the main site.
- **Pending items:**
  - Main site: needs a deploy and `bench migrate`. The patch moves its typed reasons the same way.
  - The two option lists are kept in sync by hand: a new RFO Type must be added to `delay_reason` too.

## 2026-12-15: New Complaint: screenshot by paste only; Area and building from a WhatsApp-copied society line

- **Summary:**
  - Airtel FTTH message whose society line ends with the city and WhatsApp's time, e.g. `LOVENEST APARTMENT MOSHI Pune110:39 AM`: the time, the city (Pune / PCMC / Pimpri Chinchwad) and digits glued to the city are now dropped (`clean_society_line`). **Area = Moshi** and **building = Lovenest Apartment** then fill automatically. Before, the last word read was "AM", so no Area, and the building did not match.
  - On the Complaint Information form, the screenshot field no longer shows Frappe's **Attach** button. A screenshot comes in only by **Ctrl+V** on the form or the **Paste Image** button. It is still read to text and fills the form, as before.
  - After a paste, the file link and its remove (x) stay, so a wrong screenshot can be removed and pasted again.
  - Field label and description now say "Or Paste Screenshot (Ctrl+V)". A desk save of the DocType at 09:24 today had brought back the old "Attach Screenshot" wording.
- **Reason:** The user asked: "remove attach image in new complaint and just keep paste image", and "area is Moshi and building is Lovenest apartment so it should be auto filled".
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js` (`setup_paste_image`: CSS rule hides `.btn-attach` on the field; new `clean_society_line` used by `parse_complaint_message`)
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.json` (section / field label and description)
- **Testing:**
  - Local: `node --check` passed. The doctype JSON parses.
  - Parser run in Node on the real file:
    - The Moshi message gives node 26P, 0 customers, society "LOVENEST APARTMENT MOSHI".
    - Older formats are unchanged: "VRUNDAVAN SANKUL,SHIVANE", "SIDDHARTH HEIGHTS WANWADI".
    - Building numbers are kept: "GOLDEN TOWER 2", "WING B2".
  - newsite.local:
    - `locality_from_text("LOVENEST APARTMENT MOSHI")` gives Area Moshi (team area Area 6).
    - `best_building_match` on node 26P's 11 Sites picks "Lovenest Apartment". On the raw line it matched nothing.
  - Not tested: the form in a browser (hidden Attach button, Paste Image, full fill) and the main site. The main-site API key returned 401, so main-site data (Moshi Area, 26P Sites) was not checked.
- **Pending items:**
  - Main site: needs a deploy, `bench migrate` and a browser hard refresh. Moshi / Lovenest Apartment must exist there as on newsite, or the form asks to create the Area / pick the building.
  - The main-site API key in Downloads needs renewing.

## 2026-12-14: Employee Checkin: Office, Home and Field Hours on the day row

- **Summary:**
  - The one-row-per-day Employee Checkin (day entry) now also shows **Office Hours**, **Home Hours** and **Field Hours**, e.g. "0h 20m".
    - They come from the phone's Location Pings of that day: time within an office's radius (Shift Location), within the employee's home radius (Employee Home Location), and at sites of complaints they were sent on.
    - The rules are the same as the Field Staff Location Hours report and the NOC Employee sheet (`noc_dashboard.add_location_hours`).
    - A day with no location from the phone leaves them empty, not "0h 00m".
  - They are recomputed:
    - when a punch of that day is saved;
    - every hour, for today's and yesterday's rows, since pings keep coming while people work.
  - On migrate, day rows of the last 60 days get them filled once.
- **Reason:** The user asked: "employee checkin mein office hours, home hours and fields hours bhi dal do".
- **Files or modules affected:**
  - `emp_tracking/checkin_merge.py` (3 Custom Fields, `location_split`, `set_location_hours`, `refresh_location_hours`, backfill in `after_migrate`)
  - `emp_tracking/hooks.py` (hourly `refresh_location_hours`)
- **Testing:**
  - Local: `py_compile` passed.
  - newsite.local: `bench migrate` passed and the fields were created.
    - 2 of 277 day rows had pings and got hours. The others stayed empty, which is correct: no pings.
    - Ashok Narayan Dolas on 2026-11-23: office 0h 20m. The Field Staff Location Hours calculation gives 0.34 h office for that day, which matches.
    - No punch row other than the day row holds hours.
    - The hourly job ran without errors.
  - Not tested: the Employee Checkin list in a browser, and the main site.
- **Pending items:**
  - Main site: needs a deploy and `bench migrate`.
  - "Other" time (outside office / home / sites) is not shown on the row. It is still in the Field Staff Location Hours report.
  - Hours Worked (first IN to last OUT) can be more than office + home + field when the phone was off or elsewhere.

## 2026-12-14: App readiness on rkbg-iptech: attendance paused to 1 Jan 2027, auto-Absents removed, Employee Type aligned (site data)

- **Summary** (user's decisions after a readiness check of the mobile app on the main site):
  - **Attendance paused:** both Shift Types (Field 12 Hours / Office 09:30-18:30, Mobile App) now have Process Attendance After = **2027-01-01** (was 2026-12-11). HRMS marks nothing for December any more.
  - **Auto-marked Absents removed:** 228 cancelled (114 on 11 Dec, 114 on 12 Dec), only for employee-days with no Employee Checkin.
    - Kept: Half Day records, and the 2 Absents of people who punched that day.
    - One of those (RKBG-MID-00006, 11 Dec) was cancelled by mistake during a test and restored at once as amendment HR-ATT-2026-01077-1, with the same status and shift.
  - **Employee Type aligned with the shifts** (35 changed: 5 "Office" → Field Employee, 22 Office Employee → Field Employee, 8 Field Employee → Office Employee). Result: Field Employee 89, Office Employee 28.
  - **Field staff (89) Punch-In Location = "Anywhere"** (88 changed). The app still saves GPS with every punch.
- **Reason:**
  - The readiness check found that HRMS marked ~115 people Absent each night because only 5 employees had the new APK.
  - 80 employees could not punch in at all: field staff must punch from an approved home location or shift location, and only 1 of each existed.
  - Employee Type contradicted the work people do (36 Riders / Splicers typed Office; Accounts / NOC / Project Manager typed Field).
- **How:** REST API as the mobile API user, with one-off scripts kept outside the repo. Each ran as a dry run first, then applied. The pause was done before the cancellations so HRMS could not re-mark them.
- **Files or modules affected:** none in this app (site data: Shift Type, Attendance, Employee).
- **Testing:**
  - Re-ran the read-only readiness check. Field / Office 89 / 28; no field employee blocked from punching. Absent since 11 Dec: 1 per day (people who punched); Half Day 2 per day.
  - Test employee HR-EMP-00043 read back with the new type and rule before the bulk run.
  - Updates: 96 ok, 0 failed. Cancellations: 228 ok, 0 failed.
- **Pending items:**
  - 12 office staff still cannot punch in: 11 with rule "Home or Office" and 1 "Office Only" (RKBG-MID-00019). No home location is approved and no Shift Location is on their shift. Needs an office Shift Location on their Shift Assignments, or approved home locations.
  - 5 employees (company SWSPL) have no Holiday List; the app treats Sundays as off.
  - 10 O&M managers are Office Employee but the app still tracks their GPS / location hours as field (designation contains "Maintenance").
  - Before 1 Jan 2027, set Process Attendance After back to the real start once everyone has the app.

## 2026-12-14: FTTH Work Order: A End "No" locks the form, Section Name before save, feeder partner, "Plan building"

- **Summary:**
  - **A End Permission "No" stops entry there.** Every editable field after it (71 fields: B end, Mail approval, Survey, Fiber & Splicing, Distance & RFS, Billing) becomes read-only on the form, and the Draw Route / Approve KMZ buttons are hidden. A red notice says why. These stay open:
    - A End Permission (to change the answer);
    - A End Photo;
    - Site Status & Issues (to record why, or cancel).
  - Saving an existing work order also refuses a change to a locked field. Yes opens everything again. New work orders (Extract & Fill), imports and patches are not checked.
  - **Section Name is shown before saving.** It is filled as End Location / B End are typed or extracted. It is shown on opening when empty, without marking the form "Not Saved". The rule is the same as the server's, and names typed by hand or from HOTO are kept.
  - **Check Feeder Partner** asks "Replace it with RKBG Group?". Replace rewrites the Feeder Partner line of the pasted WO Message; Keep leaves it.
  - **Draw Route: insert a checkpoint as an ODF / Encloser.** Clicking a checkpoint now opens a menu instead of removing it at once. The choices are:
    - **Insert as ODF** or **Insert as Encloser / JC**: asks for a name, adds the type word if missing ("Shree Heights" → "Shree Heights ODF"), saves a new **KMZ Point** on the work order's GIS, and links the checkpoint to it, so it is saved with the route.
    - **Remove checkpoint**.
    
    The same name at the same spot reuses the existing point. Anyone who can edit the work order can insert. A comment on the work order records it. The user asked: "checkpoint 2 odf ya encloser hoga toh vo insert ka bhi option de do".
  - **"Plan building" is dropped from the B End name** taken from Nearest ODF / JC, and from the name used to look up B End coordinates. Typos are covered ("Plan builiding Vitthal Seva Sadan" → "Vitthal Seva Sadan"). "Sai Building" stays.
- **Reason:** The user asked:
  - "if A end permission is no no moving further we will stop entry there itself";
  - "before saving show data in section name";
  - "if this error ask if replace with RKBG Group";
  - "it should not include plan building na?".
- **Files or modules affected:**
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.js` (`lock_stopped_entry`, `stopped_fields`, `approve_kmz_visible`, `fill_section_name`, `show_section_name`, `ask_replace_feeder_partner`)
  - `emp_tracking/ftth/doctype/ftth_work_order/ftth_work_order.py` (`check_stopped_entry`, `stopped_locked_fields`, `STOPPED_OPEN_FIELDS`)
  - `emp_tracking/ftth/logic.py` (`PLAN_BUILDING` in `b_end_from_odf` / `b_end_building`)
  - `emp_tracking/ftth/tests/test_logic.py`
- **Testing:**
  - Local: `node --check` and `py_compile` passed.
  - Server: `unittest emp_tracking.ftth.tests.test_logic` ran 22 tests, all passed, including the new "Plan building" cases.
  - newsite.local, with a work order set to No and rolled back:
    - changing RSU was refused ("entry stops there, so RSU cannot be changed");
    - Issue Detail saved;
    - Yes together with RSU saved.
  - Feeder partner line replacement and Section Name rules were tested in Node with sample data.
  - `add_checkpoint_kmz_point` on newsite, rolled back:
    - "Zz Test Heights" + ODF became "Zz Test Heights ODF", typed ODF, on the work order's GIS (S6F);
    - the same call again returned the same point;
    - "Zz Corner JC" kept its name and was typed Encloser / JC;
    - an unknown type was refused.
  - Not tested: the form in a browser (read-only fields, hidden buttons, the dialog, the checkpoint menu and prompt on the map), and the main site.
- **Pending items:**
  - Main site: needs a deploy.
  - Existing B End values that already contain "Plan building" are not changed.
  - A point inserted from a checkpoint is saved at once, even if the route is then not saved. It stays in KMZ Points and can be deleted there.

## 2026-12-14: Floating reminder to fill the details of a new master record

- **Summary:**
  - On **every form**, a record made with **"+ Create a new …"** on a link field (quick entry or full form) is remembered as a **Master Data Reminder**. A new Area from the Complaint form's "Create new Area" dialog is remembered too.
  - Any form that links to such a record shows a yellow bar in its sticky page header, so the bar stays at the top while scrolling. Example: "⚠ New Area **Wanwadi** was created: fill its details: Team Area, Area Manager **[Fill details Area →]** ×".
    - The arrow opens the record in a new tab, so the form being filled is not lost.
    - "×" hides the row for this browser session only.
    - Back on the tab, the bar is checked again.
  - **Done** when the new record has been saved again after it was made and none of its main fields is empty. Main fields are the mandatory, list-view, standard-filter or bold fields that can be edited. A deleted record closes its reminder.
  - Forms make no extra server call unless they link to an open reminder.
- **Reason:** The user asked: "while filling out details if someone has created new data in master of other, keep a Reminder at top floating to fill that details too and give arrow to that doctype". When asked, they chose: every form, and the reminder stays until the details are filled.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/master_data_reminder/` (new doctype: `register`, `open_keys`, `for_form`)
  - `emp_tracking/public/js/master_reminder.js` (new: wraps `frappe.ui.form.update_calling_link`, draws the bar)
  - `emp_tracking/hooks.py` (`app_include_js`, `EV_ASSET_VERSION` 20261214a)
  - `emp_tracking/emp_tracking/doctype/area/area.py` (`create_locality` adds the reminder)
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js` (shows the bar right after "Create new Area")
- **Testing:**
  - Local: `py_compile` and `node --check` passed.
  - newsite.local (server): `bench migrate` passed and the doctype was created.
  - Server-side test, rolled back:
    - `create_locality("Zztest Locality")` added a reminder.
    - `for_form` returned it with missing fields Team Area and Area Manager, and the link `/desk/area/Zztest%20Locality`. An Area with no reminder was not returned.
    - Registering the same record twice kept one reminder, and a Single doctype was skipped.
    - After Team Area and Area Manager were filled, the reminder stayed open until the record had been modified later. It was then closed as Done, with Details Filled On set.
  - Not tested: the bar in a browser, a real "+ Create a new …" quick entry, the "×" button, and the main site.
- **Pending items:**
  - Main site: needs a deploy, `bench migrate` and a restart.
  - Reminders are kept only for records created from now on.
  - A record whose main fields are all filled by quick entry still shows "open it, check its details and save" until someone saves it again.
  - Only System Manager can open the Master Data Reminder list.

## 2026-12-14: Excel exports are formatted, not plain text

- **Summary:**
  - Every **Export → Excel** now downloads a formatted sheet. This covers list / Report view exports (e.g. Complaint Information, and the OverHead "Export to Excel" button) and query / script report exports. The sheet gets:
    - a bold white header on dark blue, centred and wrapped;
    - thin borders and light banded rows;
    - a frozen header row and first column, with filter arrows on the header;
    - column widths that fit the values (up to 50; longer text wraps);
    - real date / date-time formats (dd-mm-yyyy hh:mm);
    - for a report exported with "Include filters", the filters block on top with bold labels.
  - Frappe's own export still runs first, unchanged (permissions, filters, columns, access log). Only the finished .xlsx is restyled.
  - CSV, background (emailed) exports, files over 600,000 cells, and any file that fails to format download exactly as before. A failure is written to the Error Log.
  - Same day, after the user sent an OverHead `sites_dashboard` file ("see no change in excel format"): the app's own dashboard downloads, which do not go through Frappe's Export, are formatted the same way. These are the OverHead Sites / Billing dashboards' "Export to Excel" and the Workforce dashboard's Excel. On those files:
    - the title line is larger;
    - the Filters / Generated lines are bold;
    - the grouped table's Total row is bold.
- **Reason:** The user said: "can you format the export excel properly it is just text".
- **Files or modules affected:**
  - `emp_tracking/overrides/xlsx_export.py` (new: `export_query`, `export_query_report`, `format_xlsx`, `format_xlsx_safe`)
  - `emp_tracking/hooks.py` (`override_whitelisted_methods` for `frappe.desk.reportview.export_query` and `frappe.desk.query_report.export_query`)
  - `emp_tracking/ftth/dashboards.py` (`export_board`), `emp_tracking/emp_tracking/page/workforce_dashboard/workforce_dashboard.py` (`export_excel`)
- **Testing:**
  - Local: `py_compile` passed. Ruff is not installed on the server, so no lint was run.
  - newsite.local (server, through Frappe's request handler):
    - Complaint Information export (28,667 rows): header styled, frozen at B2, filter A1:H28668, widths fitted, dates in a date format, banding and border rules present.
    - "NOC Team Availability" report with a filters block: header found on row 3 (frozen at B4, filter from A3).
  - Timing for 28,667 complaints × 11 columns: Frappe's export took 6.7 s and the formatting 18.6 s. Before the switch to conditional formats, the formatting took 65 s.
  - OverHead dashboards on newsite: `export_board("sites")` (3,013 sites) and `export_board("billing")`. Every sheet had a styled header and filter arrows. The Summary header was found on row 5, below the title block. The grouped table's Total row was bold. No formatting errors were logged.
  - Not tested: the Workforce dashboard download, opening the files in Excel and viewing them, a download from a browser, and the main site.
- **Pending items:**
  - Main site: needs a deploy and a restart. No migrate is needed.
  - Background exports (Frappe emails a link) stay plain.
  - Frappe's export also adds an "Owner" column on its own. It is still in the file.

## 2026-12-12: Complaint between two team areas: both Area Managers are notified

- **Summary:**
  - New complaint fields **2nd Team Area** and **2nd Area Manager** (Location tab). The picker lists only the other team areas.
  - **Automatic:** on a new complaint, or when its node / LINKID / site / position changes, the system finds the complaint's position. It uses the same order as the NOC map: the complaint's own position, the operator's, the LINKID's, the building's KMZ pin, then the middle of the node's KMZ pins. If another team area's boundary is within **EVision Settings → "Between two areas" (default 500 m)**, or the point lies inside that area, it becomes the 2nd Team Area. A short alert says how far away it is and where the position came from.
  - **By hand:** NOC can set or clear the 2nd Team Area. A cleared value is not filled again until the position changes.
  - **Notification:** when a complaint reaches **Assigned to Area Manager**:
    - The managers of the team area and of the 2nd Team Area each get a **phone push** (their Employee's app and their login's app) and a **desk bell** (Notification Log) if they have a login.
    - If a 2nd Team Area is added later at that step, only the new manager is told.
    - A comment on the complaint records who was notified and who could not be reached.
    - Before this change, Area Managers got no notification at all.
  - NOC dashboard: an Area Manager's complaint count now also includes complaints of their team area and those where their area is the 2nd Team Area.
- **Reason:** The user asked: "if complaint lies between two area then both area manager should be notified". When asked, they chose: NOC picks the 2nd area plus automatic detection near the boundary, and phone push plus desk bell. The A-end / B-end node fields could not be used: only 2 of 8,237 links have them.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.json` (2 fields), `.py` (`set_second_team_area`, `complaint_position`), `.js` (2nd Team Area picker)
  - `emp_tracking/emp_tracking/doctype/area/area.py` (`metres_to_ring`, `other_team_area_near`)
  - `emp_tracking/emp_tracking/doctype/evision_settings/evision_settings.json` / `.py` (`second_area_distance_m`, default 500)
  - `emp_tracking/complaint_push.py` (`notify_area_managers`, `send_area_manager_alert`, `build_area_manager_message`; the old body is now `notify_field_team`)
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py` (`add_complaint_counts`)
- **Testing:**
  - Local: `py_compile` and `node --check` passed.
  - newsite.local (server): `bench migrate` passed.
  - At a corner of Area 2's boundary, the nearest other area was Area 2 at 0 m for Area 1 / Area 3, and Area 6 at 237 m for Area 2. The centre of Area 5 found no 2nd area.
  - A test complaint (node SVR → Area 1, placed at that corner) was saved. It got 2nd Team Area = Area 2 and 2nd Area Manager = Rahul Dilliwala. It was then moved through the workflow (Start Verification, Assign to Area Manager).
    - The desk bell went to the Area 1 login: "lies between Area 1 and Area 2: please assign a team".
    - With fake phone tokens and Expo stubbed (no real push sent), both managers got a push: "Assign a team: Airtel · FTTH / Wanowarie / Between Area 1 and Area 2 / INC… / Node SVR". The comment listed both.
    - Clearing the 2nd Team Area kept it empty.
    - Everything was rolled back.
  - Not tested: a real push on a phone, how the mobile app handles a tap on the new `"type": "complaint"` push, and the desk view in a browser.
- **Pending items:**
  - Main site: needs a deploy and `bench migrate`.
  - On newsite, only Area 1 has a login (a demo user) and no manager has a phone token. A manager is reached only once they sign in to the app or get a login. Sanket Khandare (Area 3) has no Employee linked to his Field Staff record, so he can only get the desk bell, once he has a login.
  - The mobile app may need to handle `data.type = "complaint"` to open the complaint on tap.
  - If the main site limits Area Managers with User Permissions, the second manager may not be able to open the complaint. This was not checked on the main site.
  - Existing open complaints are not checked for a 2nd area until they are saved again.

## 2026-12-12: NOC complaints: Team instead of Area, Area from the message, Splicer then Assistant Splicer

- **Summary:**
  - **Team replaces Area 1-6.** The complaint list's "Area" column (it showed the team area, Area 1-6) is now **Team**: TEAM 1-6 (or the vendor), in the team area's colour. It is followed by **Area**. On the form, "Assigned Maintenance Team" is labelled **Team**, and the hidden Team Area still sets the colours, the default team and the Area Manager.
  - **Area = locality from the pasted message.** It is read from the last word(s) of the Airtel PON TT society line, e.g. "SIDDHARTH HEIGHTS WANWADI" → **Wanowarie**.
    - Matching uses the NOC import's spelling list first (WANWADI → Wanowarie, KOREGAON PARK), then the locality names.
    - If the name is unknown, a dialog asks: pick a close existing spelling (e.g. WANOWRI → Wanowarie), pick any other Area, **create a new Area** (placed under the node's team area, so it gets that Area Manager), or Skip.
    - Lines ending in a building word (HEIGHTS, TOWER, COMPLEX…) are not taken as a locality.
    - Area is editable now, and the node no longer overwrites it with Area 1-6.
  - **Rider → Assistant Splicer, after Splicer.** The order is Splicer, Assistant Splicer, 2nd Splicer, 2nd Assistant Splicer. The field names `rider` / `second_rider` and the stored data are unchanged. The new name is used in:
    - Maintenance Team member role "Rider" (renamed by a patch);
    - phone notification text;
    - mobile accept/reject message;
    - NOC map panel;
    - Team Map count;
    - Field Staff Location Hours role filter;
    - Employee Performance role labels.
- **Reason:** The user asked: "in noc module replace Area with Team and area should be picked from [the message's] last word like Wanwadi, first keep splicer then assistant splicer". When asked, they chose:
  - Team + locality Area;
  - "create new or ask if it is existing because of spelling mistake";
  - Rider → Assistant Splicer everywhere.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/doctype/area/area.py` (`locality_from_text`, `create_locality`, `BUILDING_WORDS`)
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py` (`set_team_area_manager`, `fill_from_link`, `field_job_action` texts), `.js` (`fill_locality`, `ask_locality`, `area` handler, `fill_team_area_manager`, `load_team_people`, Assistant Splicer pickers), `.json` (labels, order, Area editable without the `linkid.area` fetch, Team in list / filter, Team Area hidden), `complaint_information_list.js` (Team and Area columns)
  - `emp_tracking/emp_tracking/doctype/maintenance_team_member/maintenance_team_member.json` / `.py` (role option)
  - `emp_tracking/complaint_push.py`
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.js`
  - `emp_tracking/emp_tracking/page/team_map/team_map.py` / `.js`
  - `emp_tracking/emp_tracking/page/employee_performance/employee_performance.py`
  - `emp_tracking/emp_tracking/report/field_staff_location_hours/field_staff_location_hours.js`
  - New patches `emp_tracking/patches/rider_to_assistant_splicer.py` and `emp_tracking/patches/complaint_list_team_column.py`, and `patches.txt`
  - `emp_tracking/patches/team_members_from_sheet.py` (writes the new role, so a fresh site does not fail)
- **Testing:**
  - Local: `node --check` passed on the 5 changed JS files. `py_compile` passed on the changed Python files. Both JSON files parse.
  - The form's parser was run in Node on the user's message. Result: INC000261945114, FTTH, down time 2026-11-20 03:44:26, 41 customers, node SVR, society "SIDDHARTH HEIGHTS WANWADI".
  - newsite.local (server): `bench migrate` passed. Both patches ran: 11 members are now Assistant Splicer and 0 Rider are left; the list columns are now …, Status, Team, Area, ….
  - `locality_from_text` results:
    - WANWADI → Wanowarie; SHIVANE → Shivane; KOREGAON PARK → Koregaon Park; "…, BIBWEWADI" → Bibvewadi; "ABC SOCIETY, BANER" → Baner;
    - WANOWRI → suggestions Wanowarie, Dhanori;
    - "SIDDHARTH HEIGHTS" → nothing.
  - `create_locality("wanwadi test", "SVR")` made "Wanwadi Test" under Area 1 with manager Akash Pardeshi. It was rolled back.
  - A complaint (validated, not saved) with node SVR and Area Wanowarie kept Area = Wanowarie, Team Area = Area 1, Team = TEAM 1, manager Akash Pardeshi. Without a node, Area Baner gave Area 3 and Sanket Khandare.
  - Doctype labels and order were checked through `get_meta`.
  - Not tested: the form, the dialog and the list in a browser, and the mobile app's accept/reject text.
- **Pending items:**
  - Main site: needs a deploy and `bench migrate` (patches + doctype). Its saved list columns are updated by the patch only if they include "Area".
  - Existing complaints still hold Area 1-6 in Area (from the old rule). They show correctly, but are not changed back to localities.
  - Not renamed, as they are other data: Employee / Field Staff designation "Rider", Staff Monthly Performance designation "Rider", NOC Service Request "Rider" fields, and the map hover labels already saved in EVision Settings.

## 2026-12-11: "Employee" tile on the HR Setup page

- **Summary:**
  - HRMS's **HR Setup** home page now starts with an "Employees" heading and an **Employee** shortcut tile. The tile is green and shows "N Active". Clicking it opens the Employee list.
  - The Employee link in the HR Setup sidebar was already there and is unchanged.
- **Reason:** The user asked: "in HR Setup add Employee list". The page showed only a chart and number cards.
- **How:**
  - `add_hr_setup_employee_shortcut()` runs at the end of `after_migrate`, in its own try block, because HRMS may re-import its standard workspace on migrate.
  - It writes the shortcut row and the page layout straight to the database. `Workspace.save()` would export the page into the hrms app in developer mode.
  - It is idempotent.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (new function, `after_migrate`, `import json`, change log).
- **Testing (newsite.local, on the server):**
  - `py_compile` passed.
  - The function was run twice and committed on newsite. The result was one shortcut (Employee, Green, "{} Active", status = Active). The page content now starts with header, shortcut, then the HRMS blocks.
  - `get_desktop_page("HR Setup")` returns the Employee shortcut.
  - The hrms app's files were not changed by this: `git status` in apps/hrms showed 10 changed files before and after. Those changes were already there.
  - The cache was cleared.
  - Not looked at in a browser.
- **Pending items:**
  - Main site: the tile appears after the next deploy, when migrate runs `after_migrate`.

## 2026-12-11: "Frappe HR" tile on the desk home asks which company; HR / payroll lists filter to it

- **Summary:**
  - Clicking **Frappe HR** on the desk home now opens a "Which company?" dialog.
    - It shows one icon tile per company that has Active employees the user can see. So RKBG IPTECH, RKBG INFRATECH and RKBG AUTOTECH appear, and an empty demo company such as SWSPL does not.
    - The tiles are styled like the desk home module icons. A tile shows the company's own logo. When the logo is shared, like the RKBG group logo, it shows a short name such as AU / IN / IP on a coloured square instead.
    - The current company has a ✓.
  - The choice is saved through Frappe's own **Session Defaults** (user default "company"), the same as Navbar → Session Defaults. HR then opens as before.
  - The default company is used by:
    - new documents (Employee, Leave Application, Payroll Entry, Salary Structure…);
    - the Company filter of reports;
    - the Employee Roster.
  - **Soft company filter on lists.** About 40 HR / payroll lists open with **Company = the chosen company**: Employee, Attendance, Leave Application / Allocation, Shift Assignment, Expense Claim, Payroll Entry, Salary Slip, Salary Structure (Assignment), Additional Salary and others (`_HR_COMPANY_LISTS` in hooks.py).
    - It is a normal filter, so the user can remove it with its ✕.
    - Choosing another company also re-filters the lists already open in the tab.
    - HRMS's own list settings still run first (the onload is chained).
  - Closing the dialog opens nothing. In desk edit mode the tile works as before.
- **Reason:** The user asked: "HR pe click karne ke baad ask which branch: iptech, infratech or autotech", and then "unka data bhi separate dikhega na?". They chose option 1, the soft filter. Option 2 was strict User Permissions.
- **Files or modules affected:**
  - `emp_tracking/public/js/hr_company_picker.js` (new)
  - `emp_tracking/public/js/hr_company_filter.js` (new)
  - `emp_tracking/hooks.py`: `app_include_js`, `doctype_list_js` (built from `_HR_COMPANY_LISTS`), `EV_ASSET_VERSION` → "20261211c"
- **Testing (newsite.local, on the server):**
  - `node --check` and `py_compile` passed.
  - The hook loads the files, and the asset is served from `sites/assets/emp_tracking/js/`.
  - The company query returned exactly RKBG AUTOTECH, RKBG INFRATECH and RKBG IPTECH.
  - `set_session_default_values({"company": …})` returned "success" and changed the default. This was rolled back, and the cache was cleared afterwards. The default is back to RKBG IPTECH.
  - The list JS (`get_meta(...).__list_js`) of Leave Application, Salary Slip, Employee and Shift Assignment contains the filter code. Shift Assignment still has its "Weekly Roster" code.
  - The `_HR_COMPANY_LISTS` names do not leak into the hooks. All 40 doctypes exist on newsite.
  - **Not tested in a browser:** the click interception, the dialog, and the filter appearing on the lists.
- **Pending items:**
  - Workspace number cards and charts still count all companies.
  - Lists outside `_HR_COMPANY_LISTS` are not filtered.
  - Needs commit, push and a deploy for the main site.

## 2026-12-11: Employee Roster: day details on click; choose Weekly Off, Leave or Shift at the top

- **Summary:**
  - New **mode bar** above the calendar: **Info | Weekly Off | Leave | Shift**. Users who cannot edit see only Info.
  - **Info** (default): clicking a day opens a dialog with:
    - the weekly off or holiday, with the holiday list;
    - the shift (Shift Assignment or Default Shift);
    - leave applications, attendance (in/out, hours, late), checkins and the salary slip.
    - Each item links to its record.
  - **Weekly Off**: works as before. Click a day to set or remove the off.
  - **Leave**: pick a Leave Type (and optionally Half Day), then click a day.
    - After a confirm, a one-day **approved and submitted Leave Application** is created. HRMS's own checks run: leave balance, overlaps, already-Present attendance.
    - Clicking a leave day cancels a one-day leave. A longer leave is refused, with a link to open it.
    - Weekly off and holiday days are refused.
  - **Shift**: pick a Shift Type, then click a day. The employee gets that shift for that day only. Cells show the shift code in this mode (e.g. O = Office, F = Field), and the legend lists the codes.
    - An existing assignment that covers the day is never deleted, because checkins or attendance may link to it. If it started earlier, it ends the day before. If it starts that day, it is marked Inactive. If it ran past the day, a copy continues from the next day, and open-ended stays open-ended.
    - Choosing the shift the employee already has changes nothing.
- **Reason:** The user asked: "when clicked show information; also give an option at the top to select what they have to assign: WO, leave or shift".
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/employee_roster/employee_roster.py`: new `get_day_info`, `set_leave`, `cancel_leave`, `set_shift`, `shift_codes`; cell building shared in `_cells`.
  - `emp_tracking/emp_tracking/page/employee_roster/employee_roster.js`: mode bar, Info dialog, leave and shift clicks, styles.
- **Testing (newsite.local, on the server, in one transaction rolled back afterwards):**
  - `node --check` passed for the JS.
  - `get_roster` for December: 171 employees. Shift codes were F = Field 12 Hours, O = Office 09:30-18:30.
  - `set_shift` on RKBG-MID-00005, whose Office assignment is open-ended from 2026-01-01, to Field on 16 Dec. Result:
    - Office 01 Jan – 15 Dec
    - Field 16 Dec
    - Office from 17 Dec, still open-ended
  - The same call again returned "Already on …". Switching back to Office made the Field day Inactive and added an Office day.
  - `get_day_info` showed the right assignment.
  - `set_leave` with Leave Without Pay on 17 Dec created and submitted HR-LAP-2026-00006. The cell then showed L, and Info listed the leave. `cancel_leave` cancelled it, and the cell was cleared.
  - Leave on a weekly off was refused. A Guest user was refused (PermissionError).
  - Not checked in a browser: the mode bar layout, the Info dialog look, the confirms.
- **Pending items:**
  - Needs commit, push and a Frappe Cloud deploy before it is on the main site.
  - Switching a day back to the original shift leaves an extra one-day assignment, instead of merging it back. This is harmless, but the Shift Assignment list grows.

## 2026-12-11: Employee Checkin shows check in + check out on one row with hours worked; missing punch reminders

- **Summary:**
  - **Employee Checkin list: one row per employee per day.** The day's first IN shows:
    - **Check Out**: the day's last OUT
    - **Hours Worked**: first IN to last OUT, e.g. "9h 17m", counted the same way as the attendance Shift Types
  - The list shows only these "Day Entry" rows by default. **Show All Punches** brings back every punch, and **One Row Per Day** switches back; the choice is remembered in the browser.
  - The OUT records are not deleted, because HRMS auto attendance needs them.
  - The row updates itself on every new punch, edit and delete (doc_events on_update / after_delete). Older checkins are filled on migrate.
  - **Hours rule:** it was already in EVision Settings → Office Attendance ("Office full day" + "Grace", saved onto the office Shift Type, which counts punches 00:00–23:59). So hours worked outside the 09:30–18:30 office time already give Present.
  - **Missing punch reminders** (EVision Settings → Office Attendance → "Missing punch reminders"):
    - **Remind to check in at:** after this time, an employee with no punch today is reminded.
    - **Remind to check out after (hours):** when this many hours have passed since the first check-in and the last punch is still an IN, the employee is reminded.
    - Reminders go to the phone (Expo push, like the app's other notifications) and to the bell of the employee's User, at most once per employee per day. A scheduler job runs every 15 minutes.
    - Only Active employees who punch in the app: Mode of Attendance = Mobile App, or an active Shift Assignment / Default Shift of the app's Office / Field Shift Types (the main site's setup of 2026-12-10). Tested: an employee with only an Office Shift Assignment was reminded. Skipped on their weekly off / holiday (Holiday List Assignments, so the Weekly Off Roster is respected), on an approved leave, and when that day's attendance is already marked.
    - Both settings are empty = off.
  - **Removed the same day:** a first version made a separate report, "Checkin In Out Summary". The user said: "I don't want a report, in Employee Checkin only, merge the two into one entry". Its files were deleted and its Report record was deleted from newsite.local.
- **Reason:** User: in Employee Checkin, show in and out together in one entry with the hours completed; a settings rule to mark Present when enough hours are done, even outside the office shift time; and a notification when someone has not checked in or checked out.
- **Files or modules affected:**
  - new `emp_tracking/checkin_merge.py`: Custom Fields custom_check_out, custom_hours_worked, custom_day_entry on Employee Checkin; refresh_day; after_migrate backfill
  - new `emp_tracking/punch_reminders.py`
  - `public/js/employee_checkin_list.js` (day-entry filter and toggle)
  - `emp_tracking/doctype/evision_settings/evision_settings.json` (4 fields) and `evision_settings.py` (validation, change log)
  - `hooks.py` (doc_events Employee Checkin, after_migrate, scheduler_events cron `*/15 * * * *`)
- **Testing (newsite.local, bench execute):**
  - `checkin_merge.after_migrate` was run on newsite and kept, the same as a migrate would do: it created the 3 fields and filled 523 checkins / 289 employee-days, each day with exactly one Day Entry (e.g. 09:00 → 18:17 = 9h 17m). The list columns are now Employee Name, Log Type, Work Mode, Time, Check Out, Hours Worked.
  - Punch events, in a rolled-back transaction:
    - IN 06:00 → 1 row, no out
    - + OUT 13:00 → 13:00, 7h 00m
    - + IN 14:00 and OUT 19:30 → 19:30, 13h 30m
    - OUT moved to 20:15 → 14h 15m
    - first IN deleted → the 14:00 IN became the day entry, 20:15, 6h 15m
  - Reminders, in a rolled-back transaction with commit disabled, 4 employees set to Mobile App, check in at 10:30, check out after 9 h:
    - at 10:00, nobody was due
    - at 10:45, the employee without a punch got the check-in reminder
    - at 16:15, the employee in since 07:10 got the check-out reminder
    - once that day's attendance was marked, that employee was no longer reminded
  - Full send: 1 bell notification. A second run sent nothing more (once a day).
  - `py_compile`, `node --check` and JSON parse passed. `bench clear-cache` was run on newsite.
  - **Not checked in a browser** (list filter and toggle not seen on screen). No real phone push was sent.
- **Pending items:**
  - **Main site:** needs a deploy, `bench migrate` (creates the fields and fills the old checkins) and a restart. The last deploy failed at "Clone Repositories"; this work is not committed or pushed.
  - **To switch reminders on:** set the times in EVision Settings → Office Attendance. Reminders reach only Mobile App employees; on newsite no employee has that mode.
  - The hours rule marks attendance only for employees with one of the app's Shift Types (Default Shift is filled for Mode of Attendance = Mobile App).
  - The day's row keeps HRMS's "Time" label for the check-in time.

## 2026-12-11: Employee Roster calendar for weekly offs (synced with attendance and payroll); reports follow it

- **Summary:**
  - **New page Employee Roster** (`/app/employee-roster`; sidebar Emp Tracking → Attendance, also in the RKBG sidebar). It is a month calendar, employees down the side and days across.
    - Each cell shows: **WO** weekly off, **H** company holiday, **L** approved leave, the attendance letter (P / A / HD …), and 🔒 when a salary slip covers the day.
    - Filters: month (‹ ›), company, department, work location, search.
    - **Click a day:** weekly off on / off.
    - **Click a name:** "same day every week" for the month.
    - **Weekly Off Rotation:** many employees and weeks at once, e.g. Monday → Thursday, with "Different day for each employee", Preview and Apply.
    - Only HR Manager, HR User and System Manager can change anything; the server checks again.
  - **How it syncs:** each employee gets their own Holiday List, "<company list> - <employee>" (e.g. "RKBG Holiday List 2026 - RKBG-MID-00001"), assigned to them with a Holiday List Assignment. HRMS reads only this list, so HRMS attendance (no Absent on an off day), leave (holidays inside a leave) and payroll (payment days) all use the calendar's offs.
    - The list starts as a copy of what was in effect, so nothing changes until a day is clicked.
    - The company holidays in it always follow the company list: saving the company list copies its holidays into every employee list.
  - **Rules (user's choices):**
    - Only weekly offs are set here.
    - A past day made off cancels its submitted **Absent** attendance; the page asks first. Present / Half Day stays.
    - Days inside a submitted **Salary Slip** are locked.
    - Company holidays and approved leave days cannot be clicked.
  - **Fixed:** the Employee Attendance Detail report, the Workforce Dashboard and the punch reminders now follow Holiday List Assignments date by date (shared `weekly_off_roster.employee_holidays()`). Before, they read Employee.holiday_list / the Company default, which HRMS 16 no longer uses. Behaviour change on the Workforce Dashboard: a holiday list with no dates in the period now shows its "Weekly Off" day as off, like the report.
  - **Replaced the same day, never deployed:** a first version made one Holiday List Assignment per employee per week, with shared "<base> - WO Monday" lists, from a "Weekly Off Roster" button on the Holiday List Assignment list. That button and its file were removed; the rotation tool now lives on the Employee Roster page and writes into the employee lists.
- **Reason:** User: the weekly off is different for each employee and changes every week. They wanted a calendar view of the employee roster to set weekly holidays, synced internally with attendance and payroll.
- **Files or modules affected:**
  - rewritten `emp_tracking/weekly_off_roster.py`
  - new page `emp_tracking/page/employee_roster/` (json, py, js)
  - `hooks.py`: Holiday List on_update → sync_company_holidays; the Holiday List Assignment list script was removed
  - `emp_tracking/page/workforce_dashboard/setup.py` (menu link)
  - `emp_tracking/report/employee_attendance_detail/employee_attendance_detail.py`
  - `emp_tracking/page/workforce_dashboard/metrics.py`
  - deleted `public/js/holiday_list_assignment_list.js`
- **Testing (newsite.local, bench execute, one transaction rolled back):**
  - The roster loaded 164 RKBG IPTECH employees × 31 days.
  - **Click 14 Dec on, 13 Dec off:**
    - The employee list was made and assigned.
    - HRMS's `get_holiday_list_for_employee` returned it.
    - December offs became 6, 14, 20, 27, plus H on 25.
    - November stayed as before (Sundays; 8 Nov is a holiday).
  - **Past day with a submitted Absent (8 Dec) made off:** the Absent was cancelled (docstatus 2).
  - **Blocked:** 25 Dec (company holiday), a day of approved leave, a day inside a submitted salary slip.
  - **"Every Wednesday" for December:** 2, 9, 16, 23, 30.
  - **Rotation** Monday / Thursday, 2 weeks from 14 Dec, stagger on:
    - one employee off on 14 and 24 Dec, the other on 17 and 21 Dec
    - each week kept exactly one weekly off (the week's Sunday was removed)
    - a re-run changed nothing
  - **Holiday sync:** adding 31 Dec to the company list put it in both employee lists.
  - **HRMS payroll lookup** (`get_holiday_dates_between_range`) and the attendance report showed the same days.
  - **Permissions:** a non-HR user was refused.
  - After the rollback: no employee lists, no employee assignments.
  - `py_compile` and `node --check` passed.
  - `bench migrate` was run on newsite.local: the page and the sidebar links (Emp Tracking, RKBG) exist.
  - **Not checked in a browser** (page layout, colours, clicks not seen on screen).
- **Pending items:**
  - **Main site:** needs a deploy, `bench migrate` and a restart. The deploy is blocked by the Frappe version (HRMS needs Frappe ≥ 16.60; the bench group has 16.35). This work is not committed or pushed.
  - **Shift Type "Office 09:30-18:30 (Mobile App)"** has Holiday List "RKBG Holiday List 2026" set (on newsite). HRMS auto attendance for that shift uses that list and ignores the calendar's offs until the field is cleared. The rotation preview warns about it.
  - **Lists are per company list (year):** 2027 needs a 2027 company Holiday List assigned to the company first.
  - Removing a weekly off on a past day does not mark attendance; HRMS auto attendance or HR marks it.

## 2026-12-10: Sites / Billing dashboards redesigned (cleaner look)

- **Summary:**
  - Top row: 4 big cards, with a progress bar where a share makes sense.
    - Sites: Total, Work in progress (not RFS yet; new figure), RFS Done, On Hold.
    - Billing: Past RFS, Billing pending, Billed, Outstanding ₹.
  - The other figures sit in one strip of small numbers.
  - The per-status tiles (New, Survey, Fiber Laid …) are replaced by one coloured stacked status bar with a clickable legend.
  - "Pending at", "Who has to act", the billing pipeline and payment status are now labelled horizontal bar lists, with full names, count and % (no more "..." labels or extra chips).
  - The month chart is full width.
  - Table: number columns that are 0 for every row are hidden (they stay in the Excel export); new header and row style.
  - Fixed: the count text showed raw HTML (`<div style='text-align: right'>3013</div>`). `oh.fmt` now uses `format_number`.
  - Every card, bar and legend item still opens its sites in the Work Order list.
- **Reason:** User (with a screenshot): "too much, make it look beautiful".
- **Files or modules affected:** `ftth/dashboards.py` (tile tiers / %, chart types), `public/js/oh_tools.js` (renderer and CSS), `hooks.py` (EV_ASSET_VERSION 20261210b).
- **Testing (newsite.local, bench execute):**
  - Every count card matches its Work Order list count. Sites: 2985 / 1577 / 1408 / 1282, received 2, RFS 2, not closed 2985, cancelled 28. Billing: 1408 / 1408 / 0, AT 1406, HOTO 1406.
  - Excel export still builds.
  - `py_compile` and `node --check` passed.
  - **Not seen in a browser.**
- **Pending items:** not on the main site yet (deploy + restart; the earlier dashboard entry also needs `bench migrate` there). Billing amounts are 0 on newsite, so the ₹ cards were not checked with real data.

## 2026-12-10: Employee Checkin "Mark Present": HR approves a day's attendance

- **Summary:**
  - **Employee Checkin form:** a **Mark Present** button in the top right. After a confirm, that employee's Attendance for the checkin's day becomes Present.
  - **Employee Checkin list:** **Actions → Mark Present** for the selected checkins, one Present Attendance per employee per day. HRMS's own list actions (Fetch Shifts, Check In / Out) are kept.
  - The new `checkin_attendance.mark_present` does the work for each employee-day:
    - If the day is already Present, nothing changes.
    - A draft attendance is set to Present and submitted.
    - A submitted Absent / Half Day / other attendance is cancelled and amended to a new Present one, so the old one stays in history.
    - Otherwise a new Present attendance is made and submitted.
    - In every case, the day's checkins are linked to the Present attendance and a comment records who approved it. A day that fails (e.g. a leave on that day) is reported on screen without stopping the others.
  - Only HR Manager, HR User and System Manager see the button. The server checks these roles again, plus Attendance create / submit permission.
- **Reason:** User: "on main site in employee checkin give button on top right corner to approve attendance and mark it as present". The user chose: both form and list; replace an existing non-Present attendance; HR Manager + HR User only.
- **Files or modules affected:** new `emp_tracking/checkin_attendance.py`, `public/js/employee_checkin.js`, `public/js/employee_checkin_list.js`; `hooks.py` (doctype_js, doctype_list_js).
- **Testing (newsite.local, bench execute, in one transaction rolled back afterwards):**
  - On checkin EMP-CKIN-12-2026-000002 (day with no attendance), the Present Attendance HR-ATT-2026-01068 was made and the checkin was linked to it.
  - After that attendance was replaced by an Absent one, Mark Present cancelled the Absent one and made HR-ATT-2026-01068-2 (Present, amended from it).
  - A third run gave "already present".
  - A user without HR roles was refused (PermissionError).
  - After the rollback the day had no attendance again.
  - `py_compile` and `node --check` passed.
  - **Not checked in a browser** (button placement and the dialogs were not seen on screen).
- **Pending items:**
  - **Not on the main site yet:** rkbg-iptech.mymagicerp.com needs a deploy of this code and a restart. No migrate is needed for this part.
  - Night shifts: the day is the calendar date of the checkin time, as in the "Daily Punches" report. A punch after midnight counts for the next day.

## 2026-12-10: OverHead Project: Sites and Billing dashboards, Export to Excel, Paste Image

- **Summary:**
  - **Sites Dashboard** (`/app/oh-sites-dashboard`) and **Billing Dashboard** (`/app/oh-billing-dashboard`): new Desk pages (module FTTH), on the OverHead Project sidebar under FTTH after "FTTH Dashboard".
    - **Sites:**
      - Tiles: total, New, Pending, Survey, On Hold, Fiber Laid, Splicing Done, RFS Done, Closed, Cancelled, received / RFS this month, and the average pending age.
      - Charts: sites by status; pending buckets (same rules as FTTH Site Pending Summary, each opening that report's site list); received vs RFS per month; pending sites by stage.
      - Table per GIS / Area / Vendor / Area Manager.
    - **Billing** (sites with status RFS Done):
      - Tiles: AT pending, HOTO signature pending, billing pending, billed, invoice not sent, and the invoiced / received / outstanding / overdue amounts.
      - Charts: pipeline, payment status, invoiced vs received per month.
      - Table per GIS / Vendor / Billing Year / Area Manager / Area.
      - "Date on" picks the date that From / To filter (RFS, Invoice, HOTO, PO, WO Received).
    - Filters in the page header and quick ranges (All time / This month / Last 3 months / This FY).
    - A tile, chart chip or table number opens the FTTH Work Order list with exactly those sites.
    - **Export to Excel** (top right) gives three sheets: Summary, the table, and one row per site.
  - **Export to Excel on OverHead lists and reports:**
    - On the List / Report view of every OverHead doctype (module FTTH, plus Area, GIS Node, Site, Network Link, Maintenance Team / Vendor, KMZ Upload, Stock Entry), a top button **Export to Excel → Columns on screen / All fields**. It uses Frappe's own `export_query`, with the list's filters and sort, so export permission and row permissions apply. It is shown only to users who may export.
    - On FTTH query / script reports, the button opens the report's own Export dialog.
  - **Paste Image** in every upload dialog: a "Paste Image" source button (reads an image from the clipboard), and **Ctrl+V** while the dialog is open adds a copied image or screenshot. Built through Frappe's `FileUploader.UploadOptions` hook and a subclass of `frappe.ui.FileUploader`; no core file was edited.
- **Reason:** User: "in the OverHead project make a dashboard for sites (new, pending etc.) and a separate billing dashboard; on all reports / data an option on top 'Export in Excel'; and where an image can be uploaded, give a paste image option".
- **Files or modules affected:** new `ftth/dashboards.py`, `ftth/page/oh_sites_dashboard/`, `ftth/page/oh_billing_dashboard/`, `public/js/oh_tools.js`; `hooks.py` (app_include_js, EV_ASSET_VERSION 20261210a); `emp_tracking/page/workforce_dashboard/setup.py` (OverHead menu).
- **Testing (newsite.local):**
  - `bench migrate` passed; both pages exist and the OverHead Project sidebar lists "Sites Dashboard" and "Billing Dashboard".
  - `sites_board`: 3,013 work orders in 0.4 s.
  - `billing_board`: 1,408 sites past RFS.
  - For all 12 Sites tiles and the 6 Billing count tiles, the tile's figure equals the FTTH Work Order list count for the tile's filters (read through `get_list`, as the list does).
    - First run: the Billing tiles used "RFS Date set" (1,240) while the board counted 1,408. Changed to status "RFS Done", and they now match.
  - `export_board` for both boards made valid .xlsx files (Sites: Summary 18 rows, Sites per GIS 479, Sites 3,014; Billing: 15 / 324 / 1,409).
  - `py_compile` and `node --check` passed.
  - **Not checked in a browser:** the page look, the list / report Export button, the Paste Image button and Ctrl+V were not seen on screen.
- **Pending items:**
  - **Not on the main site yet:** rkbg-iptech.mymagicerp.com needs a deploy and `bench migrate` (makes the two pages and the menu links).
  - Billing amounts on newsite.local are all 0 (no invoices entered there). The money tiles were not checked against real amounts.
  - "Received" counts the Final Amount of invoices with payment status Fully Received (or Written Off). There is no received-amount field, so a partly paid invoice counts as outstanding in full.
  - Paste Image's button needs the browser's clipboard permission and https; if refused, it tells the user to press Ctrl+V, which always works.
  - Users without Export permission on a doctype do not see the list button; that is Frappe's rule.

## 2026-12-10: App push notifications: leave decided, new requests to managers

- **Summary:**
  - New `app_push.py`, attached in hooks.py `doc_events`:
    - **Leave Application**: `after_insert` (status Open) tells the manager(s); `on_submit` (Approved / Rejected) tells the employee.
    - **Employee Home Location** `after_insert` (Pending) and **Employee Regularization Request** `after_insert` (Pending) tell the manager(s).
  - **Manager(s)** = the employee's Reports To (their Employee's phone and their User's phone), the request's own approver (Leave Approver / Approver), and app manager logins not linked to an Employee (they see every employee).
  - New custom field **User.custom_expo_push_token**, made in `setup.after_migrate` (CUSTOM_FIELDS). New whitelisted `save_user_push_token(token)`: the signed-in user sets or clears only their own token.
  - Pushes are queued after commit and sent through `complaint_push.send_expo`, which now takes `label` so these errors are titled "App push".
- **Reason:** User asked for notifications (leave decided, manager new requests; complaint assigned already in complaint_push.py).
- **Files or modules affected:** new `emp_tracking/app_push.py`; `hooks.py`, `complaint_push.py`, `emp_tracking/page/workforce_dashboard/setup.py`.
- **Testing (local site 8005, REST API):**
  - With fake tokens, a new Leave Application queued the manager alert and approving it queued the employee alert. Both reached Expo, which answered DeviceNotRegistered (expected for fake tokens), logged in Error Log.
  - `save_user_push_token`: saved for a normal user, refused a non-Expo token, and cleared with an empty token.
  - The User custom field was made by hand on the local site (Custom Field via REST); `after_migrate` was not run.
  - Test data cleaned up (leave HR-LAP-2026-00005 cancelled; fake tokens cleared).
  - Python syntax checked.
- **Pending items:**
  - **Not deployed on rkbg-iptech:** `complaint_push` is also missing there ("No module named emp_tracking.complaint_push"). Needs deploy + `bench migrate` (makes the User field) + restart.
  - Phones only receive these pushes once Firebase (FCM) is set up for the APK.

## 2026-12-10: "Daily Punches" report: IN and OUT of a day in one row (site data, rkbg-iptech)

- **Summary:**
  - On https://rkbg-iptech.mymagicerp.com, a new **Query Report "Daily Punches"** (ref. Employee Checkin, module Emp Tracking, not standard) for System Manager, HR Manager and HR User. Filters: From / To Date (default today).
  - It shows one row per employee per day: Date, Employee, Name, First IN, Last OUT, Hours (first IN to last OUT), Shift (Shift Assignment of that day, else Default Shift), **By Shift Rule**, Attendance Marked (submitted Attendance, if any) and Punches.
  - **By Shift Rule** uses the shift's own thresholds. Office: Present ≥ 8.75 h, Half Day ≥ 4.5 h, else Absent. Field shift: any IN = Present. It can also say "No punch-out" or "No punch-in". Days without a shift use the office rule and are labelled "(no shift)".
  - The Employee Checkin list itself is unchanged.
- **Reason:** User, on Prachi Y Harshe's checkins: "keep in and out type of employee checkin together"; chose "One row per day".
- **Files or modules affected:** none in this app (site data: Report "Daily Punches"). The query was tested on newsite.local first.
- **Testing:**
  - On newsite.local, the query gave 5 rows for Nov–Dec with the right Present / Absent / No punch-out results.
  - On the main site, run through `frappe.desk.query_report.run` for 1–10 Dec: 16 rows. Prachi on 8 Dec: 09:06:59–18:24:15 = 9.28 h, "Present (no shift)". 3 Dec: 5.43 h, "Half Day (no shift)". 9 Dec: "No punch-out (no shift)".
  - Not opened in a browser.
- **Pending items:**
  - The report counts every punch of the calendar day. The nightly attendance ignores a punch-out after 22:30 (office) / 22:00 (field), so the two can differ on such days (e.g. Prachi on 4 Dec: OUT 22:38).
  - It lives only on the main site. It is not in the app, so the local site does not have it.

## 2026-12-10: Work order: Approve KMZ = Work Completed Date; Section Name "A end to B end"; HOTO Distance

- **Summary:**
  - **Approve KMZ** (button in the KMZ section, `approve_kmz`):
    - Who: only the Project Head (or System Manager). It shows only once a KMZ File or KMZ Route is there, at Final Details by Project Head or later (fiber work and splicing done), and only once.
    - It sets the new read-only **KMZ Approved Date** / **KMZ Approved By**, ticks KMZ Done, and sets the **Work Completed Date** to the approval date. A timeline note is added.
    - As with any Work Completed Date, an empty Handover (HO) Date gets the same date. The work order then goes on to AT & HOTO with "Mark RFS Done".
    - Earlier stages are refused, so an early approval cannot skip fiber work or splicing.
  - **Section Name** = "<A end> to <B end>": the End Location (new building) and the B End Location (existing building) (`set_section_name`, `section_name_of`).
    - Filled when empty, and kept in step while it is still the automatic name.
    - A name typed by hand or taken from the HOTO sheet is never overwritten.
    - The FTTH Import still places billing rows by End Location, so it is not affected.
  - **HOTO Distance (m)**, a new field in Billing → AT & HOTO, editable on the Project Head level with the other HOTO fields (`ftth_stages.FIELD_LEVELS`).
  - Fix: a route drawn on the map by an Area Manager kept its KMZ Route link. KMZ Route is on the Project Head level, so a plain save dropped it; it now saves with ignore_permissions after the write check.
- **Reason:** User: "when Project Head will approve KMZ that date will be counted as work order completion date" (button chosen, "i mean work order completion date"); "in section name it should be A end and B end, A end is new and B end is existing"; "also add HOTO Distance in Billing".
- **Files or modules affected:**
  - `ftth/doctype/ftth_work_order/` (.json: approve_kmz, kmz_approved_date, kmz_approved_by, hoto_distance, Section Name description; .py; .js)
  - `ftth_stages.py`
- **Testing:** newsite.local:
  - `py_compile` and `node --check` passed. `bench migrate` passed. HOTO Distance is on permission level 1.
  - Rolled back on FTTH-41006:
    - Section Name filled "Lunkad Dreamland Row Houses to Coopers Arcade" and followed a changed A end. A typed name was kept after the B end changed.
    - HOTO Distance saved 345.5.
    - Approve without a KMZ was refused. At Final Details with a KMZ file it set KMZ Approved 2026-12-10 / Administrator, KMZ Done, Work Completed 2026-12-10 and HO 2026-12-10. The stage stayed until "Mark RFS Done".
    - A second approval was refused. An Area Manager user was refused.
  - Cache cleared.
  - Not checked in a browser.
- **Pending items:**
  - Existing work orders get the new Section Name on their next save (only where it is empty).
  - The main site needs the deploy plus `bench migrate`.

## 2026-12-10: Work order form: Mail approval (Planning) section moved under B End Permission

- **Summary:** The whole "Mail approval (Planning)" section now sits right after "B End Permission Received? / B End Photo" (end of the "B end (from Planning)" section), before "Survey". Before, it was after the KMZ section. It covers Mail to Planning Date, Site Approved Date, Approval Snap, KMZ Sent with Mail, Approved / Required Length, Reason for Deviation, RSU, Pincode, Nearest ODF / JC and Feeder Type. Only the order changed; no field, label or permission changed.
- **Reason:** User: "move Mail Approval section under B end permission".
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.json` (field order).
- **Testing:** newsite.local:
  - All 189 fields kept.
  - `bench migrate` passed. The form meta order is now b_end_permission, b_end_photo, sb_mail … feeder_type, sb_survey.
  - Cache cleared.
  - Not checked in a browser.
- **Pending items:** The main site needs the deploy plus `bench migrate`.

## 2026-12-10: Work order: draw the KMZ route on a map (A end / B end pinned, click to add checkpoints)

- **Summary:**
  - New **Draw Route on Map** button in the work order's KMZ section (saved work orders).
  - It opens a map (street / satellite, zoom to 22):
    - **A end (green)** and **B end (red)** are already pinned from the End Lat, Long and B End Lat, Long.
    - The road route (OpenStreetMap) and the KMZ Route already linked show faintly as guides.
    - Each click adds a **checkpoint**, placed into the part of the line where it adds the least length, so points can go anywhere along the way.
    - Drag a checkpoint to move it; click it to remove it. The checkpoint count and the route length update live.
    - "Remove all checkpoints" starts again.
  - **Save Route** stores the line A end → checkpoints → B end as a **KMZ Route** named "<End Location> to <B end>" (`save_drawn_route`). It is one route per work order, updated when drawn again (`dedupe_key` "wo-drawn|<work order>").
    - It becomes the work order's **KMZ Route**, and its length the **KMZ Route Length**.
    - Opening the map again starts from the saved checkpoints (`drawn_route`).
  - The form asks to save first, and asks for both ends' Lat, Long first.
  - KMZ Done is not ticked automatically.
- **Reason:** User (KMZ section screenshot): "here give option to map point on map and already have start and end point on it".
- **Files or modules affected:** `ftth/doctype/ftth_work_order/` (.json: button field `draw_kmz_route`; .py: `save_drawn_route`, `drawn_route`; .js: `draw_route_dialog`).
- **Testing:** newsite.local only:
  - `py_compile` and `node --check` passed. `bench migrate` passed; the button field is there.
  - Rolled back on FTTH-41006:
    - Saving 4 points made KMZ Route "Lunkad Dreamland Row Houses to Coopers Arcade" (GIS S6F, "Drawn on work order FTTH-41006"), linked with its length.
    - `drawn_route` gave the 4 points back.
    - Drawing again updated the same KMZ Route.
    - An invalid point was refused.
  - Cache cleared.
  - **Not tested: the map dialog itself in a browser** (clicking, dragging, removing, guides).
- **Follow-up (same day, user's screenshot "where is start and end point here?"):** in the browser the map opened zoomed in beside the two ends (FTTH-41006: A and B about 200 m apart), with no pins or lines in view. Most likely the map was fitted while the dialog was still opening.
  - The map now starts centred on the two ends.
  - It fits them again when the dialog is fully shown (`shown.bs.modal`), after 0.7 s as a fallback, and re-measures on every resize (ResizeObserver).
  - End pins are bigger with labels always shown ("A end: …" / "B end: …").
  - A "Show A & B ends" link fits them again on demand.
  - `node --check` passed and the cache was cleared. Not yet re-checked in a browser.
- **Follow-up 2 (same day, user: "on top right add that map ka index so they can see the actual points, tree hai, encloser hai"):**
  - The drawing map shows the **KMZ Points within 300 m of the two ends** (`nearby_kmz_points`, at most 3000), coloured by their **KMZ Map pin type**: same rules and colours as the KMZ Map, from KMZ Map Settings (`kmz_pin_types`).
  - **Index top right:** A end, B end, checkpoint, route lines, then each pin type with its count. Clicking a row hides / shows that type.
  - **Clicking a KMZ point** puts a checkpoint exactly on it.
  - The street / satellite switch moved to the top left.
  - Checked on newsite.local: `py_compile` / `node --check` passed. FTTH-41006 got 103 points in 0.3 s: 7 ODF, 19 Encloser / JC, 3 Pole / Light, 14 Tree, 1 Chamber / HH, 1 Code point, 58 Building.
  - Not checked in a browser.
- **Follow-up 3 (same day, user: "if I connect to an already existing checkpoint it will be considered the same point, right?" → "add all three"):**
  - **A checkpoint put on a KMZ point stays linked to it.** The route's GeoJSON keeps a `checkpoints` list (index, kmz_point, title, type). The checkpoint is saved at the KMZ point's own position (`save_drawn_route(links=…)`). Reopening places it at the point's current position, so a corrected point moves the route (`drawn_route`, `kmz_point_info`).
  - **On the map:** a linked checkpoint is bigger, in its pin type's colour with an orange ring, and its tooltip shows the point's name and type. The Index explains it.
    - Dragging it away makes it a plain checkpoint.
    - The same KMZ point cannot be added twice.
    - The info line counts the checkpoints on KMZ points.
  - **New read-only field "Route Via (KMZ points)"** in the KMZ section (`route_via`, filled on save, `route_via_text`). It shows the counts per type, then the order: "A end → Festival apt encloser (Encloser / JC) → Tree → Pole (Pole / Light) → B end".
  - Checked on newsite.local (rolled back on FTTH-41006):
    - 4 checkpoints, 3 on KMZ points, saved: 841.8 m.
    - Route Via text as above. The stored checkpoints are linked, and the encloser was snapped to its exact position.
    - Reopening gave the linked types back. A corrected tree position moved its checkpoint.
    - Redrawn without KMZ points, Route Via said so.
  - `py_compile`, `node --check` and migrate passed. Not checked in a browser.
- **Pending items:**
  - Browser check of the dialog.
  - The main site needs the deploy plus `bench migrate`.

## 2026-12-10: Road route from OpenStreetMap (OSRM), no API key needed

- **Summary:**
  - The work order's road route (B end → A end along the roads, Route Map and Road Distance) now comes by default from the **public OpenStreetMap routing servers** (OSRM at routing.openstreetmap.de, the router behind "Directions" on openstreetmap.org). It needs no key.
    - `road_route` → `osrm_road_route`.
    - "Route Along" picks the foot, car or bike server.
  - **OH Settings** has a new **Road Route Provider** (OpenStreetMap (OSRM) / OpenRouteService).
    - OpenRouteService is used only when chosen and its key is set (the key field shows only then).
    - If OpenRouteService fails, OSRM is tried.
  - Patch `ftth_road_route_provider` sets the provider and "foot-walking" where they were empty.
  - As before, a route is asked only when a work order's two ends change (not on every save, never on imports). Requests send a generic app User-Agent, as the OSM servers ask.
- **Reason:** User: "to show route roadwise can we use openstreetmap api" → "yes build OSRM on local site". No OpenRouteService key had been set, so no work order had a road route.
- **Files or modules affected:**
  - `ftth/doctype/ftth_work_order/ftth_work_order.py`, `ftth_work_order.json` (description)
  - `ftth/doctype/ftth_settings/` (.json, .py)
  - new `patches/ftth_road_route_provider.py`, `patches.txt`
- **Testing:** newsite.local only:
  - `py_compile` passed. `bench migrate` passed. The settings now hold OpenStreetMap (OSRM) and foot-walking.
  - OSRM from the bench server answered in about 1.6 s. A test pair gave foot 108 points / 5034 m and car 210 points / 7839 m.
  - A rolled-back save of FTTH-41005 drew "Road route (B end to A end)", 335 m, on its Route Map.
  - No Error Log entries. Cache cleared.
  - Not tested: the Route Map in a browser.
- **Pending items:**
  - Existing work orders get a road route only when their ends are next changed. A bulk fill would break the OSM servers' fair-use rule, so it is not done; a slow one-a-second fill or an own OSRM server would be needed for that.
  - The main site needs the deploy.

## 2026-12-10: Shifts for every employee, attendance marking from 11 Dec (site data, rkbg-iptech)

- **Summary:**
  - Every active employee (117) now has a submitted, open-ended **Shift Assignment** from 2026-12-11:
    - **Field 12 Hours (Mobile App)** for 89: designation Rider / Splicer / Assistant to the Splicer, or no designation with Employee Type "Field Employee".
    - **Office 09:30-18:30 (Mobile App)** for 28: everyone else, including O&M managers, NOC, accounts and the project manager. RKBG-MID-00005 kept its existing Office assignment from 2026-01-01.
  - Both Shift Types: **Process Attendance After = 2026-12-11** (was 2026-11-23).
- **Reason:**
  - Before this, no employee had a Default Shift and only one had a Shift Assignment, so HRMS auto attendance marked only that one person.
  - The start date was moved first so that HRMS does not back-fill ~1,900 Absent records for 23 Nov – 10 Dec (only 5 employees had used the app). The user chose "from tomorrow" and the field / office rule.
- **How it was done:**
  - A first attempt set Employee.default_shift through the API. Frappe silently dropped the field (protected for the API user), and 5 employees with the retired Employee Type "Office" were refused. Those Employee records only show a new "modified" time; no field changed.
  - Shift Assignments were used instead: HRMS-standard, cancellable, and they leave the Employee record alone.
- **Files or modules affected:** none in this app (site data: Shift Type, Shift Assignment).
- **Testing:**
  - Count of active Shift Assignments: Field 89, Office 28. Active employees without one: 0.
  - The first marking run (11 Dec ~23:02, for 11 Dec) is still to come.
- **Pending items:**
  - **From 11 Dec, every employee without a punch on a working day is marked Absent.** The new APK must reach all phones.
  - 10 Dec is not processed for anyone, including RKBG-MID-00005.
  - 5 employees still have Employee Type "Office" (HR-EMP-00013, -00016, -00031, -00037, -00048: four Riders, one Splicer). Their Employee record cannot be saved until it is changed to "Office Employee" or "Field Employee". Not changed: needs the user's decision.
  - To undo: cancel the Shift Assignments (HR-SHA-26-12-*) and set Process Attendance After back.

## 2026-12-10: A End Permission "No" stops the work order

- **Summary:**
  - Before, the 2026-12-04 rule held only work orders created since 2026-12-02 **and** already surveyed. It stopped only the Fiber Team being given, and a Handover date could still move a work order on. Example: FTTH-41005 (No, no survey distance) still offered "Send to Area Manager" and showed no notice.
  - Now **"No" stops every work order**, surveyed or not, old or new:
    - The stage stays at Survey whatever else is filled (`logic.a_end_refused`, `compute_stage`). Only Cancelled goes past it.
    - No Send button (`send_label`), and the server refuses to send (`send_to_next_stage`).
    - None of the later-stage data can be entered: Fiber Team, Fiber ID, Route Video, Splicers 1–4, splicing photos, HO / RFS / Work Completed / HOTO dates (`PROGRESS_FIELDS`, `check_a_end_permission`; before, only Fiber Team). Data already there is kept, so an older work order set to No still saves.
    - Red notice: "A End Permission is No: this work order is stopped …".
  - Setting it to **Yes** releases the work order.
  - A blank answer still holds new surveyed work orders, as before.
- **Reason:** User: "i told you na if said No permission for A end then stop further process".
- **Files or modules affected:**
  - `ftth/logic.py`, `ftth/tests/test_logic.py`
  - `ftth/doctype/ftth_work_order/` (.py, .js)
- **Testing:** newsite.local only:
  - `py_compile` and `node --check` passed. Logic unit tests: 22 OK, including the new `test_a_end_no_stops_everything`.
  - Rolled-back checks on FTTH-41005:
    - Survey filled with No → stays at Survey.
    - Send → refused.
    - Fiber Team → refused.
    - HO Date → refused.
    - Changed to Yes → moves to Fiber Team Assignment.
    - An older AT & HOTO work order set to No still saves.
  - Cache cleared.
  - Not tested: the form in a browser (notice, Send button hidden).
- **Pending items:**
  - A work order that is already past Survey when it is set to No stays at its stage (nothing new can be sent or entered). Say if it should go back to Survey instead.
  - The main site needs the deploy.

## 2026-12-10: Team Area for the GIS Nodes that had none (190 of 235 placed)

- **Summary:**
  - New patch `gis_node_team_area_fill` gives a Team Area, and that team's Area Manager and number, to GIS Nodes without one. Each node takes the first signal it has:
    1. Its KMZ pins inside a team boundary (30 nodes).
    2. Else its work orders' End positions (18).
    3. Else its locality's Team Area (105).
    4. Else the nearest team boundary within 5 km of its points (37).
  - The open work orders of those nodes then take their node's Area Manager (`wo_area_manager_from_node` run again: 449 updated).
  - `plan()` is a dry run; only empty Team Areas are filled.
- **Reason:** User: "assign team area to the 235 nodes" (left over from `evision_team_areas`, 2026-11-27).
- **Files or modules affected:** new `patches/gis_node_team_area_fill.py`, `patches.txt`.
- **Testing:** newsite.local only:
  - `py_compile` passed. The dry run, then `bench migrate`, placed 190 nodes.
  - Nodes per team now: Area 1 73, Area 2 97, Area 3 211, Area 4 49, Area 5 78, Area 6 57. 45 nodes have none.
  - Open work orders differing from their node's manager (where the node has one): 0. Still "Shyam Morale": 13.
  - Cache cleared.
  - Not checked: the placements one by one on the map.
- **Pending items:**
  - 45 nodes are still unplaced. They have no points near a boundary, and their locality is "Not set" or in no Team Area:
    04R, 04T, 0NA, 0QD, 0TH, 10M, 1BJ, 1CK, 1NF, 1OL, 1SX, 1ZS, 25B, 26V, 2J1, 2JC, ACD, ARS, BJFP, CHD, CY0, DEMO-NODE, G4O, G6G, GAD, GSK, H4G, H7L, H9G, H9R, I8K, I9U, IOR, JGP, M2M, MG3243, MHB, OWZ, OXB, P0K, QRT, SKB, TKSS, TSLP, V1W.
  - Some of these localities only differ in spelling from team localities (Hinjawadi / Hinjewadi, Somatane / Somanthe). Others are localities not yet in a team (Wadgaon Sheri, Mundhwa, Deccan).
  - The 37 "nearest boundary" placements are best checked on the Team Map.
  - On deploy the patch also runs on the main site.

## 2026-12-10: Work order Area Manager node-wise (GIS Node's Area Manager)

- **Summary:**
  - **On save:** a new work order, or one whose GIS changes, takes the GIS Node's Area Manager and number whenever the node has one (`FTTHWorkOrder.set_area_manager_from_node`). Before, it was filled only when empty, so imported sheet names (mostly "Shyam Morale") stayed.
    - A name typed by hand in the same save is kept.
    - A plain save with the same GIS changes nothing.
    - Area Manager (Login) is looked up again for the new name.
  - **Patch `wo_area_manager_from_node`:** open work orders (not Closed / Cancelled) whose node has an Area Manager now show it, with its number and login. It is a direct update, so no stage change, notification or "modified".
  - Work orders whose node has no Area Manager keep their old name.
- **Reason:** User: "is area manager assigned node wise in OH project". On newsite.local, 2310 of 2985 open work orders showed a different Area Manager from their node. The user then said "do both" (refresh + keep it node-wise).
- **Files or modules affected:**
  - `ftth/doctype/ftth_work_order/ftth_work_order.py`
  - new `patches/wo_area_manager_from_node.py`, `patches.txt`
- **Testing:** newsite.local only:
  - `py_compile` passed.
  - `bench migrate` ran the patch: 1826 work orders updated, none left differing where the node has a manager.
  - Open work orders per manager now:
    - Sanket Khandare 756
    - Rahul Dilliwala 639
    - Vilas Gaikwad 457
    - Shyam Morale 439 (node has no manager)
    - Amar Belapurkar 266
    - Akash Pardeshi 245
    - Sachin Khude 153
  - Rolled-back checks:
    - GIS changed → the node's manager and number.
    - GIS changed with a name typed by hand → the typed name kept.
    - Plain save → unchanged.
    - New work order with the sheet name "Shyam Morale" → the node's manager.
  - Cache cleared.
  - Not tested: the form in a browser.
- **Pending items:**
  - 484 open work orders still differ: their GIS Node has no Team Area / Area Manager (235 nodes), or they have no GIS. Giving those nodes a Team Area fixes them.
  - No Area Manager has a login (Field Staff → Employee → User), so stage alerts still go to the Area Manager role.
  - When deployed, the patch also runs on the main site (same data problem there: 2310 differing).

## 2026-12-10: FTTH Settings moved into OH Project as "OH Settings"

- **Summary:**
  - The OverHead Project sidebar has a new **Settings** section with **OH Settings**, which opens FTTH Settings (`setup.py`, rebuilt on migrate). It also shows in the all-modules RKBG sidebar.
  - The settings form's title is **OH Settings** (new `ftth_settings.js`).
  - Renamed to "OH Settings":
    - the FTTH Dashboard shortcut;
    - the work order list's menu item (was "New work order mail settings");
    - the hints that mentioned FTTH Settings on the work order form (mail dialog, Route Map and splicing teams descriptions).
  - The "FTTH" tab was removed from the RKBG Settings page, so the settings live in one place.
  - The doctype itself keeps the name **FTTH Settings**: code, patches and imports use it, and renaming a doctype is not upgrade-safe.
- **Reason:** User: "move ftth settings into OH project and name as OH settings".
- **Files or modules affected:**
  - `emp_tracking/page/workforce_dashboard/setup.py`
  - `emp_tracking/doctype/evision_settings/evision_settings.js`
  - new `ftth/doctype/ftth_settings/ftth_settings.js`
  - `ftth/workspace/ftth_tracker/ftth_tracker.json`
  - `public/js/ftth_work_order_list.js`
  - `ftth/doctype/ftth_work_order/` (.js, .json: description texts)
- **Testing:** newsite.local only:
  - `py_compile`, `node --check` (4 files) and JSON parse passed.
  - `bench migrate` passed. The "OH Settings" link is in the OverHead Project, RKBG and FTTH Tracker sidebars, and in the FTTH Dashboard shortcuts.
  - Cache cleared.
  - Not tested: the pages in a browser (form title, sidebar position).
- **Pending items:** The main site needs the deploy plus `bench migrate`.

## 2026-12-10: Mobile app API user and "Mobile App API" role (site setting, rkbg-iptech)

- **Summary:**
  - On https://rkbg-iptech.mymagicerp.com, the OH Field mobile app now uses the API key of user `support05@softworld.co.in` instead of Administrator's.
  - That user has the roles HR User, Maintenance Agent and a new role **Mobile App API**. Through the Role Permission Manager (Custom DocPerm), Mobile App API has:
    - read / write / create on Location Ping, Employee Regularization Request, Employee Ticket, Trip 2, Trip Stop, Employee Timeline, Employee Checkin;
    - delete as well on Employee Home Location;
    - submit and delete as well on Leave Application;
    - read / write on Complaint Information and Employee;
    - read only on KMZ Point, KMZ Route, EVision Settings, HR Settings, Shift Location.
  - System Manager was given temporarily for the setup and removed afterwards.
  - The "Employee" role could not be added (Frappe dropped it); HR User covers what the app needs from it.
- **Reason:**
  - Administrator's API secret was regenerated, which broke every installed app copy ("server temporarily unavailable" on punch).
  - A separate API user means admins can change their own keys without breaking the app, and the APK no longer carries an admin key.
- **Files or modules affected:** none in this app (site data: Role, Custom DocPerm, User). The setup script is kept outside the repo (scratchpad `setup-mobile-user.js`); it can be re-run safely.
- **Testing:**
  - As support05, **after** removing System Manager, the app's requests returned 200: Employee, Employee Checkin, Attendance, Shift Type, Shift Assignment, Shift Location, Employee Home Location, Leave Type / Allocation / Application, Holiday List, Company, Department, Complaint Information, KMZ Point / Route, Location Ping, Employee Regularization Request, User, the EVision and HR Settings values, and the "Field Staff Location Hours" report.
  - The same setup was tested on the local site, including creating an Employee Checkin and a Location Ping (deleted afterwards).
  - Writes were **not** test-posted on the main site, to avoid fake punches; the first real punch from the app will confirm them.
- **Pending items:**
  - Never click "Generate Keys" on support05. If that account is ever disabled, the app stops working.
  - A dedicated account (e.g. `mobileapp@…`) would be safer.
  - The installed APK (c7164bc7) still has the old, dead key; a new APK is needed.

## 2026-12-10: Work order: asks to send a mail after the first save, addresses can be added

- **Summary:**
  - After a new work order is saved for the first time, the form asks **"Send this work order by mail?"**.
    - The **To** box is filled from FTTH Settings > New work order mail (Area Manager / Manager of the work order, roles, users, other email addresses).
    - More addresses can be typed in (comma or one per line), or some removed. **Send Mail** sends it; **Not now** skips it.
  - A **Mail Work Order** button on every saved work order opens the same dialog any time.
  - A wrong address stops the send with a message. The work order's timeline notes who it was mailed to.
  - Nothing is mailed automatically any more. The 2026-12-04 `after_insert` mail and the "first Send" mail of the entry below were removed (`ftth_mail.mail_suggestions`, `send_work_order_mail`; hook removed from `hooks.py`).
  - FTTH Settings: the switch is now **"Ask to mail a new work order after its first save"** (default on). Patch `ftth_ask_new_wo_mail` turns it on.
    - The recipient fields always show, as the button uses them too.
    - "Other email addresses (always suggested)" is where fixed addresses are added.
- **Reason:** User: "after saving the WO for first it should ask should i send it into mail to someone, in settings give option to add email address".
- **Files or modules affected:**
  - `ftth_mail.py`, `ftth_stages.py`, `hooks.py`
  - `ftth/doctype/ftth_work_order/ftth_work_order.js`
  - `ftth/doctype/ftth_settings/` (.json, .py)
  - new `patches/ftth_ask_new_wo_mail.py`, `patches.txt`
- **Testing:** newsite.local only:
  - `py_compile` and `node --check` passed.
  - `bench migrate` passed; the switch is on.
  - Rolled-back checks:
    - Creating a work order queued no mail.
    - The suggestions gave the settings address and skipped the invalid one typed in the settings.
    - A typo ("typo@") was refused.
    - Sending to the suggestion plus an added address queued one mail to both (the duplicate was dropped) and wrote the timeline note.
    - The first Send queued no extra mail.
  - Cache cleared.
  - Not tested: the dialog in a browser (opening after the first save, Not now, button).
- **Pending items:**
  - The main site needs the deploy plus `bench migrate`; see the deploy note in the reply.
  - The site's outgoing Email Account must work for mails to leave the Email Queue. This was not checked.

## 2026-12-10: Areas: Area 1–6 hidden from the list, localities show their team area's Area Manager

- **Summary:**
  - The Area list opens with the filter "RKBG Team Area = No", so Area 1–6 no longer show (`area_list.js`). The filter can be removed, and "Team view" still shows Area 1–6 with their localities.
  - Every locality with a Team Area shows that team area's **Area Manager**, number and login (`Area.set_manager_from_team_area`). Changing a team area's manager updates all its localities (`push_manager_to_localities`).
  - Patch `area_manager_from_team_area` fills existing localities.
  - Area 1–6 were **not deleted**: GIS Nodes, Network Links, Maintenance Teams, localities' Team Area, the team boundaries and the NOC map still use them (user chose "hide from list").
- **Reason:** User: "remove area 1 to 6 and merge area manager according to other areas".
- **Files or modules affected:**
  - `emp_tracking/doctype/area/area.py`, `area_list.js`
  - new `patches/area_manager_from_team_area.py`, `patches.txt`
- **Testing:** newsite.local only:
  - `py_compile` and `node --check` passed.
  - `bench migrate` ran the patch: Area 1 → 14, Area 2 → 11, Area 3 → 22, Area 4 → 9, Area 5 → 10, Area 6 → 13 localities (79 in all).
  - Rolled-back checks:
    - A new manager on Area 2 reached its localities.
    - Putting Wagholi in Area 4 gave it Sachin Khude and his number.
  - Cache cleared.
  - Not tested: the list filter in a browser, and the main site.
- **Pending items:**
  - 96 localities have no Team Area, so they still have no Area Manager. Examples are Wagholi, Talegaon and Somatne. Set their Team Area (or use "Add to team area" on a team) and the manager follows.
  - The main site needs the deploy plus `bench migrate`.

## 2026-12-10: OH Project (FTTH Work Order): Save first, then Send to the next person

- **Summary:**
  - The form's primary button is always **Save**. It stores the data only. Before, it was renamed "Send to Area Manager" etc., and one click saved and handed the work order on.
  - A separate **Send to …** button (or **Mark RFS Done / Close Work Order / Cancel Work Order**) appears on a saved work order with no unsaved changes. It moves the work order to its next stage and tells the next person (`send_to_next_stage`, `send_label`, `send_work_order`).
  - A plain Save keeps the saved stage whenever the new stage would go to someone else, or would cancel / close / mark RFS Done (`logic.needs_send`, `derive(keep_stage=)`). A step within the same person's work (e.g. Survey → Fiber Team Assignment, both Area Manager) still moves on with Save.
  - New hidden field **Stage Sent** (`stage_sent`, default 1, so existing and imported work orders count as sent). A work order typed on the form is saved unsent. Its bell / WhatsApp and the new work order mail (FTTH Settings) go with the first Send, not on creation (`ftth_stages.on_update`, `ftth_mail.mail_new_work_order`).
  - FTTH Imports, data imports and patches still move stages directly and notify nobody, as before.
- **Reason:** User: "before sending any data or stage forward in OH project first give save button and then sent to whoever".
- **Files or modules affected:**
  - `ftth/logic.py`, `ftth/tests/test_logic.py`
  - `ftth/doctype/ftth_work_order/` (.json, .py, .js)
  - `ftth_stages.py`, `ftth_mail.py`
- **Testing:** newsite.local only:
  - `py_compile` and `node --check` passed. Logic unit tests: 21 OK, including the new `test_save_keeps_stage_until_sent`.
  - `bench migrate` passed. All 3012 existing work orders have `stage_sent` = 1.
  - Rolled-back checks:
    - A Survey work order given its survey moved to Fiber Team Assignment on Save.
    - Given a Fiber Team, it stayed there on Save; Send moved it to Fiber Work.
    - An AT & HOTO work order set to Cancelled stayed on Save; Send cancelled it.
    - A new work order was saved unsent. Saves sent nothing; the first Send sent the mail hook, bell and WhatsApp. A second Send said "Nothing new to send".
    - Notification and mail calls were counted with stubs. The local site has the new work order mail switched off.
  - Cache cleared.
  - Not tested: the form in a browser (button show / hide while editing, labels), and the main site.
- **Pending items:**
  - The main site (rkbg-iptech) needs the deploy plus `bench migrate`.
  - The work order list has no filter for "saved but not sent" yet.

## 2026-12-04: Work order: splicing teams from settings, Rider → Assistant Splicer, route video and splicing photos needed

- **Summary:**
  - **Number of splicing teams in FTTH Settings.** "Splicing Team Size" is now **Splicing Teams per Work Order** (1 to 4, default 2; `ftth_settings.validate`, `splicing_team_count()`). Patch `splicing_teams_default`: the old default 1 (or empty) → 2. The work order form shows that many teams (controller `onload` → `show_splicing_teams`); a team that already has someone stays visible.
  - **Teams 3 and 4 added**: new fields `splicer_3`, `rider_3`, `splicer_4`, `rider_4` (Area Manager level, Splicing WhatsApp numbers, Performance Leaderboard). Team 2 no longer hides itself when empty.
  - **"Rider" → "Assistant Splicer"** on the work order: Splicer 1–4 / Assistant Splicer 1–4 (field names `rider_n` kept, so data, imports and reports are unchanged). The pickers list Field Staff typed Assistant Splicer or Rider. The old sheet field `assistant_splicer` is labelled "Assistant Splicer (from sheet)".
  - **Route Video with the Fiber Team.** Route Video and Route Video Taken sit in the "Fiber Team photos & route video" section (no longer collapsed). For work orders created since 2026-12-04 (not from an FTTH Import), **Fiber Work is done only with the Route Video uploaded** (`logic.fiber_work_done`). Uploading it ticks Route Video Taken.
  - **Splicing photos needed.** Splicing Snap A / B are in their own "Splicing photos" section under the teams. On those new work orders **the work order leaves Splicing only when both photos are uploaded**; the tick alone no longer counts and is cleared without the photos (`logic.splicing_done`, `derive`). Older and imported work orders keep the old rule.
  - The form shows a red notice for the missing video / photos, and the Save button follows the same rules (`get_next_stage`).
- **Reason:** User: "give settings to let user decide how many Rider and splicer team should be assign, default keep 2 teams, Replace word rider with Assistant Splicer, Route Video should be uploaded by Fiber team, If no photo uploaded by Rider and Splicer then they Cannot move to next stage".
- **Files or modules affected:**
  - `ftth/logic.py`, `ftth/tests/test_logic.py`
  - `ftth/doctype/ftth_work_order/` (.json, .py, .js)
  - `ftth/doctype/ftth_settings/` (.json, .py), `ftth/install.py`
  - `ftth_stages.py`, `emp_tracking/report/performance_leaderboard/performance_leaderboard.py`
  - new `patches/splicing_teams_default.py`, `patches.txt`
- **Testing:** newsite.local:
  - `py_compile` and `node --check` passed. Logic unit tests: 20 OK, including a new one for the route video / splicing photo rules.
  - `bench migrate` ran the patch (setting 1 → 2).
  - Rolled-back checks:
    - The labels, permission level 2 for the team fields and level 3 for Route Video were confirmed.
    - The setting refused 5 teams, and the form received 2 teams.
    - A new work order with a Fiber ID stayed at Fiber Work without the video; with the video it moved to Splicer Assignment (tick set).
    - With a splicer and the tick only, it stayed at Splicing (tick cleared). With both photos it moved to Final Details.
    - Stages of existing open work orders were recomputed with no change.
  - Cache cleared.
  - Not tested: the form in a browser (team show/hide, notices, pickers).
- **Pending items:**
  - The main site needs the deploy plus `bench migrate`.
  - The NOC complaint side (Complaint Information, Employee Performance) still says "Rider"; it was not part of this request.

## 2026-12-04: Auto attendance stuck since 26 Nov: Shift Type check-out buffer (site setting, rkbg-iptech)

- **Summary:**
  - On https://rkbg-iptech.mymagicerp.com, the Shift Types "Office 09:30-18:30 (Mobile App)" and "Field 12 Hours (Mobile App)" now have "Allow check-out after shift end time" = **240 min**. It was 329 and 359.
  - This is a site setting changed through the REST API. No code or file in this app changed.
- **Reason:**
  - No Attendance had been created since 2026-11-26, so the mobile app showed every day as "Pending".
  - With the old buffers, both shifts' actual end was 23:59. HRMS `update_last_sync_of_checkin` (hourly_long) only moves "Last Sync of Checkin" after the actual end has passed. Its 23:xx run is before 23:59, and after midnight it looks at the new day. So Last Sync never moved: Office stayed at 2026-11-26 21:31, Field stayed empty, and `process_auto_attendance` skipped every day after it.
  - With 240 min, the actual ends are 22:30 (Office) and 22:00 (Field). The 23:02 run then advances Last Sync and marks that day.
  - "Automatically update Last Sync of Checkin" was already ticked, and the scheduler is enabled and running (last hourly_long run 2026-12-04 11:02).
- **Files or modules affected:** none (site data: Shift Type records).
- **Testing:**
  - The API save returned the new values (240), with auto_update_last_sync = 1.
  - The fix itself is **not verified yet**: the first run that should advance Last Sync and mark the pending days (27 Nov onward) is tonight around 23:02.
- **Pending items:**
  - Check tomorrow that Attendance exists for 27 Nov – 4 Dec and that Last Sync of Checkin is 2026-12-04 22:31 / 22:01.
  - Check-outs later than 22:30 (Office) or 22:00 (Field) no longer count for that day's shift.
  - To undo, set the buffers back to 329 / 359.

## 2026-12-04: Work order: A end permission holds the work, B end from Nearest ODF, road route on the map

- **Summary:**
  - **A / B End Permission Received** are Yes / No selects (were ticks). Patch `permission_yes_no`: ticked → Yes, unticked → blank (not answered).
  - **A end permission holds the work.** A surveyed work order created since 2026-12-02 without A End Permission "Yes" stays at "Survey by Area Manager" (`logic.a_end_blocked` in compute_stage, and get_next_stage in the form). A Fiber Team cannot be given until then (`check_a_end_permission`, only when the Fiber Team is newly set, so older work orders still save). The form shows a red notice. ROW Application Pending still counts blank / No for A or B.
  - **B End Location from Nearest ODF / JC.** `logic.b_end_from_odf()` keeps only the building: instructions ("NO:-", "kindly connect from", "Exiting/Existing", "RFS"), the words ODF / JC / Encloser / Node, the ODF code (S6F07) and numbers are dropped. All-capital names get title case; short words such as ASM stay. Example: "NO:- kindly connect from Exiting RFS ODF COOPERS ARCADE S6F07" → "Coopers Arcade"; a code alone (S9I) is kept. B End is filled when Nearest ODF is given or changed (on the form at once, and on save), unless B End was also changed by hand in the same save.
  - **B End Location dropdown** (Autocomplete): suggestions while typing from buildings of RFS work orders and earlier B ends (`b_end_choices`); a new name can still be typed.
  - **Road route on the map.** FTTH Settings > "Road route on the work order map": OpenRouteService API key (Password) and Route Along (foot-walking default / driving-car / cycling-regular). On save, when the A / B end coordinates changed, the route is fetched (`road_route`, 15 s timeout) and stored (hidden `road_route`, `road_route_for`; new read-only **Road Distance (m)**). The Route Map draws it solid blue (`logic.ROAD_LINE`) instead of the straight dashed line, and the line under the map shows "Road route: n m". Imports never call it. No key, missing coordinates or a failed request: Error Log entry, the save goes on, the straight line stays.
- **Reason:** User: "if unticked on A end Permission Issue then no need to proceed further, give yes or no instead of checkbox, B end location should come from WO field named Nearest ODF … also give dropdown if want to change B end Location, and map in wo should be from road and not directly straight line". Routing service chosen by the user: OpenRouteService (free key).
- **Files or modules affected:** `ftth/logic.py`, `ftth/doctype/ftth_work_order/` (.json, .py, .js), `ftth/doctype/ftth_settings/ftth_settings.json`, `ftth/tests/test_logic.py`, new `patches/permission_yes_no.py`, `patches.txt`.
- **Testing:** newsite.local:
  - `py_compile` / `node --check` passed. `bench run-tests --module emp_tracking.ftth.tests.test_logic`: 19 tests OK, including new ones for b_end_from_odf, the A end hold and the road line. `test_distance_issue_stage` now sets A End Permission Yes.
  - `bench migrate` ran the patch: 1 Yes, 3,013 blank (before: 1 ticked, 3,013 unticked).
  - Rolled-back checks:
    - Nearest ODF example → B End "Coopers Arcade".
    - Surveyed with permission blank / No → stage Survey, and the Fiber Team was refused. Yes → Fiber Team Assignment, then the Fiber Team saved (Fiber Work).
    - A B End changed by hand was kept. A new Nearest ODF gave "Matoshree Apt".
    - The dropdown for "arc" listed Krishnai Arcade, Pralhad Arcade …
    - With a fake ORS key: no route, 1 Error Log, the work order saved with the straight line.

  A real road route was not fetched (no ORS key yet). Not checked in a browser.
- **Pending items:**
  - Get a free key at openrouteservice.org and paste it into FTTH Settings. Existing work orders get their road route the next time they are saved with both ends' coordinates (there is no bulk refresh, to stay within the daily quota).
  - Main site deploy plus `bench migrate` (runs the patch).

## 2026-12-04: FTTH Work Order: new work order mail setting, node-wise logins, tab changes

- **Summary:**
  - **New work order mail.** FTTH Settings has a "New work order mail" section where you choose who gets an email when a work order is created:
    - the work order's Area Manager and / or Manager (from its GIS Node);
    - everyone with chosen roles (Table MultiSelect, new child doctype FTTH Mail Role);
    - chosen users (FTTH Mail User);
    - other email addresses.

    Sent by new `ftth_mail.py` (doc_events `after_insert`, `frappe.sendmail`, so it goes through the Email Queue). The mail lists WO ID, Unique ID, End location, B end, GIS, Area, Area Manager, Manager, Segment, WO received, IBD team and HP, with a link to the work order. A person's address is their login's email, else their Employee's company / preferred / personal email. Bad and duplicate addresses are skipped. Rows saved by an FTTH Import, data imports and patches send nothing. **Off until switched on in FTTH Settings.** The Work Order list's menu has "New work order mail settings", which opens FTTH Settings (it has been off the OverHead menu since 2026-10-29).
  - **Node-wise logins.** Area Manager (Login) and the new **Manager (Login)** (Details tab, under Manager) are filled from the GIS Node's person through Field Staff > Employee > User (`login_of`), else the one user with that full name. A changed Area Manager / Manager looks the login up again, unless the login was also changed by hand. Manager (Login) is editable by Project Head (field level 1).
  - **Tabs.** "Site Status & Issues" is its own tab, between "Fiber & Splicing" and "Distance & RFS" (was a section on the first tab).
  - **Section Name** moved from the Billing tab to the Details tab (GIS / Node, under Team). It is the same field (`billing_section_name`, still filled from the Link Register's HOTO rows), so no data moves.
  - Follow-up (user: "keep section name in billing tab also"): the Billing tab shows it again, back in its old place (AT & HOTO, under Billing Year), as a read-only virtual field `billing_section_name_view` (a controller property, no database column) that always equals the Details tab's Section Name. Checked on newsite.local: FTTH-34141 shows "Sant Shrushti Apartment" in both; no new column in the table.
  - The doctype's `field_order` was rebuilt from its fields (it lacked the fields added on 2026-12-02).
- **Reason:** User: "when work order is created give setting option ki on mail who should get notified, and in overhead project area manager will be assigned node wise, add just manager also in details tab of OH, move site status & issues to new tab before Distance & RFS, and add section name field too in details tab".
- **Files or modules affected:** `ftth/doctype/ftth_work_order/` (.json, .py), `ftth/doctype/ftth_settings/` (.json, .py), new `ftth/doctype/ftth_mail_role/`, `ftth/doctype/ftth_mail_user/`, new `ftth_mail.py`, `ftth_stages.py` (FIELD_LEVELS), `hooks.py` (after_insert), `public/js/ftth_work_order_list.js`.
- **Testing:** newsite.local: `py_compile` / `node --check` passed, `bench migrate` (the first run lost the MySQL connection, the second completed), clear-cache. Checks in transactions that were rolled back:
  - Tabs are Location & Survey, Fiber & Splicing, Site Status & Issues, Distance & RFS, Billing.
  - Details > GIS / Node has Section Name and Manager (Login).
  - A typed work order on node 03W queued 1 mail (to the address in the settings), subject "New work order FTTH-40799: Test Building". An imported row sent 0. Mail switched off gave no recipients. The mail's link is the Desk form URL (/desk/ftth-work-order/…).

  Logins could not be shown resolving: on newsite.local and on the main site none of the node Area Managers / Managers has an Employee with a user (Sanket Khandare, Amar Belapurkar, Shyam Morale and Amol Jagdale have no Employee linked in Field Staff). Not checked in a browser.
- **Pending items:**
  - For the Area Manager / Manager to get mails and notifications by login: link their Field Staff to their Employee and give the Employee a User. Without a login, their Employee's email is used.
  - Switch the mail on in FTTH Settings and pick recipients.
  - Main site deploy plus `bench migrate`.

## 2026-12-03: NOC Summary column lines

- **Summary:** The NOC Summary table has vertical lines between columns (header, rows and total), with a darker line where a column group starts (Unique cuts, SLA, Closing time (TAT), Day / Night calls, People). Month rows stay without lines.
- **Reason:** User's screenshot of the summary table: "columns ko lines do".
- **Files or modules affected:** `emp_tracking/page/noc_summary/noc_summary.js`.
- **Testing:** `node --check` passed on the bench server. Not checked in a browser.
- **Pending items:** Browser check; main site deploy.

## 2026-12-03: Day / Night calls in NOC Summary; Performance report off the menu

- **Summary:**
  - **NOC Summary** gets a "Day / Night calls (day 08–20 h)" column group: Day new, Night new, Day SLA %, Night SLA % (on by default), and Day / Night closed and MTTR (optional in Customize). Each item counts in the shift it was received in (a cut: its first SR), using the day / night hours from RKBG Settings (`shift_of`). There is also a "Day / Night calls" tile (day / night received, with each shift's In SLA %), and footer totals.
  - Users with a saved Customize view get the new columns and tile once (`NS_ADDED` "shift").
  - The existing "Calls (day / night)" filter still shows one shift only.
  - The NOC Operations menu no longer lists "Performance (Day / Night)"; it still opens from NOC Summary's menu (Other reports).
- **Reason:** User: "can we add night and day filter in noc summary itself instead of making separate report?"
- **Files or modules affected:** `emp_tracking/noc_reports.py` (summary_board), `emp_tracking/page/noc_summary/noc_summary.js`, `emp_tracking/page/workforce_dashboard/setup.py`.
- **Testing:** newsite.local, 2026-01-01 to 2026-11-30: `py_compile` / `node --check` passed. In SRs and Unique cuts, per Day / Month and with busiest days only, Day + Night = New and = Closed in every row (0 mismatches). Day / night received matched NOC Performance exactly (4,486 / 967 SRs). In / Out of SLA differs slightly (day out 2,044 vs 2,040, night 183 / 785 vs 182 / 783) because NOC Summary counts SRs closed in the range and NOC Performance counts SRs received in it. Menu rebuilt (`make_navigation`); NOC Reports shows NOC Summary, Unique Cut Master, SLA / TAT Summary; Performance & Teams no longer lists Performance. Not checked in a browser.
- **Pending items:** NOC Performance's per-splicer view is not in NOC Summary. Main site deploy plus `bench migrate`.

## 2026-12-03: "Open in new tab" opens the summary table, not the dashboard

- **Summary:**
  - **NOC reports:** "↗ Open in new tab" adds `ev_summary=1` to the URL. The new tab shows the summary table straight away, with the tiles and chart hidden. "Hide summary" / "See summary" brings the normal view back. The flag is read when the page loads (`evision.__boot_params`), because the report page rewrites the URL with its filters.
  - **NOC Summary:** its new tab (`view=table`) shows the filters and the summary table only, with a "Show dashboard" button for the tiles and charts.
  - `EV_ASSET_VERSION` "20261203d".
- **Reason:** User: "open in new tab mein summary report khulna chahiye na ki dashboard".
- **Files or modules affected:** `public/js/evision.js`, `emp_tracking/page/noc_summary/noc_summary.js`, `hooks.py`.
- **Testing:** `node --check` and `py_compile` passed; newsite.local cache cleared. Confirmed in Frappe's query_report.js that URL keys that are not filters are ignored (`set_route_filters` only sets matching filters). Not clicked in a browser.
- **Pending items:** Browser check; main site deploy plus clear-cache.

## 2026-12-03: "Open in new tab" on every NOC report

- **Summary:** All 9 NOC reports (those using `evision.noc_report_onload`, e.g. Pending Summary, Unique Cut Master, SLA / TAT Summary, Performance, Team Availability, Field Staff Location Hours) get a **↗ Open in new tab** button next to "Full screen", like NOC Summary's. New `evision.noc_report_new_tab()` puts the report's current filter values in the URL (`/app/query-report/<report>?from_date=…`); Frappe's router turns them into the report's filters in the new tab. `EV_ASSET_VERSION` "20261203c".
- **Reason:** User's screenshot of NOC Summary's button: "give this for every summary in local".
- **Files or modules affected:** `public/js/evision.js`, `hooks.py`.
- **Testing:** `node --check` and `py_compile` passed; newsite.local cache cleared. Not clicked in a browser.
- **Pending items:** Browser check on newsite.local; main site deploy plus clear-cache.

## 2026-12-03: Unique cuts show a name

- **Summary:** NOC Unique Cut Master has a **Name** column after "Unique cut", and NOC Summary's row details have a Name column after the cut / SR. The name comes from new `noc_reports.place_name()`: the complaint's Society / Building Name, else Link as Reported (older imported complaints), else Location. A cut shows the different names of its complaints in received order (e.g. "Lunkad Daffodils, 7 Avenues Balewadi"). `load()` now also reads `link_as_reported` and `location`; `build_cuts()` adds `place`.
- **Reason:** User's screenshot of the Unique cut column: "can we have name also in it?"
- **Files or modules affected:** `emp_tracking/noc_reports.py`, `emp_tracking/report/noc_unique_cut_master/noc_unique_cut_master.py`, `emp_tracking/page/noc_summary/noc_summary.js`.
- **Testing:** newsite.local: `py_compile` / `node --check` passed. November 2026: 4 of 4 cuts named (CMP-2611-34941 → Namdev Srushti … CMP-2611-40575 → Lunkad Daffodils, 7 Avenues Balewadi); NOC Summary items named in Unique cuts (4/4) and SRs (5/5). June 2025: 785 of 785 cuts named (from Link as Reported). Not checked in a browser.
- **Pending items:** Main site deploy.

## 2026-12-03: Employee sheet imported on the main site; DOB / Gender / Date of Joining optional

- **Summary:**
  - **Main site (rkbg-iptech.mymagicerp.com), via its REST API:** all RKBG IPTECH employees from "Employee Sheet Final 25-11-2026.xlsx" are now in the Employee list (107; the site has 118 employees in all). 58 were already there and were skipped (26 of them under older HR-EMP- IDs, matched by name). 49 were added.
  - **IDs:** each employee got the sheet's Employee Master ID, except 10 people who got series numbers (RKBG-MID-00185 … 00196). Seven of them share a sheet ID with the earlier person in the sheet (00111, 00113, 00114, 00121). Three have sheet IDs used by other people on the main site (00119, 00120, 00121).
  - **Data rules (user's choices):** "?", "?????" and notes left blank. Tejas Vivek Modi ("Terminated", no leaving date) saved as Inactive with Resignation / Termination = Termination. Sambhaji Kende's birth date (01-07-2026, after his joining date) left blank. Department names get the company abbreviation (" - RI"). Reporting person and leave approver set where the sheet's name matches an employee.
  - **Masters:** designation "Accounts Executive" created on the main site.
  - **Employee form:** Date of Birth, Gender and Date of Joining are no longer mandatory, so employees without them can be saved. These are Property Setters `Employee-<field>-reqd` = 0 (module Emp Tracking), created on the main site and added to `fixtures/property_setter.json` so every site gets the same after migrate.
- **Reason:** User: "add this employee on main site" (sheet on Google Drive), then "here i want list" → all sheet employees in the main site's Employee list.
- **Files or modules affected:** `fixtures/property_setter.json` (3 Property Setters). Main site data: Employee (49 new), Designation (1 new), Property Setter (3 new).
- **Testing:** newsite.local: fixtures synced, Employee now requires only Employee Master ID, Company, First Name and Status; a test employee without the three dates saved and re-saved (rolled back). Main site: dry run first (49 to add, none already there); import reported 49 added, 0 problems; count afterwards 118 employees, 107 RKBG IPTECH.
- **Pending items:**
  - All 49 new employees have no date of birth (Sambhaji Kende's was invalid), 42 have no gender and 39 no joining date, which HR should fill in. Payroll / leave for them need a joining date.
  - Sheet errors for HR: duplicate IDs 00111 / 00113 / 00114 / 00121; Sambhaji Kende's birth date.
  - RKBG INFRATECH (6) and AUTOTECH (1) rows were not imported (user: IPTECH only).
  - Copies of the sheet (with Aadhaar / PAN) are still on the bench server (~/emp_import_tmp) and in the session scratchpad, to be deleted.

## 2026-12-03: NOC Summary opens itself in a new tab

- **Summary:** The summary table's title bar ("Summary (unique cuts) · click a row …") has an **↗ Open in new tab** button. It opens `/app/noc-summary` in a new browser tab with every filter in the URL: quick range (or From / To), team, team area, operator, complaint type, day / night calls, Count in, Show per, one row per team, busiest days only, own fibre / own teams. When the page opens it reads those filters from the URL (`url_filters`, taken from Frappe's route_options), and they win over the user's saved Customize view. Opening the page normally (no URL filters) works as before.
- **Reason:** User's screenshot of the summary table: "here add button to open in new tab the same summary".
- **Files or modules affected:** `emp_tracking/page/noc_summary/noc_summary.js` (`open_in_new_tab`, constructor / init).
- **Testing:** `node --check` passed on the bench server. Confirmed in Frappe's `router.js` that the URL's query string is put in route_options before the page is built (`parse` → `set_route_options_from_url`). Not clicked in a browser.
- **Pending items:** Browser check; main site deploy.

## 2026-12-03: NOC reports rows in two alternating colours

- **Summary:** The 9 NOC reports get the same white / light blue (#f1f6fe) alternating rows as NOC Summary, with a light blue hover; dark mode uses a slightly lighter shade of the card colour. New `evision.noc_stripe_rows()` (called from `noc_report_after_render`) records each row's place in the rows being shown whenever the table renders them, and adds the class `ev-alt` to every other row's HTML. The table draws only the rows on screen and redraws them while scrolling, and folded tree rows are hidden, so plain CSS `:nth-child` would drift. Stripes stay even after scrolling, sorting, filtering and folding. `EV_ASSET_VERSION` "20261203b".
- **Reason:** User: "yes add same in reports too" (after the alternating rows on NOC Summary).
- **Files or modules affected:** `public/js/evision.js`, `hooks.py`.
- **Testing:** `node --check` and `py_compile` passed; newsite.local cache cleared. A node test with a mock table: sorted rows ABABAB in the order shown, a folded row keeps them alternating (ABABA), a second call does not add the class twice, header rows are not striped. Not checked in a browser.
- **Pending items:** Browser check; main site deploy plus clear-cache.

## 2026-12-03: NOC Summary rows in two alternating colours

- **Summary:** NOC Summary table rows alternate between white and a light blue (#f1f6fe); dark mode uses a transparent / soft light shade. The alternation starts again under each month row. Hover and the opened (drill-down) row keep their own highlight.
- **Reason:** User: "in summary add alternative light colors just 2".
- **Files or modules affected:** `emp_tracking/page/noc_summary/noc_summary.js`.
- **Testing:** `node --check` passed on the bench server. Not checked in a browser.
- **Pending items:** Browser check; main site deploy.

## 2026-12-03: Full text, no "..." on NOC Summary and the NOC reports

- **Summary:**
  - **NOC Summary:**
    - People columns (Closed by, splicers, who was present …) show every person with the full name. This replaces "Sanket K.", first 2 names and "+N"; chips wrap within the cell.
    - Tiles wrap instead of ending in "…", and chart legends are no longer truncated.
  - **The 9 NOC reports** (all that use `evision.noc_report_after_render`):
    - New `evision.noc_fit_columns()` widens each column to its longest value as the formatter shows it, and to its heading, so no cell ends in "…". It uses the same measuring as the table's own double-click on a column edge; columns only get wider, and users can still drag them.
    - Summary tile labels and values wrap.
  - `EV_ASSET_VERSION` "20261203a" so browsers load the new evision.js.
- **Reason:** User: "dont want aaise ... anywhere, not in report too, please pura dikhna chahiye" (show the full text).
- **Files or modules affected:** `emp_tracking/page/noc_summary/noc_summary.js`, `public/js/evision.js`, `hooks.py`.
- **Testing:** `node --check` passed for both JS files; `py_compile` for hooks.py; newsite.local cache cleared. Not checked in a browser (no browser available in this session), so the column widths have not been seen yet.
- **Pending items:** Browser check of a few NOC reports and NOC Summary. Main site deploy plus `bench build` and clear-cache. Other screens of the app (lists, other dashboards, maps) were not changed.

## 2026-12-03: NOC reports open in a new tab

- **Summary:** NOC Summary and NOC Dashboard get an **"Open in new tab"** button group listing every NOC report. Each opens the report in a new browser tab with the page's filters in the URL (`/app/query-report/<report>?from_date=…&to_date=…&team=…`), which Frappe's router turns into the report's filters. NOC Summary sends all its filters (dates, team, team area, operator, complaint type, day / night calls, own fibre / own teams); NOC Dashboard sends the Performance dates and team. The existing same-tab links (NOC Summary's menu, NOC Dashboard's "NOC Reports" group) work as before.
- **Reason:** User: "give option for all summary to open in new tab".
- **Files or modules affected:** `emp_tracking/page/noc_summary/noc_summary.js` (`open_report`), `emp_tracking/page/noc_dashboard/noc_dashboard.js` (`openReport`).
- **Testing:** `node --check` passed for both files on the bench server. Confirmed in Frappe's `router.js` that URL query parameters become route_options. Not clicked through in a browser.
- **Pending items:** Browser check; main site deploy plus `bench build`.

## 2026-12-03: NOC Summary table look

- **Summary:** NOC Summary table made compact and easier to scan:
  - One line per row: smaller padding; SLA bar and "x in · y out · %" side by side; people chips (Closed by, splicers) on one line, the first 2 then "+N" with the rest on hover.
  - A light "–" instead of the repeated "nothing closed" (the words stay on hover).
  - Days with nothing received or closed (only carried-forward pending) are dimmed, so the busy days stand out.
  - The month row sticks under the column header instead of sliding behind it when scrolling.
- **Reason:** User's screenshot of the table: "make visuals better".
- **Files or modules affected:** `emp_tracking/page/noc_summary/noc_summary.js`.
- **Testing:** `node --check` passed on the bench server. Not checked in a browser (no browser available in this session).
- **Pending items:** Browser check; main site deploy plus `bench build`.

## 2026-12-03: TAT buckets in NOC Summary

- **Summary:** NOC Summary page:
  - **Table:** a "Closing time (TAT)" column group with **< 1 day / 1 day / 2 days / 3+ days** and **Still open**. The four buckets count the row's closed cuts / SRs by time from received to Team SR closed (same rule as the SLA / TAT Summary, `tat_bucket`), so they add up to the row's Closed. Still open counts items received in the row and not closed by the end of the range. 3+ days and Still open are shown in red; the footer has the totals.
  - **Tile:** "Closed in under 1 day" (% and "n of m closed").
  - **Chart:** "Closing time (TAT)", stacked In / Out of SLA per bucket, plus Still open.
  - All three follow every filter (Count in, Show per, team, busiest days only …) and can be switched off in Customize. Users who had saved a Customize view get the new items once (`NS_ADDED` / `seen` in the view); after that their own choice counts.
  - `noc_reports.summary_board` sends `tat_0..tat_3` and `tat_open` per row, and `tiles.tat` / `tiles.tat_open`.
- **Reason:** User: "yes add TAT buckets to NOC Summary" (follow-up to trimming the NOC Reports menu).
- **Files or modules affected:** `emp_tracking/noc_reports.py`, `emp_tracking/page/noc_summary/noc_summary.js`.
- **Testing:** newsite.local, all data (2025-04-01 to 2026-11-30): `node --check` and `py_compile` passed. `summary_board` in SRs and Unique cuts, per Day / Month / Whole range and with busiest days only: in every row the buckets added up to Closed (0 mismatches). SR totals matched the SLA / TAT Summary report exactly (10,395 / 650 / 127 / 109, 9 still open). 8 closed SRs have no Actual SLA; they are in the buckets but in neither In nor Out of the chart, as in the existing In / Out tiles. Not checked in a browser.
- **Pending items:** Main site deploy plus `bench build` (page JS). SLA / TAT Summary stays on the menu for its per-splicer view, which NOC Summary does not have.

## 2026-12-03: NOC Reports menu trimmed to NOC Summary

- **Summary:** The NOC Operations menu → NOC Reports now lists only **NOC Summary**, **Unique Cut Master** and **SLA / TAT Summary**. Pending Summary, Cut Team Summary, Unique Cut Summary and Major Outage Closure are off the menu. They were the same table as the NOC Summary page, which already has their filters: Count in Unique cuts / SRs, Show per Day / Week / Month / Whole range, one row per team or all teams, busiest days only (Major Outage), Closed by / splicers / team present columns, and "Customize" for each user's tiles, charts and columns. The four reports are not deleted: they still open from NOC Summary's menu (Other reports), the NOC Dashboard's report links and old URLs. Unique Cut Master (one row per cut) and SLA / TAT Summary (TAT buckets, per splicer) stay, because NOC Summary has no table like them.
- **Reason:** User: "unnecessary summary tables, can we merge properly into one with custom filters".
- **Files or modules affected:** `emp_tracking/page/workforce_dashboard/setup.py` (NOC_TILE "NOC Reports" items, header change log).
- **Testing:** newsite.local: `py_compile` passed; `make_navigation()` run; the "NOC Operations" Sidebar now reads NOC Summary, Unique Cut Master, SLA / TAT Summary under NOC Reports. The archived Workspace Sidebar still lists the old items; Frappe 16 keeps it read-only and the desk does not draw it. Not checked in a browser.
- **Pending items:** Main site deploy plus `bench migrate` (the menu is rebuilt in after_migrate). Possible follow-up: TAT buckets in NOC Summary so SLA / TAT Summary can leave the menu too.

## 2026-12-03: Team dropdowns show only the team name

- **Summary:** Maintenance Team link dropdowns no longer show the "TEAM 1, TEM-00001, Area 1" line under each team, only "TEAM 1". New `team_query` in `maintenance_team.py` is registered as the Maintenance Team `standard_queries` hook. It still finds a team by name, series no or area, returns only the name, and uses `frappe.get_list`, so permissions and form filters still apply. This undoes the visible part of the 2026-12-02 "Team dropdowns show the team's Area" change for Maintenance Team. Fiber Team is unchanged.
- **Reason:** User's screenshot of the team dropdown: "dont add this".
- **Files or modules affected:** `emp_tracking/doctype/maintenance_team/maintenance_team.py`, `hooks.py`.
- **Testing:** newsite.local: `py_compile` passed. Frappe's `search_link("Maintenance Team", ...)`: "" / "TEAM" → TEAM 1-6 and Pune Fiber Team, all with empty description; "TEM-00003" → TEAM 3; "Area 4" → TEAM 4. Not checked in a browser.
- **Pending items:** Main site deploy (code change, needs `bench restart` there). Fiber Team dropdowns still show "FBT-00001, Area 1"; say if that should go too.

## 2026-12-02: RKBG and Dark Blue desk themes

- **Summary:** Two more themes in Frappe's theme picker after Light / Dark / Automatic. In Frappe 16 that is sidebar user menu (bottom left) → Settings → Appearance → Theme, or Ctrl+Shift+G; both use frappe.ui.ThemeSwitcher:
  - **RKBG**: light mode with the RKBG logo royal blue (#24398f) for primary buttons, checkboxes and selected sidebar items, a blue-tinted sidebar, and a thin logo-red line under the top bar.
  - **Dark Blue**: dark mode on navy surfaces and borders (#0b1530 …) with light-blue (#7ea2ff) primary actions.

  Each is a Frappe base mode plus a colour layer. The base goes into User.desk_theme as usual (Frappe only accepts Light / Dark / Automatic). The colour theme is the user default "rkbg_theme", which Frappe sends at login, so no new field and no Frappe file change. `public/css/rkbg_themes.css` sets only Frappe CSS variables, scoped to `[data-rkbg-theme][data-theme]`. `public/js/rkbg_themes.js` applies the saved theme on every page and wraps the dialog's fetch_themes / refresh / get_preview_html / toggle_theme to add the cards with their own previews. It falls back to Frappe's three if those change in an update. `emp_tracking/rkbg_theme.py` has `set_theme` (whitelisted, validates against THEMES). hooks.py `app_include_css` / `app_include_js` are now lists with the new files; asset version 20261202b.
- **Reason:** User: "ok add RKBG and dark blue theme".
- **Files or modules affected:** `public/css/rkbg_themes.css` (new), `public/js/rkbg_themes.js` (new), `rkbg_theme.py` (new), `hooks.py`.
- **Testing:** newsite.local: `node --check` / `py_compile` passed; both files served (CSS 200) and listed in the include hooks. `set_theme("dark-blue")` as fiberteam@demo.local saved the default and set desk_theme Dark; "pink" was refused (ValidationError); clearing works. After setting "rkbg", `get_bootinfo().user.defaults` carried it. The demo user was left with no theme and desk_theme Light. The look itself (colours, previews in the dialog, switching back to Light / Dark) was not checked in a browser.
- **Pending items:** Browser check of both themes; possible colour tuning after seeing them. Main site deploy.

## 2026-12-02: Team dropdowns show the team's Area

- **Summary:** Maintenance Team search fields are now `series_no,area`, and Fiber Team's `series_no,team_area`. Every link dropdown for a team (complaint form, Network Link, Team Monthly Cable, NOC dashboard / NOC Summary filters, the NOC reports' Team filter) shows the area under the team, e.g. "TEAM 1 — TEAM 1, TEM-00001, Area 1". Teams can also be found by typing the area ("Area 3" → TEAM 3).
- **Reason:** User: "jidhar bhi team 1 vagera aayega dropdown, uske neeche area bhi mention kardo".
- **Files or modules affected:** `emp_tracking/doctype/maintenance_team/` (.json, .py header), `ftth/doctype/fiber_team/` (.json, .py header).
- **Testing:** newsite.local after migrate, with Frappe's `search_link`: "TEAM" → TEAM 1 … with "Area 1" …; "Area 3" → TEAM 3; Fiber Team "Amrut Rathod" → "FBT-00001, Area 1". All team pickers found in the app are Link fields to Maintenance Team. The Workforce Dashboard's Team select is HR employee teams, not these. Not checked in a browser.
- **Pending items:** Main site deploy.

## 2026-12-02: KMZ Map "Map contents" grouped by GIS Node

- **Summary:** KMZ Map → right panel → Map contents has "Group by: KMZ folders / GIS Node" above the tree. KMZ folders is the existing Google Earth-style tree from the files' own folder chains. GIS Node puts each node as a top folder, sorted A-Z with "No GIS Node" last, and that node's KMZ folders and pins / lines / shapes inside it. Folder clicks (zoom), eyes (hide / show) and the places search work the same in both. The choice is remembered per browser (localStorage; falls back to KMZ folders if storage is blocked). Each tree item now carries its GIS Node (`register(..., gis)`), and switching rebuilds the tree from the loaded data without a reload.
- **Reason:** User: "My Places folder node ke hisaab se" (KMZ map folders by node).
- **Files or modules affected:** `emp_tracking/page/kmz_map/kmz_map.js`.
- **Testing:** `node --check` passed. With all data from `get_map_data()` on newsite.local: 12,598 items in 129 node folders plus "No GIS Node" (6,916 items without a node). Not checked in a browser.
- **Follow-up (user's screenshot: "03W > My Places > 03W > …", wants the buildings and routes straight under 03W):** in GIS Node grouping, Google Earth's "My Places" folders and any folder that only repeats the node's own name are left out of the path. Real folders such as "Cutover KMZ" or "PUNE_MAH_PUN2121" stay. Checked with `get_map_data(gis="03W")` on newsite.local and the same rule in Python: 58 entries straight under 03W (e.g. "Aasra Bunglow to SILVER PARK ODF", "Ekta Park to 03W Encloser"). `node --check` passed; not checked in a browser.
- **Pending items:** Many KMZ rows have no GIS Node; the existing "Assign Nodes" button can match them to the nearest node. Main site deploy.

## 2026-12-02: Fiber Team login (demo)

- **Summary:**
  - Fiber Team gets a **Team Login** field (`team_login`, Link User). One login per team: the same user on two teams is refused. Saving gives the user the Fiber Team role.
  - New `emp_tracking/ftth_access.py`, registered in hooks.py (`permission_query_conditions` and `has_permission` for FTTH Work Order). A user whose only work role is Fiber Team sees and opens only work orders whose Fiber Team has them as Team Login. Other users are not affected: users with System Manager, Project Head, FTTH Manager / User, Area Manager, Splicing Team, Accounts or Management.
  - Fiber Work notification (`ftth_stages.stage_users`): the assigned team's Team Login. A team without one notifies the Fiber Team users that are not another team's login. The WhatsApp to the team's contact number is unchanged.
  - Demo on newsite.local (user: "demo"): `fiberteam@demo.local` is the Team Login of Fiber Team "Amrut Rathod".
- **Reason:** User: "make fiber team login" (demo).
- **Files or modules affected:** `ftth/doctype/fiber_team/` (.json, .py), `ftth_access.py` (new), `hooks.py`, `ftth_stages.py`; newsite.local Fiber Team "Amrut Rathod".
- **Testing:** newsite.local after migrate. `fiberteam@demo.local`: list 15 work orders, all Amrut Rathod; can open its own, cannot open another team's or an unassigned one. `areamanager@demo.local`: all 3013, unchanged. Notifications: Amrut Rathod → `fiberteam@demo.local`; Prakesh Rathod (no login) → nobody by bell (before the fix it went to Amrut's login). `py_compile` passed. Not checked in a browser.
- **Follow-up (user: "fiber team will see only fiber & splicing tab"):** `public/js/ftth_work_order.js` `wo_fiber_team_view`: for a Fiber Team-only user (same role list as `ftth_access.py`), every tab and section outside Fiber & Splicing is hidden, and that tab is opened. Frappe hides the then-empty Details tab itself. Kept: sections Fiber, Splicing and the photos (sb_fiber, sb_splice, sb_snaps). The stage tracker header above the tabs still shows. Screen-only. Checked: `node --check`, and the hide list computed from the doctype JSON (20 sections / tabs hidden, the 3 Fiber & Splicing sections kept). Not checked in a browser.
- **Follow-up 2 (user: "fiberteam@demo.local does not have doctype access via role permission for document Page"):** the Fiber Team role had no home page. After login, Frappe opened the app's first menu page (Workforce Dashboards), which only HR / Employee / Management roles may open. `ftth_stages.set_work_order_home_pages` (after_migrate) gives Fiber Team and Splicing Team the home page `desk/ftth-work-order` when they have none. Checked on newsite.local over HTTP: login as fiberteam@demo.local returns home_page "desk/ftth-work-order", that page answers 200, and the work order count for the user is 15.
- **Pending items:** Main site deploy, and real team logins there.

## 2026-12-02: Handover (HO) Date is the RFS date; side panel lines in the settings form

- **Summary:**
  - FTTH Work Order shows only **Handover (HO) Date**. RFS Date is hidden and set from it on save (`logic.derive`), so stage, RFS Done status, aging, the pending report and other reports keep working on `rfs_date`. Old rows with only an RFS / Work Completed date get it as HO Date. A HO Date before 2000 (an Excel blank read as 1900-01-18) is ignored. Patch `ho_date_is_rfs_date` aligned existing rows. The form's next-stage / Save-button logic counts HO Date as RFS done.
  - Fiber ID: already editable only by the Fiber Team level (3) besides the office roles; checked, no change.
  - The NOC map side-panel lines (added earlier today) were only in the map's ⚙ dialog. RKBG Settings' Map hover table gets lines only when the settings are saved. Patch `evision_settings_panel_rows` saves them once. The section is renamed "Map hover and side panel (what a point shows on hover, and the NOC map's panel on click)", under the Maps tab.
- **Reason:** User: "Fiber ID will be entered by Fiber Team and Handover date and RFS date are same, keep only handover date"; and could not find the side panel settings.
- **Files or modules affected:** `ftth/logic.py`, `ftth/doctype/ftth_work_order/` (.json, .py, .js), `ftth/tests/test_logic.py`, `patches/ho_date_is_rfs_date.py` (new), `patches/evision_settings_panel_rows.py` (new), `patches.txt`, `emp_tracking/doctype/evision_settings/evision_settings.json`.
- **Testing:** 16 unit tests OK (new `test_ho_date_is_rfs_date`). newsite.local migrate: "rows still different: 0"; 1240 work orders have HO Date = RFS Date; RFS Date hidden in the meta. Before: HO Date on only 2 rows (one equal, one 1900-01-18), RFS Date on 1239. EVision Map Hover Row has 20 "panel" rows after the patch. Not checked in a browser.
- **Follow-up (user: "keep hover and side panel separate"):** RKBG Settings → Maps now has two sections. "Map hover (what a point shows when the mouse is on it)" keeps the hover rows. A new "NOC map side panel (what the panel beside the map shows when a complaint is clicked)" holds its own table `map_panel_rows`, with the same row type. `evision_settings.py`: `all_hover_rows` / `set_hover_rows`; sync, `map_hover`, `get_map_settings` and `save_map_settings` read both tables and write each row back to its own. The ⚙ dialog on the map shows the side panel under its own heading (`public/js/evision.js`, asset version 20261202a). Patch `evision_settings_panel_table` moved the rows, keeping Show, labels and order. newsite.local: map_hover_rows 63 rows (no panel), map_panel_rows 20; unticking MTTR through `save_map_settings` removed it from the panel config (test rolled back, MTTR still shown). Not checked in a browser.
- **Pending items:** Main site deploy (both patches write data there on migrate). Work Completed Date is still a separate field; say if it should go too.

## 2026-12-02: Planned route on the work order's Route Map; NOC map side panel settings

- **Summary:**
  - **Route Map** (FTTH Work Order): when both ends have coordinates, a planned-route line B end → A end is added (`logic.route_map_geojson`, name `PLANNED_LINE`). The form draws it dashed orange with the label "Planned: <n> m straight · planning <n> m", and it is not counted as route covered. A matched KMZ route is still drawn as a solid line with its length. Patch `refresh_route_maps` redrew the stored map of existing work orders. That also brings in the B End pins filled earlier today, since maps are otherwise only redrawn on save.
  - **NOC map side panel** (the details beside the map when a complaint is clicked): new point "Side panel (clicked complaint)" in RKBG Settings → Maps → Map hover, also in the ⚙ dialog on the NOC map. It has one line per panel row (Operator, Received, Open for, Restored, MTTR, Link status, Priority, Team, Vendor, Splicer, Rider, Area, Site, LINKID, Link, Complaint code, Unique cut, Airtel INC, Map position) plus "Node and fibre routes box". Each line has Show, label and order. All are ticked by default, so the panel looks as before until changed. The "Open complaint" / "All open complaints" buttons always show.
- **Reason:** User asked to show the planned route on the Route Map, and for a setting to choose what the NOC map's side panel shows and hides.
- **Files or modules affected:** `ftth/logic.py`, `ftth/doctype/ftth_work_order/ftth_work_order.js`, `ftth/tests/test_logic.py`, `patches/refresh_route_maps.py` (new), `patches.txt`, `emp_tracking/doctype/evision_settings/evision_settings.py` (`_HOVER_POINTS`), `emp_tracking/page/noc_dashboard/noc_dashboard.js` (`showComplaint`).
- **Testing:** 15 unit tests OK (new `test_route_map_planned_line`). newsite.local migrate: "Route Map redrawn on 1850 work orders"; FTTH-40797's map has both pins and the planned line. `map_hover("NOC Map")["panel"]` returns the 20 lines in order, and `get_map_settings("NOC Map")` lists them under "Side panel (clicked complaint)". `node --check` / `py_compile` passed. Neither map was looked at in a browser (dashed style, labels, panel with rows unticked).
- **Follow-up (user: "why 17 m if planning is 90 m?"):** the planned line's label now reads "Straight line <n> m · planned cable <n> m". The pin-to-pin distance (17 m on FTTH-40797, checked by hand: 16.8 m) is the straight line; Planning's 90 m is the cable along the real path (risers, walls, poles, spare loop), so the two are not meant to match. The label now shows only on hover over the line (sticky tooltip, line weight 4), user: "hover karne pe hi info dikhao".
- **Follow-up 2 (user: "zoom in more into map"):** the Route Map zooms to 22 (was 18, Leaflet's default because Frappe's tile layers set no maxZoom). The Default, Satellite, labels and terrain layers stretch their level-19 tiles beyond that (`ftth.deep_zoom`, same as the NOC map). `node --check` passed; not tried in a browser (beyond 19 the tiles are enlarged, so they get softer).
- **Pending items:** Browser check; main site deploy (the `refresh_route_maps` patch rewrites the stored Route Map of the main site's work orders on migrate).

## 2026-12-02: FTTH Work Order: Area Manager view, A / B End permission ticks, Distance Issue split

- **Summary:**
  - "B End / Distance Issue" is split into **B End Issue** (existing field `b_end_issue`, relabelled; existing ticks stay as B End Issue) and a new **Distance Issue** (`distance_issue`). Either tick sends the work order to "B End Approval by Project Head" until the Approval Date is set (`logic.compute_stage`, form `get_next_stage`). The stage tracker's approval step and "Send Mail to Planning" show for either tick.
  - New section "Permissions (ROW)" in Location & Survey: **A End Permission Received** / **B End Permission Received** (`a_end_permission`, `b_end_permission`). For work orders created from 2026-12-02 (`logic.PERMISSION_TICKS_FROM`), a surveyed site without both ticks counts as "ROW Application Pending" in the FTTH Site Pending Summary, besides the Permission Issue types. Older work orders are judged by Issue Type only.
  - The three new checks are on the Area Manager's permission level (2).
  - **Area Manager view** (`public/js/ftth_work_order.js`, `wo_area_manager_view`): a user with Area Manager and none of Project Head / FTTH Manager / FTTH User / System Manager sees only IBD Team, HP, GIS, Area, Company Engineer (+ No), Site status & issues and the Location & Survey and Fiber & Splicing tabs. Hidden: WO message, WO number / IDs / dates / status / stage, link register, team / manager / area manager fields, Distance & RFS tab, Billing tab. This is screen-only (the data is still readable through the API).
- **Reason:** User asked for the Area Manager's limited view, permission checkboxes for A and B end, and B End issue and Distance issue as separate ticks.
- **Files or modules affected:** `ftth/doctype/ftth_work_order/` (.json, .js), `ftth/logic.py`, `ftth/report/ftth_site_pending_summary/ftth_site_pending_summary.py`, `ftth/tests/test_logic.py`, `ftth_stages.py` (FIELD_LEVELS), `public/js/ftth_work_order.js`.
- **Testing:** 14 unit tests OK (new: permission ticks in buckets, Distance Issue stage). newsite.local after migrate: the four checks read back with the new labels on permlevel 2; Area Manager has write on level 2; a work order saved with only Distance Issue went to "B End Approval by Project Head" (rolled back). Pending report counts unchanged for existing work orders (ROW 477, total 2985). `node --check` / `py_compile` passed. The Area Manager view was not checked in a browser (needs a login with only Area Manager, e.g. `areamanager@demo.local`).
- **Follow-up (user's screenshot: "give this with respective of its end field"):** the separate "Permissions (ROW)" section is removed. A End Permission Received now sits in "End location (A end)" under End KMZ Pin, and B End Permission Received in "B end (from Planning)" under B End KMZ Pin. Each has a short description. Checked on newsite.local after migrate: the fields follow end_point / b_end_point, are still on permlevel 2, and the old section is gone.
- **Follow-up 2 (user's screenshot as Area Manager: B End Lat, Long and KMZ pin not visible):** End Lat, Long, End KMZ Pin, B End Lat, Long and B End KMZ Pin moved from the Project Head level (1) to the Area Manager level (2) in `ftth_stages.FIELD_LEVELS`. Read-only empty fields are hidden by Frappe, so the Area Manager could not see or fill them. Project Head still edits them, since it writes every level. New patch `fill_b_end_lat_long` fills B End Lat, Long, latitude / longitude and, when found, the B End KMZ Pin on existing work orders that had none. It uses the chosen pin or the same lookup a save does, writes only empty values and leaves `modified` alone. newsite.local: filled 775 of 1953; the screenshot's FTTH-40797 now has 18.5978160, 73.8134967 and its pin; 1178 have no match in the master / KMZ pins.
- **Follow-up 3 (user: "just one splicer and rider"):** Fiber & Splicing shows Splicer and Rider ("Rider 1" relabelled). Assistant Splicer, Splicer 2 and Rider 2 show only on work orders that already have a value (`depends_on`). Old data (36 / 0 / 43 rows on newsite) stays visible, and importer, notifications and leaderboard are unchanged. Checked in the meta after migrate.
- **Follow-up 4 (user: "area manager will also 2 photos"):** new Attach Image fields **A End Photo** (`a_end_photo`, under A End Permission Received) and **B End Photo** (`b_end_photo`, under B End Permission Received), on the Area Manager level (2). Read as one survey photo per end; the user has not confirmed what the photos are. Checked after migrate: both columns exist, Attach Image, permlevel 2. Not required and no rule uses them yet.
- **Pending items:** Browser check with `areamanager@demo.local`; main site deploy (the `fill_b_end_lat_long` patch will write B End coordinates on the main site's work orders when it migrates).

## 2026-12-02: Extract & Fill: no double messages; create a missing vendor

- **Summary:** The "Extract & Fill" button now runs one extraction at a time (a guard flag on the form). A second click while the master lookups were still running started a second run, so every message showed twice. When the vendor named in "Hi <vendor> team," is not in the IBD Team master, the user is asked "IBD Team / Vendor X is not in the master. Create it now?". Yes creates the IBD Team (active) and fills it in. Users who cannot create IBD Teams still get it under "Not found in master". Project Head may now create / edit IBD Teams (`ftth_stages.grant_permissions`, applied on every migrate).
- **Reason:** User's screenshot: "Not found in master … IBD Team / Vendor DSP CORPORATE" shown twice, and asked to be offered to create the vendor.
- **Files or modules affected:** `ftth/doctype/ftth_work_order/ftth_work_order.js` (`extract_data` guard, `ask_create_ibd_team`), `ftth_stages.py`.
- **Testing:** `node --check` and `py_compile` passed; `bench --site newsite.local migrate` OK; Custom DocPerm IBD Team / Project Head reads read=1, create=1, write=1. The double-click cause is inferred from the code (there is only one handler and one message call per run), not reproduced. The prompt and the create were not tried in a browser.
- **Pending items:** Browser check on newsite.local; main site deploy.

## 2026-12-02: FTTH Work Order: B End Lat, Long from the master, ignoring the ODF words

- **Summary:** When a work order has a B End (or New B End) but no B End Lat, Long, the building is looked up without its ODF words ("Vitthal Seva Sadan-Plan ODF" → "Vitthal Seva Sadan", "… ODF-1", "Connect from X ( New ODF Plan … )" → "X"). Order: KMZ Point (also sets B End KMZ Pin), then FTTH Master Data End Location Name, then other FTTH Work Orders' End Location; a row on the same GIS wins. Runs on save and in the form as soon as B End is filled (Extract & Fill or typing), with an alert naming the source. Coordinates already typed are never replaced.
- **Reason:** User: "can you get b end lat long too from master ignoring odf".
- **Files or modules affected:** `ftth/logic.py` (`b_end_building`), `ftth/doctype/ftth_work_order/ftth_work_order.py` (`b_end_location`, whitelisted `find_b_end_location`, `connect_kmz_pins`), `ftth/doctype/ftth_work_order/ftth_work_order.js` (`fill_b_end_lat_long`, b_end / new_b_end handlers), `ftth/tests/test_logic.py`.
- **Testing:** Unit tests on the bench server: 13 OK (new `test_b_end_building`). newsite.local: "Vitthal Seva Sadan-Plan ODF" on GIS 2G3 → 18.5978160, 73.8134967 from KMZ Point; a work order saved with that B End got the Lat, Long, B End latitude/longitude and KMZ pin (rolled back). Of 1953 work orders with a B End but no coordinates, 679 would now be found (KMZ Point 575, FTTH Master Data 78, other work orders 26); existing records were not changed. `node --check` passed. Not checked in a browser.
- **Follow-up (same day, user's screenshot: B End "S6F07-Exiting ODF", pin "S6F Encloser", Lat, Long empty):** a KMZ pin chosen by hand (End or B End) now fills that end's empty Lat, Long on save, and picking a pin on the form fills it at once (replacing the old value, since the pin was chosen on purpose). "Exiting / Existing / Exsting / Old ODF (of)" also counts as ODF words. Tested: 13 unit tests OK (3 more cases); on newsite.local a work order saved with that B End and pin got 18.5654233, 73.9179881 (rolled back). The form's pin handler was not tried in a browser.
- **Follow-up 2 (user: "encloser nahi aa raha"):** the B End KMZ Pin is now also found through its encloser pin. Names tried in order: the building, "<Building> Encloser" / "Enclosure", and for an ODF code "<GIS><nn>" (e.g. "S6F07") the node's "<GIS> Encloser" (`logic.b_end_pin_names`). Tested: 13 unit tests OK; on newsite.local "S6F07-Exiting ODF" with no pin got pin "S6F Encloser" and 18.5654233, 73.9179881 on save (rolled back). Of 1953 work orders with a B End but no coordinates, 775 would now be found (KMZ Point 684, 124 of them via an encloser pin; Master Data 65; other work orders 26).
- **Follow-up 3 (user: "show lat long" in the End KMZ Pin dropdown):** KMZ Point search fields are now point_name, gis, latitude, longitude (`ftth/doctype/kmz_point/kmz_point.json`), so every KMZ pin dropdown shows "<id>, <GIS>, <lat>, <long>" under the pin name, and pins can be searched by GIS or coordinates. Tested on newsite.local after migrate with Frappe's own `search_link`: "Swami Sankul ODF" → "j4suate9c3, 18.5282222, 73.9570639"; searches over 27,901 pins took 0.04-0.48 s. Not checked in a browser.
- **Pending items:** Main site deploy. Existing work orders get the coordinates only when saved again (no bulk fill run; can be done on request). Names that differ by spelling (e.g. "Radha Nagari" vs the master's spelling) are not matched.

## 2026-12-02: FTTH Work Order: Area Manager and Company Engineer can be changed

- **Summary:** Area Manager, Area Manager No, Company Engineer and Company Engineer No on FTTH Work Order are no longer read-only. They still come from the GIS Node, but only when empty (`fetch_if_empty`), so a typed value is kept on save. Changing GIS on the form fills all four again from the new GIS Node. Changing the Area Manager name looks up Area Manager (Login) again, unless the login was also changed in the same save. Editing is on permission level 1 (Project Head, FTTH Manager / User, System Manager), the same level as Area Manager (Login).
- **Reason:** User asked for an option to change the Area Manager and Company Engineer on a work order.
- **Files or modules affected:** `ftth/doctype/ftth_work_order/` (.json, .js, .py), `ftth_stages.py` (FIELD_LEVELS).
- **Testing:** newsite.local, after migrate: the four fields read back as editable, fetch-if-empty, permlevel 1. On a saved work order (GIS 2G3), typed values (Test Manager / 9999999999 / Test Engineer) were kept after save and reload, and the old login was cleared because no user has that name; the test save was rolled back. Area Manager role has no write on level 1, Project Head has. `node --check` / `py_compile` passed. Not checked in a browser (including the GIS-change refill). Not deployed to the main site.
- **Pending items:** Main site deploy. Area Managers themselves cannot change these fields (Project Head level); say if they should.

## 2026-12-02: FTTH site aging, "FTTH Site Pending Summary" report, MWO vendor extraction, EVision → RKBG

- **Summary:**
  - **Site aging** on FTTH Work Order: new read-only fields Financial Closure Date, Final Closure Date, "Site Aging till Final Closure (days)" (`aging_final`) and "Site Aging till Financial Closure (days)" (`aging_financial`). Aging = days from WO Received Date (the PO receipt) to the closure date, or to today while open. Financial closure = payment Fully Received / Written Off; final closure = stage Closed. The closure date is set on the save that closes the site. Cancelled sites and received dates in the future get 0. Rules in `ftth/logic.py` (`closure_dates`, `aging_days`, in `derive`); daily refresh `update_site_aging()` (one SQL update, `scheduler_events` daily); patch `ftth_site_aging` fills existing rows. There is no 180-day countdown anywhere (none existed in the code); the report shows sites over 180 days in red.
  - **New report "FTTH Site Pending Summary"** (module FTTH): open sites per step, in process order. Each site is in one bucket: YTS - Yet to Start, ROW Application Pending (Permission Issue A/B End / Permission Issue), WIP (issue WIP or fiber team given), Survey Pending (no survey distance), On Hold - Other Issue, KMZ Pending (RFS done, KMZ Done not ticked), AT / HOTO & Billing Pending. Each bucket is split into aging bands 0-30 / 31-60 / 61-90 / 91-180 / 181-365 / 365+ days, with average and oldest aging and a stacked chart. Filters: WO received dates, GIS, Area, IBD Team, Segment. "Show sites" lists the sites, oldest first, optionally for one bucket. Roles: System Manager, FTTH Manager / User, Project Head, Area Manager, Management.
  - **MWO "Extract & Fill"** (`ftth_work_order.js`): also fills IBD Team / Vendor from the greeting "Hi NILAM ENTERPRISES team," (exact name, else the only active team starting with it; listed under "Not found in master" otherwise), Area from "Area:-", and Fiber Type from "CORE:- 24F".
  - **EVision → RKBG** (user's request: every EVision name, data values and NOC SLA/MTTR included): labels and descriptions (RKBG Team Area, RKBG SR Closed On, RKBG MTTR, RKBG SLA (4 hours), RKBG Link ID, RKBG Dashboards); desk tile / sidebar "RKBG" (old "EVision" deleted on migrate); menu items "RKBG Teams", "RKBG Settings" (form title too); select values Team Type / Maintenance Responsibility "RKBG", RFO "Not Belongs to RKBG", RFO type "FIBER DOES NOT BELONG TO RKBG", list-colour field "RKBG SLA", FTTH issue "B End Not RKBG"; KMZ folder "RKBG Team Areas"; IBD Team "Evisions Tele Infra Pvt. Ltd" renamed "RKBG Tele Infra Pvt. Ltd". Patch `rename_evision_to_rkbg` moves the stored values. Kept on purpose: internal doctype / field names (EVision Settings, evision_sla, evisions_link_id ...), the NOC sheet's import keys ("NOT BELONGS TO EVISION" is still read).
  - Follow-up (user: "Feeder Partner in this WO is RKBG IPTECH PRIVATE LIMITED, not Evision ... change evision to rkbg"): the Extract & Fill feeder-partner check now expects RKBG (any case/spacing, e.g. "RKBG IPTECH PRIVATE LIMITED") and warns "... not RKBG" otherwise. A message naming Evision now gets the warning. Regex checked in node: "RKBG IPTECH PRIVATE LIMITED" passes, "Evision" warns.
- **Reason:** User asked for site aging from PO receipt until financial and final closure (instead of a 180-day clock), a stage-wise pending report by aging, vendor extraction from the MWO message, and RKBG instead of EVision everywhere.
- **Files or modules affected:** `ftth/logic.py`, `ftth/doctype/ftth_work_order/` (.json, .py, .js), `ftth/report/ftth_site_pending_summary/` (new), `ftth/tests/test_logic.py`, `hooks.py`, `patches.txt`, `patches/ftth_site_aging.py` (new), `patches/rename_evision_to_rkbg.py` (new); for the rename also area, complaint_information (+ list JS), complaint_list_colour(s), network_link, maintenance_team, gis_node, fiber_team, ftth_master_data, evision_settings (.json, .js), workforce_dashboard (setup.py, .py, .js, .json), team_map.py, kmz_map.py, ftth_stages.py, noc_complaint_import.py, public/js/ftth_work_order(_list).js, patches oh_project_masters / network_links_from_ftth_master / noc_flow_fixes / evision_team_areas.
- **Testing:** On the bench server, `python -m unittest emp_tracking.ftth.tests.test_logic`: 12 tests OK (2 new: site aging, pending buckets). `bench --site newsite.local migrate` ran both patches without errors. On newsite.local: 2983 of 3013 work orders have aging (max 1640 days). The report returns 2985 open sites (Survey Pending 807, ROW 477, YTS 200, WIP 93, KMZ Pending 1372, AT/HOTO & Billing 36, On Hold 0). A work order run through validate showed aging 93 / 93. After the rename: Maintenance Team team_type RKBG (7), Network Link RKBG (3166), issue "B End Not RKBG" (83), RFO "Not Belongs to RKBG" (1318), colour rows "RKBG SLA" (2), KMZ folder renamed (6), IBD team renamed with its 3 work orders, tile/sidebar "RKBG" present and "EVision" gone, labels read back as RKBG. The MWO parser functions were run in node on the user's sample: all fields, vendor "NILAM ENTERPRISES" and release date 2026-08-31 came out right. `node --check` / `py_compile` passed on the changed files. Not checked in a browser (form, report page, Extract & Fill button). Nothing run on the main site.
- **Pending items:** Main site needs a deploy and migrate. The KMZ Pending count is large because KMZ Done is ticked on only 36 work orders. PO Date (Billing tab) is empty everywhere, so aging uses WO Received Date. Some WO Received Dates are wrong (e.g. 2066-09-24) and show 0 aging. Browser checks of the RKBG labels, the report and Extract & Fill are still to do. The browser tab / breadcrumb may still read "EVision Settings" (internal doctype name).

## 2026-12-02: RKBG logo instead of the "E" app icon; demo Area Manager / Fiber Team logins

- **Summary:**
  - `hooks.py`: `app_logo_url = "/assets/emp_tracking/images/rkbg_group_logo.png"`. Frappe 16 drew a letter icon ("E" from the app title "Emp Tracking") wherever the app has no logo (sidebar header, app switcher); it now shows the RKBG logo that was already in `public/images`.
  - newsite.local, data only (user's request: "for demo just one"): users `areamanager@demo.local` (role Area Manager, set as Area 1's "Area Manager (Login)") and `fiberteam@demo.local` (role Fiber Team). Fiber Team "Amrut Rathod" got Team Area "Area 1". The password was given to the user in chat and is not recorded here.
- **Reason:** User asked for separate logins for Area Manager and Fiber Team (demo first), and to replace the "E" symbol with RKBG.
- **Files or modules affected:** `emp_tracking/hooks.py`; newsite.local User, Area, Fiber Team records.
- **Testing:** On newsite.local, `frappe.get_hooks("app_logo_url", app_name="emp_tracking")` returns the RKBG path, and the image is served from `sites/assets/emp_tracking/images/`. The demo users were created and show the expected roles. Not checked in a browser. Not checked on the main site.
- **Pending items:** Main site needs a deploy for the logo. Fiber Team has no per-team login field yet, so the demo Fiber Team user is not tied to one team. The demo users have not yet been checked for what they can see after login.

## 2026-12-01: Site root "/" no longer "Not Found" after login; Prachi gets NOC Head

- **Summary:**
  - The role home page set by `make_home_pages()` (Employee, Team Lead, HR Manager, HR User, Finance Manager, Management) is now `desk/workforce-dashboard`, not `app/workforce-dashboard`.
  - On Frappe 16 the desk moved to `/desk`. The `/app` → `/desk` redirect is not used when Frappe looks up the home page, so a logged-in user opening the site root got "Not Found".
  - Fixed directly on both sites as well (Role records), so no deploy is needed for the fix itself.
  - Main site, data only (user's request): Prachi Y Harshe (RKBG-MID-00125, prachi.harshe@rkbggroup.com) got the **NOC Head** role, the only NOC role on the site.
  - Main site (user's request): Employee links (Rider, Splicer, etc.) show the employee's name, not only the ID. Property Setter "Employee-main-show_title_field_in_link" = 1, the same setting as Customize Form → "Show Title in Link Fields". newsite already had it. Checked: RKBG-MID-00086 → Gaurav Makarand Thorat, RKBG-MID-00047 → Dipak Madhukar Lad.
  - Main site, test splicer login (user's request: "login through emp id"):
    - System Settings "Allow Login using User Name" turned on.
    - User `rkbg-mid-00047@rkbgiptech.com` (placeholder email, no welcome email) created with username `RKBG-MID-00047` and the Employee role, and linked to Employee RKBG-MID-00047 (Dipak Madhukar Lad, Splicer).
    - Checked: `/api/method/login` with usr `RKBG-MID-00047` returned "Logged In", home page `desk/workforce-dashboard`.
    - The password was given to the user in chat and is not recorded here.
- **Reason:** User reported that the main site's `/login` worked but the `.com` root showed "Not Found".
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (HOME_PAGE); Role records on rkbg-iptech.mymagicerp.com and newsite.local; User prachi.harshe@rkbggroup.com on the main site.
- **Testing:**
  - Main site, logged in as Administrator via the API: `/` was 404 "Not Found" before the fix and returned 200 (desk) after it. `/desk/workforce-dashboard` returns 200.
  - newsite.local: Role home pages confirmed as `desk/workforce-dashboard` in the database.
  - Python compile check of setup.py passed.
  - Prachi's roles read back as Employee and NOC Head. Not yet tested by logging in as Prachi.
- **Pending items:** Deploy the setup.py change to the main site, or the next migrate there will write the old `app/...` value back and the root will show "Not Found" again.

## 2026-12-01: Location hours: field sites from the FTTH map, 2nd Rider / Splicer

- **Summary:** `noc_dashboard.add_location_hours` decides the Field / Home / Office / Other hours used by the Field Staff Location Hours report and the NOC Dashboard Employee sheet. "Field" now also covers:
  - complaints where the employee is **2nd Rider / 2nd Splicer**;
  - complaints **without coordinates** (most of them), located by their building's KMZ pin (KMZ Point `custom_site` = complaint Site). Before, time at those buildings counted as "Other".
- **Reason:** User's request to track each field employee's time at home / office / field / other. The EmployeeTracker app now sends a ping every 3 minutes while a field employee is punched in (see the app's CHANGELOG).
- **Files or modules affected:** `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.py`.
- **Testing:**
  - Python syntax check passed.
  - Ran "Field Staff Location Hours" on newsite.local (developer mode, code reloaded) for RKBG-MID-00011, 20–30 Nov: 0.34 h office on 23 Nov, the report runs without error.
  - No test yet with pings at a complaint building (no recent pings on the site).
- **Pending items:** Deploy and restart the bench on the main site.

## 2026-11-30: No "Helpdesk" on the site, Field Staff off the sidebar, menu rebuild no longer stops on archived Workspace Sidebars

- **Summary:**
  - **No "Helpdesk" word** (user's request):
    - The NOC tile and menu are now "NOC Operations" (was "NOC Helpdesk"). It is not plain "NOC" because `/desk/noc` is the NOC DocType's URL.
    - The old "NOC Helpdesk" and hidden "Helpdesk NOC" tiles / sidebars are deleted on migrate (OLD_SIDEBARS); "Helpdesk NOC" is no longer mirrored.
    - Removed the "Helpdesk NOC" fixtures (`fixtures/desktop_icon.json`, `fixtures/workspace_sidebar.json`, their hooks entries) and `workspace_sidebar/helpdesk_noc.json`, which re-created it on every migrate.
    - Tile picture renamed to `noc_operations.svg`; `workforce_dashboard.js` OH_SIDEBARS follows.
    - The Frappe Helpdesk app's own "Helpdesk" tile / workspace / portal are not changed (another app; its tile is already hidden).
  - "Field Staff" removed from the shared Master Data menu (NOC Helpdesk and OverHead Project), user's request. The doctype stays: Area / GIS Node managers link to it, and it opens from the search bar.
  - Newer Frappe 16 (newsite) keeps the old Workspace Sidebars as a read-only archive. Saving one raised "is an archive of the previous navigation", which stopped `make_navigation()` after the first tile, so the NOC Helpdesk menu was never rebuilt on migrate. New `set_old_sidebar_items()` skips only that archive error; any other error still fails and is logged.
  - Main-site data work (done through the API, not code; user's requests):
    - The 6 Maintenance Teams got newsite's member lists.
    - The SWSPL employees that are real staff were merged into their RKBG IPTECH records (rename / merge, links follow).
    - The SWSPL demo employees HR-EMP-00001..00012 and their own test records were deleted.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`, `workforce_dashboard.js`, `hooks.py`, `setup_noc_dashboard.py`, `public/icons/desktop_icons/{solid,subtle}/noc_operations.svg` (was `noc_helpdesk.svg`); removed `fixtures/desktop_icon.json`, `fixtures/workspace_sidebar.json`, `workspace_sidebar/helpdesk_noc.json`.
- **Testing (newsite.local):**
  - `make_navigation()` ran without error (with `in_migrate`, as on a deploy).
  - "NOC Operations" desk tile (visible) and Sidebar (26 items) exist; no Desktop Icon / Workspace Sidebar / Sidebar / Workspace named or titled "NOC Helpdesk" or "Helpdesk NOC" is left. Only the Helpdesk app's own "Helpdesk" remains (tile hidden).
  - `py_compile` of `hooks.py`, `setup.py`, `setup_noc_dashboard.py` and `node --check` of `workforce_dashboard.js` passed.
  - Not checked in a browser.
  - The NOC Helpdesk and OverHead Project `Sidebar` records have no Field Staff item; NOC Master Data = Areas, GIS Nodes, Sites, Network Links, EVisions Teams, Vendors.
  - Syntax check of `setup.py` passed.
- **Pending items:**
  - Not committed, not deployed: the main site keeps Field Staff in its menu until the next deploy and migrate.
  - The "FTTH Tracker (Custom)" sidebar on newsite still lists Field Staff; it is not built by this app.

## 2026-11-30: Areas stays in NOC Helpdesk, Field Staff from the Employee list, NOC flow test

- **Summary:**
  - **Areas opened under "Emp Tracking"** (main site, user's screenshot):
    - The Master Data item "Areas" was a URL link. Frappe 16.35 keeps the open sidebar only when that sidebar has a link to the opened doctype, so it fell back to the Area module's sidebar ("Emp Tracking").
    - Areas is now a DocType link with `route_options` "{}", so it still opens the list (not the tree), in every sidebar (`page/workforce_dashboard/setup.py`, rebuilt on migrate).
    - The other Master Data items were already DocType links.
  - **Field Staff from the Employee list** (user: "field staff take from employee list"):
    - New Employee link at the top of Field Staff (active employees). Picking one fills Name and Contact No, also on the server before naming (`field_staff.py`, new `field_staff.js`).
    - One Field Staff per Employee. Employee stays optional for people who are not employees.
    - Quick entry turned off, so "+ Add" opens the full form with the Employee field.
    - New patch `link_field_staff_employees`: links existing Field Staff whose Name matches exactly one Employee. On newsite that is 15 of 179; the rest are spelling variants or building names from an old import, and are left unchanged.
  - **NOC flow test** (user: "test the flow for NOC Head / NOC Executive"; there is no separate NOC Executive role: NOC executives use NOC Head, which owns 7 workflow steps).
- **Testing (newsite.local):**
  - Areas: all 6 sidebars have Areas as a DocType link with route_options; clicking it opens List/Area/List.
  - Whole complaint workflow with role-only users (rolled back): NOC Head registers → Start Verification → Assign to Area Manager → Area Manager: Assign Maintenance Team → Maintenance Agent: Accept → Start Work → Fiber Restored → NOC Head: Inform Operator → Confirm Restored → RFO → Close. Every step passed, and Link Status / SLA / MTTR / Unique Cut were set.
  - A NOC-Head-only user (rolled back):
    - all 9 NOC reports ran;
    - he could create / edit every master data doctype, EVision Settings and Complaint List Colours;
    - he could read KMZ / Attendance / Location Ping;
    - all 4 pages are allowed.
  - Field Staff:
    - New from an Employee: Name filled, Series STF-00180.
    - A second one for the same Employee is refused with a message.
    - Without an Employee it still works.
    - In the browser, picking an Employee on the new form filled Name.
  - `py_compile` / `node --check` passed.
- **Pending items:**
  - Not committed, not on the main site.
  - On the main site, Field Staff that match no Employee name need linking by hand (or tidying, since some are not people).

## 2026-11-30: Map settings on the map, List Settings for NOC Head, Pending Summary per week / month / year

- **Summary:**
  - **⚙ on each map (top right):** NOC Map, Team Map and KMZ Map (user: "give the map settings on the map too, top right").
    - The button opens the map's settings: per kind of point, the hover details (tick, label, ↑ ↓ order). On the NOC / KMZ map also the Index: corner, open / folded, and each row's tick, label and colour.
    - Saved to EVision Settings (`get_map_settings` / `save_map_settings`); the map redraws at once. The KMZ Map reloads only when the Index corner changes.
    - Shown to System Manager and users who may edit EVision Settings.
  - **List Settings for NOC Head** (user: "NOC Head should filter and add / remove / rearrange list fields"):
    - On the 8 NOC Helpdesk lists (Complaints, Areas, GIS Nodes, Sites, Network Links, Teams, Vendors, Field Staff) the list menu shows Frappe's own "List Settings" for NOC Head (`evision.add_list_settings`).
    - Its save goes through `overrides/list_view_settings.py` (hooks `override_whitelisted_methods`). For NOC Head and only those lists, it runs Frappe's save as Administrator, because Frappe also writes Property Setters. Everyone else is unchanged.
    - NOC Head gets read on List View Settings (patch `noc_head_permissions`, re-run).
    - Filters, Customize Quick Filters and saved filters are Frappe's own and already open to NOC Head.
  - **"You do not have permission to access Maintenance Team: TEAM 1"** (main site):
    - Patch `noc_head_permissions` (re-run) also gives **read** on the NOC master data (Maintenance Team / Vendor, Area, Site, Network Link, GIS Node, Field Staff) to Area Manager, Maintenance Agent and Management.
    - On newsite, Management had no access to Maintenance Team at all. On a site with its own Role Permission rules for a doctype, a role missing there loses access.
    - Tested: a Management-only user (rolled back) can read TEAM 1.
    - **Cause found on the main site** (read-only checks with the admin API key the user gave):
      - NOC Head already reads Maintenance Team there, and patch `noc_head_permissions` has run.
      - But the NOC Head user has User Permissions Employee = his own record and Company, applied to all doctypes.
      - TEAM 1's member (Maintenance Team Member.employee) is another employee, and that link did not ignore user permissions, so TEAM 1 was hidden from him. The same would hit complaints with a 2nd Rider / 2nd Splicer.
    - **Fix:** "Ignore User Permissions" on Maintenance Team Member.employee and Complaint Information.second_rider / second_splicer (Rider, Splicer and Team Leader already had it). Location Ping.employee is left as it is, so employees still see only their own pings. His HR restrictions are unchanged.
    - Tested on newsite: a NOC Head with an own-Employee User Permission (rolled back) can read every team and a complaint with a 2nd splicer.
    - Main site, with the user's go-ahead: 3 Property Setters (ignore_user_permissions = 1) added through the API.
      - The site's doctype meta now shows all five complaint / team Employee links ignoring user permissions.
      - Not tested as Rushikesh himself: the API cannot act as another user.
  - **NOC Pending Summary** (user: "filters month, year, day, week and all; better view"):
    - New "Range" filter: Today / Yesterday / This week / This month / Last month / Last 3 months / This year / All time / Custom dates. It fills From / To.
    - New "Show per" filter: Day / Week / Month / Year / All (one row).
    - Rows are added up per period by the workbook's rules (`noc_reports.group_by_period`: opening from the first day, pending from the last, received / closed / SLA summed). Labels read like "Week of 02 Nov 2026" or "November 2026". The chart follows the period. Team wise works per period too.
- **Files or modules affected:**
  - `public/js/evision.js` (`map_settings_button`, `map_settings`, `add_list_settings`)
  - `noc_dashboard.js`, `team_map.js`, `kmz_map.js`
  - `evision_settings.py`
  - `overrides/list_view_settings.py`
  - `hooks.py` (`override_whitelisted_methods`, EV_ASSET_VERSION 20261130b)
  - `patches/noc_head_permissions.py`, `patches.txt`
  - `noc_reports.py` (`period_label`, `group_by_period`, Year)
  - `report/noc_pending_summary/*`
- **Testing (newsite.local):**
  - NOC map ⚙: the dialog opens with 4 point types + 12 index rows. Moving Status to the top and saving put Status first in the hover box at once. The user's settings were saved before the test and restored after.
  - `save_map_settings` order / label / corner / start checked and rolled back.
  - A temporary NOC-Head-only user (deleted after) had "List Settings" in the Complaint list menu.
    - The dialog opened, and saving through the API worked for Complaint Information.
    - It was refused for Employee.
  - Pending Summary Aug–Oct 2025: Day / Week / Month / Year / All all give 1,796 received, 1,802 closed, 4 pending at the end. Month + Team wise: 21 rows.
  - In the browser, Range "Last 3 months" + Show per Month gave Sep / Oct / Nov 2026 rows.
- **Pending items:**
  - Not committed and not on the main site.
  - `hooks.py` also holds another session's uncommitted line (Complaint Information push notification); commit only my hunks.

## 2026-11-30: Phone notification to the assigned Rider / Splicer

- **Summary:**
  - New `emp_tracking/complaint_push.py`, hooked in `hooks.py` as Complaint Information `on_update`.
  - When a complaint reaches **Assigned to Maintenance Team**, the Rider, Splicer, 2nd Rider and 2nd Splicer get a push on the EmployeeTracker app. A person added later to an already assigned complaint is notified alone.
    - Text: operator and link type, the building / section, the INC number, their role and the Area Manager's remarks.
    - Tapping it opens the complaint in the app, which has a Route button (Google Maps directions).
  - Vendor complaints are skipped, because a vendor sends its own people.
  - Queued after the save commits, so the save never waits for the push or fails because of it.
  - Sent through Expo's push service to the token the app saves on the Employee (`custom_expo_push_token`).
  - A comment on the complaint records who was notified and who has no app registered.
  - Failed pushes go to the Error Log.
  - `send_test_push(employee)` (System Manager only) sends a test notification and returns Expo's answer.
  - `field_job_action()`: the 2nd Rider / 2nd Splicer may now Accept / Reject from the app too.
- **Reason:** User's request: when the NOC executive or Area Manager assigns a complaint to a Splicer and Rider, their phone gets a notification with the complaint's information and route.
- **Files or modules affected:** `emp_tracking/complaint_push.py` (new), `emp_tracking/hooks.py`, `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.py`.
- **Testing:**
  - Python syntax check (`py_compile`, Python 3.13 on Windows) of the three files passed.
  - **Not run:** no bench restart and nothing tested on a site (needs the Linux bench server), and no real push sent.
- **Pending items:**
  - Deploy: `bench restart` on each site's bench (no migrate needed, since there are no new fields), including the main evision site.
  - Android pushes from Expo need Firebase Cloud Messaging set up for the APK (`com.trackpulse.app`): `google-services.json` in the app, and the FCM V1 key uploaded to EAS. Until then Expo answers with an error, which is logged in Error Log. The app also announces new complaints itself while it is open.
  - Background jobs must be running (`bench worker` for the "short" queue) for the push to go out.

## 2026-11-30: NOC Summary table look, "not importable" fix, NOC Head permissions

- **Summary:**
  - **NOC Summary table redesign** (user: "this is not looking good"):
    - Header groups above the columns: Unique cuts / SLA / People.
    - Team colour dot (Maintenance Team > Team Colour; `summary_board` returns `team_colours`).
    - Day shown as "Fri 12 Sep 2025". Rank badge: #1 red, #2 orange.
    - Zeros as a faint "–", pending in red, new and total bold.
    - In / Out of SLA as one bar with "2 in · 8 out · 20%". In SLA and Out of SLA alone are still in Customize.
    - People as name chips ("Rohan T." with the count; full name on hover; first 3, then "+N"). "Not recorded" is dashed.
    - Month band with row / new / closed pills. Footer row with totals and the overall SLA bar.
    - CSV download uses plain values.
  - **"Cannot set import as DocType (KMZ Point) is not importable"** (main site, newer Frappe):
    - 11 FTTH doctypes gave roles the Import right without the doctype allowing import: KMZ Point / Route / Polygon, GIS Node, Field Staff, Fiber Team, FTTH Import, FTTH Link, FTTH Work Order, IBD Team, Node Site.
    - They now have Allow Import ticked, so saving their permissions (e.g. in Role Permissions Manager) works.
  - **NOC Head can work everything in NOC Helpdesk:** new patch `noc_head_permissions` (Custom DocPerm, nothing removed):
    - GIS Node and Field Staff: full rights (they were read only).
    - KMZ Point / Route / Polygon: read (the NOC map routes, buildings and enclosers, and the Team Map nodes, were empty for NOC Head).
    - Attendance and Location Ping: read (Team Availability, Team present, Field Staff Location Hours).
    - The rights already there (Complaints, Areas, Sites, Network Links, Teams, Vendors, settings, all NOC reports and pages) are confirmed.
  - **Main site: "colours not visible in complaints, nothing on hover"** (2026-11-30):
    - What was checked, without a login:
      - The main site serves the latest `evision.js` (with `map_hover`).
      - Its Frappe still has the colour variables, the indicator pill classes, list formatters and the Leaflet tooltip styles.
      - So the cause could not be confirmed from outside.
    - Made safe anyway:
      - `get_colours()` starts from DEFAULT_COLOURS with the table on top, so the list is coloured even with an empty or partial Complaint List Colours table. An empty cached result is no longer kept.
      - NOC Map, Team Map and KMZ Map define a fallback for `evision.map_hover` / `bind_hover`, so their hover boxes show (as before) even if `evision.js` is missing.
    - Tested on newsite:
      - With the colour table emptied (rolled back), all 48 default colours still come back.
      - The NOC map and Team Map hover boxes are unchanged.
- **Reason:** User's requests: the table look; the error message from the main site; "give enough permission to NOC Head so he can operate everything in NOC Helpdesk" (main site rkbg-iptech.mymagicerp.com).
- **Files or modules affected:**
  - `page/noc_summary/noc_summary.js`
  - `noc_reports.py` (`team_colours`)
  - 11 `ftth/doctype/*/*.json` (`allow_import`)
  - `patches/noc_head_permissions.py`, `patches.txt`
- **Testing (newsite.local):**
  - migrate ran the patch: all 14 doctype rules present.
  - All 11 FTTH doctypes pass DocType validation.
  - A temporary user with only NOC Head (rolled back) could:
    - create / edit complaints, GIS Nodes, Field Staff, Areas, Network Links and Sites;
    - edit Teams and both settings pages;
    - read KMZ routes (5 rows), Attendance and Location Ping, and load the NOC Summary (174 rows).
  - Headless Chromium screenshot of the new table.
  - `node --check` / `py_compile` passed.
- **Pending items:**
  - Not checked on rkbg-iptech.mymagicerp.com: no access from here. It applies on deploy (migrate).
  - Users on the main site must have the NOC Head role.

## 2026-11-30: NOC Summary is one interactive dashboard + summary

- **Summary:** The NOC Summary page (tabs showing each report's tiles) is rebuilt as one interactive board. The main summary follows the Major Outage Closure layout.
  - **Filters:**
    - Quick ranges: Today / Yesterday / This week / This month / Last month / Last 90 days, plus From / To.
    - Team, Team Area, Operator, Complaint type (both choices read from the Complaint form) and Calls (Day / Night).
    - **Count in:** Unique cuts or SRs.
    - **Show per:** Day / Week / Month / Whole range, with one row per team or all teams together.
    - **Busiest days only:** the Major Outage view, each team's N busiest days of the month, N from EVision Settings.
    - Own fibre faults only, Own teams only.
  - **Tiles:** New, Opening, Closed, Pending, In SLA %, Avg MTTR, Out of SLA, SRs received, Busiest day, Team present (last day), Top closer.
  - **Charts:** daily trend (new / closed / pending); per team, new vs closed (click a team to filter to it); SLA split.
  - **Summary table columns:** period, team, busiest rank, new, opening, total, closed, pending, In / Out SLA, SLA %, MTTR, **Closed by** (with counts; "Not recorded" when closed with no splicer), splicers on new SRs, working, members, **Team present** (members present in Attendance, splicers), who was present, present but no complaint.
    - It works the same in unique cuts and in SRs.
    - Click a header to sort. Click a row to see its cuts / SRs (received, closed, SLA, closed by, complaints), with "Open in list".
    - There is a Total row.
  - **Major Outage layout (user's screenshot of the report: "these rows should show"):**
    - The page opens with Busiest days only, per day, per team.
    - Columns in the report's order: Team, Rank, Busiest day, New, Opening, Total, Closed, Pending, In SLA, Out of SLA, Closed by, Splicers on new SRs, **2nd splicers**, Working, Team present.
    - Rows sit under a month row that can be folded, sorted by team then rank.
    - Cuts closed with no splicer show as "Not recorded (n)", so Closed by adds up to Closed (the report calls these "Other").
    - Checked against `major_outage()` for Sep 2025 on newsite: same days, figures, 2nd splicers and Working.
  - **Customize** (per user, saved on the server as a user default): which tiles, charts and columns show, and the filters the page opens with. "Reset to default" undoes it.
  - Menu: the separate NOC reports (with the same filters) and "Download summary (CSV)".
- **Reason:** User asked for one interactive dashboard plus summary instead of separate reports, with Major Outage Closure as the main summary, team available and who closed in both the cut and the unique cut summary, filters such as day-wise, and the user choosing what the dashboard and summary show.
- **Files or modules affected:**
  - `noc_reports.py`:
    - New `summary_board`, `get_board_view`, `save_board_view` and `team_presence` (taken out of `team_availability`, which now uses it).
    - `load()` takes operator / team_area / complaint_type / shift filters and returns a few more fields.
  - `page/noc_summary/noc_summary.js` (rebuilt) and `.py` (note).
- **Testing (newsite.local):**
  - `summary_board` on Sep 2025:
    - Day / team: 174 rows. Month: 6 rows, 616 new, 618 closed, 42.9 % in SLA, about 1 s.
    - SRs + busiest days by month: rank 1 rows.
    - Night + Airtel, all teams: 71 / 71.
  - Customize save / read / reset checked.
  - `team_availability` still returns rows (30 for 1-5 Sep 2025).
  - Headless Chromium: page loads with 9 tiles, 3 charts and the table. Clicking a row shows its 20 cuts. Busiest-days month view gives 12 rows. The Customize dialog opens.
  - `node --check` / `py_compile` passed.
- **Pending items:**
  - Team present is 0 on newsite: there is no Attendance for any Maintenance Team member there.
  - Not deployed on the main site.
  - The separate summary reports are still in the sidebar. They can be taken out if the board replaces them.

## 2026-11-30: Unique Cut dropdown, no confetti after saving, one status bar after saving

(Code written on 2026-11-28 and 2026-11-30; the in-file notes are dated 2026-11-28.)

- **Summary:**
  - **Unique Cut dropdown** on the complaint form. An operator (Airtel) can send several new complaints that are one fibre cut for EVision, so NOC now picks the cut they belong to:
    - The list shows every cut that still has an open complaint, plus closed cuts received in the last N days. N is the new setting **EVision Settings > Complaints & SLA > "Unique Cut dropdown: days back"** (default 3).
    - Each row shows the cut, how many complaints it has and how many are open, node, building, team area, operator(s) and the latest received time.
    - Cuts on the same node come first (marked "same node"), then the same team area, then open cuts, newest first. The list reloads when the Node ID changes.
    - Picking a cut shows "Added to cut X: N complaint(s) already in it".
    - Typing a new value or leaving it blank still works. Blank = the complaint is its own cut, as before.
    - **Search:** typing searches every existing cut, of any date, by cut, node, building, INC number or complaint ID (`get_unique_cuts(txt)`). The typed cut itself comes first. The old NOC sheet cuts are numbers (e.g. 24042873, 4 complaints).
    - **View of a cut:** a box under the field lists the cut's other complaints (INC, operator, status, building, received time), each opening its form. "Open in list" opens the Complaint list filtered by that cut (`get_cut_complaints`, `show_cut_complaints`).
  - **Confetti removed:** it came from a Client Script named "confetti" made in the desk on 2026-10-03, not from the app's code. The patch `disable_complaint_confetti` turns it off (kept, not deleted). The other Complaint Information client script ("Complaint Type") stays on.
  - **Two status bars after saving a new complaint:** Frappe's first refresh after the insert does not clear custom dashboard sections, so the stage tracker was drawn twice. `evision.stepper()` now removes its earlier copy before drawing.
  - **Map hover fix:** the NOC map complaint hover box showed MTTR as raw seconds; it now shows "5h 21m". Checked the user's own ticks: Building, Status, Open for, Closed on, SLA, MTTR. An open pin showed Building, Status and Open for. A test closed pin showed all of Status, Closed on, SLA and MTTR. On newsite no closed complaint has a map position, so no closed pins appear there.
- **Reason:** User's requests: "give a dropdown in Unique Cut", "remove the confetti after adding a complaint", "two status bars show at the top after saving".
- **Files or modules affected:**
  - `complaint_information.py`: `get_unique_cuts`, `CUT_CLOSED_STATES`.
  - `complaint_information.js`: `setup_unique_cut`.
  - `complaint_information.json`: Unique Cut description.
  - `evision_settings.json` / `.py`: `unique_cut_days`.
  - `public/js/evision.js`: `stepper`.
  - `hooks.py`: EV_ASSET_VERSION 20261128i.
  - New patch `disable_complaint_confetti`.
- **Testing (newsite.local):**
  - migrate ran the patch: "confetti" is disabled, "Complaint Type" is still enabled.
  - `get_unique_cuts(node="GGG")` returned 13 cuts, with GGG's first.
  - Headless Chromium:
    - Saving a copy of a complaint added no confetti canvas and showed 1 stage tracker. Before the fix it was a full-screen canvas and 2 trackers.
    - The Unique Cut dropdown opens on focus with the cut rows.
  - The 4 test complaints made by these save tests were deleted afterwards.
  - `node --check` passed.
- **Pending items:**
  - Not on the main site. The confetti patch disables the script there too, if it exists.
  - The Unique Cut reports count cuts as before. No change was needed.

## 2026-11-28: Map hover settings (what a map point shows when the mouse is on it)

- **Summary:**
  - New table **EVision Settings > Maps > Map hover**: one row per detail of each map point. For each row you can tick Show, change the label, and drag the row to change the order. The first ticked detail is the bold heading and the rest show as "Label: value". Empty values are skipped, and a point with nothing ticked shows no hover box.
  - **NOC Map:**
    - Complaint pin: 24 details (ID, building, status, open for, operator, LINKID, team, splicer, rider, received / closed, SLA, MTTR …).
    - Fibre route, Building pin and Encloser / JC pin.
  - **Team Map:** Team area, Network Link dot, GIS Node and Open complaint. The red "Area is TEAM N's" warning is always added.
  - **KMZ Map:** Pin, Route line (nothing ticked by default) and Shape. The node pins' fixed GIS label and the red / orange down / affected warning stay.
  - The defaults give the same hover boxes as before.
  - Shared helpers: `evision.map_hover()` and `evision.bind_hover()`.
- **Reason:** User asked: "make settings for what is visible when hovering on any point on the map".
- **Files or modules affected:**
  - New child doctype `EVision Map Hover Row`.
  - `evision_settings.json` / `.py`: `MAP_HOVER`, `map_hover()`, `sync_hover_rows()`. `get_map_index` also returns `hover`.
  - `page/noc_dashboard/noc_dashboard.js`.
  - `page/team_map/team_map.js` / `.py`.
  - `page/kmz_map/kmz_map.js`.
  - `public/js/evision.js`.
  - `hooks.py` (EV_ASSET_VERSION 20261128h).
  - New patch `evision_map_hover`.
- **Testing (newsite.local):**
  - migrate ran the patch: 63 hover rows were created.
  - `map_hover()` returns the defaults. With Building unticked and Status ticked it returned `[ID, Status]`; that save was rolled back.
  - `node --check` passed on the 4 JS files.
  - In headless Chromium the hover boxes were read from the map layers:
    - NOC map, complaint: default, a custom list and "nothing ticked".
    - NOC map: route, building and encloser.
    - Team Map: area, link, the other-area link warning and complaint.
    - KMZ Map: pins.
  - The settings Maps tab shows the table.
- **Pending items:** Not deployed on the main site. The table has 63 rows, so Frappe shows it in pages of 50.

## 2026-11-28: Everything held back committed: OverHead code, master data loaders, NOC data fixes, Series No

- **Summary:**
  - The main site said "No Network Link has Node ID GGG": it had no Network Links, because the FTTH Master Data loaders were held back. The user asked for all of the NOC and master data to go to the main site, and chose "push the loaders + data files".
  - **Committed now:**
    - FTTH Master Data (doctype + 9,730-row data file and import), Network Links from it (8,237, incl. GGG's 24), GIS Nodes / Sites / Link Register matched to it.
    - Team members from the sheet; complaint fixes (team area, link status, default team, SLA); default settings, formulas and map index; Site number fix; Series No on 8 masters.
    - The remaining OverHead code: KMZ Map / Upload / Polygons, Fiber Team, OverHead menu, GIS Node Area dropdown, and the GIS Node → FTTH Master Data connection.
  - **New patch `team_areas_after_master_data`**, right after the loaders. On the main site the team areas placement had already run before any links existed, so it runs the placement (`team_areas_v2`) again over the loaded data.
  - **Complaint form:** "No Network Link has Node ID …" is now an orange note shown once per node. It used to be two message boxes (from the paste and the node change).
  - `patches.txt` line endings normalised (it had mixed CRLF / LF).
  - KMZ Routes / Pins (the map data) are not part of this: upload the KMZ on the main site.
- **Testing (newsite.local):**
  - migrate ran `team_areas_after_master_data`: same placement as before (nodes 375, links 7,102, localities 78, complaints 15,355).
  - `node --check` / `py_compile` passed.
  - All other patches had run and been checked on newsite earlier (see the entries below).
- **Not tested:** A deploy on the main site. There, the loaders add only what is missing and keep the records the main site already has.

## 2026-11-28: Default complaint list colours for the main site

- **Summary** (user, with a screenshot of the main site's empty Complaint List Colours: "fill this on the main site"). The default colours came from the patch `complaint_list_colours`, which was held back because it also changes old complaints. Now:
  - `set_defaults` adds every default row that is **missing** (it used to work only when the table was empty). Rows already there keep their colour.
  - New patch `complaint_list_colour_defaults` runs it on deploy.
  - New **"Load default colours"** button on the Complaint List Colours page (`load_defaults`, needs write access) does the same at any time.
  - The defaults: Status (12 workflow states), Operator, Link Status, Link Type (FTTH blue, Backbone violet …), Area 1-6, EVisions SLA (In green, Out red); 48 rows.
- **Files or modules affected:**
  - `doctype/complaint_list_colours/` (py, new js)
  - new `patches/complaint_list_colour_defaults.py`, `patches.txt`
- **Testing (newsite.local):**
  - `py_compile` / `node --check` passed.
  - With 2 Status rows removed (rolled back), `set_defaults` added 2 (46 → 48), and a second run added 0.
- **Not tested:** The button in the browser; the main site.

## 2026-11-28: Empty complaint list on the main site: list made fail-safe; one Area Manager on Area

- **Summary:**
  - **Complaint list** (the user's screenshot of evision.mymagicerp.com: "20 of 1,000+" and no rows):
    - The main site runs a newer Frappe (`/desk/` URLs), and the new list script (`complaint_information_list.js`, commit 93b4423) is the likely cause. Without the main site's browser console the exact error is not known.
    - The script is now fail-safe: every coloured column falls back to the plain value if drawing it fails (`clc_safe`); pills are drawn without `frappe.ui.badge` when that is missing; the status colour and colours loading can no longer stop the list. Errors are written to the console.
  - **Area form** (user: "why two area managers"): the old "Area Manager" (User login, empty) is hidden; "Area Manager (Field Staff)" is now just **Area Manager**. A login is still found by the manager's name (`area_managers`).
- **Files or modules affected:** `doctype/complaint_information/complaint_information_list.js`, `doctype/area/area.json`.
- **Testing (newsite.local):**
  - `node --check`; migrate.
  - The Area 1 form shows Series No, Area Code, Status, Area Manager, Area Manager No, Boundary.
  - The complaint list draws its rows (22) even with `frappe.ui.badge` removed.
- **Not tested:** The main site (no access); the real cause there is not confirmed.
- **Pending items:**
  - Needs commit, push and deploy to reach the main site.
  - The browser console error from the main site would confirm the cause.

## 2026-11-28: Series No on every master (NOD-00001, ARE-00001 …)

- **Summary** (user: masters should be numbered in a series instead of Frappe's own IDs; chose "series as a second ID"):
  - A read-only, unique **Series No** field is filled automatically and shown in the list and filters. It is also searchable, so every Link dropdown finds a master by its number and shows it in the description.

    | Master | Series |
    |---|---|
    | GIS Node | NOD-00001 |
    | Area | ARE-00001 |
    | Site | SIT-00001 |
    | Network Link | LNK-00001 |
    | Maintenance Team | TEM-00001 |
    | Maintenance Vendor | VEN-00001 |
    | Field Staff | STF-00001 |
    | Fiber Team | FBT-00001 |

  - **IDs and links are unchanged** (GGG, Area 6, LINKID …), because the Airtel messages, KMZ folders and text node fields use them.
  - New records get the next number on insert (`master_series.set_series_no`, doc event `before_insert`). Each series has its own counter (tabSeries "NOD-" …).
  - Patch `master_series_numbers` numbers existing records oldest first and sets the counters.
- **Files or modules affected:**
  - new `master_series.py`; `hooks.py` (doc_events)
  - the 8 doctype JSONs (field + search fields)
  - new `patches/master_series_numbers.py`, `patches.txt`
- **Testing (newsite.local):**
  - Migrate numbered GIS Node 610, Area 181, Site 9,681, Network Link 8,237, Maintenance Team 7, Vendor 63, Field Staff 179, Fiber Team 2. Examples: GGG = NOD-00444, Area 1 = ARE-00176, Baner = ARE-00123, TEAM 6 = TEM-00006.
  - In a rolled-back test, a new GIS Node got NOD-00611 and a new Area got ARE-00182.
  - Link search: "NOD-00444" → GGG (Gultekadi, NOD-00444, Amar Belapurkar), "ARE-00176" → Area 1, "TEM-00006" → TEAM 6, "LNK-00001" → BLK-PUN-00001.
- **Not tested:** The browser forms and lists. The Frappe Cloud site.
- **Pending items:** Not committed or deployed.

## 2026-11-28: Commit of the team areas data (after the NOC commit 93b4423)

- **Summary** (user: "commit the team areas data too"). The patches committed:
  - `evision_team_areas` (+ `evision_team_areas.json`, the updated boundaries and managers)
  - `complaint_team_area_manager`, `locality_team_areas`
  - `maintenance_team_colours` (TEAM N colour = Area N colour)
  - `team_areas_v2`
  - On a fresh site they create Area 1-6 with boundaries and managers, put nodes, links, localities and complaints into them, and build the Areas tree.
- **Changes for this commit:**
  - `evision_team_areas` draws the KMZ Polygon shapes only when the KMZ Polygon doctype is in the app (held back with the OverHead KMZ code).
  - `team_areas_v2` falls back to the Area "Pune" only when that Area exists.
- **Not in this commit:** the FTTH Master Data import and what it makes, the team members from the sheet, complaint backfills, colour / settings defaults, the Site number fix, and the OverHead code.
- **Testing:**
  - The staged snapshot compiles, and every patch in `patches.txt` exists.
  - On newsite the two patches were run again with KMZ Polygon treated as missing: nodes / links / localities / complaints placed stayed 375 / 7,102 / 78 / 15,355.
- **Not tested:** A fresh site (the main site's first run).

## 2026-11-28: Commit of the NOC complaint work only (OverHead Project and data loaders held back)

- **Summary** (user: "commit and push only NOC complaint, not OverHead project, and not data"; chose "NOC + what it needs" and left all data loaders out):
  - **In the commit:**
    - Complaint Information (form, list colours, team area / manager / default team, message reader, workflow condition), Complaint List Colours.
    - NOC Dashboard (map, enclosers, show / hide routes), NOC reports with their dashboards, NOC Summary page, Field Staff Location Hours.
    - EVision Settings (rules, formulas, map index).
    - Team Map page; Area (team areas, tree, list / Team view) with the Area tree patch.
    - Maintenance Team (Area Manager, colour, areas table, team map button), Network Link rules.
    - GIS Node Team Area field and rules (and its Area dropdown).
    - Shared `evision.js`, the NOC sidebar (incl. Master Data) and Field Staff read for NOC roles.
  - **Held back (still only on newsite, not committed):**
    - OverHead: FTTH Master Data, KMZ Map / Upload / Polygons, Fiber Team, the OverHead sidebar changes, GIS Node → FTTH Master Data connection.
    - Data loaders: FTTH Master Data import and the Network Links / Sites / nodes made from it, team areas placement (v1, v2), team members from the sheet, complaint backfills, colour / settings defaults, the Site number fix.
  - **Code change for the split:** `point_in_ring` moved from KMZ Polygon to Area, so Area / Network Link / complaints do not import the held-back KMZ code. KMZ Polygon and the team areas patch import it from Area.
- **What the main site has after deploying only this:**
  - No Area 1-6 or boundaries (they come with the held-back team areas data), so complaints get no team area / Area Manager until that data is loaded.
  - The complaint list colours page starts empty (grey badges).
  - EVision Settings use the built-in defaults until saved.
  - All new fields exist, so saving complaints works.
- **Pending items:** The held-back OverHead code and data loaders.

## 2026-11-28: "Master Data" section shared by the OverHead Project and NOC Helpdesk sidebars

- **Summary:** The user asked that the data common to OverHead and NOC be named "Master Data" and also shown in NOC's sidebar.
  - One **Master Data** section, the same in both sidebars: Areas (list; "Team view" for the tree), GIS Nodes, Sites, Network Links (LINKIDs, used by complaints), EVisions Teams, Vendors, Field Staff.
  - **OverHead:**
    - "Network" keeps Link Register, KMZ Map, Upload KMZ and Team Map. GIS Nodes and Sites moved to Master Data.
    - "Teams & Vendors" became Master Data plus a "Teams" section with Fiber Teams.
  - **NOC:** "Maintenance Teams" (Performance & Teams) and "Areas" (Settings) moved into Master Data. Team Map stays in Performance & Teams.
  - NOC roles (NOC Head, Maintenance Agent) were given read / select on Field Staff (`OH_LINK_PERMS`). They already had it on Area, GIS Node, Site, Network Link, Maintenance Team and Maintenance Vendor.
- **Files or modules affected:** `page/workforce_dashboard/setup.py`.
- **Testing (newsite.local, migrate):**
  - The NOC sidebar reads: Complaints … NOC Reports … Performance & Teams … **Master Data (Areas, GIS Nodes, Sites, Network Links, EVisions Teams, Vendors, Field Staff)** … Settings.
  - The OverHead sidebar reads: FTTH … Fiber Store … Network … **Master Data (same 7)** … Teams (Fiber Teams).
  - Custom DocPerm rows exist for NOC Head / Maintenance Agent on Field Staff, GIS Node and Network Link.
- **Not tested:** Logging in as a NOC-only user and opening each Master Data list. The Frappe Cloud site.
- **Pending items:** Not committed or deployed.

## 2026-11-28: Updated team areas map applied (Evision team (1).kmz)

- **Summary:**
  - The user sent an updated team map ("Evision team (1).kmz", Google Drive), still Team 1-6 = Area 1-6.
  - Areas 1, 2, 3 and 5 got smaller: 116 → 46, 46 → 31, 199 → 144 and 125 → 68 km². Areas 4 and 6 are unchanged.
  - `evision_team_areas.json` holds the new boundaries, so a fresh site such as the main site uses them directly.
  - New patch `team_areas_v2` clears what the old boundaries decided and places everything again with the same rules:
    - node team area and Area Manager
    - link area (links now outside every boundary go back to their locality, or "Pune", since Area is required)
    - localities' team area
    - complaints' team area and Area Manager
    - the Areas tree
  - Teams' members, colours and the links' assigned teams are not touched.
- **Files or modules affected:** `patches/evision_team_areas.json` (boundaries), new `patches/team_areas_v2.py`, `patches.txt`.
- **Testing (newsite.local, migrate):**

  | | Before | After |
  |---|---|---|
  | GIS Nodes placed | 446 (A1 76, A2 51, A3 159, A4 34, A5 85, A6 41) | 375 (A1 59, A2 50, A3 135, A4 34, A5 53, A6 44) |
  | Network Links in a team area | 7,612 | 7,102 (A1 750, A2 1,436, A3 2,541, A4 393, A5 1,087, A6 895) |
  | Localities with a team area | 80 | 78 |
  | Complaints with a team area | 15,568 | 15,355 |
  | Links assigned to a team of another area (Team Map) | 262 | 256 |

  - Spot checks: GGG Area 6 / Amar Belapurkar; D1J and G3Q Area 2 / Rahul Dilliwala; H6Q Area 4 / Sachin Khude. Open complaints keep their area team and manager.
  - Team Map draws the new boundaries.
- **Not tested:** The Frappe Cloud site.
- **Pending items:**
  - 235 GIS Nodes (was 164) and 97 localities are now in no team area: the new boundaries leave them outside, or they have no position.
  - Two test complaints (hbqbj795og, CMP-2609-00005) have no team area.
  - Not committed or deployed.

## 2026-11-28: "Areas" menu opens the list again

- **Summary:**
  - The user said "clicking Areas opens the tree view". Both "Areas" menu items (OverHead Project → Teams & Vendors, NOC Helpdesk → Settings) open the **list** (`/app/area/view/list`), with + Add Area and filters. A tree doctype otherwise opens in tree view by default.
  - New `area_list.js` adds a **"Team view"** button that opens the tree (Area 1-6 with their localities).
- **Files or modules affected:** `page/workforce_dashboard/setup.py`, new `doctype/area/area_list.js`.
- **Testing (newsite.local):** migrate; `/app/area/view/list` shows 20 of 181 areas with the buttons "Team view", "List View", "Actions", "Add Area". The menu items point to the list address in `setup.py`; the menu click itself was not clicked in the headless test (the script did not reach the sidebar item).
- **Pending items:** Not committed or deployed.

## 2026-11-28: GIS Node Area dropdown, and "Create new area?" for a name not in the list

- **Summary:**
  - **Area dropdown** on GIS Node (user: "in GIS node no dropdown for area"). The field stays free text, because 242 of 610 nodes have area spellings not in the Area list ("Kondhawa", "Tathwade", "Not set" …) and a strict link would stop them saving.
    - A dropdown of every locality, A-Z, each with its team area ("Hadapsar · Area 1"), opens on click and narrows while typing.
  - **Picking or typing an Area on a GIS Node:**
    - A locality in a team area fills the Team Area; its Area Manager follows on save.
    - Another capitalisation ("hadapsar") becomes the Area's own spelling.
    - A name not in the list asks **"Create new area?"** (user: "if adding new, always ask should I create new"). The dialog has the name, the Team Area (Area 1-6) and a code "NOC-<NAME>" filled in; Yes creates the locality Area and uses it, No keeps the typed text.
  - The Team Area picker shows Area 1-6 only.
- **Files or modules affected:** `public/js/gis_node.js`.
- **Testing (browser, newsite.local, GIS Node GGG, not saved):**
  - On click the dropdown listed 50; "hadap" narrowed it to "Hadapsar · Area 1".
  - "hadapsar" became "Hadapsar".
  - "Demo Nagar XYZ" opened the dialog with Area 6 and code NOC-DEMO-NAGAR-XYZ and the Yes / No buttons. Yes was not clicked, and no Area was created (checked).
- **Not tested:** The "Yes, create" button (creating the Area). The Frappe Cloud site.
- **Pending items:** The 242 node area spellings outside the Area list could be cleaned up (mapped to the right Area) so the field can later become a strict dropdown. Not committed or deployed.

## 2026-11-28: NOC Summary page (all report dashboards in tabs); new node → link → complaint flow fixed end to end

- **Summary:**
  - **NOC Summary page** (`/app/noc-summary`, first item in NOC Reports; user: "put all these dashboards in one, with tabs"):
    - One tab per report: Pending, Cut Team, Unique Cut, Cut Master, Major Outage, SLA / TAT, Performance, Team Availability, Field Staff Hours.
    - Shared filters: From, To, Team, own fibre faults only, own teams only.
    - Each tab runs its report through `frappe.desk.query_report.run` (same numbers as the report) and shows the tiles and chart. "Open full report" opens the report with the same filters for its table.
    - Tabs load when opened; the last tab is remembered.
  - **Adding records from the start** (user: "if someone has to add a new node, link or anything from start, how to do it"). Checked by creating a node → site → link → complaint and rolling it back; fixed on the way:
    - **New Sites failed** ("Duplicate entry SITE-34944"). `format:SITE-{#####}` keeps its number in Frappe's shared series row "" (also Complaint, KMZ Upload, FTTH Work Order …), but `match_network_to_master` (2026-11-27) only moved "SITE-" after inserting SITE-30894 … 40574.
      - Patch `fix_site_series` moves "" to the highest SITE number (40574), and `match_network_to_master` now moves both.
      - New complaint, KMZ Upload … numbers jump forward to 40575+.
    - **GIS Node:**
      - The Team Area picker shows only Area 1-6.
      - Without a Team Area, it is taken from the area most of its Network Links are in.
      - The Area Manager (and phone) always follows the Team Area.
    - **Network Link:**
      - With no position, Area = its node's Team Area.
      - With no team and no vendor, it gets the area's EVisions team (TEAM N, responsibility EVisions).
    - **New complaint:** Link Status "NEED TO ASSIGN" from the start. The workflow sets "New" only after validate, so the empty check now counts a blank state as New.
- **Files or modules affected:**
  - new `page/noc_summary/`; `page/workforce_dashboard/setup.py`
  - `ftth/doctype/gis_node/gis_node.py`, `public/js/gis_node.js`
  - `doctype/network_link/network_link.py`, `doctype/complaint_information/complaint_information.py`
  - `ftth/patches/match_network_to_master.py`, new `patches/fix_site_series.py`, `patches.txt`
- **Testing (newsite.local):**
  - Browser: all 9 NOC Summary tabs load: tiles 4/4/4/6/6/6/6/5/5, a chart on 8 (Field Staff Hours has none: only one team has location data).
  - Flow (rolled back, nothing kept): GIS Node ZZ9 (Hadapsar, Team Area 2) → Area Manager Rahul Dilliwala; Site SITE-40575; Network Link DEMO-LINK-1 without position → Area 2, TEAM 2, EVisions; Complaint CMP-2611-40576 → New, NEED TO ASSIGN, Area 2, Rahul Dilliwala, TEAM 2, building Demo Heights.
  - Before the series fix the Site step failed. Before the link-status fix the complaint had none.
- **Not tested:** The same steps through the browser forms (done in code with the same validations). The Frappe Cloud site.
- **Pending items:**
  - Rahul Dilliwala (Area 2) has no phone in Field Staff, so the node's Area Manager No stays empty.
  - Not committed or deployed.

## 2026-11-28: No Team Leader, only the Area Manager

- **Summary** (user: "no TL, only area manager", with the list Area 1 Akash Pardeshi, Area 2 Rahul Dilliwala, Area 3 Sanket Kandhare, Area 4 Sachin Khude, Area 5 Vilas Gaikwad, Area 6 Amar Belapurkar; these were already the Area Managers on Area 1-6):
  - **Maintenance Team:**
    - Team Leader and its name are hidden.
    - "Manager Name" is now **Area Manager**, read only, and always the team Area's Area Manager (fetch + `validate`).
    - The stored leader Employees are not deleted: they are the area managers' Employee records, and `app_attendance` gives a team's leader the field (12 h) shift, so new Employees' default shift does not change.
  - **Complaint form:** "Team Leader" hidden.
  - **Team Map cards:** Area Manager only.
  - Found and noted: the old leaders came from the client's OH Project sheet ("Team / Vendor Name", loaded 2026-10-09). The NOC Master Data complaints show the real per-team names match the area manager list (TEAM N = Area N's manager).
- **Files or modules affected:**
  - `doctype/maintenance_team/` (json, py)
  - `doctype/complaint_information/complaint_information.json`
  - `page/team_map/team_map.js`
- **Testing (newsite.local):** migrate; TEAM 3 form shows Team Type, Area, Area Manager (Sanket Khandare, read only), Status, Team Colour, Members, with no leader field.
- **Pending items:** Not committed or deployed.

## 2026-11-28: Team Map page (team assignment view)

- **Summary:** New Desk page **Team Map** (`/app/team-map`; user: "make new map for team assignment view"). It is on the menu under NOC Helpdesk → Performance & Teams and OverHead Project → Teams & Vendors.
  - **Map:**
    - Each team area's boundary filled in its Team Colour.
    - Network Links as dots in their assigned team's colour. A link assigned to a team of **another area** gets a red ring.
    - GIS Nodes (their own KMZ pin) in their area team's colour.
    - Open complaints as "!" pins in their team's colour.
    - Vendor / no-team items are grey. Clicking a link, node or complaint opens it.
  - **Controls:** Links: All / Other area only / Hide; GIS Nodes and Open complaints on / off; a count line ("8182 links shown · 262 assigned to a team of another area"); a legend.
  - **Team cards** (TEAM 1-6):
    - Area, manager and phone, leader, splicers, riders, areas, links, links of another area (red), open complaints.
    - Click a card to zoom to that team and fade the others; "All teams" shows all again; "Open team" opens the form.
  - **Data:** `team_map.get_team_map`, one call.
  - **Team form button:** "View team on map" on the Maintenance Team form now opens this separate Team Map, zoomed to that team with its card highlighted and scrolled into view (route option `team`). It used to open the KMZ Map (user: "separate map for it"). Browser check: TEAM 6 → Team Map on Area 6, 836 links, other cards faded.
- **Files or modules affected:**
  - new `page/team_map/` (json, py, js)
  - `page/workforce_dashboard/setup.py` (menus)
- **Testing (newsite.local):**
  - `node --check` / `py_compile` passed.
  - After migrate, the page shows 6 team cards and boundaries; 8,182 links, 262 of them assigned to a team of another area. The menu has "Team Map".
  - Seen on the cards: TEAM 1 has 154 links of other areas, TEAM 2 has 29, TEAM 3 has 16.
- **Not tested:** Clicking a card and the "Other area only" switch in the browser (drawn from the same data; the code path was read only). The Frappe Cloud site.
- **Pending items:** The 262 links on a team of another area are data for the user to correct (link team or area boundary). Not committed or deployed.

## 2026-11-28: Maintenance Team: one leader field, team colour, "View team on map"; NOC flow check and fixes

- **Summary:**
  - **One leader field** (user: "why two, give one option only"):
    - "Team Leader / Supervisor" (Employee) is the only one shown.
    - The name is hidden and always follows the Employee, because complaints copy it.
    - Every team that had a name also had the Employee, so nothing was lost.
  - **Team Colour** (new field):
    - TEAM 1-6 got their area's boundary colour (patch `maintenance_team_colours`).
    - The colour is used for the team's area boundary on the KMZ Map.
  - **"View team on map"** button on the team form:
    - Opens the KMZ Map filtered to the team's area, with that area's boundary in the team colour.
    - New `set_area` / route option `area`.
    - Found while testing and fixed: on the first open the Area value was lost, because `on_page_show` set it before the filter choices loaded. It now waits for the page's load step.
  - **NOC flow check** (user: "make sure the whole NOC flow is valid and connected"). A read-only check over all 28,665 complaints, links, nodes and teams:
    - Consistent (0 problems): complaint node is a GIS Node; LINKID on the complaint's node; Site on the complaint's node; complaint team area = node's team area; complaint Area Manager = team area's manager; node Area Manager = team area's manager.
    - Fixed in code (and applied by patch `noc_flow_fixes`):
      - A complaint with **no team and no vendor** gets the EVisions team of its team area (`set_default_team`; on the form as soon as the node is known). The 6 open ones without a team were fixed; the 2 test complaints with no node / area stay empty.
      - An **empty Link Status** takes its workflow step's one, not only when the step changes. 4 open complaints were fixed.
- **Files or modules affected:**
  - `doctype/maintenance_team/` (json, py, js)
  - `doctype/complaint_information/` (py, js)
  - `doctype/area/area.py`
  - `page/kmz_map/` (py, js)
  - patches `maintenance_team_colours`, `noc_flow_fixes`; `patches.txt`
- **Testing (newsite.local):**
  - `node --check` / `py_compile` passed; the migrate ran both patches.
  - Teams: colours `#2563eb … #7c3aed`; leader names follow the Employee (Pune Fiber Team → Sunil Kale).
  - After the patch, every open complaint has a Link Status and a team or vendor, except CMP-2610-00748 / 00749, which have no node or area.
  - Browser: TEAM 6 → "View team on map" → KMZ Map with Area 6, 37 GIS nodes, 867 routes, 2,264 pins and 1 boundary shape.
- **Not tested:** The default-team step on a brand new complaint in the browser (checked through the patch and code path). The Frappe Cloud site.
- **Pending items (data, for the user to decide; nothing changed):**
  - 587 complaints were done by an EVisions team of another area (history), and 262 Network Links name an EVisions team of another area. Either the link's team or the area boundary is off.
  - 1,013 Network Links have no team and no vendor.
  - 24 old complaints name a vendor and also a rider / splicer. 1 open complaint has a splicer / rider who is not in its team.
  - 69 closed complaints have no Team SR closed time, and 14 have a closed time before the received time (sheet typing errors, e.g. CMP-2610-10350 closed "1900-01-07"); their SLA cannot be worked out.
  - TEAM 6 has no Team Leader.
  - Each team's leader is another area's manager (e.g. TEAM 1 leader Rahul Dilliwala, manager of Area 2); this may be intended.
  - Not committed or deployed.

## 2026-11-28: Summary report dashboards fixed; Areas as a tree (team areas with their localities)

- **Summary:**
  - **NOC report dashboards** (user: "fix summary ka dashboard"):
    - The tiles are one row of equal cards that fill the width, with label and value. Frappe's fixed tile height had squeezed the labels; there are no more single orphan tiles on a second row.
    - The chart sits in a matching card.
    - Frappe's table footers ("For comparison, use >5…", "Set Level / Expand All") are hidden while the table is.
    - Scoped to NOC report pages (`.ev-noc-report`, removed when another report opens). `EV_ASSET_VERSION` bumped.
  - **SLA / TAT chart:** whole numbers on the axis (was "600.00"), and narrow bars when there are only a few months. A first try with `spaceRatio` 1.6 made the bars vanish (Frappe Charts needs a value below 1) and was fixed to 0.8.
  - **Areas as a tree** (user: "only show Team 1 … Team 6 and under teams the area names"):
    - Area is a tree DocType (NestedSet, `parent_area`). Team areas are the groups; each locality sits under its Team Area, kept in step on save.
    - The tree view (Settings → Areas) shows only Area 1-6 with manager and count. Opening one lists its localities A-Z.
    - "Localities without a team area (95)" opens the list of the rest. "List view" button.
    - Patch `area_tree` builds the tree; `get_tree_children`, `area_tree.js`.
  - **Maintenance Team form → "Areas" section** (user: "here show areas too"):
    - The team's Area with its manager and phone, and its localities as chips that open the Area.
    - "Open Areas tree" button.
    - `maintenance_team.json` / `.js`. Browser check: TEAM 1 shows Area 1 · 16 areas · Akash Pardeshi, with Akurdi … Undri.
  - **Fiber Team: Team Area** (user: "put this in fiber team"; chose "give each fiber team an Area"):
    - New field "Team Area". Only Area 1-6 can be picked, and the server refuses a locality.
    - "Areas" section with the area, manager, phone and localities.
    - The drawing is now shared with the Maintenance Team form (`evision.render_team_areas` in `public/js/evision.js`, asset version bumped).
    - Files: `ftth/doctype/fiber_team/` (json, py, new js).
    - Browser check: Amrut Rathod with Area 3 showed Sanket Khandare (7517652584) and 23 localities. The test value was taken off again, so both fiber teams have no Team Area yet. TEAM 1 still shows its 16 areas after the move to the shared helper.
    - **Area list as a table** (user: "put the area list in this format", the Members table): No., Area (link), Area Code, Status pill and an open icon, styled like a Frappe child table. It replaces the chips, on both the Maintenance Team and Fiber Team forms. Browser check: TEAM 6 shows its 12 areas (Bibvewadi 411037, Chikhali, Dhankawadi …).
    - **"Add row" under the area table** (user: "give option to add row, only from areas not assigned anywhere"):
      - Opens a picker (multi-select, searchable) that lists only localities in no team area.
      - The chosen ones are put under the team's area (`area.add_to_team_area`). Each Area is saved, so the tree follows.
      - Complaints in those localities with no team area get this team area and its manager.
      - A locality already in a team, or a team area itself, is never moved from here.
      - Browser test on TEAM 6: 50 options, none already assigned. Adding "9 DRD" made the table 13 rows, and its tree parent was Area 6. Undone afterwards (it has no complaints).
    - **Menu:** "Fiber Teams" is back in OverHead Project → Teams & Vendors. It was taken off on 2026-10-29, and the user could not find it. "Areas" there now opens the Areas tree. Browser check after migrate: the menu lists Areas, EVisions Teams, Fiber Teams, Vendors, and the Fiber Team list shows the Team Area column.
- **Files or modules affected:**
  - `public/js/evision.js`, `hooks.py`
  - `report/noc_sla_tat_summary/noc_sla_tat_summary.py`
  - `doctype/area/` (json, py, new `area_tree.js`)
  - `page/workforce_dashboard/setup.py` (Settings → Areas opens the tree)
  - `patches/area_tree.py`, `patches.txt`
- **Testing (newsite.local):**
  - `py_compile` / `node --check` passed; the migrate built the tree: 6 team areas holding 16 / 10 / 23 / 9 / 10 / 12 localities, and 95 without a team area.
  - Browser: SLA / TAT and Team Availability dashboards with six even cards and the carded chart; the SLA chart shows its bar. The Areas tree shows Area 1-6, and Area 3 opened lists Balewadi, Baner, Bavdhan …
- **Not tested:** Saving an Area from the form after the change (tree update on save), and creating new Areas through the NOC complaint import. The Frappe Cloud site.
- **Pending items:**
  - The team areas stay named "Area 1-6" (user's decision 2026-11-28: "don't rename, use that only").
  - Not committed or deployed.

## 2026-11-28: Map Index settings; Maps limits explained

- **Summary:**
  - **Map Index settings** (user: "add option to set index on map"; chose position, what it shows, folded / open, labels / colours). EVision Settings → Maps, for the KMZ Map and the NOC complaint map:
    - Index corner (any of four) or Hidden.
    - Starts open or folded.
    - A row per Index line (21 rows, new child DocType **EVision Map Index Row**): Show tick, label, colour, with the default shown beside it.
    - A colour changed there is also drawn on the map: complaint dots, routes, building squares, encloser diamonds; no-node routes, down and affected on the KMZ Map. A colour left at its default keeps the map's own (KMZ Map Settings, or the NOC theme colours that differ in dark mode).
    - `get_map_index`; patch `evision_map_index`.
  - **Maps limits** now say what they are (user asked "what are these"): the most lines / pins / shapes / complaints / routes drawn at once, and why (the browser slows down).
- **Files or modules affected:**
  - `doctype/evision_settings/` (json, py), new `doctype/evision_map_index_row/`
  - `page/kmz_map/kmz_map.js`, `page/noc_dashboard/noc_dashboard.js`
  - `patches/evision_map_index.py`, `patches.txt`
- **Testing (newsite.local):** `node --check` / `py_compile` passed, and the migrate created 21 rows. Browser test with:
  - KMZ Map Top left, Folded, Shapes hidden: the Index was top-left, folded, with no Shapes row.
  - NOC map Top right, encloser `#ff0000`, "Closed late" renamed to "Late": the key was top-right, with a red diamond and "Late".
  - Settings restored to the defaults afterwards.
- **Not tested:** Changing these from the browser form (set from code). Hidden position and all-rows-unticked (code path only). The Frappe Cloud site.
- **Pending items:** Not committed or deployed.

## 2026-11-28: NOC reports open on their dashboard; editable formulas in EVision Settings

- **Summary:**
  - **Dashboard first** (user: "first show dashboard, then a button on top to see the summary"):
    - Every NOC report (and Field Staff Location Hours) opens with only its tiles and chart.
    - The table is hidden until **See summary** is clicked; **Hide summary** hides it again. The choice is remembered per report while the tab is open.
    - Other (non-NOC) reports are not affected.
    - `public/js/evision.js` (`noc_apply_table`: a class with `display:none !important`, because Frappe calls `$report.show()` after `after_datatable_render`); `EV_ASSET_VERSION` bumped.
  - **Editable formulas** (user: "give option to change formula and also suggest field names").
    - EVision Settings → Formulas has a table with one row per number. Each row shows the formula, "Fields you can use" and the default:
      - SLA In when (`restore_hours <= sla_hours`)
      - In SLA % (`in_sla / (in_sla + out_sla) * 100`)
      - Pending now (`max(0, opening + received - closed)`)
      - Office Present from / Absent under hours
      - In field %
    - On save each formula is checked. Only the listed field names, numbers, + − × ÷, comparisons, and / or, and `max() min() round() abs()` are allowed, and it is run on sample values.
    - Rows are fixed: Add row is hidden, and unknown rows are dropped on save.
    - Formulas run with Frappe's restricted compiler. A broken one falls back to the default (Error Log).
    - Used by the complaint SLA, all NOC reports and the dashboard (In SLA %, Pending), the office Shift Type thresholds, and Field Staff Location Hours.
    - The explanation text shows the formulas as written. New child DocType **EVision Formula**; patch `evision_formulas`.
- **Files or modules affected:**
  - `public/js/evision.js`, `hooks.py` (asset version)
  - `doctype/evision_settings/` (json, py, js), new `doctype/evision_formula/`
  - `doctype/complaint_information/complaint_information.py`, `noc_reports.py`
  - `report/noc_pending_summary`, `noc_performance`, `noc_major_outage_closure`, `noc_sla_tat_summary`, `noc_unique_cut_master`, `field_staff_location_hours` (py)
  - `patches/evision_formulas.py`, `patches.txt`
- **Testing (newsite.local):**
  - `py_compile` / `node --check` passed; migrate ran the patch, and the 6 formula rows were created with today's formulas.
  - Defaults give the old results: SLA 3.5 h In / 5 h Out, In SLA % 3/1 = 75.0, Pending 2+5−4 = 3. The Pending Summary for November gives the same pending (3).
  - Refused with a message: `in_sla / total * 100` (unknown name), `__import__('os')`, `in_sla.__class__`, `open('x')`.
  - Changed "SLA In when" to `restore_hours <= sla_hours + 1`: a 4.5 h restore became In; Out again after restoring the default.
  - Found while testing and fixed: the compile cache first used `frappe.local.__dict__`, which Frappe does not allow.
  - Browser: Unique Cut Summary opens with no table (0 visible); See summary shows it (1) and the button turns to "Hide summary". The Formulas tab table renders.
- **Not tested:** Changing a formula from the browser form (tested from code). The Frappe Cloud site.
- **Pending items:** Not committed or deployed.

## 2026-11-28: A dashboard on every NOC summary report; Formulas tab in EVision Settings

- **Summary:**
  - **Dashboard inside each report** (user's choice: "dashboard inside each report"). Every NOC summary report now opens with summary tiles and a chart above its table. New ones:
    - **Major Outage Closure:** months, outage days, new cuts, closed, In SLA %, busiest day; chart of new vs closed cuts per team.
    - **Unique Cut Master:** cuts, SRs, closed, still open, In SLA %, Out of SLA; chart of cuts per team (In / Out / Open, stacked). Counted before the Cut SLA filter.
    - **SLA / TAT Summary:** SRs, In / Out of SLA, In SLA %, average MTTR (over all closed SRs), still open.
    - **Team Availability:** more tiles (days, present per day, people sent); chart of members present and SRs per day for each team.
    - Pending / Cut Team / Unique Cut Summary, Performance and Field Staff Location Hours already had tiles and charts.
  - **SLA hours in labels:** "Closed within N h" (Pending Summary tile) and "closed within N hours" (NOC Dashboard Performance) now follow EVision Settings. They were a fixed "4".
  - **EVision Settings → Formulas tab** (user: "in settings add show calculation formula"). It explains how each number is worked out, with the page's current values:
    - pending / received / closed / pending now
    - SLA, MTTR, In SLA %, TAT
    - unique cuts and major outage days
    - day / night calls
    - office Present / Half Day / Absent
    - location hours
    - team areas and complaint managers
- **Files or modules affected:**
  - `report/noc_major_outage_closure`, `noc_unique_cut_master`, `noc_sla_tat_summary`, `noc_team_availability`, `noc_pending_summary` (py)
  - `noc_reports.py`
  - `page/noc_dashboard/noc_dashboard.js`
  - `doctype/evision_settings/` (json, js)
- **Testing (newsite.local, on the server):**
  - `py_compile` / `node --check` passed.
  - All 8 NOC summary reports were run for 1 Sep – 28 Nov 2026. Each returns a chart and tiles, e.g.:
    - Unique Cut Master: 580 cuts, 577 closed, 51 % In SLA
    - Major Outage Closure: 14 outage days, busiest 11 Sep 2026 · Team 4 · 13
    - SLA / TAT: 582 SRs, 7.2 h MTTR
  - Browser: Unique Cut Master and Major Outage Closure dashboards and the Formulas tab look right.
- **Not tested:** In the browser, SLA / TAT, Team Availability and the "closed within N hours" caption after an SLA change. The Frappe Cloud site.
- **Pending items:**
  - Team Availability shows "Present per day 0.0": no Attendance is marked for the team members on newsite.
  - Not committed or deployed.

## 2026-11-27: EVision Settings (rules on screen); Field Staff Location Hours redesigned

- **Summary:**
  - **EVision Settings (new single DocType).** These business rules were fixed in code and can now be changed on screen:
    - SLA hours (complaint SLA In / Out and NOC overdue / in-SLA)
    - RFO counted as own fibre, and major outage days per month (NOC reports)
    - Day / night call hours
    - Office full day and grace. Saving writes them onto the office Shift Type's Half Day / Absent thresholds.
    - Home / office radius, and the longest gap between pings (location hours)
    - KMZ Map and NOC map drawing limits
  - An empty field falls back to the old value (`DEFAULTS`). The page also links to the other settings screens: Complaint List Colours, KMZ Map Settings, Areas, Maintenance Teams, Field Staff, Shift Types, FTTH and WhatsApp Settings.
  - New NOC menu group "Settings": EVision Settings, Complaint List Colours, Areas.
  - 2026-11-28: the page is in tabs (user: "give this in tabs"): Complaints & SLA, Office Attendance, Field Location, Maps, Other Settings (the links). JSON only; checked in the browser on newsite.
  - 2026-11-28: day / night call times are 12-hour IST dropdowns ("8:00 AM", "8:00 PM"; user: "show indian timing"). Patch `evision_settings_ist_times` converts the saved 8 / 20. Checked on newsite: stored "8:00 AM" / "8:00 PM", still read as hours 8 / 20.
  - 2026-11-28: Other Settings is a row of tabs, one per settings page (user: "make this into tabs"). Each tab has a live preview and an "Open to edit" button:
    - List Colours, Map Pin Types
    - Areas (managers, phones, localities without a team area)
    - Maintenance Teams, Field Staff
    - Shift Types (times in 12-hour format)
    - FTTH, WhatsApp
    - Checked in the browser on newsite (Areas and Shift Types previews).
  - 2026-11-28: **NOC Dashboard "Live complaints" tab removed**. The user said "remove whole dashboard because we already have summary reports". The page keeps Performance, Map and Employee sheet, opens on Map, and no longer reloads the overview every minute. Checked in the browser on newsite: tabs Performance / Map / Employee sheet, with Map open even when "live" was the remembered tab.
  - **Field Staff Location Hours** (user: "not good"):
    - Lists every Maintenance Team member (plus other field staff), grouped Team → person → day, with Role, "In field" share and "Last seen (app)".
    - People whose phone sent nothing are listed as "No location from app" instead of being left out.
    - Summary tiles: staff, sent location (x / y), field hours, home / office hours, complaints.
    - The chart compares teams and is shown only when two or more teams have hours.
    - Zero hours show as a quiet dash. Team and Role filters added.
- **Reason:** User's requests: "give settings for each thing so nothing is hard coded…" and "not good" (one person, one full-width bar).
- **Files or modules affected:**
  - new `doctype/evision_settings/`
  - `doctype/complaint_information/complaint_information.py`
  - `page/noc_dashboard/noc_dashboard.py`, `page/kmz_map/kmz_map.py`, `page/workforce_dashboard/setup.py`
  - `noc_reports.py`
  - `report/field_staff_location_hours/` (py, js)
  - patch `evision_settings_defaults`, `patches.txt`
- **Testing (newsite.local):**
  - `py_compile` / `node --check` passed, and the migrate ran the patch.
  - Saved values equal the old ones (SLA 4, office 9 h / 15 min, day 8, NOC routes 400). The office Shift Type stays at 8.75 / 4.5.
  - SLA set to 5: a 4.5 h restore went from Out to In. Office 8 h / 10 min set the Shift Type to 7.83 / 4.0. Everything restored afterwards.
  - Browser:
    - The settings page and its links render.
    - The report from 1 Sep to 27 Nov shows 36 field staff, 6 / 36 sending location, and TEAM 1-6 with their members.
- **Not tested:**
  - Changing day / night hours, radius, ping gap or map limits and checking the reports / maps (only read through `setting()`; their defaults are unchanged).
  - The Frappe Cloud site.
- **Pending items:**
  - The team members have no location pings on newsite (only 7 employees ever sent any), so their hours are 0 until they use the phone app.
  - Code names, labels, workflow states and page layouts are still in code. They are structure, not business rules.
  - Not committed or deployed.

## 2026-11-27: Complaints get their team area's Area Manager; coloured complaint list; enclosers on the NOC map; account line not read as the building

- **Summary:**
  - **Complaint Area Manager:**
    - New fields: "Area Manager" (Field Staff) with phone, and "Team Area". The User field is now "Area Manager (Login)".
    - On save and when a node or LINKID is chosen, these come from the node's Team Area.
    - With no node, they come from the locality's Team Area (new Area field "Team Area"; localities set by patch from the placed nodes, links and complaints).
    - The login fills only when the manager has a User (none of the six has one yet).
    - Workflow "Assign to Area Manager" now needs either the login or the Field Staff manager.
  - **Complaint list colours:** new page "Complaint List Colours" (list menu → Colours, for System Manager / NOC Head). It holds column, value and colour, with default colours.
    - Status, Operator, Link Status, Link Type and EVisions SLA are coloured badges.
    - The Area column shows Area 1-6 in its colour, with the locality as tooltip.
  - **NOC Dashboard map:** the complaint node's Encloser / JC pins are yellow diamonds, with a map key row. The words come from KMZ Map Settings.
  - **Complaint message reader:** a one-word line with a long number (customer account "02036688293_wifi") is no longer taken as the building.
  - **Calmer complaint list** (user: "can we make this look better?"):
    - Pills only for Status and Link Status. Link Status is in sentence case ("Need to assign"), so it is no longer cut off.
    - Operator, Link Type and Area show as a coloured dot with plain text. A locality with no team area shows a hollow dot.
    - SLA "In" is a small green tick; "Out" stays a red pill.
  - **Team splicers / riders** (user's team sheet):
    - TEAM 1-6 members set by patch `team_members_from_sheet`: 27 Employees with role Splicer or Rider.
    - On a complaint, the Rider / Splicer pickers list only the chosen team's riders / splicers. A team's only rider or splicer is filled in.
- **Reason:** User's requests: "assign area manager according to area in complaint", "give option to add colors… they all look grey", "add area name like this, colors to different areas", "give some symbol for encloser in NOC complaint map", and the D1J / NAMDEV SRUSHTI message not filling the building.
- **Files or modules affected:**
  - `doctype/complaint_information/` (json, py, js, new `complaint_information_list.js`)
  - `doctype/area/` (json, py)
  - new `doctype/complaint_list_colour/` and `doctype/complaint_list_colours/`
  - `fixtures/workflow.json`
  - `page/noc_dashboard/` (py, js)
  - patches `complaint_team_area_manager`, `locality_team_areas`, `complaint_list_colours`
  - `patches.txt`
- **Testing (newsite.local, `bench migrate` on the server):**
  - **Patches:**
    - The first run of `complaint_team_area_manager` failed (a counter bug) and was fixed and re-run.
    - Localities: 80 got a Team Area; 95 have none (no placed data).
    - 15,565 complaints have an Area Manager, and 15,568 a Team Area.
  - **Save logic:** complaint on GGG → Area 6 / Amar Belapurkar. Locality Baner (no node) → Sanket Khandare (Area 3).
  - **Browser:**
    - The user's D1J message fills node D1J, Namdev Srushti (SITE-39739), LINKID 202603239, 9 customers, down time 2026-11-16 19:10:49, Area 2 / Rahul Dilliwala.
    - NOC map, GGG complaint: "14 enclosers", 15 diamonds (including the key). Hide routes → "Show routes" (routes off), and back.
    - The complaint list shows the coloured badges (101 on one page) and Area 1-6 pills. After the restyle, the screenshot shows 60 dot labels and pills only on Status / Link Status / Out.
    - Team patch: "all found". New complaint, TEAM 1 → rider Kuldeep Kamathe filled. The splicer choices are only Rahul Tupe, Rohan Tupe, Shamburaj Khilare.
- **Not tested:**
  - Saving the colour page and seeing the list change (only defaults were viewed).
  - The workflow transition with only a Field Staff manager.
  - The Frappe Cloud site.
- **Pending items:**
  - 95 localities have no Team Area (e.g. Lohogaon, Shivajinagar, Aundh T.S.). Set it on the Area record, then save the complaints or run the patch again. 10,818 complaints have no Area at all.
  - From the team sheet, Pramod Mali (TEAM 2 rider) and Alok (TEAM 4 splicer) have no Employee record and were not added.
  - "Gaurav" (TEAM 3 rider) and "Deepak" (TEAM 3 splicer) were taken to be Gaurav Thorat and Deepak Lad; their Employee records have first names only.
  - The six managers have no User login, so "Area Manager (Login)" stays empty. Area-Manager-only screens (NOC dashboard "my areas") need logins.
  - Not committed or deployed.

## 2026-11-27: EVision team areas (Area 1-6) with their Area Managers

- **Summary:**
  - **Area:**
    - New fields: "EVision Team Area" tick, "Area Manager (Field Staff)" with phone, and Boundary (JSON).
    - `team_area_at(lat, lon)` finds the team area that a point lies in.
  - **Areas 1-6** made from the user's "Evision team.kmz" (Team 1-6). Managers:
    - Area 1 Akash Pardeshi
    - Area 2 Rahul Dilliwala
    - Area 3 Sanket Khandare
    - Area 4 Sachin Khude
    - Area 5 Vilas Gaikwad
    - Area 6 Amar Belapurkar
  - **Maintenance Team** TEAM 1-6 gets its Area and manager name.
  - **GIS Node:**
    - New "Team Area" field. Area keeps the locality.
    - The team area comes from the node's own KMZ pin if it lies inside a boundary, else the area most of its Network Links lie in, else the "Team N" most of its FTTH Master Data rows name.
    - Area Manager and Area Manager No are replaced by that area's manager (user's choice).
  - **Network Link:**
    - Area is the team area the link lies in. Links outside every boundary take their node's area. Location keeps the locality.
    - New or edited links with a position get their team area on save, unless they already have one.
  - **KMZ Map:** the six boundaries are drawn (folder "EVision Team Areas"). The Area filter takes a team area or a locality.
- **Reason:** User's request with the team area KMZ and the list of area managers. 3,969 Network Links had the fallback area "Pune".
- **Files or modules affected:**
  - `doctype/area/` (json, py)
  - `doctype/network_link/network_link.py`
  - `ftth/doctype/gis_node/gis_node.json`
  - `patches/evision_team_areas.py` + `evision_team_areas.json` (boundaries and managers)
  - `patches.txt`
  - `page/kmz_map/kmz_map.py`
- **Testing (newsite.local, `bench migrate` on the server):**
  - The patch ran. 446 of 609 GIS Nodes were placed: 195 by their own pin, 243 by their links, 8 by master data team. Per area: Area 1 76, Area 2 51, Area 3 159, Area 4 34, Area 5 85, Area 6 41.
  - 7,612 of 8,237 Network Links were placed. "Pune" fell from 3,969 to 263.
  - TEAM 1-6 have their area and manager.
  - GGG is in Area 6 under Amar Belapurkar.
  - A new link at GGG's position gets Area 6 on validate.
  - The Area 3 filter on the KMZ Map gives 151 nodes.
- **Not tested:** In a real browser by a user. The Frappe Cloud site.
- **Pending items:**
  - 163 GIS Nodes are not placed: no pin and no link inside a boundary, and no "Team N" in the master. 625 links are not placed.
  - Area 2's manager (Rahul Dilliwala) has no phone number in Field Staff.
  - Field Staff still has the duplicates "Sanket k" / "Sanket Kandare".
  - Not committed or deployed.

## 2026-11-27: Full KMZ file shows on the KMZ Map; KMZ polygons imported; NOC map "Show routes" after "Hide routes"

- **Summary:**
  - **KMZ Polygon (new DocType, FTTH):**
    - The KMZ's shapes (area remarks, DSA / cluster boundaries, team areas), which were skipped before.
    - Stores the outer ring, the Google Earth line / fill colours and the area in sq m.
    - KMZ Upload imports them ("KMZ Polygons Created") with the same dedupe and node matching as routes.
    - The KMZ Map draws them under the routes (fill kept see-through, at most 0.35), in the "Shapes" layer, the folder tree and the search. The popup shows the area.
  - **KMZ Upload:** rows that already existed are now stamped with the new upload (`custom_kmz_upload`). Before, only new rows were.
  - **KMZ Map → KMZ File filter:**
    - Lists every completed upload.
    - Finds rows by their first file name or by the upload that holds them.
    - Choosing "KMZ - Till - 16.09.2026.kmz" showed nothing before, because all 38,548 of its distinct routes / pins already came from the 8 "Part" files. Its name was not even in the list.
  - **NOC Dashboard:** "Hide routes" turns into "Show routes", which puts the complaint's routes back. Before, the button disappeared.
- **Reason:** User's reports: "not everything in it is getting imported on map" and "when clicked on hide route then also give show routes options".
- **Files or modules affected:**
  - `ftth/doctype/kmz_polygon/` (new)
  - `doctype/kmz_upload/` (py, json)
  - `page/kmz_map/` (py, js)
  - `page/noc_dashboard/noc_dashboard.js`
- **Testing (newsite.local, on the server):**
  - `py_compile` and `node --check` passed.
  - The file holds 44,876 pins, 14,346 lines and 892 polygons. 20,654 of them are exact repeats (same name, same place / length). Every distinct line and pin (10,650 routes, 27,898 pins) was already in the database.
  - Re-ran KMZ-UP-34939: 10,650 routes and 27,898 pins stamped. The file is in the KMZ File list.
  - Second re-run, after polygon support: 594 KMZ Polygons created (892 in the file, the rest exact repeats). 480 have a colour from the KMZ, 106 have a GIS Node.
  - Browser, node G3Q: "68 routes and 172 pins on the map. 39 shapes." Search "dsa" found 39, and Enter zoomed to the yellow DSA shapes under the routes.
  - Found and fixed while testing: the route loop reused the name `site`, which hid the shapes whenever the last route had a Site.
  - The filter on that file returns the 4,000 / 8,000 drawing limit (totals 10,650 / 27,898), and 18 routes / 33 pins with node H6Q. Part 3 still returns its own rows (1,394 / 3,920).
- **Not tested:** The NOC "Show routes" button was only syntax-checked, not clicked. Nothing was tested on the Frappe Cloud site.
- **Pending items:**
  - The whole file at once is more than the map draws (4,000 lines / 8,000 pins). It shows fully with a GIS Node, Area or KMZ Path filter.
  - 1,504 routes and 4,920 pins in this file have no GIS Node.
  - Not committed or deployed.

## 2026-11-27: KMZ Map folder tree like Google Earth; deeper zoom; building name read from complaint messages

- **Summary:**
  - **KMZ Map → "Map contents" tab:** the KMZ folder chains as a tree, as in Google Earth (Completed node KMZ → H6Q → "Dayanand Apartment to LAXMI MOHAN ODF" → its line and pins). Each folder shows how many lines / pins it holds.
    - Clicking a folder opens it and zooms to everything inside it; the arrow only opens / shuts.
    - Clicking a pin or line zooms to it and opens its popup.
    - The eye hides or shows a folder or a single row; this is kept when the map reloads.
    - Pins whose type is off in the Index (ODF, Encloser, Pole, Tree by default) are still listed, with the eye shut, so a folder shows all its contents; opening one puts it on the map.
    - Large folders list 300 rows at a time ("Show more").
    - The old node list is now the "GIS Nodes" tab.
    - **Search box** above the tree (like Google Earth's Places search). Every typed word must appear in a folder, pin or line name, in any case. Only matches and the folders leading to them stay, and those folders open by themselves. A folder whose own name matches shows all its contents. The box shows "N found", and Enter zooms the map to everything found.
    - `get_map_data` sends each folder chain once (`paths`), and every row ends with its index in that list.
  - **Zoom:** the KMZ Map and the NOC Dashboard map now zoom to level 22. Frappe's tile settings have no maximum, so Leaflet stopped at 18; past level 19 the level-19 tiles are enlarged.
  - **Complaint form, building from the message:**
    - Airtel PON TT messages now keep the society line (e.g. "DAD COMPLEX DEFENCE ACCOUNT DEPARTMENT, BIBWEWADI") as `society_hint`. It was ignored before.
    - The hint is matched by words (case, punctuation and filler words such as Society / Apartment ignored) against the node's Sites and Network Links.
    - When one building clearly matches, Society / Building and LINKID fill themselves; otherwise the form asks NOC to pick it.
    - Reading no longer stops at the down time. In messages where the date comes before the port and society ("INC / PON TT / date / 1 / GGG-L1/1/11 / DAD COMPLEX ..."), the node and building used to be lost.
- **Reason:** User's requests: "in places give search option", "building name fetch nahi ho raha", "show folders inside folders on the map like this" (Google Earth screenshot), and "zoom doesn't go in enough".
- **Files or modules affected:** `page/kmz_map/kmz_map.js`, `page/kmz_map/kmz_map.py`, `page/noc_dashboard/noc_dashboard.js`, `doctype/complaint_information/complaint_information.js`
- **Testing (newsite.local, on the server):**
  - `node --check` and `py_compile` passed.
  - Browser test, new Complaint with the message "INC… / PON TT / GGG-L1/1/11 / DAD COMPLEX DEFENCE ACCOUNT DEPARTMENT, BIBWEWADI / 12 / date": node GGG, Society / Building "Dad Complex Defence Account Department" (SITE-39272), LINKID 202601048, customers 12.
  - The user's own layout (date first, building over two lines): node GGG, the same building and LINKID, down time 2026-11-21 14:02:28, customers 1. The older layouts (S1B / MPJ "PLANET MILLENNIUM" / 24W "VRUNDAVAN SANKUL,SHIVANE") still read correctly.
  - Browser test, KMZ Map on node H6Q:
    - The tree shows Completed node KMZ and My Places; H6Q lists the same building folders as the user's Google Earth screenshot.
    - The first folder holds its line, "Dayanand Apartment" and "Laxmi Mohan ODF" (ODF type off, listed with the eye shut). Clicking that ODF pin showed it, zoomed to it and opened its popup.
    - Map maxZoom 22.
    - Search "odf": 19 found. Only Completed node KMZ → H6Q (opened by itself) with its 6 "… ODF" folders, and My Places → the two "RFS ODF & OLT" folders, were left. A search with no match showed "No place matches the search." Enter zoomed the map (zoom 17).
- **Not tested:** In a real browser by a user. The NOC Dashboard zoom change was only syntax-checked. The Frappe Cloud site.
- **Pending items:**
  - The KPI tiles on the KMZ Map show counts as "13.000" / "22.000" (number format). This is older code and was not changed.
  - Not committed or deployed.

## 2026-11-27: GIS Nodes, Sites and Link Register matched to FTTH Master Data

- **Summary:** The new patch `emp_tracking.ftth.patches.match_network_to_master` makes the OverHead Project → Network lists match FTTH Master Data. It only adds missing records and fills blank fields; nothing already entered is overwritten.
  - **GIS Nodes:** 486 → 609. Every master GIS code that looks like a real code (3–4 letters / digits) and was missing is created, with the area and team seen most often on its master rows. 10 codes were skipped as typos (19 rows): `.35Q`, `2 E2`, `2E 2`, `2E'2`, `2E2.`, `BCW (1BE)`, `Kamdhenu Mira D Wing`, `Ravet`, `S0A/1QA`, `Tube Park`.
  - **Sites:** 772 → 9,681. Every master building (name + GIS) without a Site on its node is created: B Location = Survey B End, Vendor Name = Team, Month = "Mon/YYYY". Existing sites only had blank B Location / Vendor / Month filled; their ETIPL topology codes are unchanged (696 before and after). Numbering continues SITE-31666 … SITE-40574.
  - **Link Register:** blank GIS filled from the master (links with no GIS: 16,902 → 8,835; the rest are links not in the master), and blank A End filled. The one missing master Link ID (619062023) was added. Values that differ from the master (177 A End spellings, 2 GIS) were left as they are.
- **Reason:** User's request: "can you make this data match to Master data" (Network menu: GIS Nodes, Link Register, Sites).
- **Files or modules affected:** `ftth/patches/match_network_to_master.py` (new), `patches.txt`
- **Testing (newsite.local, on the server):**
  - `py_compile` passed. `bench migrate` ran the patch; no errors from it. The Error Log only has `helpdesk.search.build_index` entries from the helpdesk app's own search index job.
  - Running the patch a second time changed nothing (609 nodes, 9,681 sites, 16,992 links, 8,835 without GIS), and was rolled back.
  - GIS Node GGG: Site 24, FTTH Link 24, FTTH Master Data 24, Network Link 24, and the Site Diagram draws the 24 buildings.
  - 101 master rows have no Site: 82 have no GIS, and 19 are on the skipped codes.
- **Not tested:** The Frappe Cloud site.
- **Pending items:**
  - Fix the 10 skipped GIS codes in the sheet / master and run again.
  - 1,854 new sites have no B Location (blank in the master).
  - Not committed or deployed.

## 2026-11-27: Network Links created from FTTH Master Data (fixes "No Network Link has Node ID GGG")

- **Summary:**
  - The Complaint form finds the LINKID by the node in the operator's message, by looking up Network Link where Node ID = node. Network Link held only 2 demo links, so every real node failed with "No Network Link has Node ID GGG".
  - The new patch `emp_tracking.patches.network_links_from_ftth_master` makes one Network Link per Evisions Link ID in FTTH Master Data: 8,235 links on 525 nodes. Each has:
    - type FTTH, operator Airtel, status Active;
    - Node ID and GIS Node ID = the site's GIS;
    - Society / Building = the site name, and the lat-long from the sheet;
    - Area = the Area record of the same name, else "Pune" (mandatory field); the sheet's area text goes in Location;
    - "Team 1–6" → EVisions + that Maintenance Team; a vendor name matching a Maintenance Vendor → Vendor + that vendor; other vendor text → Vendor; blank → EVisions.
  - Existing Link IDs are never changed. "OK" placeholders are skipped. A Link ID shared by several sites takes the first site.
  - The GIS Node form gets a "Sites & Links" group: FTTH Master Data (by GIS) and Network Link (by Node ID), each with its count. The user expected a node's master-data rows to show on the node; e.g. GGG shows 24 and 24.
- **Reason:** User's request: "to solve this error I gave you the master data", and "GGG was in the master data, why doesn't it show here?" (GIS Node list).
- **Files or modules affected:** `patches/network_links_from_ftth_master.py` (new), `patches.txt`, `ftth/doctype/gis_node/gis_node.json` (connections)
- **Testing (newsite.local, on the server):**
  - `bench migrate` ran the patch with no errors: 8,237 Network Links (2 demo + 8,235 new); 24 on node GGG; 8,182 with lat-long; 3,969 with the fallback area "Pune".
  - Browser test: a new Complaint with the Airtel message "INC… / GGG / 3 / date" fills node GGG and shows "Several links are on node GGG. Please pick the LINKID." instead of the error.
  - LINKID search on node GGG for "gagan" returns Gagan Galaxy (202208055) and Gagan Enclave (202312067), with the building name shown.
- **Not tested:** The Frappe Cloud site. Picking a LINKID in a real browser.
- **Pending items:**
  - A node with several buildings still needs the LINKID picked by hand. The message's society name is not used to choose one yet.
  - 3,969 links have the fallback area "Pune", because the sheet's area name is not in the Area master.
  - Not committed or deployed.

## 2026-11-27: FTTH Master Data: one master of 9,730 FTTH sites in OverHead Project

- **Summary:**
  - New DocType **FTTH Master Data** (module FTTH), on the OverHead Project menu under FTTH.
  - One record per site, with all 51 columns of the sheet grouped as Work Order, Site (A End), Survey, Survey by Area Manager, Approval, Fiber, Splicing, Completion and Data Match Notes.
  - Records are named FMD-00001 … FMD-09730 in sheet order; new ones continue from FMD-09731.
  - Values are kept as written. Distances such as "150+450" stay text, "yes" becomes "Yes", and the 6 cells that are not real dates (e.g. "16/16/2022", "Still not Recived") are kept in Data Match Notes.
  - The columns the sheet leaves empty (snaps, video, phone numbers) are fields too, ready to fill.
  - Data loads through the patch `emp_tracking.ftth.patches.import_ftth_master_data` (bulk insert from `ftth_master_data.json.gz`, 1.2 MB), so a Frappe Cloud deploy loads it too. The patch is skipped when the DocType already has rows.
- **Reason:** User's request: "make one master in overhead project and take this data in it". Source: "Master Data for Software - ODN sites only (no vendor fill).xlsx" (Google Drive, last changed 2026-11-27; the identical copy in Downloads was used), tab "Master data". The year tabs repeat the same rows; the helper tabs were not imported.
- **Files or modules affected:** `ftth/doctype/ftth_master_data/` (new), `ftth/patches/import_ftth_master_data.py` + `ftth_master_data.json.gz` (new), `patches.txt`, `page/workforce_dashboard/setup.py` (menu)
- **Testing (newsite.local, on the server):**
  - `py_compile` passed.
  - `bench migrate` imported 9,730 records (FMD-00001 to FMD-09730). The first migrate stopped on empty number cells (Int columns are NOT NULL) and was rolled back; they are now stored as 0.
  - Counts match the sheet: 9,657 with an RFS date, 8,543 with a Link ID. The FMD- series is at 9,730.
  - A second migrate imported nothing more.
  - A new record got FMD-09731, with spaces trimmed and Year filled from Month (rolled back). Saving an existing record works.
  - Screenshots: list (name, GIS, area, team, RFS date, Link ID; filters GIS, Area, Team, Area Manager, Year, KMZ), the form, and the menu entry.
- **Not tested:** The Frappe Cloud site.
- **Pending items:**
  - GIS, Area, Team and Link ID are plain text, not links to GIS Node / Area / Link Register.
  - Not committed or deployed.

## 2026-11-27: Desk tiles hidden even when the menu rebuild fails

- **Summary:** `after_migrate()` now runs `keep_only_desk_icons()` in its own try block. Until now it ran only as the last step of `make_navigation()`, so any earlier failure in the menu rebuild (logged as "rebuilding the desk menu after migrate failed") skipped the hiding.
- **Reason:** After deploying on Frappe Cloud, the main site still showed Milestone. The cause there is not known yet (the site's Error Log has not been checked); this makes the hiding independent of the rest of the menu rebuild.
- **Files or modules affected:** `page/workforce_dashboard/setup.py`
- **Testing (newsite.local, on the server):**
  - `py_compile` passed.
  - `after_migrate()` with `frappe.flags.in_migrate` set, as during a real migrate: the menu rebuild succeeded and only OverHead Project, NOC Helpdesk and Frappe HR stay visible.
  - Without the flag (a plain `bench execute`), Frappe 16.54 refuses to save the archived Workspace Sidebars and the menu rebuild fails. The new block still hid the tiles.
- **Not tested:** The Frappe Cloud site.
- **Pending items:** On the main site: check that the site was updated after the deploy, check its Error Log for "emp_tracking" entries, and redeploy to pick up this commit.

## 2026-11-27: Desk home shows only OverHead Project, NOC Helpdesk and Frappe HR

- **Summary:**
  - `DESK_ICONS` is now OverHead Project, NOC Helpdesk and Frappe HR (it was OverHead Project, Emp Tracking, NOC Helpdesk and EVision). After every migrate, `keep_only_desk_icons()` hides all other desk tiles.
  - The Emp Tracking and EVision tiles are still built, so their sidebars and pages (e.g. the Workforce Dashboard home page) keep working, but they are hidden from the desk home.
  - **Why tiles such as Milestone still showed:** in Frappe 16.54 the desk home follows the hidden flags of a user's saved Desktop Layout, not the Desktop Icon's. The new `hide_others_in_saved_layouts()` therefore sets, in every saved layout:
    - the three tiles and the modules inside them (e.g. Frappe HR's Leaves, Payroll) to shown;
    - everything else to hidden, including the modules of hidden apps, which Frappe otherwise draws loose on the home screen (Accounting, Users, Build, ...).
  - Frappe HR and its modules, hidden by this app before, are shown again in Desktop Icon too.
- **Reason:** User's request: "just keep overhead, noc and hr on the screen on main site" (screenshot of the main site showed Flow, Frappe Framework, Underground, WorkForce, Emp Tracking, ERPNext, Milestone, EVision and Studio as well).
- **Files or modules affected:** `page/workforce_dashboard/setup.py`
- **Testing (newsite.local, on the server):**
  - `py_compile` passed.
  - Ran `keep_only_desk_icons()`. Administrator's saved layout and the Desktop Icons now show only OverHead Project, NOC Helpdesk and Frappe HR at the top level.
  - Headless-browser screenshot of `/desk`: exactly those three tiles. Clicking Frappe HR shows its 9 modules (Expenses, HR Setup, Leaves, Payroll, Performance, Recruitment, Shift & Attendance, Tax & Benefits, Tenure).
  - A first version left the hidden apps' modules loose on the home screen and HR's modules hidden; both were fixed and retested.
- **Not tested:** The main site (it has apps newsite.local doesn't, e.g. Underground; the rule hides any tile not in the list). Users other than Administrator.
- **Pending items:** On the main site: pull and run `bench --site <main-site> migrate`. Staff who used the Emp Tracking tile no longer see it; their login home page (Workforce Dashboard) is unchanged. Not committed.

## 2026-11-27: Office attendance: Present when 9 hours (15 min grace) are completed, whatever the punch times

- **Summary:**
  - The Shift Type "Office 09:30-18:30 (Mobile App)" now judges hours worked (first punch-in to last punch-out), not the clock times:
    - 8 h 45 min or more = Present (a 9-hour day with 15 min grace; e.g. 10:00–19:00, 10:00–18:45, 07:00–16:00);
    - 4.5 h to under 8 h 45 min = Half Day;
    - under 4.5 h = Absent.
  - Punches at any time of the day count (window 00:00–23:59; it used to be 08:30–21:30).
  - The field shift (riders / splicers) is unchanged: any punch-in = Present.
  - It is HRMS's own Auto Attendance with the Shift Type's working-hours thresholds; no HRMS code is changed.
  - New sites get the values from `app_attendance.SHIFT_TYPES`. Existing sites get them from a one-time patch, because `ensure_shift_types()` never overwrites an existing Shift Type.
- **Reason:** User's request: "if an employee punches in at 10 and out at 7 and office hours are completed, mark Present irrespective of shift". User's choices: 9 h full day, Half Day then Absent below it, office staff only; then "add 15 min grace, present from 8h45".
- **Files or modules affected:** `app_attendance.py`, new patch `patches/office_shift_hours_rule.py`, `patches.txt`
- **Testing (newsite.local, on the server):**
  - `py_compile` passed.
  - `bench run-patch emp_tracking.patches.office_shift_hours_rule` succeeded, then was re-run with `--force` after the grace was added. The Shift Type now has 570 / 329 min, Half Day threshold 8.75 h, Absent 4.5 h, and the patch is in Patch Log.
  - HRMS `ShiftType.get_attendance` on sample punches (9 h rule, before the grace): 09:30–18:30 and 07:00–16:00 → Present 9.0 h; 12:00–21:30 → Present 9.5 h.
  - With the grace:
    - 10:00–19:00 → Present 9.0 h; 10:00–18:59 → Present 8.98 h; 10:00–18:45 → Present 8.75 h.
    - 10:00–18:44 → Half Day 8.73 h; 10:00–17:00 → Half Day 7.0 h; 10:00–14:30 → Half Day 4.5 h.
    - 10:00–13:00 → Absent 3.0 h.
  - Punches at 00:05, 07:00 and 23:50 all match the office shift (window 00:00–23:59). Checked with an employee's Default Shift set temporarily and rolled back.
- **Not tested:** A full run of the hourly Auto Attendance job on real punches. No active employee has Mode of Attendance = Mobile App yet, and there are no November attendance records.
- **Pending items:**
  - Days are counted from midnight to midnight, so a day that crosses midnight is split across two dates.
  - Not committed or deployed.

## 2026-11-27: Map: building points, and hovering a building or violet route highlights its routes

- **Summary:**
  - **Hover highlight:** on the NOC Dashboard Map tab, hovering a violet (other building) route makes every route to that same building bold and full colour, drawn on top. Moving away restores them. The tooltip follows the mouse and names the building (Site's `site_name`). A route with no building lights up alone.
  - **Building points:**
    - Each building of the node is a cyan square at its KMZ pin (Site has no coordinates), so it differs from the round complaint dots in both shape and colour.
    - The complaint's own building is larger, with a blue border.
    - Hovering a building lights up its routes and shows its name and route count.
    - The side panel says how many buildings are shown and how many have no pin.
  - **Layer order fixed with map panes:** routes < buildings < closed complaint dots < open complaint pins, so buildings never cover complaints.
  - The map key has three new lines (building, the complaint's building, hover).
  - `get_complaint_route` now returns `site` / `site_name` per route, plus `buildings` and `no_pin`.
- **Reason:** User's requests: "when I hover over building purple line highlight it" and "add building point with different color".
- **Files or modules affected:** `page/noc_dashboard/noc_dashboard.js`, `page/noc_dashboard/noc_dashboard.py`
- **Testing (newsite.local, on the server):**
  - `py_compile` and `node --check` passed.
  - `get_complaint_route("CMP-2610-02729")`: node V0N, 222 routes, 118 buildings with a pin, 0 without. The own building is SITE-01774 "Vastu Anand Apartment".
  - Headless-browser screenshot, with the hover fired from script on "Shree Ram Residency": cyan squares drawn, its 6 routes bold, tooltip "Shree Ram Residency · SITE-01756, 6 fibre routes", and the map key updated.
- **Not tested:** A real mouse hover in a real browser.
- **Pending items:** Reload the page (and restart bench if the Python change isn't picked up). Not committed or deployed.

## 2026-11-26: NOC Performance redesigned; map shows open complaints and the complaint's node routes

- **Summary:**
  - **NOC Performance redesigned:**
    - What the user didn't like in the first version: 18 cut-off columns, and a chart that was one big block.
    - Now each period (and team / splicer) is a bold total row, with a "Day calls" and a "Night calls" row under it.
    - 7 columns: Calls, Closed, Still open, In SLA, Out of SLA, In SLA %, Avg MTTR (h).
    - Cards: Day / Night calls, In SLA % and average MTTR.
    - Chart: with one period, day vs night split into In SLA / Out of SLA / still open; with several, day and night calls per period. Whole numbers on the y axis.
  - **Fluid report tables removed again:** `evision.noc_fluid_table`, added earlier the same day, squeezed grouped (tree) tables into unreadable columns and left them empty. The Pending / Performance reports get wider fixed columns instead.
  - **Map: open complaints stand out:**
    - a dot with a pulsing ring (red after 4 hours) and an age badge ("30d");
    - counts above the map (open, over 4 h, oldest);
    - the side panel lists open complaints oldest first, and a click zooms to one.
  - **Map: the complaint's node route:**
    - Opening a complaint draws its GIS Node's KMZ routes. Routes to its own building are thick blue, the node's other routes thin violet.
    - The node comes from the Node ID, GIS Node ID, Site's node or LINKID's Network Link.
    - The view fits the building's routes, else the node's routes within 3 km.
    - Buttons: "Open node on KMZ Map", "Hide routes". New API `get_complaint_route`.
- **Reason:** User's feedback and requests on 2026-11-26.
- **Files or modules affected:**
  - `report/noc_performance` (.py/.js), `report/noc_pending_summary/noc_pending_summary.py` (widths)
  - the report .js files (fluid option removed)
  - `public/js/evision.js`, `hooks.py` (`EV_ASSET_VERSION` 20261126k)
  - `page/noc_dashboard` (.py/.js)
- **Testing (newsite.local):**
  - `py_compile` and `node --check` passed.
  - Headless-browser screenshots:
    - NOC Performance for Team 1, Sep–Nov: one bold row (93 calls) with Day 78 / Night 15 rows, 7 readable headers and a filled chart.
    - Month-wise Jun–Sep chart.
    - Pending Summary table and chart.
    - Map: 4 open complaints with pulsing rings and age badges, and the open list.
    - Complaint CMP-2610-02729: "Node V0N: 222 fibre routes drawn, 2 to this building", zoomed to the building with the thick blue route.
- **Not tested:** In a real browser. Complaints whose node has no KMZ routes (the panel says so).
- **Pending items:** Not committed or deployed.

## 2026-11-26: NOC points: vendor rule, cut team summary, performance, team availability, field hours, complaints map

- **Summary (user's NOC points):**
  - **Vendor rule:** when a complaint is assigned to a vendor, Rider / Splicer / 2nd Rider / 2nd Splicer are hidden (form) and emptied.
    - The form empties them when a vendor is picked.
    - The server empties them only when the vendor is newly set, so the 39 old closed complaints that name both keep their history.
  - **NOC Cut Team Summary (new report):** per day and team, every SR counted, with "Closed by" (splicer with count). NOC Unique Cut Summary also gets "Closed by".
  - **NOC Performance (new report):** month-wise or day-wise, optionally per team or splicer, with day calls and night calls side by side. A day call is one received 08:00–19:59 (the user's choice). For each: received, closed, In/Out of SLA, In-SLA % and average MTTR.
  - **Team members and NOC Team Availability (new report):** new child table Maintenance Team Member (employee, role, active) on Maintenance Team. Per day and team the report shows:
    - members and splicers;
    - who was Present in Attendance;
    - SRs received;
    - who was sent (with counts);
    - present members with no call.
  - **Field Staff Location Hours (new report):** hours at home / office / complaint sites / other per field employee per day, using the same rules as the dashboard's Employee sheet.
  - **NOC Dashboard Map tab:** complaints only, coloured by status. Clicking one shows its details with an "Open complaint" button.
    - Position: the complaint's own coordinates, else the operator's, else its LINKID's Network Link, else a KMZ pin of its site.
    - Complaints without any of these are counted under the map, not drawn.
  - **Reports look:**
    - An empty period shows a message (no complaints between the dates, and the latest complaint date) instead of an empty chart and rows of dashes.
    - "Closed within 4 h" shows "–" when nothing was closed.
    - Tables with few columns stretch to the full width.
    - Any `…_pct` column is coloured by SLA.
  - **Menu:** NOC Helpdesk gets "Cut Team Summary" and a new section "Performance & Teams".
- **Reason:** User's requests on 2026-11-26.
- **Files or modules affected:**
  - `noc_reports.py`
  - new reports `noc_cut_team_summary`, `noc_performance`, `noc_team_availability`, `field_staff_location_hours`
  - `noc_pending_summary` / `noc_unique_cut_summary` / `noc_unique_cut_master` / `noc_major_outage_closure` / `noc_sla_tat_summary`
  - new doctype `maintenance_team_member`; `maintenance_team` (.json/.py)
  - `complaint_information` (.json/.py/.js)
  - `page/noc_dashboard` (.py/.js)
  - `page/workforce_dashboard/setup.py`
  - `public/js/evision.js`, `hooks.py` (`EV_ASSET_VERSION` 20261126i)
- **Testing (newsite.local, on the server):**
  - `py_compile`, `node --check` and JSON checks passed. `bench migrate` passed: the 4 reports, the Members table, the vendor `depends_on` and the menu are all there.
  - Report results (April 2026):
    - Cut Team Summary: 210 rows; "Closed by" filled (e.g. Team 1, 1 Apr: Rohan Tupe (4), Aakash Nawadi (1)).
    - Performance: April 675 day + 142 night calls = 817 SRs, the same as Pending Summary. Day In-SLA 44.1%, night 16.9%.
    - Team Availability: 202 rows; shows who was sent; "Members not set" because no team has members yet.
    - Field Staff Location Hours: 63 rows (Sep–Nov 2026 pings).
    - November (no data) shows the message.
  - Vendor rule, checked as a real save would see it (`load_doc_before_save`), with nothing saved and the transaction rolled back: a newly set vendor empties the people, and an unrelated edit to an old vendor complaint keeps its splicer.
  - Map tab, in a headless-browser screenshot: 4 of 6 open complaints drawn, details panel filled on click, and "2 not on the map" shown.
  - **New complaints show up live.**
    - Test: one complaint was inserted for today (Team 3, no RFO, like a real new complaint) and then rolled back; it no longer exists.
    - It appeared at once in the Performance tab (received 0 → 1), NOC Performance (1 day call), Team Availability (Team 3, who was sent), the Map (4 → 5) and Live complaints (6 → 7).
  - **Fix found by that test:** "Own fibre faults only" used to keep only RFO = Own Fiber Issue. RFO is filled only at closing, so new open complaints were left out of the reports.
    - A blank RFO now counts.
    - Only complaints marked with another RFO are left out.
- **Not tested:** These screens in a real browser. The vendor rule through the form by a user. Team Availability with real member lists and attendance.
- **Pending items:**
  - Fill each Maintenance Team's Members list, or Team Availability cannot show who was present.
  - Only 2 of 28,661 complaints have coordinates, and Areas / GIS Nodes have none, so old complaints cannot be placed on the map. New complaints appear when NOC fills LINKID / Site / coordinates. Giving Areas coordinates would let old complaints show at their area (not done; needs a decision).
  - Not committed or deployed.

## 2026-11-26: Month bands on charts, NOC reports full screen, one OverHead sidebar for FTTH

- **Summary:**
  - **Month bands:** day-by-day charts covering more than one month get a light band behind every other month, with the month's name. This applies to the NOC Pending / Unique Cut Summary reports and the NOC Dashboard's "Day by day" chart.
    - New helper `evision.month_bands()` draws the bands into the chart's SVG and redraws them after a resize.
    - Labels are day numbers, and the chart shows every n-th one.
    - Frappe's report page overwrites a chart's `axisOptions`. The reports therefore send theirs as `ev_axis`, and `evision.noc_report_after_render` merges it in and draws the chart once more.
  - **NOC reports full screen:**
    - A "Full screen" button shows the report page alone on the whole screen (browser Fullscreen API).
    - The table now fills the screen height (`100vh - 150px`; Frappe's default box left empty space below).
    - Major Outage Closure columns were narrowed to about 1,455 px, so it fits a desktop screen. A missing 2nd splicer shows blank, not "Na".
  - **OverHead Project / FTTH:**
    - The cause: the FTTH module, moved into emp_tracking on 2026-11-24, had no Sidebar document, so Frappe 16.54 computed an "FTTH" sidebar (hammer icon) listing the same work-order screens as OverHead Project.
    - The OverHead Project Sidebar now belongs to module FTTH (`SHELL_MODULES` in setup.py). Frappe no longer builds the copy, and FTTH screens open inside OverHead Project.
- **Reason:** User's requests: a light background per month on charts, "make it full screen", and "why overhead and ftth is same?".
- **Files or modules affected:**
  - `public/js/evision.js`, `public/css/evision.css`, `hooks.py` (`EV_ASSET_VERSION` 20261126g)
  - `report/noc_*/*.js`, `report/noc_pending_summary/noc_pending_summary.py`, `report/noc_major_outage_closure/noc_major_outage_closure.py`
  - `page/noc_dashboard/noc_dashboard.js`
  - `page/workforce_dashboard/setup.py`
- **Testing (newsite.local, on the server):**
  - `py_compile` and `node --check` passed.
  - `make_navigation()` ran with the migrate flag. The app's shells are now Emp Tracking, NOC Helpdesk and OverHead Project (module FTTH), and the computed "FTTH" shell is gone.
  - In headless Chromium screenshots:
    - Pending Summary over August–October shows three month bands and readable day labels.
    - Major Outage Closure has the Full screen button, and its table is 850 px tall at a 940 px window. At 1,740 px with the desk sidebar open it is 33 px wider than the screen; it fits with the sidebar collapsed or in full screen.
    - An FTTH Work Order opens with the OverHead Project sidebar.
- **Not tested:** The Full screen button in a real browser (the headless one cannot enter full screen).
- **Pending items:** Unrelated error seen in the Error Log: "Report execution failed for: FTTH GIS Summary" (2026-11-26 10:34, filter GIS = 03W). Not investigated.

## 2026-11-26: NOC dashboard and reports redesigned; tabs on the dashboard and the Complaint form

- **Summary:**
  - **EVision colours fixed in both themes.** In Frappe 16.54 the Espresso "ink" colours are pale tints in light mode and deep shades in dark mode. Every EVision accent built on them (icons, coloured figures, bars) washed out on white and disappeared on dark cards.
    - `evision.css` now uses explicit accent colours for light and dark.
    - This affects every EVision page, not only NOC.
  - **NOC Dashboard in tabs:** Live complaints (with the open-cut count), Performance and Employee sheet.
    - The last tab is remembered.
    - Performance and Employee sheet load when they are first opened.
  - **Performance redesigned:**
    - It opens with a carry-forward strip (opening + received − closed = pending, the NOC sheet's own rule) and the In/Out SLA split.
    - Quick ranges (This month / Last month / Last 3 months).
    - The team table shows SLA bars.
    - Time to close is one split bar with a legend.
    - Busiest days are grouped by month.
    - Labels are in sentence case and chart colours follow the theme.
  - **Reports restyled:**
    - Shared cell colours (`evision.noc_formatter`): In SLA green, Out of SLA red, pending amber, zeros shown as "–".
    - Shared scope filters (`evision.noc_scope_filters`).
    - Short column names.
    - Pending / Unique Cut Summary team-wise and Major Outage Closure are trees (day or month rows with their teams under them).
    - Readable chart labels. The SLA/TAT chart is split by the first row key that has more than one value.
  - **Complaint Information form in tabs:** Complaint / Location / Assignment / Closure & SLA. Time & SLA is no longer collapsed.
  - **Bug fix:** `frappe.datetime.month_start()` ignores its argument, so "last 3 months" defaults (dashboard quick range and Major Outage report) used this month. They now use moment.
- **Reason:** User's requests: the dashboard and reports "don't look good", and asked for tabs on the dashboard and the complaint form.
- **Files or modules affected:**
  - `public/css/evision.css`, `public/js/evision.js`, `hooks.py` (`EV_ASSET_VERSION` 20261126c)
  - `emp_tracking/page/noc_dashboard/noc_dashboard.js`, `noc_reports.py` (`kpis.opening`)
  - `emp_tracking/report/noc_*` (.py / .js)
  - `doctype/complaint_information/complaint_information.json` (4 Tab Breaks; the diff only adds them) and `.py` (file history)
- **Testing (newsite.local, on the server):**
  - `py_compile` and `node --check` passed. `bench migrate` passed, and the four Tab Break fields are in the DocType.
  - Reviewed in headless Chromium screenshots (logged in as Administrator):
    - the dashboard's Live and Performance tabs, in light and dark mode;
    - Pending Summary (team-wise tree), SLA TAT Summary, Major Outage Closure and Unique Cut Master;
    - a closed complaint's form with its tabs.
  - The quick range and tab buttons worked when clicked in that browser.
- **Not tested:** A real user's browser and phone-width layouts. The Employee sheet tab with an employee picked.
- **Pending items:** As in the entry below (missing workbook complaints, Unique Cut grouping).

## 2026-11-26: NOC reports and dashboard laid out like the NOC report workbook

- **Summary:**
  - Five new Script Reports. Each one is a tab of the client's NOC workbook:
    - **NOC Pending Summary** (PENDING SUMMARY; with "Team Wise", TEAM WISE PENDING SUMMARY)
    - **NOC Unique Cut Summary** (UNIQUE CUT TEAM SUMMARY)
    - **NOC Unique Cut Master** (UNIQUE CUT MASTER)
    - **NOC Major Outage Closure** (MAJOR OUTAGE CLOSURE)
    - **NOC SLA TAT Summary** (the ALL TEAM SUMMARY pivots; "Rows" picks the pivot layout)
  - All five are in a new "NOC Reports" section of the NOC Helpdesk menu.
  - The NOC Dashboard has a new **Performance** section, with From / To / Team filters. It shows KPI tiles, a daily received / closed / pending chart, a team-wise table, TAT buckets and the major outage days. It also has a "NOC Reports" button menu that opens each report with the same dates.
  - Every number comes from one module, `emp_tracking/noc_reports.py`, so the dashboard and the reports always agree. The rules are copied from the workbook's LOGIC / CUT LOGIC notes.
  - New field **Unique Cut** on Complaint Information. If left blank, it is set to the Complaint Code. The NOC import fills it from UNIQUE CUT.
  - Patch `backfill_unique_cut` filled it for the existing complaints from their "Unique cut:" detail line, then the code, then the name.
- **Reason:** User's request ("this is how you have to show dashboard and … reports"), with the NOC workbook as the layout.
- **Default scope = the workbook's scope:** own teams only, RFO "Own Fiber Issue" only, no terminations. Checked against the workbook: 3,555 of the 3,576 complaints in both are Own Fiber Issue. Both scope checks can be switched off in every report.
- **Differences from the workbook (on purpose):**
  - The first day's opening carry-forward is the real backlog. The workbook started from 0.
  - Days ≥ 3 are labelled "3+ Days". The workbook says ">3 Days" for 3 days too.
  - A Closed complaint with no Team SR closed time counts at its Company close time. With neither time it is left out (46 imported 2025 complaints).
  - The workbook's PRESENT TEAM COUNT / AVAILABLE SPLICER were typed by hand. The report shows "Splicers Working", counted from the complaints.
- **Files or modules affected:**
  - `emp_tracking/noc_reports.py` (new)
  - `emp_tracking/emp_tracking/report/noc_*` (5 new reports)
  - `emp_tracking/emp_tracking/page/noc_dashboard/noc_dashboard.js`
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.{json,py}`
  - `emp_tracking/noc_complaint_import.py`
  - `emp_tracking/patches/backfill_unique_cut.py`
  - `emp_tracking/patches.txt`
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (menu)
- **Testing (newsite.local, on the server):**
  - `py_compile` passed for every changed Python file. `node --check` passed for every JS file. All JSON files parse.
  - `bench migrate` passed. The patch ran: no empty Unique Cut is left, and 506 differ from the Complaint Code. All 5 reports exist, and the NOC Helpdesk menu shows the NOC Reports section.
  - All 5 reports ran for April 2026, in 0.1–0.4 s each.
  - Against the workbook's PENDING SUMMARY:
    - 2 Apr (77 / 31) and 5 Apr (24 / 57) received / closed match exactly. 1, 3 and 4 Apr are within 1–4.
    - Closing pending on 30 Apr is 8, as in the workbook.
  - `get_performance` returns in 0.2 s.
- **Not tested:** The reports and the dashboard section in a browser (layout, chart, buttons).
- **Pending items:**
  - 462 complaints in the workbook (April–September 2026) are not in the app, so app totals are lower than the workbook's.
  - The app's Unique Cut mostly equals the Complaint Code, while the workbook groups about 15% of SRs into shared cuts. Until those are imported, cut counts ≈ SR counts.
  - The dashboard opens on the current month. newsite.local has no complaints after 2026-10-27, so it shows zeros until the dates are changed.

## 2026-11-26: Separate workspace icons for OverHead Project and NOC (NOC tile renamed "NOC Helpdesk")

- **Summary:**
  - Each module tile now writes its own Frappe 16.54 `Sidebar` ("shell") through the new `make_shell()` in `make_navigation()`. Each one has its own header icon and menu:
    - OverHead Project: `radio-tower`
    - Emp Tracking: `dashboard`
    - NOC Helpdesk: `monitor-cog`
  - The NOC tile is renamed **NOC Helpdesk** (`NOC_TILE`). The old "NOC" Desktop Icon, archived Workspace Sidebar and Sidebar are deleted through `OLD_SIDEBARS`.
  - The NOC desk tile picture is renamed to `noc_helpdesk.svg` (solid and subtle) and recoloured orange (`#EA580C`). It was the same purple as EVision.
- **Reason:**
  - User's request: OverHead Project and NOC showed the same workspace icon.
  - Cause: Frappe 16.54's migration merged the "OverHead Project", "Emp Tracking" and "NOC" sidebars into one `Sidebar` called "Emp Tracking" (see its `merged_from`). All three tiles therefore showed its single "dashboard" icon.
  - Why the rename: a shell's name is its URL segment, and `/desk/noc` already belongs to the NOC DocType. With a shell named "NOC", routes would be read as NOC records.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`
  - `emp_tracking/emp_tracking/page/workforce_dashboard/workforce_dashboard.js` (`OH_SIDEBARS`)
  - `emp_tracking/public/icons/desktop_icons/{solid,subtle}/noc.svg` → `noc_helpdesk.svg`
- **Testing (newsite.local, on the server):**
  - `py_compile` passed for `setup.py`. `node --check` passed for `workforce_dashboard.js`.
  - Before the change, the merged "Emp Tracking" sidebar items were backed up to `~/backups/sidebar_emp_tracking_items_2026-11-26.tsv`.
  - Ran `make_navigation()` with `frappe.flags.in_migrate` set, as `after_migrate` would. The boot `module_sidebars` then had three shells:
    - Emp Tracking (`dashboard`, Dashboards)
    - OverHead Project (`radio-tower`, FTTH / Fiber Store / Network / Teams & Vendors)
    - NOC Helpdesk (`monitor-cog`, Complaints)
  - The "NOC" Desktop Icon, Workspace Sidebar and Sidebar are gone. "NOC Helpdesk" exists. No new Error Log entries.
- **Follow-up (same day): tiles added to saved desk layouts**
  - The new tiles were still missing from the desk home. Frappe 16.54 draws only what a user's saved Desktop Layout lists, and never appends icons created later. Administrator's layout (saved 2026-11-24) had "Emp Tracking" only.
  - New `add_desk_icons_to_saved_layouts()` runs from `keep_only_desk_icons()` after every migrate. It adds each missing `DESK_ICONS` tile as a visible entry after "Emp Tracking" and drops a stale "NOC" entry. The user's other entries, their order and their hidden flags are left alone.
  - Before the change, Administrator's layout was backed up to `~/backups/desktop_layout_administrator_2026-11-26.json` on the server.
  - Ran it on newsite.local: the layout went from 42 to 45 entries, and the visible top level now has Emp Tracking, OverHead Project, NOC Helpdesk and EVision. A second run changed nothing. `py_compile` passed.
- **Not tested:** The desk home, sidebar header and tile clicks in a browser.
- **Pending items:**
  - Outside `bench migrate`, Frappe 16.54 refuses writes to the archived Workspace Sidebar. A plain `bench execute ...make_navigation` therefore fails in `make_tile()`. `after_migrate` works.
  - The `Sidebar` writes also need developer mode or migrate.
  - EVision has no Sidebar of its own, because the Module Def "Evision" blocks that title. Its tile behaves as before.

## 2026-11-25: Milestone tile removed from the desk home

- **Summary:** "Milestone" was taken out of `DESK_ICONS`. `keep_only_desk_icons()` now hides its desk tile, like every other non-EVision icon. Only the tile is hidden: milestone_app (BNI Milestone) and its data stay installed.
- **Reason:** User's request. Milestone belongs to milestone_app (BNI) and is not an EVision module. It was on the desk home only because it was in the keep list since 2026-10-29.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`.
- **Testing (newsite.local):**
  - `py_compile` passed.
  - `keep_only_desk_icons()` ran, and the cache was cleared.
  - The visible top-level tiles are now EVision, NOC, Emp Tracking and OverHead Project. Milestone has `hidden = 1`.
- **Follow-up (same day):**
  - The tile was still shown for Administrator. Administrator had a saved **Desktop Layout** (2026-11-24) in which Milestone was `hidden: 0`, and Frappe 16 draws the desk home from that saved layout.
  - Only the Milestone entry in that layout was set to `hidden: 1`. This was a data change on newsite.local, with no code change.
  - Checked afterwards: it reads `hidden = 1`. It is the only Desktop Layout on the site.
- **Not tested:** The desk home in the browser.
- **Pending items:**
  - `keep_only_desk_icons()` does not update saved Desktop Layouts. A user who saved an arrangement before an icon was hidden keeps seeing that icon until they reset their layout.
  - To show Milestone again, put "Milestone" back in `DESK_ICONS`, set the icon's `hidden` to 0, and unhide it in the user's layout.

## 2026-11-25: Weekly Shift Roster tool

- **Summary:**
  - New **Weekly Roster** button on the Shift Assignment list. The dialog takes:
    - employees;
    - a shift rotation (1 or more Shift Types, in order);
    - a start date (defaults to next Monday);
    - a number of weeks (1–26).
  - **Preview** shows the plan. **Create** makes one submitted Shift Assignment per employee per week.
  - Week *i* gets rotation row *i mod n*. With one row, the employee gets the same shift every week.
  - A week is **skipped** if the employee already has an active submitted Shift Assignment that overlaps it. It is also skipped if the employee is not Active. Existing assignments are never changed, so running it again is safe.
  - Each week is created in its own savepoint. A failed week is shown as "Failed" with the error, and the weeks before it are kept.
  - HRMS's own list `onload` ("Shift Tools" button) is kept.
- **Reason:** HRMS 16.53.0 has no Shift Assignment Schedule. Before this, a different shift each week had to be entered by hand, one assignment per week. User asked for a weekly roster tool.
- **Files or modules affected:** `emp_tracking/shift_roster.py` (new), `emp_tracking/public/js/shift_assignment_list.js` (new), `emp_tracking/hooks.py` (`doctype_list_js`).
- **Testing (newsite.local, on the server):**
  - `py_compile` passed for `shift_roster.py` and `hooks.py`. `node --check` passed for the JS.
  - Ran `create_weekly_roster` on demo employee HR-EMP-00066 in one transaction, rolled back afterwards. The Shift Assignment count was 5 before and 5 after.
    - Dry run, 6 weeks: the 4 existing demo weeks were Skipped, and weeks 5–6 were To Create.
    - Real run with JSON arguments (as the browser sends them): 2 created (Office, then Field), 4 skipped.
    - Re-run with the same input: 0 created, 6 skipped.
    - Empty employees, an unknown Shift Type and 99 weeks were all rejected with clear messages.
  - `bench --site newsite.local clear-cache` was run.
- **Not tested:**
  - The dialog in the browser.
  - The "Failed" path: no HRMS validation error was produced in the test.
  - A non-Administrator user's permissions.
- **Pending items:** Try the button in the browser. The demo records (employee HR-EMP-00066 and HR-SHA-26-11-00002 … 00005) are still on newsite.local and can be removed when no longer needed.

## 2026-11-24: FTTH Work Order tests fixed; New Project removal keeps a backup

- **Summary:**
  - `test_ftth_work_order.py`: `setUp` now creates the Field Staff "Test Manager" before the GIS Node. GIS Node.area_manager is a Link to Field Staff, and the tests still passed plain text, so all 4 failed with `LinkValidationError`. They were already broken in the ftth_tracker app before the move.
  - `patches/remove_new_project.py`: new `backup_rows()`. Before anything is deleted, it writes every New Project row, its Fiber / Splicing team rows, comments and attachment list to `<site>/private/backups/new_project_backup_<time>.json`. If the file cannot be written, the patch stops and nothing is deleted. If there are no rows, it does nothing.
- **Reason:**
  - CI "Run Tests" still failed (in 2 seconds) after the stub clean-up.
  - The first deploy to the Frappe Cloud site (evision.mymagicerp.com, still on the old code) runs this patch. That site may hold real New Projects, unlike the 4 test rows on newsite.local.
- **Files or modules affected:** `emp_tracking/ftth/doctype/ftth_work_order/test_ftth_work_order.py`, `emp_tracking/patches/remove_new_project.py`.
- **Testing:**
  - The 4 FTTH Work Order tests passed on newsite.local, run in one transaction with commit disabled and rolled back. Before the fix they failed with the same error. Afterwards there were 0 test work orders and no ZZT node left.
  - `backup_rows()`:
    - It wrote nothing when the table is missing (newsite.local).
    - In a simulated run against the Area table it saved 175 of 175 rows. That test file was deleted.
- **Not tested:** CI (runs after the push); the patch on the cloud site.
- **Pending items:** Deploy on Frappe Cloud is done by the user (no access from here). Take a site backup there first.

## 2026-11-24: CI test run fixed (empty test stubs removed)

- **Summary:**
  - Removed the 24 auto-generated doctype test files that had no test methods (15 in Emp Tracking, 9 in FTTH).
  - `test_ftth_work_order.py` (4 real tests) now declares `IGNORE_TEST_RECORD_DEPENDENCIES` for its 10 linked doctypes.
- **Reason:** CI failed in "Run Tests" with `DocType Payment Gateway not found` before any test ran. For every doctype that has a test file, Frappe builds sample records by following Link fields. The chain went into ERPNext and ended at Payment Gateway (payments app, not installed in CI or on the bench). The stubs tested nothing, and the work order test makes its own GIS Node and IBD Team in `setUp`.
- **Files or modules affected:** 24 deleted `test_*.py` files under `emp_tracking/emp_tracking/doctype/` and `emp_tracking/ftth/doctype/`, and `emp_tracking/ftth/doctype/ftth_work_order/test_ftth_work_order.py`.
- **Testing:**
  - On the server, `py_compile` passed.
  - The 19 pure-Python tests (`test_performance`, `test_logic`, `test_linking`) passed.
- **Not tested:** The integration tests (including `test_ftth_work_order`) were not run locally. They insert records, so they were not run on newsite.local, and there is no throwaway test site. CI runs them.
- **Pending items:** None known. If CI still fails, the next step depends on its log.

## 2026-11-24: FTTH Tracker code moved into emp_tracking (module "FTTH")

- **Summary:**
  - The whole ftth_tracker app is now part of emp_tracking as module **FTTH** (`emp_tracking/ftth/`): 13 doctypes, the FTTH GIS Summary report, the FTTH Tracker workspace, number cards, dashboard charts, the importer, `logic.py`, `linking.py`, `install.py`, patches and tests.
    - DocType names did not change (FTTH Work Order, GIS Node, KMZ Route …), so all data and links stay as they are.
    - All `ftth_tracker.*` import and method paths were rewritten to `emp_tracking.ftth.*`. That includes the uses in `kmz_upload.py`, `kmz_map.py`, `ftth_stages.py` and the FTTH Work Order JS.
    - The `modified` time of every moved JSON was bumped, so migrate re-syncs it under the new module.
  - `hooks.py`:
    - `required_apps = ["ftth_tracker"]` removed.
    - New `before_install` / `after_install` (FTTH roles and FTTH Settings defaults).
    - FTTH roles added to `after_migrate`.
  - New patch `emp_tracking.ftth.patches.ftth_settings_defaults` fills FTTH Settings on sites that already had emp_tracking, such as Frappe Cloud.
  - CI now builds a version-16 bench and installs ERPNext and HRMS before emp_tracking.
  - **newsite.local:**
    - Backup taken first: `20261124_143510-newsite_local-database.sql.gz`.
    - The old patch names were marked done in Patch Log under their new names.
    - ftth_tracker was removed from the site's installed apps (`remove-from-installed-apps`, no data deleted), then migrate was run.
    - The leftover Module Defs "FTTH Tracker" / "FTTH Tracker (Custom)" were deleted. The FTTH Tracker Workspace Sidebar and Desktop Icon were pointed at the new module and app.
- **Reason:** ftth_tracker was never on GitHub (it existed only on the bench server), so CI and Frappe Cloud could not install emp_tracking, which required it. User asked to bring its code into emp_tracking.
- **Files or modules affected:**
  - `emp_tracking/ftth/` (new).
  - `emp_tracking/modules.txt`, `emp_tracking/hooks.py`, `emp_tracking/patches.txt`.
  - `emp_tracking/emp_tracking/doctype/kmz_upload/kmz_upload.py`, `emp_tracking/emp_tracking/page/kmz_map/kmz_map.py`.
  - `emp_tracking/ftth_stages.py`, `emp_tracking/public/js/ftth_work_order.js`, `emp_tracking/public/js/ftth_work_order_list.js`.
  - `emp_tracking/emp_tracking/report/performance_leaderboard/performance_leaderboard.py` (comment).
  - `.github/workflows/ci.yml`.
- **Testing:**
  - On the server:
    - `compileall` passed, and the importer, work order controller and new patch import.
    - The 12 FTTH unit tests (`test_logic`, `test_linking`) passed.
  - On newsite.local:
    - Migrate ran twice without errors.
    - Row counts of all 12 FTTH tables are the same before and after the move (e.g. 3012 work orders, 486 GIS Nodes, 27898 KMZ Points).
    - Every FTTH DocType, Report, Workspace, Number Card and Dashboard Chart is now module FTTH.
    - FTTH Work Order loads its controller from `emp_tracking.ftth`, and FTTH-33926 validates.
- **Not tested:**
  - CI (runs on GitHub after the push).
  - A fresh install, and Frappe Cloud.
  - Not opened in a browser.
- **Pending items:**
  - **OH.local** still has the separate ftth_tracker app (it has no emp_tracking), so `apps/ftth_tracker` stays on the bench for it. That copy no longer gets changes made in emp_tracking.
  - ftth_tracker's 11 uncommitted local changes were moved in as they were; its own repo was left untouched.

## 2026-11-24: HR / Payroll setup shipped with the app (no employee or payroll data)

- **Summary:**
  - New `emp_tracking/hr_setup.py`, run from `after_migrate`. It creates the HR setup saved in `emp_tracking/hr_setup/*.json` on any site where it is missing:
    - 25 Salary Components. Account rows are kept only when their company and account exist on that site.
    - 7 Leave Types.
    - 3 Salary Structures (RKBG Staff Monthly RA / RI / RIF). Each is submitted, and only created when its Company and all of its components exist.
    - HR Settings and Payroll Settings. Applied once per site (default `emp_tracking_hr_settings_applied`), so later edits there are kept.
    - The "RKBG IPTECH" Letter Head (not set as default). Its logo now points to `/assets/emp_tracking/images/rkbg_group_logo.png`, shipped in `public/images`.
  - Existing records are never changed, and a failed record is written to the Error Log without stopping the migrate.
  - Refresh the JSON from a site with `bench --site <site> execute emp_tracking.hr_setup.export_hr_setup`.
  - The 27 HR form and list settings made in Customize Form now ship as Property Setter fixtures (module set to "Emp Tracking", `HR_FORM_DOCTYPES` in hooks.py). They cover Attendance, Expense Claim, Leave Allocation and Leave Application naming series, Salary Slip and Payroll Entry list columns, track changes, and hidden accounting dimensions.
  - Both RKBG print formats were already app files and are unchanged.
- **Reason:** User asked to push all HR structure (print formats, salary structures, settings) to the repo without data. Plain fixtures were not used for masters and settings: they overwrite the record on every migrate, and a submitted Salary Structure whose Company is missing would stop the migrate.
- **Files or modules affected:**
  - `emp_tracking/hr_setup.py` (new).
  - `emp_tracking/hr_setup/` (new: `salary_component.json`, `leave_type.json`, `salary_structure.json`, `settings.json`, `letter_head.json`).
  - `emp_tracking/public/images/rkbg_group_logo.png` (new).
  - `emp_tracking/hooks.py` (`after_migrate`, `HR_FORM_DOCTYPES`, Property Setter fixture filter).
  - `emp_tracking/fixtures/property_setter.json`.
- **Testing:**
  - On the server, `py_compile` passed.
  - Import test on newsite.local, inside a transaction that was rolled back:
    - A renamed Leave Type, Salary Component and RA Salary Structure were created, and the structure was submitted.
    - An account row for a missing company was dropped.
    - A structure for a missing company was skipped.
  - `bench --site newsite.local migrate` ran without errors:
    - 27 HR Property Setters are in place.
    - The settings flag is set.
    - No "emp_tracking HR setup" entries are in the Error Log.
- **Not tested:** Not run on a second site (for example Frappe Cloud) where the records are actually missing.
- **Pending items:**
  - **RKBG Staff Monthly - RI will not import on another site.** Current HRMS (16.53) rejects its House Rent Allowance row, formula `round((BDA)*0.35)` with "Depends On Payment Days" on. BDA is already prorated by payment days, so HRA is prorated twice in months with absent days. The error lands in that site's Error Log. Fixing it (turning "Depends On Payment Days" off on that row) changes payroll, so it waits for HR's decision. RA and RIF pass.
  - Accounts of Salary Components and Structures must be set on a site whose companies or accounts differ.
  - Employee Type (`custom_employee_type`) on newsite.local: after this migrate its options are "Field Employee / Office Employee" (from the merged `setup.py`), but 77 employees hold "Office" and 2 hold "Field". Saving those employees will fail until the data or options are aligned.

## 2026-11-24: "RKBG Payslip Classic" print format, laid out like the Excel payslip

- **Summary:**
  - New standard Print Format **RKBG Payslip Classic** for Salary Slip. It copies the Excel payslip layout:
    - One bordered box with the logo, company name and address at the top.
    - Name / Emp Code, Date of Joining / Bank Name, Designation / Account No., Location / PF No., ESIC No., Present Days / PAN.
    - "Payslip for the month of October - 2026".
    - Earning & Reimbursements | Deduction & Recoveries, followed by two empty rows.
    - Total Earnings / Total Deduction, Net Pay, and "Amount In Words:- ... Only."
    - The company stamp under the box.
  - Components print with the sheet's short labels: Earned Basic + D.A., H.R.A, Local Conv., Prov. Fund, P. Tax, MLWF.
  - Amounts are rounded to rupees and printed as 52151.00.
  - Employer-only rows (PF Employer, ESIC Employer, Bonus, Net CTC Cost) are not printed.
  - The existing "RKBG Salary Slip" (modern layout) is unchanged.
  - New Company Custom Fields **Name on Payslip** (`custom_payslip_name`) and **Company Stamp** (`custom_company_stamp`). They are created in `after_migrate`.
  - **Data, same day:**
    - The RKBG Group logo the user sent is uploaded as the public file `/files/rkbg_group_logo.png`. It is set as Company Logo on RKBG IPTECH, AUTOTECH and INFRATECH (not SWSPL).
    - The RKBG IPTECH stamp is set as that company's Company Stamp, as the **private** file `/private/files/rkbg_iptech_stamp.png`, because it carries a signature. Frappe embeds private images into the PDF.
    - The stamp image the user sent did not reach the session's disk, so it was cropped from the user's Excel payslip screenshot. It is low resolution (149×132 px).
    - New Letter Head **RKBG IPTECH**, laid out like the sheet's header: logo on the left, then "RKBG IPTECH PVT. LTD." and the two address lines. It is HTML, not the default, and is not set on the Company.
    - RKBG IPTECH "Name on Payslip" is set to "RKBG IPTECH PVT. LTD.".
    - New Address "RKBG IPTECH-Billing" (Swasti Apartment, 2nd Floor, Opp SNDT / Karve Road, Erandwane, Pune 411004, Maharashtra), linked to the Company.
  - The payslip template prints the address in the sheet's two lines: line 1, then "line 2, city;pincode".
- **Reason:** User asked for the salary print format in the structure of their Excel payslip. The Company records hold only the short name ("RKBG IPTECH") and have no stamp, so the full legal name and the stamp needed a place to be stored.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/print_format/rkbg_payslip_classic/` (new).
  - `emp_tracking/payslip_print.py` (new).
  - `emp_tracking/hooks.py` (`after_migrate`).
- **Testing:**
  - On the server, `py_compile` and the JSON parse passed, and `bench --site newsite.local migrate` ran without errors.
  - The Print Format is in the DB as standard (module Emp Tracking), and both Company Custom Fields exist.
  - Rendered `Sal Slip/RKBG-MID-00002/00001` to HTML and PDF without errors.
    - Values checked: deductions 1800 + 200 + 4 = 2004, Net Pay 50147, and "Fifty Thousand One Hundred Forty Seven Only."
- **Not tested:**
  - The PDF was not looked at as an image, because no PDF-to-image tool was available.
  - Not opened in a logged-in browser.
  - Logo, address and stamp are empty on every company, so those parts were not seen printed.
- **Pending items:**
  - Logo and the IPTECH stamp are set (the PDF of an IPTECH slip has both images).
  - HR still to fill in:
    - Name on Payslip on all three companies.
    - The Company Stamp for AUTOTECH and INFRATECH.
    - A Company Address for each company.
  - A sharper scan of the stamp can replace the cropped one later.
  - Choose "No Letterhead" when printing, or the default letter head prints above the box.
  - Gross is the slip's exact total rounded, so it can differ by ₹1 from the sum of the rounded rows (Oct slip: rows 52150, total 52151). This is the same as "RKBG Salary Slip".
  - Not committed.

## 2026-11-23: PT by the Maharashtra rule, PF back on 15,000, October payroll redone; coloured attendance Excel

- **Summary:**
  - **Data, all three RKBG structures (RI / RA / RIF):**
    - Professional Tax now applies to women too. Men: 0 up to 7,500, 175 up to 10,000, 200 above. Women: 0 up to 25,000, 200 above. February is 300 instead of 200. The `gender == 'Male'` condition was removed and the rule moved into the formula.
    - PF on RI set back to `round(min(BDA, 15000) * 0.12)`. It had been edited on screen to 25,000.
  - **October payroll redone:**
    - HR-PRUN-2026-00001 / 00002 / 00003 were cancelled. HRMS cancelled and deleted their 17 slips and cancelled Journal Entry ACC-JV-2026-00001.
    - The cancelled runs are kept, because the cancelled JV links to them and cannot be deleted.
    - New runs HR-PRUN-2026-00005 (IPTECH), 00006 (AUTOTECH) and 00007 (INFRATECH) made 17 draft slips.
  - **Salary Formula Viewer** explains the new men / women PT rule in simple words.
  - **Employee Attendance Detail** has a new **Download Excel (Coloured)** button.
    - It calls whitelisted `download_xlsx` (HR / System Manager only) and builds the .xlsx with openpyxl.
    - Styling: navy header; status fills P green / A red / ½P orange / L blue / WO and H yellow; the weekly-off column shaded; Late / Early in red.
    - Layout: a thick border per employee block, frozen headers, landscape fit-to-width printing, and a legend.
  - **Simplified the same day** (user: too much, especially on a phone):
    - 3 rows per employee (Status, In, Out), with the name merged across them.
    - A late In or early Out is shown in red instead of separate Late By / Early By rows.
    - Totals: Present, Absent, Weekly Off, Work Hrs, Late Days.
    - One title line, no filter line or legend, softer colours, grid lines hidden.
  - **Then laid out like the biometric sheet**, same day, from the user's screenshot:
    - Title, date range, company and printed-on line, then one "Days" header row.
    - Per employee: an "Employee: code : Name" line with the month summary (Total Work Duration, Present, Absent, WeeklyOff, Leaves Taken, Late By Days, Early going By Days).
    - A 6-row block (Status, InTime, OutTime, Duration, Late By, Early By) with dotted inner lines and a thick outer border, in Arial 8.
    - Status A in red and WO in blue; the employee's weekly-off / holiday columns yellow in the rows below, even when the status is A.
    - The report rows now carry `_off_days` and `_early_days` for this; they are not shown on screen.
    - Checked on Minal's block: the same values and colours as the sheet.
- **Reason:** User's requests: PT ₹200, PF on 15,000 for now, and a proper coloured table when exporting the report (Frappe's Export writes plain cells).
- **Files or modules affected:**
  - `doctype/salary_formula_viewer/salary_formula_viewer.py`.
  - `report/employee_attendance_detail/employee_attendance_detail.py` and `.js`.
  - Data: Salary Structures RKBG Staff Monthly - RI / RA / RIF, the October Payroll Entries, Salary Slips and JV.
- **Testing:**
  - Site backup taken first (`20261123_153700-newsite_local-database.sql.gz`).
  - New slips: Minal PT 200, PF 1,800, net 40,075.06. Trushali (22,177) and Vijaya (25,000) have no PT. Men keep 200. Every PF is capped at 1,800.
  - The first redo attempt stopped on deleting a cancelled Payroll Entry. It rolled back fully (state re-checked) and was rerun without the delete.
  - Viewer text checked in the console. `py_compile` OK.
  - Coloured Excel built in the console for October / RKBG IPTECH; fills, borders, freeze panes and print setup were read back with openpyxl.
  - **Not tested in the browser:** the button, the download and the viewer screen.
- **Pending items:** the October slips are drafts again and need submitting (and the JV again) in the demo. The cancelled Payroll Entries and JV stay as cancelled records.

## 2026-11-23: Employee Attendance Detail report (biometric-style month grid)

- **Summary:** New Script Report **Employee Attendance Detail**.
  - **Layout:** for each employee, six rows (Status, In Time, Out Time, Duration, Late By, Early By) and one column per day of the month, plus totals: Present, Absent, Leave, Weekly Off, Work Hrs and Late Days.
  - **Filters:** Month, Year, Company, Employee, Department, Branch, Shift Start / End, Late / Early grace.
  - **Colours:** P green, A red, ½P orange, WO / H yellow, L blue.
  - **Data:** submitted Attendance (status, In / Out Time). Employee Checkins are used when an Attendance has no times. WO / H come from the Holiday List.
  - **Late / Early:** measured against the Attendance shift, then the employee's Default Shift, then the filter defaults 09:30–18:29 with 15 min late / 10 min early grace. These copy the biometric machine's "FS" shift.
  - Read-only.
- **Reason:** User's request: view the biometric "Monthly Status Report" data employee-wise in Frappe. HRMS's Monthly Attendance Sheet shows only the status.
- **Files or modules affected:** `emp_tracking/emp_tracking/report/employee_attendance_detail/` (`__init__.py`, `.json`, `.py`, `.js`).
- **Testing:**
  - Loaded with `frappe.reload_doc`, `py_compile` OK, `bench clear-cache`.
  - `execute()` run in the bench console for October 2026.
  - **Minal Mhatre:** every In / Out / Late By / Early By value for 1–16 Oct equals the biometric sheet. Totals also equal it: present 23, absent 4, weekly off 3, work 189:07, late days 10, early-going days 15.
  - **Trushali Jori:** present 22.5, absent 3.5, weekly off 4 and work 184:37 equal the sheet. Late days are 24 against 23, and early days 3 against 2.
  - All employees: 73 shown.
  - **Not tested in the browser** (filters, colours).
- **Pending items:**
  - "RKBG Holiday List 2026" has Weekly Off = Sunday but no holiday dates. The report shows Sundays as WO from the list's weekly-off day only when a month has no holidays; the list itself was not changed.
  - The machine's Duration and OT split is not copied: Duration here is out minus in.
  - No workspace shortcut yet.

## 2026-11-23: "RKBG Salary Slip" print format

- **Summary:** New standard Jinja print format **RKBG Salary Slip** for Salary Slip, in the Emp Tracking module. The template is a separate `.html` file, which Frappe reads for standard formats. It shows:
  - the company and the month;
  - employee details: code, designation, department, joining date, PAN, UAN/PF, ESIC, bank, IFSC, and the account number masked to its last 4 digits;
  - days in month, paid days and absent/LOP days;
  - Earnings (full month and earned) next to Deductions, with totals;
  - Net Pay in figures and words;
  - an "information only" line for employer contributions and CTC rows. These are rows marked "do not include in total" or statistical, so they are not mixed into pay.
  - Advance rows also show the Additional Salary Remarks.
- **Redesign, same day (user: "make professional salary slip"):** the layout is now a formal bordered payslip.
  - **Header:** company name and "PAYSLIP for the month of …". The Company Logo and the company's linked Address / GSTIN / phone / email are shown automatically once they are filled in; none are set today.
  - **Employee details:** a bordered grid that now also shows the Pay Period.
  - **Attendance row:** days in month, paid days, absent/LOP days, pay date and slip number.
  - **One combined table:** Earnings | Rate | Amount | Deductions | Amount, with a Gross / Total row.
  - **Net Pay band** with the amount in words.
  - **Employer Contributions & Benefits grid**, for information only.
  - **Signature lines:** employee and authorised signatory.
- **Rounding, same day:**
  - All amounts now print in whole rupees, using `frappe.utils.rounded`. This affects the print only; the slip keeps its exact values.
  - Checked on Minal's October slip: the rows add up to the printed gross 42,079, deductions are 3,004 and net is 39,075. In some months the rounded rows may differ from the printed total by ₹1–2.
- **Reason:** User's request: a good salary slip print format. HRMS's own "Salary Slip" format fails on this site with "Unknown column 'uan_number'".
- **Files or modules affected:** `emp_tracking/emp_tracking/print_format/__init__.py`, `print_format/rkbg_salary_slip/` (`__init__.py`, `rkbg_salary_slip.json`, `rkbg_salary_slip.html`).
- **Testing:**
  - Loaded on newsite.local with `frappe.reload_doc` (no full migrate).
  - Rendered Minal's October slip to HTML and to PDF (wkhtmltopdf 0.12.6) and checked the PDF by eye: layout, amounts and totals match the slip (gross 42,079.06, deductions 3,004, net 39,075).
  - PDF from the bench console needs the site URL to resolve. `newsite.local` does not resolve on the server, so the test used `host_name = http://127.0.0.1:8005` for that run only, not saved.
  - **Not tested:** printing from the browser.
- **Pending items:**
  - Not set as the default print format for Salary Slip (Customize Form → Default Print Format).
  - The letter head is not drawn by this format.
  - Bank / IFSC / ESIC show "-" where the Employee record is empty.

## 2026-11-23: Salary Advance deduction on the salary slip (like the Excel "Advance" column)

- **Summary:**
  - The existing deduction component **Advance** (ADV) is now linked to each company's **Employee Advances - RI / RA / RIF** account (data change on newsite.local, so the payroll Journal Entry can post it). A description was also added to it.
  - New `emp_tracking/payroll_advance.py`: `after_migrate` adds a **Remarks** custom field (`custom_remarks`) to Additional Salary, for notes like "3000 fooding" from the Excel. It is registered in `hooks.py`.
  - How to use it: add an Additional Salary (Employee, component Advance, amount, Payroll Date in the month, Remarks) and submit it. Then re-save the draft salary slip, or recreate the slips from the Payroll Entry.
- **Reason:** User's request: an advance option on the salary slip, like the "Advance" column in the attendance Excel (Nagpur - MDPE sheet).
- **Files or modules affected:** `emp_tracking/payroll_advance.py` (new), `emp_tracking/hooks.py`. Data: Salary Component "Advance" (accounts, description), Custom Field "Additional Salary-custom_remarks".
- **Testing:**
  - On newsite.local, Advance ₹3,000 for Minal (October): after submitting the Additional Salary, the draft slip was unchanged until it was saved again. After the re-save it showed Advance 3,000 and net pay was ₹3,000 lower. The test was rolled back and the slip is back to net 40,275.06.
  - The same re-save also changed PF from 1,800 to 3,000. This is because of the PF formula edit `min(BDA, 25000)` made from the screen today on "RKBG Staff Monthly - RI"; it is not part of this change.
  - `after_migrate` was run in the bench console: the field was created and the column exists. Then `bench clear-cache`.
  - **Not tested:** the browser form, and payroll Journal Entry submit with an Advance row.
- **Pending items:**
  - "Advance / Petrol Amount" (APA) has no accounts yet.
  - Remarks show on Additional Salary only, not on the printed slip.
  - The full Employee Advance flow (pay first, recover through salary) is available in HRMS but not set up.

## 2026-11-23: Salary Formula Viewer (salary structure formulas in simple words)

- **Summary:** New single DocType **Salary Formula Viewer** with child table **Salary Formula Row**. Choose a Salary Structure plus an example gross, variable pay and gender. Every component is then listed with:
  - the formula in simple words (e.g. "60% of Gross", "12% of Basic + DA (counted up to 15,000)");
  - its condition ("Only if Gross ≤ 21,000");
  - whether it is cut for absent days, and whether it is part of pay or information only (CTC break-up);
  - an example amount for a full month;
  - example totals: gross, deductions, net pay and CTC.
  
  It reads the live structure and saves nothing (save disabled), so it never goes out of date or changes payroll. Example amounts use HRMS's own formula evaluator (`hrms.payroll.utils._safe_eval` / `COMPONENT_EVAL_GLOBALS`, checked on HRMS 16.53.0), guarded by a fallback to `frappe.safe_eval` if those internal names change.
- **Reason:** User's request: a screen that shows the salary structure formulas, for the payroll demo and for HR.
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/salary_formula_viewer/` (json, py, js, `__init__`), `emp_tracking/emp_tracking/doctype/salary_formula_row/` (json, py, `__init__`).
- **Testing:**
  - `py_compile` and JSON parse on the server: OK.
  - Loaded on newsite.local with `frappe.reload_doc` for these two doctypes only, then `bench clear-cache`. A full `bench migrate` was **not** run, because the app-attendance change below is still waiting for its own migrate.
  - `load_formulas` run in the bench console on "RKBG Staff Monthly - RI" with gross 48,313, variable 2,843, Female (Minal's assignment). The example amounts equal the full-month amounts on her October slip: Basic + DA 28,988, HRA 10,146, Education 3,836, PF 1,800, LWF 4, Net CTC 55,844. A second check with gross 18,000, Male gave ESIC 135 and PT 200, so the conditions apply.
  - **Not tested in the browser** (form, buttons, read-only table).
- **Pending items:** Simple-words text covers the patterns in the RKBG structures; other formulas show with component names in place of abbreviations. No workspace link yet: open it from the search bar.

## 2026-11-23: Attendance from mobile-app punches; one "punch from anywhere" setting

- **Summary:**
  - **Attendance from app punches (new `emp_tracking/app_attendance.py`):** uses HRMS's own Auto Attendance, no HRMS code changed.
    - New Mode of Attendance option **"Mobile App"** (fixture). Only employees with this mode get automatic attendance (user's decision).
    - `after_migrate` creates two Shift Types once (never overwritten afterwards):
      - **Office 09:30-18:30 (Mobile App)**: punches 08:30–21:30 count.
      - **Field 12 Hours (Mobile App)**: riders, splicers and maintenance staff. They work 12 hours from their own punch-in, so any punch between 00:00 and 23:59 counts.
    - Both shifts: Auto Attendance on, HRMS updates "Last Sync of Checkin" itself, IN/OUT taken from the app's log type, **Present if punched in** (no half-day / absent hour thresholds, user's decision), and Absent on working days without a punch from the day the shift is created ("Process Attendance After" = creation date, so no past dates are marked).
    - `after_migrate` gives active "Mobile App" employees without a Default Shift the right one. Employee `before_save` (doc_events) does the same when HR sets the mode, and clears our shift when the mode is changed to something else. Field shift = designation contains Rider / Splicer / Maintenance, or leader of an active Maintenance Team. HR can still change Default Shift by hand.
  - **One setting instead of two:** "Allow Punch From Anywhere" (checkbox, 2026-10-21) is retired. `overrides/employee_checkin.py` now skips the Shift Location radius when **Punch-In Location = "Anywhere"**, the field the mobile app already uses. On migrate, `setup.retire_allow_punch_from_anywhere()` gives ticked employees "Anywhere" (only RKBG-MID-00011, already "Anywhere"), then deletes the checkbox custom field. Punch-In Location label fixed ("Punch- In" → "Punch-In") and given a description.
- **Reason:** User's requests: app punch in/out should count as attendance for payroll (Payroll Settings already use Attendance); the Employee form had two settings for the same thing.
- **Files or modules affected:** `emp_tracking/app_attendance.py` (new), `emp_tracking/hooks.py` (after_migrate, Employee before_save), `emp_tracking/overrides/employee_checkin.py`, `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`, `emp_tracking/fixtures/custom_field.json` (Mode of Attendance, Punch-In Location).
- **Testing:**
  - `py_compile` on the changed Python files: OK. `custom_field.json` parses as valid JSON.
  - Field-shift rule checked on the site's designations (Rider, Splicer, Rider / Splicer, O&M managers → 12-hour; Office Assistant, Noc Executive, Field Engineer, Team Lead → office).
  - HRMS 16.53.0 source read to confirm the Shift Type field names, `auto_update_last_sync`, and that default-shift employees are processed.
  - **Not run:** `bench --site newsite.local migrate` (no shell access to the server from this session), so the shifts, the "Mobile App" option and the checkbox removal are not on the site yet. Nothing tested in the browser or by the hourly job.
- **Pending items:**
  - Run `bench --site newsite.local migrate`, then set Mode of Attendance = "Mobile App" on the employees who use the app.
  - Company SWSPL has no default Holiday List: "Mobile App" employees there would be marked Absent on Sundays and holidays.
  - Field shift: a punch-out after midnight is counted on the next day.
  - Not implemented: automatic punch-out after 12 hours.

## 2026-11-21: Leave setup, 15 leaves a year (office carried forward, field encashed)

- **Summary:**
  - **HR's rule (2026-11-21):** 15 leaves a year and no other leave types. For field employees the balance is encashed; for the others it is carried forward.
  - **User's choices:** leave year Jan–Dec; all 15 credited at the start of the year; unlimited carry-forward; encashment per day = Gross / 30.
  - **App code:** new hook `overrides/salary_structure_assignment.py` (`before_validate`). It fills the standard field "Leave Encashment Amount Per Day" with `base / 30` when that field is blank. HR can still type another value.
  - **Site data on newsite.local** (one-time script, not part of the app):
    - Salary Component **Leave Encashment** (LENC).
    - Leave Types:
      - **Annual Leave - Office**: max 15, carry forward, no limit;
      - **Annual Leave - Field**: max 15, encashable, earning component Leave Encashment.
    - Leave Policies HR-LPOL-2026-00001 (office) and HR-LPOL-2026-00002 (field), 15 days each.
    - Leave Periods 2026 for RKBG IPTECH / AUTOTECH / INFRATECH (HR-LPR-2026-00001..3).
    - 17 submitted Leave Policy Assignments (HR-LPOL-ASSGN-00001..17). Each creates a 15-day allocation:
      - 2 field: RKBG-MID-00001, RKBG-MID-00008;
      - 15 office.
    - "Leave Encashment Amount Per Day" set on the 3 submitted Salary Structure Assignments, where it was blank: 1,796.27 / 1,610.43 / 1,609.03.
- **Reason:** HR confirmed the company leave rule. HRMS takes the per-day encashment from each employee's Salary Structure Assignment. The salary structures are shared by employees with different Gross, so the amount has to come from each assignment's own Gross.
- **Files or modules affected:** `emp_tracking/overrides/salary_structure_assignment.py` (new), `emp_tracking/hooks.py` (doc_events). Site data as listed above.
- **Testing:**
  - The setup script was first run with rollback, then committed. All 17 allocations show 15 new leaves.
  - Hook checked in `bench console` without saving: base 30,000 with a blank rate gives 1,000; a typed 999 is kept.
  - `bench clear-cache` was run.
  - Not tested in the browser: a Leave Application, the year-end carry-forward, or a Leave Encashment to Additional Salary.
- **Pending items:**
  - **Leave already taken in 2026:** the 15 days are the full 2026 allowance, so leave already taken in Jan–Nov 2026 must be entered or the balances adjusted.
  - **Leave approvers:** HR Settings requires a leave approver on each Leave Application, and none of the 17 employees has one yet. Approvers need user logins.
  - **2027 periods:** make 2027 Leave Periods, then assign policies with "carry forward" ticked for office staff. For field staff, create Leave Encashment at year end; it posts as Additional Salary.
  - **Accounts:** the Leave Encashment component has no expense account yet. This is the same open item as the other payroll accounts.
  - **Field staff list:** only employees with Employee Type / Work Type = Field (2 today) get the encashable leave type. Mark other field staff before assigning their policy.

## 2026-11-20: DEMO attendance for the two field employees, June 2026 (site data, no app code)

- **Summary:** For a demo, the user asked for attendance that matches the field staff's full pay. Two submitted HRMS **Attendance Requests** (reason "On Duty", 01–30 June 2026, holidays included) were created:
  - HR-ARQ-26-11-00001 for RKBG-MID-00001 Dasharath Yewale;
  - HR-ARQ-26-11-00002 for RKBG-MID-00008 Amol Jagdale.

  Each request created 30 "Present" Attendance records linked to it. The explanation on both says **"DEMO DATA … Not real attendance."**
- **Reason:** The draft June slips pay these two in full, and the demo should show attendance that agrees with that pay.
- **Files or modules affected:** None in the app. Site newsite.local: Attendance Request (2), Attendance (60), Salary Slip (2 drafts re-saved).
- **Testing:** 30 Present records per employee. After re-saving, both draft slips still show 30 / 30 days, with net 51,884 and 46,267.
- **Pending items:** This is not real attendance. Cancel both Attendance Requests before real payroll, which also cancels the 60 attendance records they made, and enter real field attendance (mobile check-in or On Duty requests).

## 2026-11-20: Field staff no longer paid by eSSL machine attendance (site data, no app code)

- **Summary:** The user confirmed that Dasharath Yewale (RKBG-MID-00001) and Amol Jagdale (RKBG-MID-00008) are field employees.
  - Their 60 imported June 2026 eSSL Attendance records (30 each) were **cancelled**, not deleted. Payroll counts unmarked days as present, so they are paid in full.
  - Both were set to Work Type = Field and Employee Type = Field.
  - Their draft June slips were recalculated: 30 / 30 days, net 51,884 and 46,267, the same as the payment sheet.
  - Minal Mhatre (RKBG-MID-00005, office) keeps her attendance cut: 24.5 / 30 days, net 37,651.61.
- **Reason:** The user asked why the slips differed from the payment sheet. The sheet pays a full month, while the slips cut pay for days not punched on the office eSSL machine, which field staff don't use daily.
- **Files or modules affected:** None in the app. Site newsite.local: Attendance (60 cancelled), Employee (2), Salary Slip (2 drafts recalculated).
- **Testing:** Gross, deductions, net pay and every CTC row of both recalculated slips equal the payment sheet: 53,888 / 2,004 / 51,884 / 61,929 and 48,271 / 2,004 / 46,267 / 55,798.
- **Pending items:**
  - When the eSSL machine is connected live, field staff must not get automatic attendance from the office shift. Their attendance should come from the mobile check-in or leave applications.
  - Other field employees among the 16 matched machine users have not been identified.

## 2026-11-20: June 2026 draft salary slips (site data, no app code)

- **Summary:**
  - The 3 Salary Structure Assignments (RKBG-MID-00001 / 00005 / 00008) were cancelled and amended to start **2026-06-01** instead of 2026-11-01 (a date chosen at setup, not by the user), with the same structure, Gross and Incentive.
  - Draft Salary Slips were created for 01–30 June 2026. Payment days come from the imported eSSL attendance (payroll based on Attendance; half day = 0.5; weekly offs paid).

  | Employee | Payment days / 30 | Gross | Deductions | Net |
  |---|---|---|---|---|
  | RKBG-MID-00001 | 5.5 | 9,879.46 | 915 | 8,964.46 |
  | RKBG-MID-00005 | 24.5 | 39,455.61 | 1,804 | 37,651.61 |
  | RKBG-MID-00008 | 2.5 | 4,022.57 | 494 | 3,528.57 |

- **Reason:** The user asked for salary slips. June is the only month with attendance on the site, and November is not over.
- **Files or modules affected:** None in the app. Site newsite.local: Salary Structure Assignment (3 cancelled, 3 amended), Salary Slip (3 drafts).
- **Testing:**
  - Amounts were checked by hand. Gross = rate × payment days ÷ 30 (e.g. 48,313 × 24.5 ÷ 30 = 39,455.6). PF = 12% of earned Basic + DA capped at 15,000 (711 / 1,800 / 290). PT 200 for men, LWF 4.
  - **Not done:** submitting the slips, a Payroll Entry, and printing.
- **Pending items:**
  - PT and the ESIC threshold use the monthly rate, not the salary earned in the month. In short months Maharashtra PT would be 175 below 10,000 earned.
  - Leave With Wages (CTC side only) is not reduced in short months, unlike Bonus.
  - The deduction accounts must be set before submitting.
  - The other 14 employees have no salary assigned.

## 2026-11-20: eSSL attendance for June 2026 imported; employees linked to machine IDs (site data, no app code)

- **Summary:**
  - **Source:** the eSSL "Monthly Status Report (Detailed Work Duration)" for 1–30 June 2026, the file `ThumbPrint_report.xls` from the auto-milestone site's private files, with 42 machine users.
  - **Matching:** each machine user was matched by name (same first name, near-identical last name) to an **active** employee on newsite.local. 16 matched: 13 RKBG employees, plus SWSPL HR-EMP-00024 Amar Belapurkar, HR-EMP-00055 Pramod Kalvankar and HR-EMP-00059 Shyam Morale. Their eSSL user ID was written to **Attendance Device ID** (it was blank for all of them), so punches from the machine can be matched to the employee.
  - **Attendance:** 469 submitted Attendance records (84 Present, 22 Half Day, 363 Absent), with in/out time, working hours, late entry and early exit. P / WOP → Present, ½P / WO½P → Half Day (other half Absent), A → Absent. Weekly offs (WO) get no record.
  - **Payroll Settings:** "Payroll Based On" changed from Leave to **Attendance**, so absent days reduce pay. Unmarked days, including weekly offs, still count as present, as before.
- **Reason:** The user sent the eSSL attendance report and chose both: import the month, and link employees to the machine.
- **Files or modules affected:** None in the app. Site newsite.local: Employee (attendance_device_id), Attendance, Payroll Settings.
- **Testing:**
  - The parsed report was checked against eSSL's own summary line: the Present count (P + ½ × half days) is equal for all 42 users.
  - A dry run (rolled back) created 469 records without errors. After the real run, each of the 16 employees' present days on the site equal the eSSL summary (e.g. RKBG-MID-00005 21.5, RKBG-MID-00006 23, RKBG-MID-00013 18.5), and no record was skipped as an existing one.
  - HRMS's check-in API `add_log_based_on_employee_field` (matches on attendance_device_id) exists in this HRMS version.
  - **Not done:** connecting a machine, and a salary slip for June. Salary structures start 2026-11-01, so June attendance cannot go through payroll.
- **Pending items:**
  - 26 machine users are not on the site, so they got no attendance: Rohan Mhatre, Omkar Kangude, Abhishek Gaikwad, Aniket Baikar, Nitesh Pathak, Rushikesh Angre, Rahul Gangote, Rajesh Bhapkar, Shrikant Shewale, Sheetal Shimpi, Ashish Biradar, Sambhaji Kende, Atul Ghate, Vaishnavi Mahajan, Amrut / Prakash / Harilal Rathod, Sanjay Pawar, six "Solar" users, and the two Admin cards.
  - Live sync from the machine needs a program on a PC in the office network (e.g. Frappe's biometric attendance sync tool), an API user, and a Shift Type for the "FS" shift (about 09:30–18:30 from the report) with auto attendance. None of these is set up yet.
  - The one-time import script stays in the session scratchpad (`essl/essl_import.py`), and the server copies were deleted.

## 2026-11-20: Payroll structure from the "Payment calculation format" sheet (site data, no app code)

- **Summary:** HRMS payroll was set up on newsite.local to reproduce "Payment_calculation_format.xlsx".
  - **Salary Structures:** "RKBG Staff Monthly - RI / RA / RIF" (one per RKBG company), monthly, submitted.
  - **Earnings** (prorated by payment days):
    - Basic + DA = 60% of Gross; House Rent Allowance = 21% of Gross; Conveyance = 2,500.
    - Incentive = the assignment's *Variable*.
    - Education Allowance = Gross − the others (the balancing figure). Gross rate = the assignment's *Base*.
  - **Deductions:**
    - Provident Fund = 12% of Basic + DA, capped at 15,000.
    - ESIC = 0.75%, only when Gross ≤ 21,000.
    - Professional Tax: men only, Maharashtra slabs (nil up to 7,500, 175 up to 10,000, 200 above, 300 in February).
    - Labour Welfare Fund = 4.
  - **Employer / CTC rows:** shown on the slip with "Do not include in total", so they never change gross or net. PF Employer = 13% of capped Basic + DA; ESIC Employer = 3.25% (Gross ≤ 21,000); Bonus = 8.33% of Basic + DA; Insurance Policy = 1,140; LWF Employer = 13; Leave With Wages = Gross ÷ 24; ESIC Wages; Net CTC Cost = the sum.
  - **Amounts that change month to month, via Additional Salary:** Washing Allowance, Petrol & Other, Arrear, Advance, Income Tax, Advance / Petrol Amount.
  - **Components:** 18 new Salary Components. House Rent Allowance, Provident Fund, Professional Tax, Income Tax and Arrear already existed and were reused. Salary Component expense account "Salary - <abbr>" was set on the paid earnings.
  - **Assignments** for the 3 employees in the sheet, matched by UAN and date of joining, from 2026-11-01: RKBG-MID-00001 (Gross 53,888 / Incentive 3,670), RKBG-MID-00005 (48,313 / 2,843), RKBG-MID-00008 (48,271 / 3,670).
  - **Payroll Settings:** "Include holidays in total working days" turned on, so a month is its calendar days like the sheet (31 / 31). Holiday List "RKBG Holiday List 2026" (no holidays yet) was assigned to the 3 companies through Holiday List Assignment, which HRMS 16 requires for salary slips.
- **Reason:** The user asked for the payroll structure of this sheet.
- **Files or modules affected:** None in the app. Site newsite.local records: Salary Component, Salary Structure, Salary Structure Assignment, Holiday List, Holiday List Assignment, Payroll Settings. The one-time setup script stayed in the session scratchpad (`empimp/payroll_setup.py`), not in the app.
- **Testing:**
  - A dry run (rolled back) calculated December 2026 salary slips for the 3 employees.
  - Gross, total deductions, net, PF, PT, LWF, PF Employer, Bonus, Insurance, LWF Employer, Leave With Wages and Net CTC Cost match the sheet exactly for all 3 (net 51,884 / 46,509 / 46,267; Net CTC Cost 61,929 / 55,844 / 55,798).
  - The only difference: for RKBG-MID-00005 the sheet has Conveyance 2,499 / Education 3,837, and the structure gives 2,500 / 3,836 (same gross).
  - After the real run: 3 submitted structures, 3 assignments, 3 holiday list assignments, and no salary slips saved.
  - **Not done:** a Payroll Entry, a month with leave without pay or a mid-month joiner (proration), and printing a slip.
- **Pending items:**
  - Deduction components (PF, ESIC, PT, LWF, Advance, Income Tax) have no liability accounts yet. The accountant must set them before a Payroll Entry can post its journal entry.
  - Professional Tax follows the sheet and skips women. Maharashtra law charges women earning over 25,000 (200 / 300 in February), so this should be confirmed.
  - LWF 4 / 13 every month follows the sheet. Maharashtra LWF is normally deducted in June and December only.
  - Income Tax is entered manually (Additional Salary). HRMS can calculate TDS from an Income Tax Slab if wanted.
  - The other 14 employees need a Salary Structure Assignment with their Gross and Incentive rates.
  - "RKBG Holiday List 2026" has no holidays and ends 2026-12-31. Add the holidays, and a 2027 list before January payroll.
  - This was set up on newsite.local only. The production site needs the same setup.

## 2026-11-20: 17 employees imported from the employee sheet; Employee Master ID series fixed

- **Summary:** The 17 employees in "Copy of Employee Sheet Sample Data_Software.xlsx" were added on newsite.local: 15 RKBG IPTECH, 1 RKBG AUTOTECH, 1 RKBG INFRATECH.
  - **IDs and codes:** each keeps the sheet's Employee Master ID (RKBG-MID-00001 … 00016, 00119, 00124) and Employee Code (IPT-0001 …, AUT-0001, INF-0001). All filled sheet columns went into the new tabs.
  - **Reporting Person:** set for 9 employees. Shyam Arjun Morale is the existing employee HR-EMP-00059.
  - **Masters created:** Branch "Pune"; Departments "Operations & Maintenance", "Administration" and "Inventory & Stores" (RKBG IPTECH); 8 Designations. "Accounts / Finance" went into the existing "Accounts" department, and "Full Time" into the existing Employment Type "Full-time".
  - **Duplicates:** 9 SWSPL employees who are the same people (HR-EMP-00020, 21, 22, 23, 27, 30, 32, 60, 64) were set to **Inactive**, with a remark naming their new ID. They were not deleted. They were not set to "Left", because that needs a relieving date and none is known. Only Status and Remark were written, directly, because these old records lack DOB / gender / joining date and a full save is refused.
  - **Employee Master ID series:** the option was changed from `RKBG-MID-#####` (which named employees `RKBG-MID-#####00001`) to `RKBG-MID-`, and its counter was set to 124, so the next employee is RKBG-MID-00125. Re-exported to `fixtures/property_setter.json`.
- **Reason:** The user asked to fill in the employee details from the sheet, chose "create new and retire the old duplicates", and asked to fix the series.
- **Files or modules affected:**
  - `emp_tracking/fixtures/property_setter.json` (naming_series options)
  - Site newsite.local: Employee records, Branch, Department, Designation, Series
- **Testing:**
  - A dry run, rolled back at the end, inserted all 17 without errors.
  - After the real run, all 17 were compared with the sheet (code, company, full name, DOB, joining date, mobile, Aadhar, PAN, status) with 0 mismatches.
  - The 9 duplicates show Inactive with the remark.
  - Series: IPT- 16, AUT- 1, INF- 1, RKBG-MID- 124.
  - No employee is missing its tree position (lft), and no user accounts were created.
  - The one-time import scripts and the copy of the sheet rows were deleted from the server's `/tmp` afterwards.
  - **Not done:** opening the employees in a browser.
- **Pending items:**
  - "Rahul Bhaskar Gangote" (Reporting Person and leave approver for 5 employees) is not an employee or user on the site, so their Reporting Person is blank.
  - "Leaves will be approved by" is a link to a User. None of the named approvers has a login, so it was left blank for everyone.
  - Sheet columns that were empty stay empty (blood group, bank details, ESIC, insurance numbers, etc.). "NA" and "?" were treated as empty.
  - The misspelt department "Operationa & Maintenance - RI" already existed and was left as it is.
  - The Employee Master ID field still defaults to HR-EMP-; pick RKBG-MID- when adding an RKBG employee.

## 2026-11-20: Employee form in the 13 sections of the employee master sheet

- **Summary:** The Employee form now has one tab per section of "Employee Sheet Sample Data_Software", in the sheet's order:
  1. System Identification & Company Info
  2. Personal Information
  3. Contact & Communication Details
  4. Emergency Contacts
  5. Identity & Statutory Documents
  6. Organisational & Job Details
  7. Probation, Tenure & Lifecycle
  8. Previous Employment & Experience
  9. Banking & Statutory Compliance
  10. Insurance & Dependents
  11. Assets & Equipment
  12. Offboarding & Separation
  13. Remarks

  These are followed by **Login & Attendance** (User ID, attendance device, holiday list, shift, punch settings, approvers; kept because login, attendance and field tracking use them) and Connections.
  - Standard ERPNext/HRMS fields are reused and relabelled to the sheet's names wherever one exists. Examples: Probation End Date = `final_confirmation_date`, Work Location = `branch`, Last Working Day = `relieving_date`, Leaves will be approved by = `leave_approver`, Notice Period (Days) = `notice_number_of_days`. Previous employer, designation, salary and experience use the standard Previous Work Experience table.
  - 60 new Custom Fields were added for sheet columns with no standard field (Aadhar, licence, PF/ESIC, insurance and family members, assets, offboarding Yes/No fields, remark, and the tab, section and column breaks).
  - Fields not in the sheet are moved to a hidden tab and hidden, not deleted, so existing values and HRMS logic are unchanged.
  - "Show only when Salary Mode = Bank" was removed from the bank fields, and "show only when a provider is set" from Medical Insurance No.
  - Not added: Sr. No., Age, Days / Years Since Joining (calculated in the sheet), and Updated By / Last Updated On (Frappe records these itself).
- **How:** Everything was done through Frappe's **Customize Form** (`save_customization`, run once from `bench console`), so the result is only Custom Fields and Property Setters; no Employee code was added. The 64 custom fields made in Customize Form (60 new, plus Employee Code, Photo Needed?, Employee Type and Punch-In Location made earlier in the UI) and the 84 Employee Property Setters were given Module = Emp Tracking. They were exported as fixtures (`fixtures/custom_field.json`, `fixtures/property_setter.json`), so they are in git and reach Frappe Cloud on deploy. HRMS's own Employee fields, and Work Type / Allow Punch From Anywhere (created by `workforce_dashboard/setup.py`), are not in the fixtures.
- **Reason:** The user asked for the Employee form to show the sheet's fields section by section, using Customize Form and Property Setters with as little code as possible, and to hide fields that are not needed.
- **Files or modules affected:**
  - `emp_tracking/hooks.py` (two `fixtures` entries)
  - New: `emp_tracking/fixtures/custom_field.json`, `emp_tracking/fixtures/property_setter.json`
  - Site newsite.local: Employee Custom Fields and Property Setters
- **Testing:**
  - Before the change, all 27 Employee Custom Fields and 10 Property Setters were backed up to JSON (in the session scratchpad and at `/tmp/employee_customization_backup_2026-11-20.json` on the server).
  - Customize Form saved 196 fields (60 new).
  - The Employee meta, read back after a cache clear, shows the 13 sheet tabs + Login & Attendance + Connections with the fields above. All required fields (Employee Master ID, Company, First Name, Date of Birth, Gender, Date of Joining, Status) are visible.
  - `bench --site newsite.local migrate` ran without errors, and the layout was unchanged afterwards. The only new Error Log was a Data Import save (the known "section title row" sheet problem), not from this change.
  - **Not done:** opening the form in a browser, and saving an employee through the new tabs.
- **Pending items:**
  - Customize Form named the new fields from their labels, so a few have double underscores (e.g. `custom_laptop__pc_serial_no`). Users don't see this.
  - Future Customize Form changes to Employee get no module. Set Module = Emp Tracking on them and re-export these two fixtures, or the next deploy won't carry them.
  - Employment Type values in the sheet ("Full Time") don't match the existing records ("Full-time"), and Work Location ("Pune") needs a Branch record, before importing.
  - "Employee Type" (Office/Field, made in the UI) and the app's "Work Type" (Field/Office) look like the same thing. Both are kept; the user should pick one.

## 2026-11-20: Employee Code series per company (IPT / AUT / INF)

- **Summary:** A new Employee's **Employee Code** (`custom_employee_code`) comes from its company's **Employee Code Prefix**: RKBG IPTECH → `IPT-0001`, RKBG AUTOTECH → `AUT-0001`, RKBG INFRATECH → `INF-0001`. Each prefix has its own 4-digit counter.
  - The Employee ID ("Employee Master ID" naming series) is not changed. Companies with no prefix (SWSPL) get no automatic code.
  - The form fills the next code as soon as a company is picked. This is only a preview and does not use up a number. The final number is given on save (`before_insert`).
  - On save:
    - A blank code, a code with another prefix, or a code another employee already has gets the next number.
    - A free code with the right prefix (typed in, or from Data Import) is kept, and the counter moves up to it, so imported codes are never given out again.
  - The prefix is a new Custom Field on Company (`custom_employee_code_prefix`, after Abbreviation). `after_migrate` creates it and fills IPT / AUT / INF only where it is blank, so a prefix changed later is never overwritten.
  - The first version, earlier the same day, named the Employee ID itself IPT-####. It was replaced before any employee was saved with it, because the form's Employee ID is the separate "Employee Master ID" series.
- **Reason:** The user asked for employee codes to start with IPT-, AUT- or INF- depending on the company, and to see the code on the form when the company is picked.
- **Files or modules affected:**
  - New: `emp_tracking/overrides/employee.py`, `emp_tracking/public/js/employee.js`
  - `emp_tracking/hooks.py` (`doctype_js`, `doc_events`, `after_migrate`)
- **Testing:**
  - `py_compile` passed on the server, and `node --check` passed on `employee.js`.
  - `setup()` ran on newsite.local, then `clear-cache`. The three RKBG companies have AUT / INF / IPT, and SWSPL is blank. `get_hooks` lists the `before_insert` hook and `public/js/employee.js`.
  - In `bench console`, real `Employee.insert()` calls were made and then rolled back. Results:
    - Blank codes gave IPT-0001, IPT-0002, AUT-0001, INF-0001.
    - INF-0010 was kept, and the next INF employee got INF-0011. A lowercase "inf-0005" was saved as INF-0005.
    - A used IPT-0001 was replaced by the next number, AUT-0009 on an IPTECH employee was replaced by an IPT code, and SWSPL got no code.
    - The preview showed IPT-0001 / AUT-0001 / none for SWSPL.
    - After the rollback there were no IPT/AUT/INF Series rows.
  - **Not done:** the form in a browser, an import through Data Import, and a full `bench migrate`.
- **Pending items:** The "Employee Master ID" naming series option is `RKBG-MID-#####` (Property Setter on Employee `naming_series`). Frappe adds its own `.#####`, so IDs come out as `RKBG-MID-#####00001`. The option should be `RKBG-MID-` (or `RKBG-MID-.#####`). Not changed; waiting for the user's decision.

## 2026-11-17: KMZ Map: map blank on Frappe 16.54

- **Summary:** The KMZ Map page now loads Frappe's Leaflet map library itself (`frappe.require("leaflet.bundle.js")` and `.css`) before it draws the map. The filter options load at the same time.
- **Reason:** The user reported that the KMZ map was not visible. Frappe 16.54 (released 2026-10-27) no longer loads Leaflet with the desk; its own Geolocation field loads it on demand. The page called `L.map()` with `L` undefined, so no map was drawn.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/kmz_map/kmz_map.js`
- **Testing:** `node --check` passed. On the server, `assets.json` lists `leaflet.bundle.js` / `leaflet.bundle.css`, and `bench --site newsite.local clear-cache` ran. **Not done:** opening /app/kmz-map in a browser.
- **Pending items:** Manager Dashboard loads Leaflet from unpkg.com, so its maps don't need Frappe's copy. The Workforce Dashboard maps check `window.L` and show a plain list of locations when it is missing. They could use the same `frappe.require` if their maps should show.

## 2026-11-17: EVision tile back on the desk, next to the module tiles

- **Summary:** The desk home shows an **EVision** tile again, after OverHead Project, Emp Tracking and NOC (those three stay). Its sidebar has every module menu in one list: Dashboards, FTTH, Fiber Store, Network, Teams & Vendors, Complaints (19 links). It is seen by the same roles as the old EVision tile (`TILE_ROLES`). Frappe still hides links a user cannot open. It has its own purple "grid" picture icon.
- **Reason:** The user asked to show EVision on the workspace, alongside the three module tiles.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`EVISION_TILE`, `EVISION_MODULES`, `OLD_SIDEBARS`, `DESK_ICONS`, `module_tiles`, `make_navigation`)
  - `emp_tracking/emp_tracking/page/workforce_dashboard/workforce_dashboard.js` (`OH_SIDEBARS`)
  - New: `emp_tracking/public/icons/desktop_icons/{solid,subtle}/evision.svg`
- **Testing:**
  - `py_compile` and `node --check` passed.
  - `bench --site newsite.local migrate` ran on the server. It left no "rebuilding the desk menu" Error Log. A second migrate started by mistake hit the migrate lock and logged one Filelock error. The Helpdesk search-index Error Log comes from Helpdesk, not from this change.
  - The `EVision` Desktop Icon exists: not hidden, idx 3, 17 roles, and its sidebar has the 6 sections and 19 links above. `/assets/emp_tracking/icons/desktop_icons/solid/evision.svg` returns HTTP 200.
  - **Not done:** a look at the desk in the browser, and a login as a non-admin role.
- **Pending items:** Staff (Employee-only users) also see the EVision tile, as they did before 2026-10-29. Their sidebar only lists the links they can open. Users whose browser kept an old desk layout may need "Reset Desktop Layout" once.

## 2026-11-02: FTTH Work Order form: the layout the user chose

- **Summary:**
  - The top of the FTTH Work Order form now follows the layout the user picked from a screenshot:
    - **Header:** place name, then ID · WO · area · WO date. On the right, badges for the Stage (short name, coloured by who acts), the Status (only when it differs from the stage) and the Issue Type.
    - **Step card:** neutral circles (done = dark tick, current = ringed with its owner under it, upcoming = grey number). Under them a status bar: "Waiting on you: <stage>" (amber) when the viewer's role acts, else "Now with <owner>: <stage>". Completed is green, Cancelled red.
    - **"Check this work order"** box with FTTH Tracker's warnings.
    - **Network Link row:** shows the link, or "Create Network Link" for the Project Head once HOTO is done.
  - The form below is **flat again**: the per-section cards and grey page from earlier today are removed. It keeps calmer labels and read-only values as plain text.
  - The figure tiles in the header are dropped.
  - Complaint Information uses the same step card and status bar.
  - **Browser cache:** `evision.css` / `evision.js` are loaded with `?v=` (`EV_ASSET_VERSION` in `hooks.py`). Browsers kept the old files for up to 12 hours; the user's screenshots showed the desk without the new styles.
- **Reason:** The user sent a screenshot of the layout they want ("yeh wala layout") and said the stage list was missing on their form.
- **Files or modules affected:**
  - `emp_tracking/hooks.py`
  - `emp_tracking/public/js/evision.js` (`stepper` rewritten, `notice_html`, `hero_html`)
  - `emp_tracking/public/js/ftth_work_order.js` (`wo_hero`, `wo_notices`, `wo_stage_color`)
  - `emp_tracking/public/css/evision.css` (sections 3, 3b, 5)
- **Testing:**
  - **Local:** `node --check` on both JS files and `py_compile` on `hooks.py` passed.
  - **Visual (local):** headless Chrome screenshots of a mock FTTH Work Order form looked right in light and dark mode. The mock used Frappe 16's markup and compiled desk CSS, the real `evision.js` / `ftth_work_order.js` / `evision.css`, and work order FTTH-01836's real values.
  - **Server:** `bench --site newsite.local clear-cache` run; `get_hooks` lists the `?v=` paths, and both files return HTTP 200 with them.
  - **Not done:** not seen in a logged-in browser on the real form; the Complaint Information form wasn't checked.
- **Pending items:** check FTTH-33969 and a complaint in the browser after one reload.

## 2026-11-02: FTTH Work Order list: stage strip removed

- **Summary:** The stage pipeline strip above the FTTH Work Order list ("All 1,408 | Survey 0 | …") is removed, with its styles. The coloured Stage and Issue Type pills in the list columns stay.
- **Reason:** The user asked to remove the strip and keep the coloured stage pills.
- **Files or modules affected:** `emp_tracking/public/js/ftth_work_order_list.js`, `emp_tracking/public/css/evision.css`.
- **Testing:** `node --check` passed; `bench --site newsite.local clear-cache` run so the list script is reloaded. Not checked in a logged-in browser.
- **Pending items:** none.

## 2026-11-02: OverHead desk forms: summary header and card layout

- **Summary:**
  - **FTTH Work Order form, summary header** at the top of the stage tracker. It shows:
    - the place name, large;
    - a meta line with the ID, WO ID, area, GIS and WO date;
    - badges for the Issue Type (coloured as on the list) and "Has warnings";
    - key figure tiles: planning, survey and final distance, fiber used, and days from WO to RFS. Empty figures are left out.
  - **Card layout** on the FTTH Work Order and Complaint Information forms:
    - the form page is quiet grey, and each section is a white rounded card;
    - section titles are clearer, tabs calmer, field labels smaller and grey;
    - **read-only values are plain text** (empty ones show "—"), so the grey input boxes left on a card are exactly what that role can fill in.
  - **FTTH dashboard workspace (FTTH Tracker):** rounder number cards and charts, muted titles, larger figures. Scoped to that workspace only.
  - Desk only and upgrade-safe: CSS in `evision.css` (sections 3b, 5, 6) and form scripts in emp_tracking. No Frappe or FTTH Tracker files are changed. The card layout only applies to forms that call `evision.form_style()`. It depends on Frappe 16.33 form classes; if they change, the styling stops applying but the form keeps working.
- **Reason:** The user asked for the OH project to look simple and beautiful inside the desk, not as a separate portal.
- **Files or modules affected:**
  - `emp_tracking/public/css/evision.css`
  - `emp_tracking/public/js/evision.js` (`hero_html`, `form_style`, `stepper` `opts.hero`)
  - `emp_tracking/public/js/ftth_work_order.js` (`wo_hero`, `wo_issue_color`)
  - `emp_tracking/emp_tracking/doctype/complaint_information/complaint_information.js`
- **Testing:**
  - **Local:**
    - `node --check` passed on the three JS files and `py_compile` passed on `hooks.py` / `setup.py`; files are LF.
    - Headless Chrome screenshots of a mock FTTH Work Order form looked right in light and dark mode. The mock used Frappe 16's markup, the site's compiled desk CSS and the real `evision.js` / `ftth_work_order.js`, with work order FTTH-01836's real values from newsite.local.
  - **Server:**
    - `bench --site newsite.local migrate` passed.
    - `evision.css` and `evision.js` return HTTP 200, and `/oh` returns 404.
  - **Not done:**
    - Not checked in a logged-in browser on the real forms.
    - The FTTH Tracker workspace styling wasn't screenshotted at all.
- **Pending items:**
  - Hard-refresh the desk once (Ctrl+Shift+R). The CSS / JS are plain files without a build hash, so a browser may keep the old copy.
  - Check both forms and the FTTH dashboard in light and dark mode, and send a screenshot if anything looks off.

## 2026-11-02: OH Portal tried and removed (desk only)

- **Summary:** A separate frappe-ui app at `/oh` was built and migrated today, then removed on the user's word ("make in desk only"). Removed: `frontend/`, `emp_tracking/oh_portal.py`, `emp_tracking/www/oh.py` / `oh.html`, `emp_tracking/public/oh/`, the `/oh` route rule in `hooks.py` and the "OH Portal" desk menu link in `workforce_dashboard/setup.py`.
- **Reason:** The user wants the OverHead work to stay in the Frappe desk and only look better there.
- **Files or modules affected:** the files above; `hooks.py` and `setup.py` are back to their state before the portal.
- **Testing:** see the desk design entry below for the migrate run after the removal.
- **Pending items:** none for the portal.

## 2026-11-02: FTTH Work Order list: stage pipeline and clearer columns

- **Summary:**
  - **Fixed the title column:** names like "Ashiana Malhar Tower 8 And 9" showed raw `<span class="indicator-pill…` text. FTTH Tracker's list formatter adds a warning badge as HTML to the title, and Frappe 16 shows the title as plain text. The title is now plain text, and the warning shows as a red "!" in the Stage pill.
  - **Stage column:**
    - Short names ("AT & HOTO" instead of "AT & HOTO by Pro…"), with the full name on hover.
    - Coloured by who acts: Area Manager orange, Project Head blue, Fiber Team yellow, Splicing purple, Accounts cyan, Closed green, Cancelled red.
    - Still click-to-filter.
  - **Issue Type column:** coloured by meaning. Completed is green and WIP blue. Waiting on someone is yellow (mail approval, OLT, site location, details). Permission / access / local issues are orange. B End Not Evisions, Wrong WO and Cancelled are red.
  - **Final Distance column:** "110 m"; empty or 0 shows a muted dash.
  - **Stage pipeline strip** above the rows: All plus one chip per stage in process order, with counts under the current filters (Frappe's group-by count, so permissions apply). A click filters to that stage; a second click clears it.
  - Done from emp_tracking (`doctype_list_js`), which extends FTTH Tracker's list settings and keeps its status indicator and "Only with warnings" button. FTTH Tracker's files are not edited.
- **Reason:** The user asked to make the FTTH Work Order list better (screenshot of the dark-mode list with the raw HTML in the first row and truncated stage names).
- **Files or modules affected:**
  - New: `emp_tracking/public/js/ftth_work_order_list.js`.
  - Changed: `emp_tracking/hooks.py` (`doctype_list_js`), `emp_tracking/public/css/evision.css` (section 4).
- **Testing:**
  - **Local:** `node --check` and `py_compile` passed; files are LF.
  - **Visual (local):** headless Chrome screenshots of a mock list. It ran the real formatters and pipeline code with Frappe's desk CSS and the live stage counts (Survey 1,576, AT & HOTO 1,406, Cancelled 28, Billing 2). Light and dark mode looked correct. Frappe's own dark yellow / cyan pills were too bright, so ours get a soft tint.
  - **Server:** `bench migrate` on newsite.local passed. `doctype_list_js` is registered and the file returns HTTP 200. Live stage / issue counts came from `get_group_by_count` on newsite.local.
  - **Not done:** no look at the real list in a logged-in browser.
- **Pending items:**
  - The filter bar still shows 18 standard filters (3 rows). Trimming it would change the list for every role, so that waits for the user's choice.

## 2026-11-02: EVision design layer: one Sketch-style look, dark mode, stage trackers

- **Summary:**
  - **Shared design layer** `public/css/evision.css`, loaded on the desk through `app_include_css`. It follows Frappe's own Espresso design system, the one frappe-ui and the Sketch app (sketch.netchamp.dev/feed, the user's reference) use: neutral grays, quiet borders, medium-weight type, colour only where it means something. It defines `--ev-*` tokens mapped onto Frappe's `--surface-*` / `--ink-*` / `--outline-*` variables.
  - **All 7 Evision desk pages re-themed** (Workforce / EVision Dashboards, Manager, NOC, Employee Performance, KMZ Map, KMZ Site Check, Network Topology):
    - Hard-coded hex colours in the pages' `<style>` blocks and inline styles became `--ev-*` tokens, so **dark mode now works**. Before, the cards stayed white in dark mode.
    - Type weights 800 → 600 and 700 → 500.
    - The thick coloured top strip on KPI tiles is gone; the tinted icon tile keeps the colour cue.
    - Line icons replace the emoji on the Workforce and Manager tabs.
  - **Skeleton loading** (shimmer) replaces the "Loading…" text, and **empty states** show an icon above the message, as in Sketch's empty feed.
  - **Stage tracker** at the top of two forms (`evision.stepper` in the new `public/js/evision.js`, loaded through `app_include_js`):
    - **FTTH Work Order:** steps from Survey to Closed (B End Approval only when B End / Distance Issue is ticked). It shows the done steps, the current step, "Step N of M" and who acts now. The chip says "With you" when the step is the viewer's role. Cancelled orders show the tracker greyed out.
    - **Complaint Information:** the OHP Maintenance Workflow path from New to Closed. Who acts is read from the workflow's own transitions. Rejected shows in red at the Maintenance Team step, with the Area Manager to reassign.
  - Chart series, avatar palettes and map pin / route colours are unchanged: they are data colours, not CSS.
- **Reason:** The user asked to make the whole Evision process look and work like the Sketch reference. Each page had its own hard-coded light palette (up to 44 hex colours per page), so the pages broke in dark mode and drifted apart. The forms also gave no picture of where a job stands or whose turn it is.
- **Files or modules affected:**
  - New: `emp_tracking/public/css/evision.css`, `emp_tracking/public/js/evision.js`.
  - Changed:
    - `emp_tracking/hooks.py` (`app_include_css`, `app_include_js`)
    - `public/js/ftth_work_order.js` (`WO_STEPS`, `wo_stage_tracker`)
    - `complaint_information.js` (`COMPLAINT_STEPS`, `complaint_stage_tracker`)
    - `page/workforce_dashboard`, `manager_dashboard`, `noc_dashboard`, `employee_performance`, `kmz_map`, `kmz_site_check`, `network_topology` (the `.js` of each)
  - ftth_tracker's files are not edited.
- **Testing:**
  - **Local:** `node --check` passed on all 10 changed JS files and `py_compile` passed on `hooks.py`. The changed files kept their line endings: LF, except `kmz_map.js` and `kmz_site_check.js`, which were already CRLF and were left that way.
  - **Visual (local):** a preview page loaded Frappe's real compiled desk CSS, `evision.css` and the Workforce / NOC style blocks taken from the edited files, then ran the real `evision.stepper()` against a mocked form. Headless Chrome screenshots looked correct in light and dark mode: KPI tiles, table, chips, bars, empty state, skeleton, and work order / rejected complaint / closed trackers.
  - **Server:** `bench --site newsite.local migrate` passed. `frappe.get_hooks` lists both new includes, and `/assets/emp_tracking/css/evision.css` and `/js/evision.js` return HTTP 200.
  - **Not done:** no look at the live pages or forms in a logged-in browser on newsite.local. Logging in a headless browser as Administrator was not allowed, so nothing was checked against real data, real roles or the real form layout.
- **Pending items:**
  - Check each page and both forms in the browser, in light and dark mode. Hard-refresh once (Ctrl+Shift+R): the two new files are plain assets without a build hash, so a browser may keep an old copy.
  - Standard list and form views keep Frappe's own styling. Only the Evision pages and the two trackers changed.
  - The trackers sit at the top of the forms' first tab (Frappe's form dashboard), so they don't show on other tabs.

## 2026-10-31: FTTH Work Order: each role edits only its own part

- **Summary:**
  - FTTH Work Order fields now have permission levels by owner, the same way New Project's tabs did. **1 = Project Head** (WO details, GIS, locations, planning distance, distances, KMZ, mail approval, RFS, AT & HOTO), **2 = Area Manager** (site status / issues, survey distance, B End issue, Fiber Team, splicers / riders), **3 = Fiber Team** (fiber type / ID / readings, reading and route snaps), **4 = Splicing Team** (splicing snaps), **5 = Accounts** (PO, invoice, amount, payment).
  - Calculated / read-only fields and Remarks stay at level 0, so the server still sets stage, status, area and other derived values on any save.
  - Every role that can open work orders can read all levels. Area Manager, Fiber Team, Splicing Team and Accounts User / Manager can write only their own level (plus level 0). Project Head, System Manager, FTTH Manager and FTTH User can write all levels, so imports and office corrections keep working.
  - Applied from emp_tracking with Property Setters (`permlevel`) and Custom DocPerm rows, rebuilt on every migrate by `ftth_stages.apply_field_levels()`. ftth_tracker's files are not edited.
- **Reason:** The user asked whether the system follows the role diagram. It followed the stage order, but any role could edit any field. That role restriction existed only on New Project and was lost when New Project was merged into FTTH Work Order today. The user approved adding it back.
- **Files or modules affected:** `emp_tracking/ftth_stages.py` (`FIELD_LEVELS`, `LEVEL_WRITERS`, `apply_field_levels`, `after_migrate`).
- **Testing:**
  - `py_compile` passed, the file is LF, and `bench migrate` on newsite.local passed.
  - Field levels on the server: 81 at level 0, 46 at 1, 14 at 2, 9 at 3, 3 at 4, 13 at 5. The Custom DocPerm rows match the table above.
  - In rolled-back saves:
    - The Area Manager user (pune.areamanager@example.com) saved Survey Distance and the stage moved to Fiber Team Assignment. Their PO No change was discarded.
    - The Accounts User (finance@demo.local) saved PO No. Their Fiber ID change was discarded.
  - **Not done:** a test as a Fiber Team or Splicing Team user (no user on the site has only that role), and a look at the form as each role in the browser.
- **Pending items:**
  - Users who also have Project Head, System Manager or an FTTH role can still edit everything.
  - The form shows other roles' fields as read-only. It doesn't hide empty tabs per role the way New Project's form did.

## 2026-10-31: New Project merged into FTTH Work Order

- **Summary:**
  - **FTTH Work Order is now the only doctype for a job**, from WO to billing. The **New Project** doctype and its two child tables (Project Fiber Team Member, Project Splicing Team Member) are removed.
  - Patch `remove_new_project` deleted the 4 New Project rows. They were test entries made by Administrator on 7-9 Oct 2026, and the user chose to drop them. It also deleted the rows that pointed at them (2 comments, 1 communication, 3 notification logs, 2 sidebar links, 1 child row) and dropped the three tables.
  - FTTH Work Order already had the same 11 stages, roles, Extract & Fill, AT & HOTO and Billing. It now also has these, ported from New Project:
    - **Network Link on HOTO:** when the HOTO Date is entered or changed, a Network Link (LINKID = Evisions Link ID, type FTTH, operator Airtel, Area matched to an Area record) is created. It is stored in the new custom field **Network Link (Maintenance)** (`custom_network_link`). If data is missing, the user gets an orange message listing what to fill.
    - **"Project" button menu**, for Project Head and System Manager only:
      - **Send Mail to Planning**, shown when B End / Distance Issue is ticked. It opens the same email draft as before, built from the work order's fields.
      - **Create Network Link**, for work orders that already had a HOTO Date (49 do) or whose first attempt was missing data.
  - **Network Link** "New Project" field is now **Work Order**, linking to FTTH Work Order. The fieldname `project` is unchanged and had no data.
  - **Performance Leaderboard** report and **Employee Performance** FTTH view: the "New Project" source and the "EVisions Team" rank (New Project only) are removed. The report's ref doctype is now FTTH Work Order.
  - **OverHead Project menu:** the "Projects" section is removed and "FTTH Work Orders" is now labelled **Work Orders**.
  - **WhatsApp Settings:** the field label is now "Work Order Stage Template".
  - Old patches `oh_project_masters`, `splicing_team_rows` and `transport_is_backbone` skip New Project when it no longer exists.
  - Not ported: the mobile splicing endpoints `splicing_jobs` / `upload_splicing_snap`. The EmployeeTracker app (`E:\New folder\EmployeeTrackerApp`) does not call them, and FTTH Work Order's splicers are Field Staff with no Employee or login.
- **Reason:** The user said New Project and work order are the same thing and chose to merge them into one doctype, keeping FTTH Work Order (3,012 rows) and porting only the Network Link and mail behaviour.
- **Files or modules affected:**
  - Removed: `emp_tracking/emp_tracking/doctype/new_project/`, `project_fiber_team_member/`, `project_splicing_team_member/`.
  - New: `emp_tracking/patches/remove_new_project.py` (in `patches.txt`), `emp_tracking/public/js/ftth_work_order.js`.
  - Changed:
    - `emp_tracking/hooks.py` (`doctype_js`)
    - `emp_tracking/ftth_stages.py` (helpers moved in, `make_network_link`, `find_area`, `create_network_link`, `make_custom_fields`)
    - `network_link.json`
    - `whatsapp_settings.json` / `.py`
    - `performance_leaderboard.py` / `.js` / `.json`
    - `employee_performance.py` / `.js`
    - `performance.py`
    - `workforce_dashboard/setup.py` / `workforce_dashboard.js`
    - `fiber_pulling_team.py`, `maintenance_team.py` (header comments)
    - `patches/oh_project_masters.py`, `splicing_team_rows.py`, `transport_is_backbone.py`
- **Testing:**
  - **Local:** `py_compile` and `node --check` passed, the JSON parses, all changed files are LF, and `python -m unittest emp_tracking.tests.test_performance` passed (7 tests).
  - **Server:**
    - A database backup of newsite.local was taken before migrating (`20261031_103649-newsite_local-database.sql.gz`), and `bench migrate` passed.
    - The 3 DocTypes and their tables are gone, with 0 leftover comments and notification logs. The custom field exists, Network Link.project links to FTTH Work Order, the report ref doctype and WhatsApp label are updated, both sidebars show "Work Orders", and 3,012 work orders are unchanged.
    - In a rolled-back transaction:
      - The FTTH Work Order form script includes both buttons.
      - `create_network_link("FTTH-33800")` created Network Link 202609109 (area Narhe, FTTH, Airtel, EVisions), and a second call did not create a duplicate.
      - Changing a HOTO Date on save created a link for FTTH-32652.
      - The leaderboard (42 rows) and `get_jobs_dashboard` returned data.
  - **Not done:** clicking the buttons and sending the mail in the browser, and a login as Project Head.
- **Pending items:**
  - The 49 work orders that already have a HOTO Date get no Network Link until a Project Head presses "Create Network Link" or changes the HOTO Date.
  - Only 2,576 of 3,012 work orders have an Evisions Link ID, and the Area text must match an Area record.
  - FTTH Work Order has no Customer, Link Type or Project Type, so these Network Links are always FTTH / Airtel.
  - Comments in the ftth_tracker app still say "like New Project". They were left alone because that app has other sessions' uncommitted changes.
  - The removal can't be undone with git alone: restore the database backup above if the old rows are needed.

## 2026-10-31: "Who Attended Where" split by role for each splicer

- **Summary:** On the Employee Performance page, the "Who Attended Where" card now shows each person's area chips split into one row per role they had on the complaints: **As Splicer**, **As 2nd Splicer**, **As Rider**, **As 2nd Rider**. Each row also shows that role's call count. The name, totals and click-through to the profile are unchanged.
  - Each person's own profile (click a name, or pick them in the Employee filter) now opens with a **"Where <name> Attended"** card showing the same per-role area rows, above their complaint charts. It follows the Area filter.
- **Reason:** The user asked to see the area breakdown for each splicer role separately.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/employee_performance/employee_performance.py`: `area_calls()` returns `roles: [{role, calls, areas}]` for each person.
  - `emp_tracking/emp_tracking/page/employee_performance/employee_performance.js`: new `role_areas_html()` and `.ep-role-line` / `.ep-role` styles.
- **Testing:**
  - `node --check` passed and both files are LF.
  - `get_calls_dashboard` ran on newsite.local for Splicer (22 people) and Supervisor (49 people) and returned the role split. For example, Sanket Kotkar: 1,117 calls as Splicer and 126 as 2nd Splicer.
  - In the person view (`employee=HR-EMP-00057`), `area_calls.people` holds only that person, with the same role split, which the profile card reads.
  - `bench clear-cache` was run on newsite.local.
  - **Not done:** a look at the card in the browser.
- **Pending items:** A complaint that names the same person in two roles counts once in each role row. That's why Sanket Kotkar's role rows add up to 1,243 while his total is 1,242.

## 2026-10-29: Desk home shows only the four module tiles, with picture icons

- **Summary:**
  - The desk home now shows only **OverHead Project, Emp Tracking, NOC and Milestone**.
    - Every other Desktop Icon is hidden after each migrate by `keep_only_desk_icons()`: Frappe HR and its children, and the ERPNext ones (Selling, Buying, Stock, Assets, Projects, Quality, Manufacturing).
    - The hidden names are stored in the default `emp_tracking_desk_hidden_icons`; `show_hidden_desk_icons()` brings them back.
  - The four tiles have picture icons in Frappe's rounded-square style, in solid and subtle variants: network nodes (OverHead Project, blue), location pin (Emp Tracking, green), headset (NOC, purple), flag (Milestone, orange).
  - The extra tiles the user saw (Framework, Accounting, Helpdesk, Organization ...) are not icon records on the server. They come from an old desk layout saved in the browser and go away with the desk menu's "Reset Desktop Layout".
- **Reason:** The user asked to keep only these modules on the home screen, with icons.
- **Files or modules affected:**
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`DESK_ICONS`, `keep_only_desk_icons`, `show_hidden_desk_icons`).
  - New `emp_tracking/public/icons/desktop_icons/{solid,subtle}/{overhead_project,emp_tracking,noc}.svg`.
  - New `milestone_app/public/icons/desktop_icons/{solid,subtle}/milestone.svg`.
- **Testing:**
  - The SVGs parse. `bench migrate` on newsite.local passed.
  - Visible Desktop Icon rows are exactly the four tiles. The Administrator's boot list shows the same four. Frappe's icon lookup lists the four SVGs, and they are served with HTTP 200 as image/svg+xml.
  - **Not done:** seeing the icons in the browser, and a login as a non-admin user.
- **Pending items:**
  - HR and accounts users lose the Frappe HR / ERPNext tiles too. They can still open those screens from the search bar.
  - Each user whose browser kept an old layout must use "Reset Desktop Layout" once.

## 2026-10-29: Three desk tiles instead of EVision: OverHead Project, Emp Tracking, NOC

- **Summary:** The single "EVision" tile on the desk home is replaced by one tile per module, each with its own sidebar:
  - **OverHead Project** (icon "project"): Projects (New Project) · FTTH (FTTH Dashboard, Work Orders, Imports) · Fiber Store (Fiber Dashboard, Cable Inward / Outward) · Network (GIS Nodes, Link Register, Sites, KMZ Map, Upload KMZ) · Teams & Vendors (Areas, EVisions Teams, Vendors, Field Staff). Seen by Project Head, Area Manager, Fiber / Splicing Team, Accounts User / Manager, FTTH Manager / User, Management, System Manager.
  - **Emp Tracking**: Workforce Dashboards, Employee Performance. Seen by everyone who saw EVision, staff included (staff keep this tile plus Leaves and Expenses).
  - **NOC**: NOC Dashboard, Complaints. Seen by NOC Head, Maintenance Agent, Management, System Manager.
  - The "Helpdesk NOC" tile is hidden, since NOC replaces it. Its sidebar stays and shows the NOC menu. The FTTH Tracker sidebar shows the OverHead Project menu. The EVision tile and sidebar are deleted.
- **Reason:** The user asked for the three modules as separate tiles on the desk home.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`oh_menu` per tile, `module_tiles`, `make_navigation`, `make_tile` roles / order, `OLD_SIDEBARS`, `HIDDEN_ICONS`, `MIRROR_SIDEBARS`, `restrict_desktop_icons`) and `workforce_dashboard.js` (`EV_SIDEBAR` = Emp Tracking, `OH_SIDEBARS`).
- **Testing:** `py_compile` and `node --check` passed. `bench migrate` on newsite.local passed. On the server: the 3 tiles exist and are visible with 10 / 17 / 4 roles; EVision is gone; Helpdesk NOC is hidden; the sidebars have the sections and link counts listed above. **Not done:** a look at the desk and sidebars in the browser, and a login as a non-admin role.
- **Pending items:** The tiles' place on the desk (they were given idx 0, 1, 2) is not checked on screen. Accounts users now see the OverHead Project tile; take them off if billing is not done from there.

## 2026-10-29: EVision sidebar trimmed and grouped under section headings

- **Summary:** The EVision sidebar (also copied to the Helpdesk NOC and FTTH Tracker sidebars) now has 19 links instead of 37, in collapsible sections:
  - Dashboards: Workforce Dashboards, FTTH Dashboard, NOC Dashboard, Employee Performance.
  - FTTH Work Orders: FTTH Work Orders, FTTH Imports.
  - OH Projects: New Project.
  - Complaints: Complaints.
  - Fiber Store: Fiber Dashboard, Cable Inward / Outward.
  - Network: GIS Nodes, Link Register, Sites, KMZ Map, Upload KMZ.
  - Teams & Vendors: Areas, EVisions Teams, Vendors, Field Staff.
  - Taken off the menu but still opening from the search bar: Staff Monthly Performance, Work Order Map, FTTH GIS Summary, Drum Balance, Fiber Stock Balance, Drums, Network Links (LINKID), Node Sites, KMZ Routes, KMZ Points, Network Topology, KMZ Site Check, KMZ Map Settings, IBD Teams, Fiber Pulling Teams, Fiber Teams, FTTH Settings, Leaderboard Settings.
  - Fix: the section headings never showed, because every link was saved as a top-level row (`child = 0`). Links are now children of their section.
- **Reason:** The user asked to keep only the necessary items. Their screenshot showed one long flat list.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`oh_menu`, `set_sidebar_items`).
- **Testing:** The file compiles. `bench migrate` on newsite.local passed, and the rebuilt "EVision" sidebar has the 7 sections and 19 child links listed above. **Not done:** a look in the browser.
- **Pending items:** The removed links can be put back one by one if someone misses them.
- **Later the same day:** the sections were regrouped by module, on the user's request:
  - **OverHead Project:** New Project, FTTH Dashboard, FTTH Work Orders, FTTH Imports, Fiber Dashboard, Cable Inward / Outward, GIS Nodes, Link Register, Sites, KMZ Map, Upload KMZ, Areas, EVisions Teams, Vendors, Field Staff.
  - **Emp Tracking:** Workforce Dashboards, Employee Performance.
  - **NOC:** NOC Dashboard, Complaints.
  - Migrate passed. The EVision, Helpdesk NOC and FTTH Tracker sidebars all show these 3 sections with 19 links. The 2 new Error Log rows come from Helpdesk's search index, not from this change.

## 2026-10-29: "Paste WO Message" + "Extract & Fill" on FTTH Work Order (ftth_tracker)

- **Summary:** The first tab of FTTH Work Order now starts with New Project's "Paste WO Message" section: a WO Message box and an "Extract & Fill" button.
  - It reads the Airtel MWO text and fills: WO Number (which also fills WO ID, WO Date, Segment, Building Type), Airtel Unique ID (upper case), End Location (Site Name), End Lat, Long, HP, GIS, B End or B End Lat, Long (B Point), Planning Distance (Feeder Length, "160 mtrs" → 160), Nearest ODF, Pincode, RSU, Remarks, City (from the MWO No) and WO Received Date (the "Released" date).
  - A GIS code that is not an existing GIS Node is reported, not filled. It warns when the Feeder Partner is not Evision.
- **Reason:** The user asked for New Project's paste feature on FTTH work orders.
- **Files or modules affected:** `ftth_work_order.json` (`sb_paste`, `wo_message`, `extract_data`), `ftth_work_order.js` (`MESSAGE_FIELD_MAP`, `parse_message`, `get_released_date`, `get_city`, `extract_and_fill`).
- **Also fixed:** earlier edits today had saved several files with Windows (CRLF) line endings. They were converted back to LF, so git shows only the real changes. Files: `logic.py`, `readers.py`, `run.py`, `ftth_work_order.js/.py`, `ftth_import.py`, `set_work_order_stage.py`, emp_tracking `hooks.py`, `ftth_stages.py`, and this changelog.
- **Testing:** `node --check` passed. The parser on a sample MWO message gave the right field values, released date 2026-10-01 and city Pune. `bench migrate` on newsite.local passed and the button is in the doctype. **Not done:** pasting a real message in the browser.
- **Pending items:** Message lines without an FTTH field (WO Type, BTS Type, POP ID, Core, Ports, Marketing / Sales names) are not stored.

## 2026-10-29: Link ID register imported, and "Send to Area Manager" button on FTTH Work Order (ftth_tracker)

- **Summary:**
  - **Link ID register:** "Merge - Link ID From - 2019 To Till Date.pdf" (1,240 pages, Sr No 1 to 17,005, Link IDs from 2011 to Oct 2026) was rebuilt as an .xlsx and imported as IMP-31863, mode Fill empty.
    - The PDF prints four column bands of 310 pages each; rows were lined up by their y position.
    - Result: 16,902 Link Registers created, 89 existing ones filled, 238 vendor / supervisor masters created, 0 issues.
    - Afterwards 2,573 more work orders were connected to their Link Register (36 by Link ID, 2,537 by building name + GIS). 2,576 of 3,012 are now linked. 37 picked up HOTO details for the Billing tab. This was written directly to the database: no notifications, "modified" unchanged.
  - **Save button flow** copied from New Project onto the FTTH Work Order form. The button is named after the next owner: "Send to Area Manager", "Send to Project Head", "Send to Fiber Team", "Send to Splicing Team", "Send to Accounts", "Mark RFS Done", "Close Work Order", "Cancel Work Order". It stays "Save" while the same owner keeps working.
- **Reason:** The user sent the Link ID register to import, and asked for New Project's "Send to Area Manager" flow on FTTH work orders.
- **Files or modules affected:** `ftth_tracker/ftth_tracker/doctype/ftth_work_order/ftth_work_order.js` (`STAGE_OWNERS`, `get_next_stage`, `set_send_button`). The register itself is data only.
- **Testing:**
  - The importer's reader on the rebuilt .xlsx: 17,002 rows, 16,991 unique Link IDs, 0 issues. The import on newsite.local completed with the counts above.
  - The form's `get_next_stage()` gives the same result as the server's `compute_stage()` on 11 cases. `node --check` passed. `bench migrate` passed.
  - **Not done:** clicking the button in a browser.
- **Pending items:**
  - 1 distance cell ("4800", PDF page 274) could not be placed on a row.
  - Rows where vendor and supervisor are printed close together may have both names in Vendor.
  - 436 work orders are still without a Link Register (no Link ID and no unique building-name match).

## 2026-10-29: FTTH stages and stage owners now exactly as New Project (ftth_tracker + emp_tracking)

- **Summary:** FTTH Work Order Stage now has New Project's full list. After RFS, a work order moves to **AT & HOTO by Project Head** (until AT Status = Done and a HOTO Date is set), then **Billing by Accounts** (until Payment Status is Fully Received or Cancelled/ Written Off), then **Closed**. The FTTH-only "RFS Done" stage is removed; the separate Status field still says RFS Done.
  - Notifications use New Project's owner for each stage:
    - Area Manager: Survey, Fiber Team Assignment, Splicer Assignment.
    - Project Head: B End Approval, Final Details, AT & HOTO.
    - Fiber Team: Fiber Work.
    - Splicing Team: Splicing.
    - Accounts User / Accounts Manager: Billing.
    - Closed / Cancelled: WhatsApp to the Project Heads only, no bell.
- **Reason:** The user showed New Project's stage list and asked FTTH to take the same stages, and the same "which stage goes to the Area Manager", from New Project.
- **Files or modules affected:**
  - ftth_tracker: `logic.py` (`compute_stage`, `PAYMENT_DONE`), `ftth_work_order.json` (stage options), `patches/set_work_order_stage.py` and `patches.txt` (re-run).
  - emp_tracking: `ftth_stages.py`.
- **Testing:**
  - Locally: `compute_stage()` on RFS without AT, AT without HOTO date, AT + HOTO, fully paid, cancelled, and a survey-only case. All were as expected.
  - On newsite.local: `bench migrate` passed and the stage patch re-ran. Result: 1,576 Survey by Area Manager, 1,406 AT & HOTO by Project Head, 2 Billing by Accounts, 28 Cancelled. The patch writes to the database directly, so no notifications were sent.
  - **Not done:** a real stage change sending the bell / WhatsApp, and a browser check.
- **Pending items:** The 1,406 finished sites sit at "AT & HOTO by Project Head" until AT / HOTO is entered. Most are old sites whose AT/HOTO was never recorded in the app; filling them in, or marking old ones Closed in bulk, is open.

## 2026-10-29: Billing tab on FTTH Work Order, and "FTTH - Billing Details" imported (ftth_tracker + emp_tracking)

- **Summary:**
  - **New "Billing" tab** on FTTH Work Order, with the same fields and options as New Project's AT & HOTO and Billing tabs.
    - AT & HOTO: AT Status, AT Paper Status, Billed (from Link Register), HOTO No, HOTO Date, HOTO Signature Status, Billing Year, Section Name.
    - Customer PO & Invoice: Billing Status, PO No and date, Invoice No and date, Invoice Sent, ARN, Airtel Approver.
    - Amount & Payment: Base, GST, Final (Base + GST, worked out on save), Payment Due Date, Payment Status, Billing Remark.
  - **Auto-fill:** HOTO details come from the linked Link Register's HOTO rows, filling empty fields only. The sheet's "HOTO NO" column is read as follows:
    - "HOTO 296" → HOTO No 296, AT Done, signature Done.
    - "Sign Pending" → AT Done, signature Pending.
    - "AT Pending" → AT Pending.
  - **First tab:** Evisions Link ID and Link Register moved from the RFS tab to the Work Order section.
  - **Accounts User / Accounts Manager** can open and edit FTTH Work Orders, to fill the Billing tab.
  - **Importer:** billing rows without a Link ID (the recent ones) are no longer dropped. They are placed on the work order with the same building name and GIS; when several work orders share the name, the one whose RFS month matches is used. Rows that can't be placed are listed as Issues.
  - **Import ID fix:** a file without a month/year in its name now continues the plain numbering (IMP-31861). Before, it restarted at IMP-00001 and failed as a duplicate.
- **Data loaded on newsite.local:** "FTTH - Billing Details.pdf" (170 rows, all GIS V0N, 2022-23 to 2026-27) was rebuilt as an .xlsx and imported as IMP-31861 and IMP-31862, mode Fill empty.
  - 89 rows with a Link ID → 89 Link Registers with HOTO rows. 3 existing work orders connected to them.
  - 81 rows without a Link ID → 47 placed on work orders. 34 not placed: no work order with that building name on V0N; they are listed in IMP-31862's Issues.
  - In total 49 work orders now carry billing data: 4 AT Done with HOTO No, 45 AT Pending.
  - The connection and backfill ran directly in the database: no notifications, "modified" unchanged.
- **Reason:** The user asked to add billing in a new tab of the work order and sent the billing sheet. They also asked for Evisions Link ID and Link Register on the first tab.
- **Files or modules affected:**
  - ftth_tracker:
    - `ftth_work_order.json` (Billing tab, field order)
    - `ftth_work_order.py` (`set_billing_values`)
    - `logic.py` (`hoto_values`, `final_amount`)
    - `importer/readers.py` (`wo_billing`), `importer/run.py` (`billing_to_work_orders`)
    - `doctype/ftth_import/ftth_import.py` (`sync_plain_series`)
    - new patch `patches/fill_billing_from_link_register.py`
  - emp_tracking: `ftth_stages.py` (Accounts roles).
- **Testing:**
  - Locally: `hoto_values()` on HOTO, Sign Pending, AT Pending, name-only, multiple rows and empty input; `final_amount()`; the reader on the rebuilt .xlsx (170 rows: 89 with a Link ID, 81 without, no issues).
  - On newsite.local: `bench migrate` passed and the patch ran. Both imports completed, with the counts above. The Shrirang Apartment tie was resolved to FTTH-31781 (RFS Feb-26).
  - **Not done:** a browser check of the new tab.
- **Pending items:**
  - 34 billing rows have no matching work order (e.g. Arya Heights, Khilate Niwas, Balaji Vishwa Phase 2). They may be named differently on the work order, or not loaded yet.
  - Most Link-ID rows (2022 to mid-2024) are older buildings that are not FTTH work orders on the site.
  - FTTH stages still end at RFS Done; there are no AT & HOTO / Billing stages yet.

## 2026-10-29: FTTH Work Order gets New Project's stages and roles (ftth_tracker + emp_tracking)

- **Summary:**
  - **Stage field** (read-only, in the list and its filters) on FTTH Work Order, using the same stage names as New Project. It is worked out on every save:
    `Survey by Area Manager` (no survey distance) → `B End Approval by Project Head` (B end issue without approval date) → `Fiber Team Assignment by Area Manager` → `Fiber Work by Fiber Team` (no Fiber ID / reading snaps) → `Splicer Assignment by Area Manager` → `Splicing by Splicing Team` (splicing snaps missing) → `Final Details by Project Head` → `RFS Done`, or `Cancelled`.
    An RFS or completed work order goes straight to RFS Done, so old imported rows don't show as pending survey.
  - **Area Manager (Login)** user field. It is filled automatically when exactly one user's full name matches the Area Manager name.
  - **Notifications on stage change** (emp_tracking): a bell notification and a WhatsApp message with New Project's template go to the next person.
    - Area Manager stages → the Area Manager (Login), else the Area Manager role.
    - Project Head stages and RFS Done / Cancelled → the Project Head role.
    - Fiber Work → the Fiber Team's contact number and the Fiber Team role.
    - Splicing → the splicer / rider contact numbers and the Splicing Team role.
    - Saves made by an FTTH Import send nothing.
  - **Roles:** Project Head, Area Manager, Fiber Team and Splicing Team can open and edit FTTH Work Orders (Project Head can also create). They can also select and read Fiber Team, Field Staff, IBD Team, GIS Node, KMZ Route, KMZ Point and FTTH Link. This is applied on every migrate.
  - **Patch** `ftth_tracker.patches.set_work_order_stage` fills Stage on existing work orders directly in the database. No notifications are sent and "modified" is unchanged.
- **Reason:** The user asked for FTTH work orders to follow the same roles and stages as New Project ("area manager ko gaya" and so on).
- **Files or modules affected:**
  - ftth_tracker:
    - `logic.py` (`compute_stage`, `STAGE_*`; `derive()` sets `stage`)
    - `doctype/ftth_work_order/ftth_work_order.json` (`stage`, `area_manager_user`)
    - `ftth_work_order.py` (`set_area_manager_user`)
    - `patches/set_work_order_stage.py`, `patches.txt`
  - emp_tracking:
    - new `emp_tracking/ftth_stages.py`
    - `hooks.py` (doc_events "FTTH Work Order" on_update, after_migrate)
- **Testing:**
  - `compute_stage()` checked locally with 9 cases, one per stage plus RFS and Cancelled. All were as expected.
  - All changed Python files compile. The doctype JSON diff contains only the two new fields.
  - **On newsite.local (2026-10-29):** `bench migrate` ran without errors. Afterwards the patch had filled Stage on every work order (1,576 Survey by Area Manager, 1,408 RFS Done, 28 Cancelled), and the 4 roles have Custom DocPerm rows on FTTH Work Order (Project Head with create). The web server reloaded the new code by itself.
  - **Not exercised:** a real stage change that sends the bell notification and WhatsApp.
- **Pending items:**
  - Only document-level rights were added. Field-level blocks, where each role edits only its own section as in New Project, are not set yet.
  - Fiber Team and Splicing Team roles see all work orders, not only their own (FTTH staff are Field Staff records without logins).
  - FTTH has no AT / HOTO / Billing stages; it ends at RFS Done.

## 2026-10-29: Warning when an RFS work order has no route mapped (ftth_tracker)

- **Summary:** An FTTH Work Order that is RFS Done (status RFS Done, or an RFS date set) but has no matched KMZ Route now gets the warning "RFS done but no KMZ route is mapped." It shows in the red "Please check" box and sets Has Warnings. It is a warning, not a block: the work order still saves and imports still load.
- **Reason:** The user pointed out that a site that is Ready For Service must have its mapping. Until now the only check was "RFS done but KMZ not marked done", and that needed both an RFS date and a Fiber ID and only looked at the tick box, not an actual route.
- **Files or modules affected:** `ftth_tracker/ftth_tracker/logic.py`. `compute_warnings()` has the new rule, and `derive()` now passes the computed status into it.
- **Testing:** Checked locally by calling `derive()` with: no RFS (no warning), an RFS date (warning), a work completed date only (warning), and an RFS date with a KMZ route (no warning). All four gave the expected result.
  - `bench migrate` ran on newsite.local on 2026-10-29. **Not done:** a browser check.
- **Pending items:**
  - Existing work orders get the new warning only when they are next saved or re-imported. Older RFS sites without a KMZ will start showing it then.
  - Not decided: whether to block RFS without a route, or to recalculate warnings for every existing work order in one go.

## 2026-10-29: Route Map on FTTH Work Order shows distance in metres (ftth_tracker)

- **Summary:** The Route Map on an FTTH Work Order now shows how far the route goes.
  - Each route line has a permanent "<n> m" label on it.
  - Under the map: "Route covered: <n> m" (the sum of the drawn line) and, when both ends have coordinates, "A end to B end straight line: <n> m".
- **Reason:** The user asked for the map to show how many metres the mapped route covers.
- **Files or modules affected:** `ftth_tracker/ftth_tracker/doctype/ftth_work_order/ftth_work_order.js` (new `ftth.line_length_m()` and `ftth.show_route_distance()`, called from `refresh`). Client-side only; no field or data change.
- **Testing:**
  - `node --check` on the file passed.
  - `bench migrate` ran on newsite.local on 2026-10-29. `bench build --app ftth_tracker` fails on the server (Node 18; this Frappe needs Node 24 or later), but doctype form scripts are served without a build. **Not done:** a browser check.
- **Pending items:** The length is measured from the drawn KMZ line, so it can differ slightly from the stored "KMZ Route Length (m)" if the KMZ file's own figure was calculated differently.

## 2026-10-29: FTTH Import IDs carry the file's month and year (ftth_tracker)

- **Summary:** A new FTTH Import now takes its ID from the attached file's name.
  - When the name has a month word and a year, the ID is `IMP-<MON>-<YEAR>-#####`, with its own counter per month. For example, "April 2026 FTTH Sheet.xlsx" becomes `IMP-APR-2026-00001`.
  - Short and full month names both count ("Aug", "July", "Sept"). Only whole words match, so "Marquee" is not read as March.
  - Otherwise the ID stays `IMP-#####` and continues the existing counter (e.g. "Master Data for Software.xlsx", "export.zip").
- **Reason:** The user asked for the import ID to show which month's sheet it holds, instead of a bare number like IMP-31860.
- **Files or modules affected:** `ftth_tracker/ftth_tracker/doctype/ftth_import/ftth_import.py`, which gained `month_year()` and `FTTHImport.autoname()`. The JSON autoname `format:IMP-{#####}` is unchanged; it is used only if the controller method is removed.
- **Testing:**
  - Checked locally (Windows): `month_year()` on 9 sample file names (April/Aug/Feb/July sheets, Master Data, export.zip, a Sept/Marquee name, fiber_register_2026_27, "April 2026-2027"), and the file compiles.
  - Live on newsite.local: imports IMP-APR-2026-00001/00002, IMP-MAR-2026-00001 and IMP-MAY-2026-00001 were created with the new IDs.
- **Pending items:**
  - Existing imports keep their old IDs. IMP-31860 (April 2026 sheet, queued) is not renamed.
  - The rule reads the file name only, not the sheet contents.
  - The ID is set when the import is first saved. Swapping the file later does not change it.

## 2026-10-28: "Feb 2026 FTTH Sheet" (193 Airtel FTTH work orders) imported

- **Summary:** The 193 rows of "Feb 2026 FTTH Sheet_.pdf" are now FTTH Work Orders. They were loaded through ftth_tracker's FTTH Import (monthly-sheet reader), as import IMP-31666, mode "Fill empty fields only".
  - 193 created, 0 updated, 0 failed, and 179 connections made. All 193 are RFS Done.
  - Work completed dates run from 23-01-2026 to 10-03-2026.
  - Site status: 28 Clear Site and 4 Issue Site (with manager Shyam Morale), as in the sheet. The rest are blank.
  - No new IBD Teams or GIS Nodes were needed. The site now has 1,627 work orders.
- **Reason:** The user sent the PDF to import. None of its WO numbers were on the site.
- **How it was done:** The PDF was transcribed into an .xlsx with the sheet's headers, previewed (read only), imported, and then the temporary files were deleted. Corrections made while transcribing:
  - Row 120's WO prefix "AL-ANG" was changed to "BAL-ANG".
  - Row 129's communication date 02-01-2025 was changed to 02-01-2026.
  - Row 28's distance "480+700" was entered as 1180.
  - Vendor "Skyline tecnoligy" was mapped to the existing IBD Team "Skyline".
  - HO Date was left blank, because the sheet has day counts there, not dates. The "Warje" text in the Re-work column was ignored.
- **Files or modules affected:** No code changed. Only data on newsite.local changed (FTTH Work Order, plus the File and FTTH Import IMP-31666).
- **Testing (newsite.local):**
  - The preview showed 193 work orders, no missing WO ids and none already existing.
  - The import log showed 193 created and 0 failed. The counts by status and site status were checked by SQL.
  - `bench migrate` ran.
  - **Not checked:** the records in a browser.
- **Pending items:** 8 rows have no Unique ID in the sheet. 5 have short Unique IDs that look truncated (PUN1140, PUN1057, PUN1734, PUN1164, PUN2350); they were kept as written.

## 2026-10-28: 03Y node sites imported (76 Sites with their B location)

- **Summary:** The "03Y Node details" sheet is now 76 Site records under GIS Node 03Y, which had none before. Each has its B location (what it is fed from), so the Network Topology and KMZ Map pages draw the 03Y feeder tree.
  - 19 sites hang directly off the node: 17 have B location "03Y" and 2 have "03Y Middle Enclosure", which is not a site.
  - The other 57 are linked to the 03Y site that feeds them.
- **Reason:** The user asked to import "03Y Node details.pdf".
- **Files or modules affected:** `emp_tracking/patches/import_03y_sites.py` (new), `patches/sites_03y.json` (new, the sheet's rows), `patches.txt`. Same pattern as the Team 2 site import: re-running skips rows already present (same name, node and B location).
- **Testing (newsite.local):**
  - JSON checked: 76 rows, and every B location except "03Y" and "03Y Middle Enclosure" is a site in the list.
  - `bench migrate` ran: 76 Sites under 03Y.
  - `site_parents` from the Network Topology page gives 19 sites under the node and 57 linked, e.g. Siddhi Gold ← Siddhi Vijay.
  - **Not checked:** the pages in a browser.
- **Pending items:**
  - "Arihant Society" is in the sheet twice, once fed from 03Y and once from Jyoti Palace. Both are kept; please confirm whether they are two buildings.
  - No ETIPL code or vendor was in the sheet.
  - The ftth_tracker Node Site list still has its own 3 rows for 03Y (Mantri Estate B Block Shop, Poornima Park A Wing, Siddhi Gold), not linked to these Sites.

## 2026-10-28: "Master Data for Software" (36 Airtel FTTH work orders) imported; GIS Node save fixed in ftth_tracker

- **Summary:** The 36 rows of "Master Data for Software.pdf" are now FTTH Work Orders (WOs from Oct 2023 to Jul 2026, all with an RFS month). They were loaded through ftth_tracker's own FTTH Import (master-sheet reader), as import IMP-31555, mode "Fill empty fields only".
  - 34 work orders created, all RFS Done, with IBD Team, GIS, splicer / assistant splicer, fiber team, fiber ID and A/B readings, distances and Evisions Link ID.
  - 2 existing work orders were filled, not overwritten: FTTH-01657 Gloriana Villa Society (WO 135567) and FTTH-01734 Devyani Society (WO 135630). Their RFS dates (2026-04-02, 2026-04-17) and IBD Team (Team 6 / Team 3) were kept.
  - New masters (20): 6 IBD Teams (R.K. Technosmart, Nilam, Evisions Tele Infra, OM, L K Services, Giga), 2 Fiber Teams (Prakesh Rathod, Amrut Rathod), 12 Field Staff (5 splicers, 5 assistant splicers, area managers Sanket Khandare and Vilas Gaikwad).
- **Fix in ftth_tracker:** `ftth_tracker/ftth_tracker/doctype/gis_node/gis_node.py` `on_update` used `wo.field(field)`, which returns a pseudo-column, so any GIS Node save that changed its area or people failed with a TypeError. The first import attempt failed on it and was rolled back. Changed to `getattr(wo, field)`. The generated SQL was checked before re-running.
- **Reason:** The user asked to import the PDF. Nothing from this sheet was on the site: the 1,400 earlier work orders came from the April 2026 monthly sheet.
- **How it was done:** The PDF was transcribed into an .xlsx with the sheet's own headers, previewed (read only), then imported. Cell choices:
  - Red "0" placeholder cells (no fiber snap) were left empty in 11 rows: fiber ID, A reading and the red B reading.
  - RFS is a month only, so the RFS Date is the 1st of that month.
  - Two names were aligned with the existing records: "Akash Pardesi" → "Akash Pardeshi" (existing Field Staff) and "Aditsay Manjre" → "Aditya Manjare" (spelling in the NOC sheet).
  - The temp folder, the failed import IMP-31554 and its file were deleted afterwards.
- **Files or modules affected:** `ftth_tracker/.../gis_node/gis_node.py` (one line). Data only otherwise; no emp_tracking code changed.
- **Testing / results (newsite.local):** 0 failed rows. All 34 new work orders are RFS Done with a splicer and fiber team. Spot-checked WO 104922, 135567, 138996 and 89468 against the PDF. `bench migrate` ran. **Not checked:** the records and a GIS Node save in a browser.
- **Pending items (from the sheet itself):**
  - WO 138996 Vasundhara Building has no IBD Team: the sheet had the WO number in that cell.
  - 4 rows had the survey B end differ from the planning B end while "B end issue" says No. The survey value was put in New B End (WO 138791, 139768, 67803, 129708).
  - 12 work orders carry warnings, e.g. Distance Shared more than Final Distance (WO 138996, 139768, 89468, 97958, 73046, 87313, 84187), or the RFS month before the WO received date (sheet date errors, e.g. WO 89468, 111776, 129708).
  - "Prakesh Rathod" is kept as spelled in the sheet; rename the Fiber Team if it should be "Prakash".
  - No work order is linked to the Link Register (FTTH Link): those Link IDs are not in it yet.

## 2026-10-27: Team Monthly Cable doctype; Fiber Maintenance & Project data added (Apr–Aug 2026)

- **Summary:** New doctype **Team Monthly Cable**: one record = one Maintenance Team's total cable (m) for one month and one work type (Maintenance / Project).
  - Named "TEAM 2 - Maintenance - Apr 2026"; the month is saved as its 1st day, so a team, work type and month can be entered only once.
  - The 50 figures of "Fiber Maintenance & Project Data - April 2026-2027.pdf" were added: TEAM 1–5, Apr–Aug 2026, Maintenance and Project.
  - "Team 1/6" in the sheet (Team 1 and Team 6 reported together) is saved under TEAM 1. "Team in Sheet" keeps "Team 1/6" and the remarks say so.
- **Reason:** The user asked to add this sheet's data; there was no place for cable per team per month.
- **Files or modules affected:** `doctype/team_monthly_cable/` (new: `team_monthly_cable.json`, `team_monthly_cable.py`, `__init__.py`).
- **Testing / results (newsite.local):** `bench migrate` ran. 50 records inserted. Per-team sums match the sheet's Grand Total row: Maintenance 117,759 / 35,589 / 34,003 / 26,079 / 44,948 = 258,378 m; Project 17,903 / 17,000 / 8,991 / 5,640 / 23,623 = 73,157 m. **Not checked:** the form and list in a browser.
- **Pending items:**
  - The year is assumed 2026 from the title "April 2026-2027"; the sheet has no year per row.
  - Team 1 and Team 6 cannot be split from the sheet.
  - Not yet shown on any dashboard or chart.
- **Follow-up (2026-10-27): entries added one by one, and a summary report.** The user said the sheet is only past data and teams will add entries one by one, so entry must be easy.
  - **Changed:** one record = one entry with a **Date** (default today), so a team can have many entries in a month. Month is set from the date on save. Names are `CBL-YYMM-#####`. The unique team / month / work type rule is gone; the same team, date, work type and metres only shows a warning against double entry.
  - **Added:** quick entry (`+ Add` popup) and Site / Link / Location. The list has **Add for All Teams** (one date, a grid of every active Maintenance Team; rows left at 0 are skipped; `add_entries`) and **Summary by Month**.
  - **New Script Report "Team Cable Summary":** months × teams with a Total column, a total row and a stacked chart, like the PDF pivot. Filters: Project / Maintenance (blank = both), Team, From, To.
  - **Past data:** the 50 records were deleted and re-added as dated the 1st of the month, ticked **Monthly Total from Sheet**; "Team in Sheet" is kept.
  - **Files:** `doctype/team_monthly_cable/team_monthly_cable.json`, `.py` (`add_entries`, `warn_if_repeated`), `team_monthly_cable_list.js` (new); `report/team_cable_summary/` (new: `.json`, `.py`, `.js`, `__init__.py`).
  - **Testing (newsite.local):** `bench migrate`, `clear-cache`, `node --check` on both JS files. The report gives the sheet's numbers exactly for Maintenance (258,378 m), Project (73,157 m) and both (331,535 m). `add_entries` with TEAM 2 = 120, TEAM 3 = 0, TEAM 4 = 80 made 2 entries (Month 2026-10-01). Repeating TEAM 2 = 120 saved with the orange warning; all teams 0 → "Enter the metres for at least one team". The test entries were rolled back; 50 records remain. **Not checked:** the popup, the grid dialog and the report in a browser.
  - **Pending:** no workspace shortcut was added (the WorkForce workspace is managed on the site); it can be pinned from the UI.
- **Follow-up (2026-10-27): Apr 2025 – Mar 2026 data imported.** From "Fiber Maintenance & Project Data - From Apr - 25 To Mar - 26.pdf", Maintenance and Project, TEAM 1 ("Team 1/6") to TEAM 5. Apr–Dec are saved as 2025 and Jan–Mar as 2026.
  - 119 records, ticked Monthly Total from Sheet. Project Nov 2025 for Team 4 is blank in the sheet, so no record was made. Same one-off script on the server as before; no code changed.
  - **Testing (newsite.local):** before saving, every sheet row and column was checked against its Grand Total. Team Cable Summary for 2025-04-01 to 2026-03-31 gives Maintenance 504,695 m (176,409 / 63,868 / 95,176 / 79,001 / 90,241) and Project 205,263 m (69,246 / 48,187 / 17,505 / 33,010 / 37,315), as in the sheet. 169 records in total.
  - This file's title runs Apr-25 to Mar-26, which supports reading the earlier "April 2026-2027" file as 2026 (no overlap).

## 2026-10-27: NOC Master Data sheet imported into Complaint Information (28,655 complaints)

- **Summary:** Every row of "NOC MASTER DATA APRIL 2025 TO SEPT 2026 SHEET.xlsx" (sheet MAIN DATA, received 2025-04-01 to 2026-10-01) is now a Complaint Information. All rows are in the Closed state.
  - Linked to Employee, Maintenance Team / Vendor and Area. Received / assigned / restored / company-closed times, link status, RFO, RFO type and NOC executives are copied from the sheet.
  - MTTR, SLA and aging are worked out by the doctype's own `set_times_and_sla()`.
  - New read-only fields **NOC Sheet No.** (the sheet's unique NO; the import key, so a re-run adds nothing twice) and **Complaint Code**.
  - Area is read from the link name (place words). 56 Areas were created for places not in the Area list (Baner, Chakan, Narhe, Undri, Ravet…). Their `area_code` is `NOC-<NAME>`, not a PIN code.
  - Spelling variants are mapped: people (e.g. Deepak Lad → HR-EMP-00054 "Deepak") and vendors. Values that could not be matched are written into Assignment Remarks ("Not matched from NOC sheet: …").
  - Also: the Employee Performance page now sends the Designation the dropdown shows if the control has no value. The user saw 17 people (Supervisors included) while "Splicer" was shown.
- **Reason:** The user asked to add the complaints (PDF of the June 2026 rows of NOC executive Rushikesh) so the Employee Performance page shows each splicer's calls per area with their times. The user then chose to import the whole sheet and to create the missing Areas.
- **Files or modules affected:** `emp_tracking/noc_complaint_import.py` (new: `preview`, `run`), `doctype/complaint_information/complaint_information.json` (fields `noc_sheet_no`, `complaint_code`), `page/employee_performance/employee_performance.js` (designation fallback).
- **How it was run (newsite.local):** `bench migrate`; `preview` (nothing saved); a trial `run` with `limit` 20, checked row by row; the full `run`; then a re-run.
  - First full run: 87 rows failed (RFO check inside `set_times_and_sla()` for rows without RFO Type; 6 rows with no SR RECEIVED date).
  - Fixed: times are worked out as "Resolved", and the Assigned Call time is used when SR RECEIVED is empty (noted in the remarks).
  - Re-run: 87 inserted, 28,568 skipped, 0 failed.
- **Testing / results:**
  - 28,655 imported, all Closed; 17,839 have an Area and 11,611 a Splicer.
  - Sheet NO 18580 matches the PDF: Sanket Kotkar / Hemant Chaudhari, TEAM 2, Ambegaon, 08-06-2026 16:18 → 18:00, MTTR 6,120 s, SLA In.
  - `get_calls_dashboard(Splicer)`: 12 people, 0.4 s. Deepak Lad's profile lists 645 complaints. The Area filter (Baner) works.
  - `node --check` and a Python parse passed. `clear-cache` ran. The server's /tmp copy of the sheet was deleted afterwards.
  - **Not checked:** the page in a browser, and why the Designation control was empty in the user's browser (only worked around).
- **Pending items:**
  - 10,816 complaints have no Area: the link name has no known place (e.g. "Section: … tapping HH"). More places can be added to `PLACES` and the import re-run only for the area, or Areas set by hand.
  - The 56 new Areas need their real PIN codes and Area Managers.
  - People not in Employee stay as names in the remarks (e.g. Ganesh Pangaonkar, Vithal Bhagat, Rohan Yadav, Ganesh Gonte, Digamber Waghmode, Sanjay Kolap, Ashish Birajdar); creating them as Employees and re-linking would add their calls.
  - Rows marked "OTHER" in the sheet have no splicer.
  - Complaint names use the import month (CMP-2610-…), not the month received.
  - Received Via is empty (not in the sheet).
- **Follow-up (2026-10-27): complaint charts in the person profile.** Above the Complaint Calls table, four charts are drawn from the same rows:
  - Calls by Month (In SLA / Out of SLA / not restored, stacked)
  - Average Time by Month (hours to assign, hours to restore)
  - How Long Restores Took (< 1h … > 24h)
  - Top Causes (RFO Type, top 8)
  - **Files:** `employee_performance.py` (sends `rfo_type`) and `employee_performance.js` (`complaint_visuals_html`, `complaint_charts`).
  - **Testing:** `node --check` passed. For Sanket Kotkar the server returns 1,242 calls: 709 In / 528 Out / 5 without SLA; top cause PMC TREE CUTTING ACTIVITY (173). `clear-cache` ran. **Not checked:** the charts in a browser.

## 2026-10-27: KMZ Map: Assign Nodes (nearest node by distance)

- **Summary:** "Assign Nodes" button on the KMZ Map (users who may edit KMZ Routes). A KMZ Route / Point with no GIS Node gets the node of the closest route vertex or pin that was matched by Node Name or Building Name, within a chosen distance (default 200 m, max 1000 m). A row whose next-closest other node is about as close (≤ 1.5 × distance + 30 m) is "Unsure" and only assigned when "Also assign unsure rows" is ticked. The dialog previews first (totals, top nodes, first 300 rows, unsure first, with links), then "Assign N" (worked out again on the server). Assigned rows get Matched By "Nearest Node" (new option on both doctypes, also in the map's Matched By filter); "Undo All" takes the node off every such row. Rows that are already matched are never changed.
- **Reason:** 6,155 of 10,650 routes and 16,992 of 27,898 pins had no GIS Node (KMZ folder not a GIS code, building not a Site), so most of the map showed as no-node routes.
- **Files or modules affected:** `page/kmz_map/kmz_map.py` (`nearest_node_plan`, `preview_nearest`, `apply_nearest`, `undo_nearest`), `page/kmz_map/kmz_map.js` (button, `assign_nodes` dialog), `page/workforce_dashboard/setup.py` ("Nearest Node" option).
- **Testing:** `node --check kmz_map.js` ok. On newsite.local: `bench migrate`, clear-cache; options show "Nearest Node". Preview timings on all rows: 100 m 6 s, 300 m 9 s, 500 m 12 s, 1000 m 31 s (first version took over 2 min, so reference points are now merged per 25 m and searched in a grid). Preview at 100 m: 17,550 found, 11,759 sure, 5,791 unsure. Rolled-back test: apply at 100 m assigned exactly the 11,759 sure rows (no-node routes 6,155 → 3,248, pins 16,992 → 8,140); Undo All restored 6,155 / 16,992; Guest refused; nothing left after rollback. **Not run:** the dialog in a browser; **no assignment has been saved** on the site (left for the user to run after reviewing the preview).
- **Pending items:** the user should review the preview and run Assign; "nearest" is a guess by distance, so unsure rows and routes between two nodes need a person's check.

## 2026-10-27: KMZ Map: Add Route (draw one route on the map)

- **Summary:** "Add Route" button on the KMZ Map (shown to users who may create KMZ Routes: System Manager, FTTH Manager). Click points on the map to draw the line; a click on a pin puts the point exactly on it. A toolbar shows points / length with Undo, Finish, Cancel; popups stay shut while drawing. Finish opens a dialog: Route Name (pre-filled "First pin to Last pin" when both ends were pins), GIS Node (current filter, else the pins' node), Site. Saved as a KMZ Route with Source File / KMZ Path "Drawn on KMZ Map", Matched By "Drawn on Map" (new option, also in the map's Matched By filter), A / B end split from the name, length computed, and the same dedupe key as KMZ Upload (so uploading the same line later does not duplicate it). The map refreshes without moving.
- **Reason:** user asked how to add just one route without making a KMZ file.
- **Files or modules affected:** `page/kmz_map/kmz_map.py` (`add_route`), `page/kmz_map/kmz_map.js` (button, drawing mode, dialog; `refresh(fit)`), `page/workforce_dashboard/setup.py` (KMZ Route `custom_kmz_matched_by` option "Drawn on Map").
- **Testing:** `node --check kmz_map.js` ok. On newsite.local: `bench migrate` (Matched By options now include "Drawn on Map") and clear-cache. Rolled-back test through `bench execute`: a 3-point route saved (230.6 m, node, A / B ends, Matched By, GeoJSON correct); the same route again, one point only and an empty name were refused; Guest was refused (PermissionError); nothing left after rollback. **Not run:** not tried in a browser (drawing, snapping to pins, dialog).
- **Pending items:** a drawn route can only be changed by deleting it (KMZ Route form) and drawing again; no editing of the line's shape.
- **Follow-up (2026-10-27): no-node routes dashed.** In central Pune 430 of 593 routes have no GIS Node, and node colours purple #9333ea / #7c3aed and pink #db2777 looked like the no-node fuchsia, so it was unclear which routes had a node. Routes with no GIS Node are now dashed (Index shows a dashed line), and the node palette no longer has purple, pink or red (red is for open complaints): replaced with brown, navy, slate, olive. Node colours therefore change. `kmz_map.js` only; `node --check` ok; not checked in a browser.

## 2026-10-27: KMZ Map Settings: pin types and map colours editable

- **Summary:** New single doctype **KMZ Map Settings** (Network menu → KMZ Map Settings; "Map Settings" button on the KMZ Map).
  - **Pin Types** table (child doctype **KMZ Pin Type**): Pin Type name, Match ("Name has word" / "Short code (e.g. 1PZ21)" / "Everything else"), Words in Pin Name (comma separated; `encl*` matches any ending), Colour (colour picker), Show (untick to hide that type when the map opens; it can still be switched on from the map's Index). Rows can be added, removed and reordered; the first matching row wins.
  - **Other Colours:** Down (open complaint), Affected, No GIS Node.
  - Validation: colours must be `#rrggbb`; "Name has word" rows need words; only one "Everything else", always moved to the end on save.
  - The KMZ Map reads the settings with its filter options; built-in defaults apply when nothing is saved.
- **Reason:** user asked for settings to choose the colours (after asking whether trees need to be shown).
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/kmz_map_settings/` (new), `doctype/kmz_pin_type/` (new), `patches/kmz_map_settings_defaults.py` (new; fills the current types / colours only into an empty table or empty colours) and `patches.txt`, `page/kmz_map/kmz_map.py` (`settings` in `get_filter_options`), `page/kmz_map/kmz_map.js` (`km_apply_settings`; complaint red via a CSS variable), `page/workforce_dashboard/setup.py` (menu entry).
- **Testing:** On newsite.local, `bench migrate` ran and the patch seeded the 7 current types with all colours. Through `bench execute`: settings returned correctly; in a rolled-back save, "Everything else" placed first was moved to the end, and colour "red" was refused. Locally in Node: the seeded rows classify real pin names the same as before ("Kiran Shubham Enclouser" → Encloser / JC, "Treeline Apts" → Building), Show unticked → that type starts hidden, a changed Down colour is used. **Not run:** not opened in a browser.
- **Pending items:** none known (the all-shown default was changed in the follow-up below).
- **Follow-up (2026-10-27): no-node routes no longer grey.** Routes / pins with no GIS Node were grey (#6b7280) and hard to see; the default "No GIS Node" colour is now fuchsia #c026d3 (settings JSON, `OTHER_COLOURS`, page fallback). The saved setting on newsite.local was changed from #6b7280 to #c026d3 (only because it was still the old grey); migrate re-run and cache cleared. Not checked in a browser.
- **Follow-up (2026-10-27): fewer pin types shown by default.** ODF, Encloser / JC, Pole / Light, Tree and Chamber / HH are now hidden when the map opens; only Code point and Building show. Hidden types are shown by clicking them in the map's Index, or permanently by ticking Show in KMZ Map Settings. Files: `kmz_map_settings.py` (`DEFAULT_PIN_TYPES` gets `show`), `patches/kmz_map_settings_defaults.py` (seeds Show from it). On newsite.local the saved rows were updated (verified: 5 hidden, Code point / Building shown); Python parse ok on the server. Not checked in a browser.

## 2026-10-27: KMZ Map: pins coloured by type

- **Summary:** KMZ pins are now coloured by what they are instead of their node's colour, with a white outline so they stand out from the lines: ODF (teal), Encloser / JC / Tapping (yellow), Pole / Light (grey), Tree (green), Chamber / HH (blue), code points such as "1PZ21" (pink), buildings (violet). The type is read from the pin name, because the KMZ has no type field. The legend lists each type with its count; clicking a type hides or shows those pins. Node pins keep their node colour; red / orange for open complaints still take priority.
- **Reason:** user asked for points in different colours (they blended into the lines of the same node).
- **Files or modules affected:** `emp_tracking/emp_tracking/page/kmz_map/kmz_map.js`.
- **Testing:** `node --check` passed; the type rule was run locally in Node on real pin names (e.g. "Anand Residency ODF" → ODF, "Tapping jc (Pavni PG)" → Encloser / JC, "G7M03" → code point, "Mauli Building" → building). Server cache cleared. **Not run:** not opened in a browser.
- **Pending items:** names that don't say what they are fall under Building.
- **Follow-up (2026-10-27): Index on the map.** The legend below the map is replaced by a collapsible **Index** box in the map's bottom-right corner. It explains pins by type (with counts; click to hide / show), route lines (coloured by GIS Node; grey = no node), the node pin, and, while "Show open complaints" is ticked, the complaint marker, the red-ringed node, and the red (down) and orange (affected) lines. Clicks and scrolling inside the box don't move the map. Tested with `node --check` only; not opened in a browser.

## 2026-10-27: KMZ Site Check page: check Site names against KMZ names on screen

- **Summary:** New Desk page **KMZ Site Check** (`/app/kmz-site-check`; EVision menu → Network → KMZ Site Check; it has a button to open the KMZ Map).
  - Each Site that needs checking, with its status (Exact / Close match / No match), how many KMZ lines and pins are linked to it, and the 3 closest KMZ pin names on the same node (similarity %, pins, and the Site a name is already linked to).
  - **Link:** links the chosen KMZ name's free pins (and routes whose name / A end / B end is that name) to the Site, with Matched By = Building Name.
  - **Rename & Link:** also corrects the Site name. The suggested name is the KMZ spelling without ODF / Encloser / JC and can be edited; the old name is kept in a comment on the Site.
  - Nothing changes until a button is pressed. KMZ names are never changed (KMZ Upload finds rows again by name, so renamed pins would come back as duplicates).
  - A KMZ name whose pins are all linked to another Site shows "already used" with no buttons, and the server refuses it. This prevents renaming a Site after another wing's pins.
- **Reason:** the user asked to correct building-name spelling mistakes between Sites and the KMZ, and to see them on screen for checking first.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/kmz_site_check/` (new: `__init__.py`, `kmz_site_check.json`, `.py`, `.js`); `page/workforce_dashboard/setup.py` (menu entry).
- **Testing:** On newsite.local: `bench migrate` ran (page registered). Through `bench execute` as Administrator: 115 Sites listed under "Needs Check" (592 exact, 40 close, 64 no match, 79 not linked), 102 of them with a free KMZ name to link. Apply was tested inside a rolled-back transaction: Vithal Angan linked 1 pin and was renamed, then restored by rollback. Abhirochi Parisar → "Abhiruchi Parisar D Wing Encloser" was refused because those pins belong to Site "Abhiruchi Parisar D Wing". **No data was changed.** `node --check` and a Python parse passed. **Not run:** page not opened in a browser; not tested as a non-admin user.
- **Pending items:** the team still has to go through the list and press Link / Rename & Link for each real same-building pair.

## 2026-10-27: KMZ Map: open complaints on the map; GIS Node and Area filters linked

- **Summary:**
  - **Open complaints on the map** ("Show open complaints" tick box, on by default), using the same rules as the Network Topology live view:
    - KMZ lines and pins of a site with an open complaint are drawn thick red; those of the sites fed through it (ETIPL code tree) orange. Hovering says Down / Affected.
    - The node's own pin gets a red ring and a "⚠ V0N · 2 open" label; the node list shows a red count.
    - A pulsing red "!" marker sits at each complaint (its latitude / longitude, else a KMZ pin of its site, else the node pin), with a popup linking to the complaint and site.
    - New "Open Complaints" KPI tile (only the chosen node's when a GIS Node is selected), a legend, and an "Open Complaints" layer in the layer switcher.
  - **Linked filters:** picking a GIS Node limits Area to that node's area; picking an Area limits GIS Node to the nodes in it. A value the other filter no longer allows is cleared.
- **Reason:** user asked to show nodes that stopped working through complaints in red on the map, as on the topology page, and for Area to show only the selected node's area.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/kmz_map/kmz_map.py` (`fault_overlay`, Site on route / pin rows, `node_area` in `get_filter_options`); `kmz_map.js`.
- **Testing:** On newsite.local through `bench execute` as Administrator:
  - `get_map_data(gis="V0N")`: 2 down sites (SITE-01708, SITE-01774), 16 affected sites; 21 of 222 V0N routes and 30 of 622 pins drawn red / orange; 6 open complaints, 4 with coordinates; V0N shows 2 open.
  - `get_filter_options`: every node has an area (V0N → Narhe).
  - `node --check` on the JS and a Python parse passed locally.
  - **Not run:** the page was not opened in a browser, and not tested as a non-admin user.
- **Pending items:**
  - Only about 9% of KMZ routes / pins are linked to a Site, so for other sites only the complaint marker and node ring show.
  - 2 open complaints have no site, node or coordinates, so they cannot be placed on the map.
  - The GIS Node Area values have many spelling variants (e.g. Bibewadi / Bibwewadi, Viman Nagar / Viman nagar); cleaning them would shorten the Area list.

## 2026-10-27: Leaderboard Settings: Maintenance Calls weights stored (form showed 0.000)

- **Summary:** The six Maintenance Calls weights in Leaderboard Settings are now saved values. Splicer / Rider: Per Call 1, Per Call as Assistant 0.5, In SLA +0.25, Out of SLA −0.25. Supervisor: In SLA +0.5, Out of SLA −0.5.
- **Reason:**
  - **What the user asked:** set the splicer formula from the FY 2025-26 sheet (Splicer calls × 1, Assistant calls × 0.5, In SLA × 0.25, Out of SLA × −0.25).
  - **What I found:** the scoring already used this formula through the `CALL_POINTS` defaults, but the fields had never been saved, so the form showed 0.000. Saving that form would have stored zeros and wiped every call score.
- **Files or modules affected:** `emp_tracking/patches/leaderboard_call_defaults.py` (new; writes only fields that are still empty, safe to re-run); `emp_tracking/patches.txt`.
- **Testing:** On newsite.local, I ran the patch through `bench execute`.
  - The stored values and the loaded form both show 1 / 0.5 / 0.25 / 0.25 / 0.5 / 0.5.
  - **FY 2025-26 splicer totals** from the stored Staff Monthly Performance months: Arun Charhate 618.75 and Shamburaj Khilare 435, the same as the formula on the user's table.
  - **Where totals differ, the cause is the source data**, not the formula:
    - Some stored In / Out SLA counts differ from the pasted table. For example, Sanket Kotkar's Out SLA is 277 stored against 290, and Rohan Tupe's is 387 against 427.
    - The pasted Total Score column does not follow its own formula on several rows. For example, Akshay Chavan's sheet total is 588.5, but the formula on the same row gives 538.5.
  - **Not run:** `bench migrate` has not been run yet; it will mark the patch as done without changing the stored values. The form was not opened in a browser.
- **Pending items:**
  - The differing SLA counts and sheet totals need checking against the original monthly sheets.
  - Dilip Pawar and Mahesh Khedekar (marked * on the sheet) have no FY 2025-26 months stored.

## 2026-10-27: Network Topology dashboard: feeder tree per node and failure impact

- **Summary:** A new Desk page, **Network Topology** (`/app/network-topology`; EVision menu → Network → Network Topology; also the "Topology" button on each GIS Node form).
  - **All Nodes view:** one card per node with sites, levels, open faults, upstream / fed nodes, and the "most critical" site (the one whose failure cuts off the most others).
  - **One node view:** the feeder tree drawn left to right. The node comes first, then each site under the site that feeds it, built from the Site ETIPL codes the same way as the Site Diagram.
    - A site whose feeder code has no Site hangs under the nearest code above it.
    - A site without a code hangs under its B Location.
  - **What-if simulation** (nothing is saved):
    - Click a site box to mark it as stopped; every site fed through it turns orange, and the Impact panel counts and lists them.
    - **Node Down** stops the whole node, plus the nodes fed from it.
    - **Open faults as down** marks sites with an open complaint (workflow state not Closed / Resolved / Fiber Restored / Rejected) as stopped.
  - **Side panels:** Most Critical Points (top 10, click to simulate), Open Faults and Upstream.
  - **Tree tools:** Find site, zoom, collapse / expand.
  - **Hand tool (follow-up, same day):** press and drag the tree to move it in any direction; the scrollbars are hidden.
    - A drag is not counted as a click on a box.
    - The tree now keeps its position when a click redraws it; before, it jumped back to the top-left.
    - Tested only with `node --check` and the stubbed Node run; not tried in a browser.
  - **Live faults on by default (follow-up, same day):** "Show open complaints as down" is now ticked when a node opens and after Reset. A site with an open complaint is a red box and its branch is orange without any click; untick it for a clean what-if view.
    - Tested on the live V0N data with the stubbed Node run. Open complaint CMP-2610-02728 on V0N.1.1.2.1 (Audumbar Complex A Wing) drew 1 red box and 2 orange boxes (V0N.1.1.2.1.1 Aryan Complex and V0N.1.1.2.1.2 DK Heights Audumber Complex).
    - Not tried in a browser.
  - **New field: "Fed From Node"** (`custom_fed_from`, Link GIS Node) on GIS Node records which node feeds this one, so a node failure also reaches the nodes downstream of it.
- **Reason:** The user asked for a new sidebar item showing each node's topology and what is affected when one part stops working.
- **Files or modules affected:**
  - New: `emp_tracking/emp_tracking/page/network_topology/` (`.json`, `.py`, `.js`).
  - Changed: `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (field, menu link); `emp_tracking/public/js/gis_node.js` (Topology button).
- **Testing:**
  - **Server (newsite.local):** I ran `bench migrate`, which created the page and the field. The menu link is in the EVision, Helpdesk NOC and FTTH Tracker sidebars.
    - The overview returned 22 nodes.
    - V0N: 122 sites, 6 levels, 13 first-level sites. Its most critical point is V0N.9, which feeds 57 sites. Every parent is a site of the same node, and all 122 sites are placed in the tree.
    - D1J: 95 sites, 7 levels. Its most critical point is D1J.1, which feeds 39 sites.
    - Fed-from chain test (D1J ← V0N, 1VD ← D1J, rolled back): V0N fed 2 nodes (188 more sites).
  - **This PC:** I ran the page's JS in Node with Frappe stubbed, on the real V0N data.
    - Stopping V0N.9 marked exactly 57 sites as affected, matching the server, and drew 123 boxes and 58 cut lines.
    - Node Down affected all 122 sites.
    - Collapse left 14 boxes, and the search highlighted 2 sites.
    - `node --check` passed and the Python files parse.
  - **Not checked:** the page in a real browser (look, clicks, zoom), the GIS Node button, and a login as a non-admin user.
- **Pending items:**
  - **No node-to-node data yet:** "Fed From Node" is empty on every node, so Node Down only covers the node's own sites until it is filled in.
  - **Open faults:** the 4 open complaints on the site have no site or node, so no fault shows on any tree yet.
  - **What the topology covers:** it shows feeder relations between sites. It does not trace KMZ routes or individual fiber cores.

## 2026-10-27: KMZ Map dashboard, with the full KMZ path and filters

- **Summary:** A new Desk page, **KMZ Map** (`/app/kmz-map`; EVision menu → Network → KMZ Map; also the "KMZ Map" button on each GIS Node form). Work started 2026-10-26 and finished 2026-10-27.
  - **On the map:** every KMZ Route as a line and every KMZ Point as a pin, coloured by GIS Node. A node's own pin ("C1U Node") is larger and labelled, and rows with no node are grey.
  - **Map controls:** Street / Satellite tiles (Frappe's own Leaflet and tiles), and Routes / Pins layers that can be switched off.
  - **Filters:** GIS Node, Area, KMZ File, KMZ Path contains (e.g. "C1U" or "Icon Residency"), Matched By (including Not Matched), Site, and Routes / Pins / both.
  - **KPI tiles:** routes, route km, pins, GIS Nodes, and rows with no node.
  - **Node list:** shows each node's counts; clicking a node filters the map to it, and clicking "No Node" shows the unmatched rows.
  - **Popup:** clicking a line or pin loads its node, site, length / coordinates, KMZ file, full KMZ path and how it was matched, with a link to the record.
  - **Drawing limits:** up to 4,000 routes and 8,000 pins are drawn at once, and the page says when a filter is needed to see the rest.
  - **New field: KMZ Path** (`custom_kmz_path`) on KMZ Route / KMZ Point holds the full folder chain inside the KMZ (e.g. "My Places / C1U / Kaypee Granduer to VIVANTA PRIMERA SOCIETY Encloser"). KMZ Upload now fills it.
  - **Backfill:** patch `backfill_kmz_path` filled it for the rows of the 8 uploads already made, without changing anything else.
- **Reason:** The user asked for one dashboard to view the KMZ, with its whole path, on a map with filters.
- **Files or modules affected:**
  - New: `emp_tracking/emp_tracking/page/kmz_map/` (`.json`, `.py`, `.js`) and `emp_tracking/patches/backfill_kmz_path.py`.
  - Changed: `emp_tracking/patches.txt`; `emp_tracking/emp_tracking/doctype/kmz_upload/kmz_upload.py` (fills KMZ Path, shared `row_key()`); `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (field, menu link); `emp_tracking/public/js/gis_node.js` (KMZ Map button).
  - Nothing in FTTH Tracker was changed.
- **Testing:** On newsite.local:
  - **Data on the site:** 8 KMZ Uploads already existed (Part 01 to Part 08, run from the form on 2026-10-26), with 10,650 routes and 27,898 pins.
  - **Backup and migrate:** I took a backup (`20261027_092704`), then ran `bench migrate`. The backfill filled 38,548 rows, leaving 0 without a path, and the uploads' counts stayed the same.
  - **Rolled-back rerun:** a rerun of Part 08 inside a rolled-back transaction created 0 rows.
  - **API checks:**
    - No filter: 10,650 routes, 6,654 km, 27,898 pins and 351 nodes; 4,000 lines and 7,999 pins drawn (limit reached), a 2.7 MB response in 1.3 s.
    - C1U: 21 routes and 94 pins (27 KB). "Icon Residency" path: 1 route and 2 pins. Part 03: 1,394 routes and 3,920 pins. Area and Not Matched filters also returned data.
    - The popup method returned the full path, and it refuses non-KMZ doctypes.
  - **Page:** the page loads with its script and 4 roles, and the menu link is in 3 sidebars. The JS passed `node --check` and the Python files parse.
  - **Not checked:** the page in a browser (map drawing, tiles, popups, filters), the GIS Node button, and a login as a non-admin user.
- **Pending items:**
  - **Unfiltered view:** it is capped and about 2.7 MB; a filter is needed to see every row.
  - **Unmatched rows:** 23,147 rows (60%) have no node, so the unfiltered map is mostly grey.
  - **Map tiles** come from the internet (OpenStreetMap / Esri), as in Frappe's own map view.

## 2026-10-26: KMZ Upload: one KMZ, matched to GIS Nodes by node name and building name

- **Summary:** A new doctype, **KMZ Upload** (EVision menu → Network → Upload KMZ). You attach a whole KMZ / KML and click **Match & Import**. A background job turns every route and pin into FTTH Tracker's KMZ Route / KMZ Point and files each one under a GIS Node. First match wins:
  - **Node name:** the pin is named with a GIS code (B1V, B1V05), the nearest folder above it is, or a route ends at the node ("Delight Pride to R0C Node").
  - **Building name:** the pin name, or either end of a route "A to B", equals a Site / Node Site name or a Site's B Location. Words like ODF, Encloser, JC, Node and B end are ignored, and a name that starts with the other (8+ letters) also counts. A name found under two nodes is not used.
  - **Same folder:** the rest of a building folder takes the node its matched pins got.
  - **Row details:** custom fields on KMZ Route / KMZ Point record how each row was matched (Matched By), the Site it was matched to, and the KMZ Upload it came from.
  - **Unmatched rows** are still imported without a node, and the form lists them. The log lists folders named like a GIS code that have no GIS Node.
  - **No duplicates:** the dedupe keys are FTTH Import's, so a file loaded through both never makes duplicates. Re-running only fills a missing node. Polygons are skipped.
  - **On the GIS Node form**, the rows appear in that node's "Imported KMZ Files" table.
- **Reason:** The user asked for one option to add a whole KMZ, matched to nodes by building name and node name.
- **Files or modules affected:** `emp_tracking/emp_tracking/doctype/kmz_upload/` (new: `.json`, `.py`, `.js`); `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (KMZ Route / KMZ Point Custom Fields, menu link). Nothing in FTTH Tracker was changed.
- **Testing:** On newsite.local:
  - **Backup and migrate:** I took a backup (`20261026_150447`), then ran `bench migrate`, which created the doctype and the fields. The "Upload KMZ" link is in the EVision, Helpdesk NOC and FTTH Tracker sidebars.
  - **Full import test:** I ran a full import of `KMZ_Till_16.09.2026_Part_08.kmz` inside one transaction, then rolled it back. Afterwards there were 0 KMZ rows and 0 KMZ Uploads.
    - The file has 4,113 placemarks; 325 polygons were skipped, leaving 3,541 unique rows: 837 routes and 2,704 points.
    - Matched rows: 876 by node name, 257 by building name, and 130 by same folder. These cover 96 GIS Nodes and 65 Sites.
    - 2,278 rows were not matched. Most are folders with no node: the Pathare Vasti Lohgaon survey, the PUNE_MAH_PUN2121 FAT plan, and cameras / switches. The log reports 04F as a code-like folder with no GIS Node.
    - B1V's "Imported KMZ Files" table showed its rows.
  - **Re-run:** it created 0 rows and reported 3,541 as already imported.
  - **Validation:** a non-KMZ attachment was blocked.
  - **Not checked:** the form and button in a browser, the job through the real queue (the test called it directly), and a login as a non-admin user.
- **Pending items:**
  - **The real import has not been run;** the user starts it from the form.
  - **Folders with no node** (survey and planning data) stay unmatched. Matching by distance to the nearest node pin is not done.
  - **Short names:** building names shorter than 4 letters are not matched.

## 2026-10-26: GIS Node: "KMZ Files" section

- **Summary:** Each GIS Node form has a new collapsible "KMZ Files" section, placed above the Site Diagram. It has three parts:
  - **KMZ File:** an Attach field for uploading the node's .kmz / .kml file.
  - **KMZ Folder Path:** a text field for where the node's KMZ is kept on the shared drive.
  - **Imported KMZ Files:** a table of the KMZ source files that FTTH Tracker imported for this node. It shows the folder inside the KMZ and the route and point counts, and each count links to the filtered KMZ Route / KMZ Point list.
- **Reason:** The user asked to see the KMZ file path under each node.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (GIS Node Custom Fields; the Site Diagram section now comes after the KMZ section); `emp_tracking/overrides/gis_node.py` (new `get_kmz_files`); `emp_tracking/public/js/gis_node.js` (`render_kmz_files`). Nothing in FTTH Tracker was changed.
- **Testing:** On newsite.local:
  - **Fields:** I ran `setup.after_migrate()`, which created the fields. The columns `custom_kmz_file` and `custom_kmz_path` exist, and the field order is KMZ section, then Site Diagram.
  - **API:** `get_kmz_files("03W")` returns `[]`, because the site has no KMZ Route / KMZ Point rows yet.
  - **Grouping:** with two temporary KMZ Points inserted and then rolled back, it returned one row with 2 points.
  - **Static checks:** the JS passed `node --check` and the Python files parse.
  - **Not checked:** the form in a browser, uploading a file, and a login as a non-admin user.
- **Pending items:**
  - The imported list stays empty until KMZ files are imported through FTTH Import on this site.
  - KMZ Folder Path is free text; it is not checked against the drive.

## 2026-10-26: Fiber Store: cable drum inward / outward register with a dashboard

- **Summary:** The store's fiber register ("Fiber Maintenance Project Data April 2026-2027": Outward Details, Inward Details and the Team Wise Fiber summary) now lives in ERPNext's own stock features, with no new doctypes.
  - **Items and drums:** each fiber type (6F / 12F / 24F / 48F / 96F) is an Item in metres, and each drum is a Batch named "<type>-<Cable ID>". Accessories are plain Items: closure, sleeve, rope, power meter, cleaver and IPA.
  - **Inward** is a Material Receipt into a new "Fiber Store" warehouse, with the party as a standard Supplier.
  - **Outward** is a Material Issue. Custom Fields on Stock Entry hold the job: Link ID, Project / Maintenance, A / B end, area, team, client, issued to, own / vendor and vendor bill. Stock Entry Detail holds the start / end meter readings.
  - **Validation:** a `validate` hook blocks an End Reading above the Start Reading and fills the entry's total fiber metres.
  - **Dashboard:** a standard Frappe Dashboard, "Fiber Store", with 4 Number Cards and 9 Dashboard Charts: metres issued per month (total, maintenance, project), received per month, by team, project vs maintenance, by client, by person / vendor and top areas. Drum balances use the standard "Batch-Wise Balance History" and "Stock Balance" reports.
  - **Menu:** a new "Fiber Store" section in the EVision menu.
  - **Stock Settings:** "Activate Serial / Batch No for Item" and "Use Serial / Batch fields" were switched on.
  - **Import:** the PDF's rows were read with pdfplumber into `patches/fiber_register_2026_27.json` and loaded by a patch.
- **Reason:** The user asked for a visual of the inward / outward fiber data, built with Frappe's existing features.
- **Files or modules affected:** `emp_tracking/fiber_store.py` (new); `emp_tracking/patches/import_fiber_register.py`, `patches/fiber_register_2026_27.json` (new); `emp_tracking/patches.txt`; `emp_tracking/hooks.py` (`after_migrate`, `doc_events`); `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (menu).
- **Testing:** On newsite.local:
  - **Backup:** I took a database backup first (`20261026_142932-newsite_local-database.sql.gz`).
  - **Trial run:** before the import, two sample entries posted and were rolled back, and an End Reading above the Start Reading was blocked.
  - **Migrate and import:** `bench migrate` ran the patch. It created 1 opening entry (139 drums / accessories in hand on 2026-04-01, 132,346 m), 404 inward entries and 1,162 outward entries, with 0 failures and no batch below zero.
  - **Fix on the first run:** 11 inward rows without a Sr No were first skipped as duplicates. I fixed the reference and re-ran, which posted 12 rows. The extra one was a second copy of the first such row, which the first run had already posted, so I cancelled that first copy (MAT-STE-2026-00360).
  - **Maintenance totals** match the sheet's Team Wise summary exactly for every team and month: 258,378 m (Team 1/6 117,759; Team 2 35,589; Team 3 34,003; Team 4 26,079; Team 5 44,948).
  - **Project totals** match for every team and month except Team 5 in July. The sheet has 6,717 m there and the register 4,708 m. The 2,009 m gap is the three "Rope" rows, which the sheet's summary counts as cable and the register keeps as rope.
  - **Dashboard check:** the charts and cards return data, and the menu link is in 3 sidebars.
  - **Not checked:** the dashboard in a browser, and a login as a non-admin user.
- **Pending items:**
  - **Opening stock is derived.** It comes from each drum's first reading, not from a physical count.
  - **Sheet errors kept as they were:**
    - Some rows have an End Reading above the Start Reading (e.g. S.No 108 and 622). They were posted with the sheet's Total cable and without readings, and the remarks say so.
    - Some rows have text in Total cable ("1430 H", "5 Ltr"); the number was used.
    - Vendor names are spelled differently in places (e.g. "Swarad" / "Swarad Connect").
  - **Dashboard totals differ from the sheet's summary.** The cards include vendor rows (e.g. Sheetal Enterprises, Spine Teleinfra), which the summary leaves out. Maintenance shows 260,878 m and Project 190,570 m.
  - **No prices.** Stock is posted at zero value.

## 2026-10-26: Visual "Employee Performance" dashboard page

- **Summary:** New Desk page `/app/employee-performance`, in the card style of the NOC Dashboard. The "Maintenance Calls" tab (Designation, From, To filters) shows KPI tiles (people, calls, SLA %, average MTTR, field time per day, leaves), a top-3 podium, score bars with levels and badges, a monthly calls / points chart, SLA % by month against a 70% target, In vs Out of SLA per person, a field / home / office donut and average MTTR per person. Clicking a person opens their profile: rank, level progress, badges, KPI tiles and month-by-month charts. The "FTTH / Projects" tab draws the job-based ranking (RFS, fiber, home pass) from the Performance Leaderboard report as a podium and bars. In the EVision menu, the page replaces the Performance Leaderboard report link. The report still works by URL.
- **Reason:** The user asked to see employee performance in visual form only, like the other dashboards, not as a table.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/employee_performance/` (new: `employee_performance.json`, `.py`, `.js`, `__init__.py`); `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (Dashboards menu).
- **Testing:** On newsite.local: `bench migrate` created the Page with no errors, and the menu has the link in 3 sidebars. `get_calls_dashboard` returned 5 supervisors and 12 splicers for April 2025 to today, with 12 trend months and the time split. The person view for Sanket Kotkar returned 12 months. `get_jobs_dashboard` (Vendor, from 2026-01-01) returned 16 rows (80 RFS, 14,216 m fiber). `bench clear-cache` ran. Locally: `node --check` passed. Not checked: the page in a browser (layout and charts), or as an Area Manager.
- **Pending items:** "Rider" shows an empty state, because the sheet data lists riders under Splicer. The figures are still the typed FY 2025-26 data.
- **Follow-up (same day):** An Employee dropdown was added to the Maintenance Calls tab. It lists, A to Z, the people with data for the chosen designation and period. Picking one opens their profile, and "All Employees" goes back to the full view. Clicking a name on the page also updates the dropdown. Checks: `node --check` passed and `bench clear-cache` ran on newsite.local. The dropdown has not been tried in a browser.
- **Follow-up (2026-10-27): complaint calls by area, with times.** The Maintenance Calls tab now also reads the real complaints in Complaint Information (received in the chosen period):
  - New **Area** filter. It narrows only the complaint parts, because the monthly figures have no area.
  - Main view: a **Calls by Area** chart (each complaint counted once) and **Who Attended Where**: each person's calls, restored and in-SLA counts, and calls per area. The Splicer view counts Splicer / 2nd Splicer, the Rider view Rider / 2nd Rider, and Supervisor all four. People with complaints but no monthly row are included; their names come from Employee, and they are added to the Employee dropdown.
  - Person profile: their calls by area, plus a **Complaint Calls** table. One row per complaint: Area, Site / Link, Operator, the person's role, Received, Assigned to Team, Restored, Time to Assign, Time to Restore (EVisions MTTR), SLA, Status. The complaint number links to the form.
  - Hidden for users who may not read Complaint Information. Their own complaint permissions apply.
  - **Reason:** The user asked to see how many calls a splicer attended in an area, and when each complaint was assigned and done.
  - **Files:** `page/employee_performance/employee_performance.py` (`complaint_calls`, `designation_roles`, `area_calls`, `area` argument), `employee_performance.js` (Area filter, `area_cards_html`, `area_chart`, `person_complaints_html`).
  - **Testing:** `node --check` and a Python parse passed. On newsite.local through `bench console`: Splicer view gives Amit Jadhav 1 call in Pune; Rider view gives Rahul Patil 1; the profile gives CMP-2609-00005 with role Splicer; Area Pune gives 1 person and Akurdi 0; a one-day period includes the complaint at 13:51; Guest gets None. `bench migrate` and `clear-cache` ran. **Not checked:** the page in a browser.
  - **Pending:** Only 6 complaints exist (1 with a splicer), and "Assigned to Team" / "Restored" are filled only when the workflow reaches those steps, so most of these cards stay empty until complaints are worked in the system. The FY 2025-26 monthly sheet data has no per-complaint detail.
- **Follow-up (2026-10-27): Monthly Trend legend in the top-right corner.** The chart's own Calls / Points legend overlapped the bars, so it is now hidden (`showLegend: 0`). The same legend is shown in the card header's top-right corner instead. File: `employee_performance.js`. `node --check` passed. Not checked in a browser, and `bench clear-cache` not run.

## 2026-10-24: Maintenance calls, SLA and location data in the Performance Leaderboard

- **Summary:** New doctype "Staff Monthly Performance" (one record per person per month: total days, leaves, working days, average daily time on field / home / office location, calls as supervisor or splicer, calls as assistant splicer, In / Out of SLA, average MTTR, score). The FY 2025-26 Summary sheets of the two "Location and Calls Data" files (Supervisor; Splicer and Rider) were transcribed into `patches/staff_performance_fy2025_26.json` and loaded by a patch: 17 people, 204 person-months, April 2025 to March 2026, linked to their Employee records except Dhammadip Jondhale (no Employee). The Performance Leaderboard has a new Source "Maintenance Calls" with a Designation filter. It scores each month with the sheets' formulas: Supervisor = calls + 0.5 × In SLA − 0.5 × Out SLA; Splicer / Rider = splicer calls + 0.5 × assistant calls + 0.25 × In SLA − 0.25 × Out SLA. The weights are editable in Leaderboard Settings (new "Maintenance Calls" section). It shows SLA %, call-weighted average MTTR, average field time and working hours, leaves, levels, medals and badges (Call Champ, SLA Star, Fast Fixer, Field Warrior, Always There). The doctype is in the EVision menu under Dashboards.
- **Reason:** Requested: add the supervisor and splicer/rider location and calls data to the performance report.
- **Files or modules affected:** `emp_tracking/performance.py` (`CALL_POINTS`, `score_calls`, `build_call_leaderboard`); `emp_tracking/tests/test_performance.py` (2 new tests); `emp_tracking/emp_tracking/doctype/staff_monthly_performance/` (new); `emp_tracking/emp_tracking/doctype/leaderboard_settings/leaderboard_settings.json`; `emp_tracking/emp_tracking/report/performance_leaderboard/performance_leaderboard.py`, `.js`; `emp_tracking/patches/import_staff_performance.py`, `patches/staff_performance_fy2025_26.json` (new); `emp_tracking/patches.txt`; `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (menu link).
- **Testing:** Locally: 7 unit tests passed (including one sheet value per formula), `py_compile`, `node --check`. On newsite.local: `bench migrate` ran the patch (204 records created); the report returned 5 supervisors and 12 splicers for April 2025 to March 2026. Supervisor scores match the supervisor Sheet1 (Sachin 1865, Sanket Kandhare 1826.5, Akash 1389); Rahul Dilliwala is 2060 against the sheet's 2062. An empty period returns a message, and the FTTH Vendor ranking still returns 16 rows. No new Error Log entry from this code. Not checked: the report and the form in a browser (filter show/hide when choosing Maintenance Calls), or a login as an Area Manager.
- **Pending items:** The sheets' own yearly totals differ from the sum of their monthly rows for some people (for example Rohan Tupe Out SLA 427 against 387, Akshay Chavan In SLA 366 against 316, Amol Waghmare In SLA 307 against 281), so a few splicer scores differ from the MARKS SUMMARY sheet. The monthly rows were used. Not loaded: Raj Kashinath Rathod (rows are #REF! errors), Dilip Pawar and Mahesh Khedekar (no monthly summary rows). The figures are typed data. Working them out from Complaint Information (splicer / rider, MTTR, SLA) and Employee Checkin would keep them current; not done yet.

## 2026-10-24: Node merged into GIS Node

- **Summary:** The Node master (this app) is merged into GIS Node (FTTH Tracker), which is now the only node master. Site.node and Complaint Information.node_id link to GIS Node. A patch moved the data: 21 of the 22 Nodes already existed in GIS Node; "OWC" was a typo for GIS "0WC" (Warje), and its 1 Site was moved there. The Node doctype was removed (Frappe deleted it as an orphan; the old `tabNode` table is still in the database). The Node form's Site Diagram moved to the GIS Node form (Custom Field `custom_site_diagram`, script through `doctype_js`). GIS Node's Connections panel now also lists Sites and Complaints (`override_doctype_dashboards`). OverHead roles get select / read on GIS Node instead of Node. "Nodes" left the EVision and Helpdesk NOC menus. `required_apps = ["ftth_tracker"]` was added to hooks.py, because two links now point at an FTTH Tracker doctype. The Team 2 site import patch now creates GIS Nodes instead of Nodes, which only matters on a new site.
- **Reason:** GIS Node and Node held the same GIS codes. The user asked to check the data and merge them.
- **Files or modules affected:** `emp_tracking/patches/merge_node_into_gis_node.py` (new), `patches/import_team2_sites.py`, `patches.txt`; `emp_tracking/overrides/gis_node.py` (new); `emp_tracking/public/js/gis_node.js` (new, moved from `doctype/node/node.js`); `emp_tracking/emp_tracking/doctype/node/` (removed); `doctype/site/site.json`; `doctype/complaint_information/complaint_information.json`, `.js`; `workspace_sidebar/helpdesk_noc.json`; `hooks.py`; `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`OH_LINK_PERMS`, menu, `CUSTOM_FIELDS`, `grant_oh_link_permissions`).
- **Testing:** Before the change I backed up newsite.local (`20261024_163849-newsite_local-database.sql.gz`) and exported the 22 Node rows to `sites/newsite.local/private/backups/20261024-node-before-merge.tsv`. After `bench migrate` on newsite.local: all 696 Sites link to an existing GIS Node; a Site saves; GIS Node shows the Sites & Complaints connections and has the Site Diagram field; OverHead roles have select / read on GIS Node; neither menu links Node. The first migrate logged "rebuilding the desk menu after migrate failed": `frappe.permissions.add_permission` re-validates GIS Node's standard permission rows, and FTTH Tracker ships "import" ticked on a non-importable doctype. `grant_oh_link_permissions` now inserts the Custom DocPerm row directly. I re-ran the menu rebuild and the grant without errors, and the later migrate was clean. Locally: `py_compile`, `node --check`, JSON loads. Not checked: the GIS Node form in a browser (Site Diagram and Connections).
- **Pending items:** The empty `tabNode` table can be dropped once nobody needs the old rows. FTTH Link ↔ Network Link and Field Staff ↔ Employee are not linked yet. The "import" flag on GIS Node's System Manager / FTTH Manager rows in FTTH Tracker's doctype JSON should be fixed in that app.

## 2026-10-24: One "EVision" tile for dashboards, FTTH and OH Project

- **Summary:** The desk now has one EVision tile in place of the separate Dashboard, OverHead Project and FTTH Tracker tiles. Its menu follows the work: Dashboards (Workforce, FTTH Dashboard, NOC, Performance Leaderboard) → FTTH Work Orders (list, map, imports, GIS summary) → OH Projects → Complaints → Network (GIS Nodes, Nodes, Network Links, Link Register, Sites, Node Sites, KMZ Routes and Points) → Teams & Vendors (Areas, EVisions Teams, Vendors, IBD Teams, Fiber Pulling Teams, Fiber Teams, Field Staff) → Settings (FTTH, Leaderboard). The Dashboard and OverHead Project tiles and sidebars are deleted; the FTTH Tracker and empty WorkForce tiles are hidden. The Helpdesk NOC and FTTH Tracker sidebars carry the same menu, so it stays the same while moving between screens. The FTTH Manager and FTTH User roles also see the tile. FTTH links are left out on sites without ftth_tracker.
- **Reason:** There were too many separate tiles and menus for one business. The user asked to bring them together into one EVision workspace with a proper flow.
- **Files or modules affected:** `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py` (`SIDEBAR`, `OLD_SIDEBARS`, `HIDDEN_ICONS`, `MIRROR_SIDEBARS`, `TILE_ROLES`, `oh_menu()`, `link_exists()`, `make_navigation()`, new `hide_replaced_icons()`); `workforce_dashboard.js` (`EV_SIDEBAR`, `OH_SIDEBARS`).
- **Testing:** On newsite.local I ran `make_navigation()`, then a full `bench migrate`. After both, EVision is visible with 34 menu rows, FTTH Tracker is hidden, the Dashboard and OverHead Project tiles and sidebars are gone, and no Error Log entry came from this code (the only new entry is Helpdesk's search-index rebuild). Locally: `py_compile` and `node --check`. I did not check the desk in a browser, or as an OverHead-only or Employee-only user.
- **Pending items:** Helpdesk NOC keeps its own tile (for NOC users). The menu links the FTTH and OH screens, but the records are not yet linked to each other (GIS Node ↔ Node, FTTH Link ↔ Network Link, Field Staff ↔ Employee).

## 2026-10-24: Performance Leaderboard also scores FTTH Work Orders

- **Summary:** The leaderboard now also reads FTTH Work Orders (status RFS Done) when the ftth_tracker app is installed, next to New Projects. A new "Source" filter picks FTTH Work Order, New Project or both (blank). Each Rank choice uses the matching FTTH field: Employee → Splicer / Assistant Splicer / Splicer 2 / Rider 1 / Rider 2 (Field Staff), Fiber Pulling Team → Fiber Team, Vendor → IBD Team, plus Area, Area Manager and GIS. The period now defaults to 1 January of this year, and Rank defaults to Vendor. The Vendor / Fiber Team / Link Type / Project Type filters were replaced by one Area text filter, because the two sources link to different doctypes.
- **Reason:** The report was empty on newsite.local. The FTTH data copied from OH.local is in FTTH Work Order (1,400 rows; 87 with an RFS Date, the latest on 2026-04-20), while the report read only New Project (4 rows, none with an RFS Date) and only for the current month.
- **Files or modules affected:** `emp_tracking/emp_tracking/report/performance_leaderboard/performance_leaderboard.py`, `performance_leaderboard.js`
- **Testing:** On the server (newsite.local), I ran `execute()` for every Source × Rank combination with no errors. 2026 to date: 16 IBD teams, 46 areas, 8 area managers and 58 GIS nodes ranked; the Area filter works. Locally: `py_compile`, `node --check`, and the 5 unit tests passed. I did not open the page in a browser.
- **Pending items:** The Employee rank is empty for FTTH because only 1 of the 147 RFS Done work orders has a Splicer or Rider filled in. 60 RFS Done work orders have no RFS Date (completed through Issue Type only), so they can't be placed in a period and are not scored. No FTTH work order has "Splicing Snaps A & B" ticked, so each one gets the Missing Snap penalty and none gets the Clean bonus; set the penalty to 0 in Leaderboard Settings if snaps were not tracked for the old data.

## 2026-10-24: Performance Leaderboard (gamified performance report)

- **Summary:** New Script Report "Performance Leaderboard" on New Project. Each project with an RFS Date in the period (cancelled ones excluded) earns points: per RFS, per 100 m fiber, per home pass, an on-time bonus (WO Received → RFS within the target days) and a clean-job bonus (all four fiber/splicing snaps, no re-work). Missing snaps and re-work cost points. Totals give a Level (Rookie → Bronze → Silver → Gold → Platinum → Diamond) with a progress bar to the next level, 🥇🥈🥉 medals for the top 3, badges (Fiber King, Home Hero, Speedster, Clean Sheet, On Fire 4-week streak, Century) and a best weekly streak. A "Rank" filter switches between Employee (everyone in the Fiber Team and Splicing Team tables), Fiber Pulling Team, Vendor, EVisions Team, Area, Area Manager and GIS. Point values are editable in the new single doctype "Leaderboard Settings". Both are added to the desk menu.
- **Reason:** Requested performance report with gamification, built on the existing New Project data in emp_tracking instead of the separate ftth_tracker app.
- **Files or modules affected:**
  - `emp_tracking/performance.py` (new): scoring, levels, badges, streaks (no frappe import)
  - `emp_tracking/tests/test_performance.py`, `emp_tracking/tests/__init__.py` (new)
  - `emp_tracking/emp_tracking/report/performance_leaderboard/` (new): report JSON, Python, JS
  - `emp_tracking/emp_tracking/doctype/leaderboard_settings/` (new): single doctype
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`: menu links in `oh_menu()`, `link_exists()` checks Report links
- **Testing:** Run locally: `python -m unittest emp_tracking.tests.test_performance` (5 tests, passed); the report's `execute()` against a stubbed `frappe` with sample New Project rows for every Rank option (points match hand calculation); `py_compile` on all changed Python; `node --check` on the report JS; JSON files load. Not run on the server: `bench --site newsite.local migrate`, `bench build`, opening the report in the browser, and checking it as Fiber Team / Splicing Team / Area Manager users.
- **Pending items:** Run migrate on newsite.local, then open Leaderboard Settings once and Save so the default points are stored (until then the report uses the same defaults from `performance.py`). An employee in a team gets the full points of a shared project. The FTTH Tracker app's other features (importer, KMZ, link register) were not moved into emp_tracking.

## 2026-10-21: Allow Punch From Anywhere

- **Summary:** New Employee checkbox "Allow Punch From Anywhere" (`custom_allow_punch_from_anywhere`). When ticked, that employee's check-ins skip the HRMS Shift Location radius check (home / office location), so they can punch in or out from anywhere. Everyone else is checked as before. The punch latitude and longitude are still saved.
- **Reason:** Some employees need to punch from any location instead of only near their home or office location.
- **Files or modules affected:**
  - `emp_tracking/overrides/employee_checkin.py` (new): `EmployeeCheckinMixin`
  - `emp_tracking/overrides/__init__.py` (new)
  - `emp_tracking/hooks.py`: `extend_doctype_class` for Employee Checkin
  - `emp_tracking/emp_tracking/page/workforce_dashboard/setup.py`: Employee custom field, created by `after_migrate`
- **Testing:** Local Python syntax check (`py_compile`) only. Not run on the server: `bench --site newsite.local migrate`, and a test check-in outside the radius with the box ticked and unticked.
- **Pending items:** Run migrate on the server, then test both cases. After an HRMS upgrade, confirm that `EmployeeCheckin.validate_distance_from_shift_location` still exists (verified on HRMS 16.19.0).
