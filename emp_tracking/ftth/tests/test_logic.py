# Copyright (c) 2026, Softworld and contributors
# See license.txt
"""Pure-python tests: `python -m unittest emp_tracking.ftth.tests.test_logic` or `bench run-tests --app ftth_tracker`."""

import datetime as dt
import json
import unittest

from emp_tracking.ftth.logic import (
	aging_band,
	aging_days,
	b_end_building,
	b_end_pin_names,
	classify_issue,
	pending_bucket,
	route_map_geojson,
	compute_stage,
	b_end_from_odf,
	derive,
	excel_date,
	fiber_type,
	effective_distances,
	line_length_m,
	needs_send,
	parse_lat_long,
	parse_wo_number,
	split_route_name,
)

WO = "BAL-ANG-UASL-ROM-Maharashtra/PUNE/Capex/FTTH/B2C/New Rollout/Midrise/IBW/20022025/104922"


class TestLogic(unittest.TestCase):
	def test_wo_number(self):
		info = parse_wo_number(WO)
		self.assertEqual(info["wo_id"], "104922")
		self.assertEqual(info["wo_date"], dt.date(2025, 2, 20))
		self.assertEqual(info["segment"], "B2C")
		self.assertEqual(info["building_type"], "Midrise")
		b2b = parse_wo_number("X/PUNE/Capex/FTTH/B2B/New Rollout/Flatbed(G+3)/IBW/28052025/111776")
		self.assertEqual((b2b["segment"], b2b["building_type"]), ("B2B", "Flatbed(G+3)"))
		self.assertIsNone(parse_wo_number("")["wo_id"])

	def test_lat_long_formats(self):
		for text in ("18.5210, 73.9083", "18.5210,73.9083", "18.5210 73.9083", " 18.5210 ,  73.9083 "):
			self.assertEqual(parse_lat_long(text), (18.521, 73.9083))
		self.assertEqual(parse_lat_long("abc"), (None, None))
		self.assertEqual(parse_lat_long("118.5 73.9"), (None, None))

	def test_blank_distance_means_same(self):
		self.assertEqual(effective_distances(130, None, None, None), (130, 130, 130))
		self.assertEqual(effective_distances(1220, 260, None, None), (260, 260, 260))
		self.assertEqual(effective_distances(220, 0, 0, 250), (220, 220, 250))

	def test_route_split_and_length(self):
		self.assertEqual(split_route_name("Gera Grand to ODF GARDEN VIEW"), ("Gera Grand", "ODF GARDEN VIEW"))
		# ~111 m per 0.001 deg latitude
		self.assertAlmostEqual(line_length_m([(73.9, 18.5), (73.9, 18.501)]), 111.2, delta=0.5)

	def test_derive_status_and_warnings(self):
		d = {
			"wo_number": WO, "wo_received_date": dt.date(2025, 2, 20), "ibd_team": "R.K.TECHNOSMART",
			"end_lat_long": "18.52108963626364, 73.90838399580204", "planning_distance": 220,
			"distance_shared": 250, "fiber_id": "20354", "fiber_reading_a": 400, "fiber_reading_b": 180,
			"rfs_date": dt.date(2025, 3, 1), "kmz_done": 0, "kmz_route_length": 400,
		}
		out = derive(d)
		self.assertEqual(out["status"], "RFS Done")
		self.assertEqual(out["wo_id"], "104922")
		self.assertEqual(out["eff_final_distance"], 220)
		self.assertEqual(out["eff_shared_distance"], 250)
		self.assertEqual(out["fiber_used"], 220)
		self.assertEqual(out["rfs_month"], "2025-03")
		self.assertEqual(out["days_to_rfs"], 9)
		self.assertAlmostEqual(out["latitude"], 18.5210896, places=6)
		self.assertEqual(out["has_warnings"], 1)
		text = out["warnings"]
		self.assertIn("shared to Airtel", text)
		self.assertIn("KMZ route length", text)
		self.assertIn("KMZ not marked", text)


	def test_status_progression(self):
		base = {"wo_number": WO, "ibd_team": "x"}
		self.assertEqual(derive(base)["status"], "New")
		self.assertEqual(derive({**base, "planning_distance": 100})["status"], "Survey")
		# 2026-12-21: Status uses the Stage's fiber-work check: a new work order also needs the Route Video
		video = {"route_video": "/v.mp4"}
		self.assertEqual(derive({**base, "planning_distance": 100, "fiber_id": "1"})["status"], "Survey")
		self.assertEqual(derive({**base, "planning_distance": 100, "fiber_id": "1", **video})["status"], "Fiber Laid")
		# FTTH-41270: both reading snaps + Route Video, no Fiber ID -> Fiber Laid (was Survey)
		readings = {"reading_a_snap": "/a.png", "reading_b_snap": "/b.png", **video}
		self.assertEqual(derive({**base, "planning_distance": 100, **readings})["status"], "Fiber Laid")
		# older work order (before PROOF_FILES_FROM): Fiber ID alone still counts
		old = {**base, "planning_distance": 100, "fiber_id": "1", "creation": dt.datetime(2026, 11, 1)}
		self.assertEqual(derive(old)["status"], "Fiber Laid")
		snaps = {**base, "fiber_id": "1", "splicing_snap_a": "/a.jpg", "splicing_snap_b": "/b.jpg"}
		self.assertEqual(derive(snaps)["status"], "Splicing Done")


class TestMonthlySheetRules(unittest.TestCase):
	def test_wo_number_variants(self):
		self.assertEqual(parse_wo_number("MWO NO :-" + WO)["wo_id"], "104922")
		self.assertIsNone(parse_wo_number("-")["wo_id"])
		self.assertIsNone(parse_wo_number("18.4874450625903 73.8731656967")["wo_id"])
		self.assertIsNone(parse_wo_number("AATMANAND APARTMENT")["wo_id"])

	def test_classify_issue(self):
		cases = {
			"Permission issue  A END": "Permission Issue A End",
			"Permission Issue B end": "Permission Issue B End",
			"Permission issue B END, , Mail Approval required": "Permission Issue B End",
			"Mail Approval Required": "Mail Approval Required",
			"OLT pending": "OLT Pending",
			"Completed": "Completed",
			"cancle site": "Cancelled",
			"Yet to Start": "Yet to Start",
			"B end not Belong to Evisions": "B End Not RKBG",
			"Site location not recived": "Site Location Not Received",
			"something odd": "Other",
		}
		for text, expected in cases.items():
			self.assertEqual(classify_issue(text), expected, text)
		self.assertEqual(classify_issue(None, "WIP"), "WIP")  # falls back to the second text
		self.assertIsNone(classify_issue(None, ""))

	def test_dates_and_fiber(self):
		self.assertEqual(excel_date(45431), dt.date(2024, 5, 19))
		self.assertEqual(excel_date("19/3/2026"), dt.date(2026, 3, 19))
		self.assertIsNone(excel_date("19/3/20266"))
		self.assertIsNone(excel_date(200))
		self.assertEqual(fiber_type("24"), "24F")
		self.assertEqual(fiber_type("12F"), "12F")

	def test_status_rules(self):
		base = {"wo_number": WO, "ibd_team": "x", "gis": "G0B", "planning_distance": 100}
		self.assertEqual(derive({**base, "issue_type": "Permission Issue A End"})["status"], "On Hold")
		self.assertEqual(derive({**base, "issue_type": "Cancelled"})["status"], "Cancelled")
		self.assertEqual(derive({**base, "issue_type": "Completed"})["status"], "RFS Done")
		out = derive({**base, "work_completed_date": dt.date(2025, 4, 10)})
		self.assertEqual((out["status"], out["rfs_date"]), ("RFS Done", dt.date(2025, 4, 10)))
		self.assertIn("No WO number yet.", derive({"end_location": "x", "gis": "G0B", "ibd_team": "x"})["warnings"])

	# 2026-12-02: site aging from WO Received Date to financial / final closure, or today
	def test_site_aging(self):
		today = dt.date(2026, 12, 2)
		base = {"wo_number": WO, "wo_received_date": dt.date(2026, 6, 5), "today": today}
		out = derive(base)
		self.assertEqual((out["aging_final"], out["aging_financial"]), (180, 180))
		self.assertIsNone(out["final_closure_date"])
		# paid, but AT / HOTO not done: financial clock stops at the stored date, final keeps running
		paid = {**base, "rfs_date": dt.date(2026, 7, 1), "payment_status": "Fully Received",
				"financial_closure_date": dt.date(2026, 8, 4)}
		out = derive(paid)
		self.assertEqual((out["aging_financial"], out["aging_final"]), (60, 180))
		# fully closed today: final closure date set to today
		closed = {**paid, "at_status": "Done", "hoto_date": dt.date(2026, 8, 1)}
		out = derive(closed)
		self.assertEqual((out["stage"], out["final_closure_date"]), ("Closed", today))
		# cancelled and wrong (future) dates give no aging
		self.assertIsNone(derive({**base, "issue_type": "Cancelled"})["aging_final"])
		self.assertIsNone(aging_days(dt.date(2066, 9, 24), today))

	# 2026-12-02: B Point text -> building name for the master lookup
	def test_b_end_building(self):
		self.assertEqual(b_end_building("Vitthal Seva Sadan-Plan ODF"), "Vitthal Seva Sadan")
		self.assertEqual(b_end_building("Siddhivinayak Heights ODF-1"), "Siddhivinayak Heights")
		self.assertEqual(b_end_building("Fusion City ODF- 3"), "Fusion City")
		self.assertEqual(b_end_building("Connect from VIMAL VILLA ( New ODF Plan using IP1 Cable from JC )"), "VIMAL VILLA")
		self.assertEqual(b_end_building("Odfy Tower"), "Odfy Tower")
		self.assertIsNone(b_end_building("ODF"))
		self.assertEqual(b_end_building("S6F07-Exiting ODF"), "S6F07")
		self.assertEqual(b_end_building("Connect from exiting ODF of HOTEL KETAN"), "HOTEL KETAN")
		self.assertEqual(b_end_building("Existing ODF MUKTAI APARTMENT 0KA14"), "MUKTAI APARTMENT 0KA14")
		self.assertEqual(b_end_pin_names("Ambadi Apartment")[:2], ["Ambadi Apartment", "Ambadi Apartment Encloser"])
		self.assertIn("S6F Encloser", b_end_pin_names("S6F07"))
		self.assertNotIn("AMB Encloser", b_end_pin_names("Ambadi"))

	def test_pending_bucket(self):
		def bucket(**d):
			return pending_bucket(d, d.pop("stage", "Survey by Area Manager"))
		self.assertEqual(bucket(issue_type="Yet to Start"), "YTS - Yet to Start")
		self.assertEqual(bucket(issue_type="Permission Issue B End", survey_distance=50), "ROW Application Pending")
		self.assertEqual(bucket(issue_type="WIP"), "WIP - Work in Progress")
		self.assertEqual(bucket(survey_distance=50, fiber_team="T1"), "WIP - Work in Progress")
		self.assertEqual(bucket(issue_type="Other"), "Survey Pending")
		self.assertEqual(bucket(issue_type="OLT Pending", survey_distance=50), "On Hold - Other Issue")
		self.assertEqual(bucket(rfs_date=dt.date(2026, 1, 1)), "KMZ Pending")
		self.assertEqual(bucket(rfs_date=dt.date(2026, 1, 1), kmz_done=1), "AT / HOTO & Billing Pending")
		self.assertIsNone(bucket(stage="Closed"))
		# 2026-12-02: permission ticks count for work orders created from 2026-12-02
		new = {"creation": "2026-12-03 10:00:00", "survey_distance": 50}
		self.assertEqual(bucket(**new), "ROW Application Pending")
		# 2026-12-04: Yes / No selects (were ticks)
		self.assertEqual(bucket(**new, a_end_permission="Yes"), "ROW Application Pending")
		self.assertEqual(bucket(**new, a_end_permission="Yes", b_end_permission="No"), "ROW Application Pending")
		self.assertEqual(bucket(**new, a_end_permission="Yes", b_end_permission="Yes"), "WIP - Work in Progress")
		self.assertEqual(bucket(creation=dt.datetime(2026, 11, 1), survey_distance=50), "WIP - Work in Progress")

	# 2026-12-02: Handover (HO) Date is the RFS date
	def test_ho_date_is_rfs_date(self):
		ho = dt.date(2026, 11, 20)
		out = derive({"wo_number": WO, "ho_date": ho, "rfs_date": dt.date(2026, 11, 1)})
		self.assertEqual((out["rfs_date"], out["ho_date"], out["status"]), (ho, ho, "RFS Done"))
		old = derive({"wo_number": WO, "rfs_date": dt.date(2025, 5, 1)})
		self.assertEqual(old["ho_date"], dt.date(2025, 5, 1))
		bad = derive({"wo_number": WO, "ho_date": dt.date(1900, 1, 18), "rfs_date": dt.date(2026, 8, 29)})
		self.assertEqual((bad["ho_date"], bad["rfs_date"]), (dt.date(2026, 8, 29), dt.date(2026, 8, 29)))
		self.assertNotIn("ho_date", derive({"wo_number": WO}))

	# 2026-12-02: planned route line between the two ends
	def test_route_map_planned_line(self):
		import json
		d = {"latitude": 18.59, "longitude": 73.81, "b_end_latitude": 18.60, "b_end_longitude": 73.82}
		lines = [f for f in json.loads(route_map_geojson(d))["features"] if f["geometry"]["type"] == "LineString"]
		self.assertEqual(lines[0]["geometry"]["coordinates"], [[73.82, 18.60], [73.81, 18.59]])
		one_end = json.loads(route_map_geojson({"latitude": 18.59, "longitude": 73.81}))["features"]
		self.assertEqual([f["geometry"]["type"] for f in one_end], ["Point"])

	# 2026-12-02: Distance Issue alone also waits for the Project Head's approval
	def test_distance_issue_stage(self):
		# 2026-12-04: A End Permission Yes, else a new work order stays at Survey (logic.a_end_blocked)
		base = {"wo_number": WO, "survey_distance": 120, "a_end_permission": "Yes"}
		self.assertEqual(derive({**base, "distance_issue": 1})["stage"], "B End Approval by Project Head")
		self.assertEqual(derive({**base, "distance_issue": 1, "approval_date": dt.date(2026, 12, 1)})["stage"],
						 "Fiber Team Assignment by Area Manager")
		self.assertEqual([aging_band(d) for d in (0, 30, 31, 180, 181, 400)],
						 ["0-30", "0-30", "31-60", "91-180", "181-365", "365+"])


	# Date: 2026-12-04
	def test_b_end_from_odf(self):
		self.assertEqual(b_end_from_odf("NO:- kindly connect from Exiting RFS ODF COOPERS ARCADE S6F07"), "Coopers Arcade")
		self.assertEqual(b_end_from_odf("Matoshree Apt ODF"), "Matoshree Apt")
		self.assertEqual(b_end_from_odf("ODF SWAMI SANKUL"), "Swami Sankul")
		self.assertEqual(b_end_from_odf("ASM encloser"), "ASM")
		self.assertEqual(b_end_from_odf("The Crest ODF"), "The Crest")
		self.assertEqual(b_end_from_odf("S9I"), "S9I")  # only a code: kept
		self.assertEqual(b_end_from_odf(""), "")
		# 2026-12-14: "Plan building" is not part of the name, however it is typed
		self.assertEqual(b_end_from_odf("Plan builiding Vitthal Seva Sadan"), "Vitthal Seva Sadan")
		self.assertEqual(b_end_from_odf("PLAN BUILDING KUMAR PARK ODF"), "Kumar Park")
		self.assertEqual(b_end_from_odf("Planned bulding - Shree Heights"), "Shree Heights")
		self.assertEqual(b_end_from_odf("Plan Bldg Ganesh Apt"), "Ganesh Apt")
		self.assertEqual(b_end_from_odf("Sai Building"), "Sai Building")  # a real name keeps "Building"
		self.assertEqual(b_end_building("Plan builiding Vitthal Seva Sadan"), "Vitthal Seva Sadan")
		self.assertEqual(b_end_building("Vitthal Seva Sadan-Plan ODF"), "Vitthal Seva Sadan")

	# Date: 2026-12-04
	def test_a_end_permission_holds_stage(self):
		new = {"creation": "2026-12-04 10:00:00", "survey_distance": 50}
		self.assertEqual(compute_stage(new), "Survey by Area Manager")
		self.assertEqual(compute_stage({**new, "a_end_permission": "No"}), "Survey by Area Manager")
		self.assertEqual(compute_stage({**new, "a_end_permission": "Yes"}), "Fiber Team Assignment by Area Manager")
		# older work orders never had the question: not held
		self.assertEqual(compute_stage({"creation": "2026-11-01 10:00:00", "survey_distance": 50}),
			"Fiber Team Assignment by Area Manager")

	# Date: 2026-12-10
	def test_a_end_no_stops_everything(self):
		old = {"creation": "2026-11-01 10:00:00", "a_end_permission": "No"}
		# not surveyed, old work order, even with fiber team and handover date: stays at Survey
		self.assertEqual(compute_stage(old), "Survey by Area Manager")
		self.assertEqual(compute_stage({**old, "survey_distance": 50, "fiber_team": "T1"}), "Survey by Area Manager")
		self.assertEqual(compute_stage({**old, "rfs_date": dt.date(2026, 12, 1)}), "Survey by Area Manager")
		# only cancelling goes past it; Yes releases it
		self.assertEqual(compute_stage({**old, "issue_type": "Cancelled"}), "Cancelled")
		self.assertEqual(compute_stage({**old, "a_end_permission": "Yes", "survey_distance": 50}),
			"Fiber Team Assignment by Area Manager")

	# Date: 2026-12-10
	def test_save_keeps_stage_until_sent(self):
		d = {"wo_number": WO, "creation": "2026-12-10 10:00:00", "survey_distance": 50, "a_end_permission": "Yes"}
		# same person (Area Manager: Survey -> Fiber Team Assignment) moves on with a plain Save
		self.assertEqual(derive(d, keep_stage="Survey by Area Manager")["stage"], "Fiber Team Assignment by Area Manager")
		# to someone else (Fiber Team): kept until sent, next_stage says where it is going
		out = derive({**d, "fiber_team": "T1"}, keep_stage="Fiber Team Assignment by Area Manager")
		self.assertEqual((out["stage"], out["next_stage"]), ("Fiber Team Assignment by Area Manager", "Fiber Work by Fiber Team"))
		# without keep_stage (Send button / imports) it moves on
		self.assertEqual(derive({**d, "fiber_team": "T1"})["stage"], "Fiber Work by Fiber Team")
		# cancel, close and RFS Done also wait for the button
		self.assertTrue(needs_send("Survey by Area Manager", "Cancelled"))
		# 2026-12-31: the AT & HOTO stage is the Senior O&M Manager's now (was Accounts' from 2026-12-19)
		self.assertTrue(needs_send("Final Details by Project Head", "AT & HOTO by Senior O&M Manager"))
		self.assertTrue(needs_send("Billing by Accounts", "Closed"))
		self.assertFalse(needs_send("AT & HOTO by Senior O&M Manager", "AT & HOTO by Senior O&M Manager"))
		# 2026-12-31: AT & HOTO -> Billing goes from the Senior O&M Manager to Accounts: waits for the Send button
		# (before, both were Accounts' and it moved on Save)
		self.assertTrue(needs_send("AT & HOTO by Senior O&M Manager", "Billing by Accounts"))

	# Date: 2026-12-04
	def test_route_map_road_line(self):
		d = {"latitude": 18.59, "longitude": 73.81, "b_end_latitude": 18.60, "b_end_longitude": 73.82}
		road = [[73.82, 18.60], [73.815, 18.595], [73.81, 18.59]]
		lines = [f for f in json.loads(route_map_geojson(d, road_coords=road))["features"] if f["geometry"]["type"] == "LineString"]
		self.assertEqual([f["properties"]["name"] for f in lines], ["Road route (B end to A end)"])
		self.assertEqual(len(lines[0]["geometry"]["coordinates"]), 3)

	# Date: 2026-12-04
	def test_route_video_and_splicing_photos_needed(self):
		base = {"creation": "2026-12-04 10:00:00", "survey_distance": 50, "a_end_permission": "Yes",
				"fiber_team": "T1", "fiber_id": "F1"}
		# Fiber Work needs the Route Video on new work orders
		self.assertEqual(compute_stage(base), "Fiber Work by Fiber Team")
		fibered = {**base, "route_video": "/files/route.mp4"}
		self.assertEqual(compute_stage(fibered), "Splicer Assignment by Area Manager")
		# Splicing: the tick alone is not enough, both photos are
		spliced = {**fibered, "splicer": "S1", "splicing_snaps_done": 1}
		self.assertEqual(compute_stage(spliced), "Splicing by Splicing Team")
		self.assertEqual(compute_stage({**spliced, "splicing_snap_a": "/a.jpg"}), "Splicing by Splicing Team")
		self.assertEqual(compute_stage({**spliced, "splicing_snap_a": "/a.jpg", "splicing_snap_b": "/b.jpg"}),
			"Final Details by Project Head")
		# older and imported work orders keep the tick rule
		old = {**base, "creation": "2026-12-03 10:00:00", "splicer": "S1", "splicing_snaps_done": 1}
		self.assertEqual(compute_stage(old), "Final Details by Project Head")
		self.assertEqual(compute_stage({**old, "creation": "2026-12-04 10:00:00", "ftth_import": "IMP-1"}),
			"Final Details by Project Head")
		# derive ticks from the files, and clears a tick without them on new work orders
		out = derive({**spliced, "wo_number": None})
		self.assertEqual((out["splicing_snaps_done"], out["route_video_done"]), (0, 1))


if __name__ == "__main__":
	unittest.main()
