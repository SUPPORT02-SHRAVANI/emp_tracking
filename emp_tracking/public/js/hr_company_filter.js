// Copyright (c) 2026, milind and contributors
// For license information, please see license.txt

// ---------------------------------------------------------------------------------------------
// Soft company filter for HR / payroll lists. Created 2026-12-11.
//
// Added to the list JS of the HR / payroll doctypes in hooks.py (doctype_list_js, HR_COMPANY_LISTS),
// so it runs right after HRMS's own list settings for the doctype are loaded. The logic lives in
// hr_company_picker.js (app_include_js): wrap_loaded() makes every loaded HR list open with
// Company = the company chosen on the "Frappe HR" desk tile (the user's default company).
//
// Change log
//   2026-12-11  Created.
// ---------------------------------------------------------------------------------------------

if (window.emp_tracking_hr_company) window.emp_tracking_hr_company.wrap_loaded();
