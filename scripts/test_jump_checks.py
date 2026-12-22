"""Synthetic captures for the standing jump option in stride_checks."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from stride_checks import audit, sample_times


class JumpTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.asset = Path(tmp.name) / "motion.glb"
        self.asset.write_bytes(b"jump fixture")
        keys = [0, .2, .4, .6, .8, 1, 1.2, 1.4]
        self.jump = dict(
            takeoff_s=.4, apex_s=.6, touchdown_s=.8, settled_s=1.2,
            gravity_mm_s2=1000, arc_error_mm=.1, floor_error_mm=.5, min_dip_mm=10,
            transfer_mm_s=60, settle_mm=1, seam_mm_s=5, feet={}
        )
        self.plan = dict(clip="Jump", setup="calm", keys_s=keys, jump=self.jump,
                         clearance_mm={"cuff_R": 1, "hair_cape": 0, "beard_clasp": 0},
                         layers={k: dict(pin_mm=.01, travel_mm=2, seam_mm=.01)
                                 for k in ("Hair", "Beard", "Cape")})
        self.data = dict(
            asset_sha256=np.array(hashlib.sha256(self.asset.read_bytes()).hexdigest()),
            clip=np.array("Jump"), setup=np.array("calm"), seconds=sample_times(keys),
            height_mm=np.array([100, 100, 80, 90, 110, 125, 130, 125, 110, 90, 80, 95, 100, 100, 100.])
        )
        for pair in self.plan["clearance_mm"]:
            self.data["gap_" + pair] = np.full(15, 3.)
        for i, layer in enumerate(self.plan["layers"]):
            self.data["pins_" + layer] = np.zeros((15, 1, 3))
            tips = self.data["tips_" + layer] = np.zeros((15, 2, 3))
            tips[6+i, :, 2] = 8
        for side in ("L", "R"):
            plants = dict(flat=[0, .3], push=[.3, .4], roll=[.8, .9], recover=[.9, 1.4])
            self.jump["feet"][side] = dict(length_mm=200, plants_s=plants)
            self.data["sole_" + side] = np.r_[np.zeros(5), .25, 19, .25, np.zeros(7)]
            for patch in plants:
                xz = self.data[f"plant_{side}_{patch}"] = np.zeros((15, 2))
                xz[5:8] = 50  # Movement in flight must not count as a slide.

    def check(self):
        result = audit(self.asset, self.plan, self.data)
        json.dumps(result, allow_nan=False)
        return result

    def test_good_jump_and_true_elapsed_time(self):
        report = self.check()
        self.assertTrue(report["sampled_checks_passed"])
        jump = report["measurements"]["jump"]
        self.assertAlmostEqual(jump["air_s"], .4)
        self.assertEqual(jump["rise_mm"], 20)
        self.assertEqual(jump["compression_mm"], 30)
        self.assertEqual(jump["checks"]["flight_L"]["value"], .25)
        self.assertEqual(jump["checks"]["landing_dip"]["frame"], 10)

    def test_supported_cloth_must_settle_after_landing(self):
        zone = {"points": 5, "rest_mm": [8, 10, 12], "moving_mm": [15, 20, 25]}
        self.plan["cloth"] = {"cuff_R": {"zones": {"edge": zone}}}
        self.data["rest_gap_cuff_R"] = 2.
        self.data["rest_support_cuff_R.edge"] = np.full(5, 6.)
        motion = self.data["support_cuff_R.edge"] = np.full((15, 5), 6.)
        motion[6:12] = 14
        self.assertTrue(self.check()["sampled_checks_passed"])
        motion[12, 2] = 15
        report = self.check()
        self.assertIn("settled_support_cuff_R.edge.peak", report["failed"])
        self.assertEqual(report["measurements"]["cloth"]["cuff_R"]["settled_s"], 1.2)

    def test_midpoint_penetration_floating_contact_and_false_flight(self):
        self.data["sole_L"][3] = -.61
        self.data["sole_R"][9] = .6
        self.data["sole_R"][7] = 0
        report = self.check()
        self.assertEqual(set(report["failed"]), {"jump.penetration_L", "jump.lift_R", "jump.flight_R"})
        self.assertEqual(report["measurements"]["jump"]["checks"]["penetration_L"]["frame"], 3)

    def test_slide_is_strict_and_landing_gets_its_own_pivot(self):
        self.data["plant_L_push"][4, 0] = 4
        self.data["plant_R_recover"][9:] = 123
        self.assertEqual(self.check()["failed"], ["jump.slide_L_push"])

    def test_wrong_arc_apex_and_stalled_transfer(self):
        self.data["height_mm"][[3, 5, 9]] = [110, 135, 115]
        self.assertTrue({"jump.arc", "jump.higher_sample", "jump.takeoff_direction",
                         "jump.touchdown_direction", "jump.touchdown_speed_change"}
                        <= set(self.check()["failed"]))

    def test_equal_samples_can_straddle_the_true_apex(self):
        self.jump["touchdown_s"] = .9
        self.data["height_mm"][4:12] = [110, 130, 140, 140, 130, 110, 90, 80]
        for side, foot in self.jump["feet"].items():
            foot["plants_s"].update(roll=[.9, 1], recover=[1, 1.4])
            self.data["sole_" + side][8] = 5
        report = self.check()
        self.assertEqual(report["failed"], ["jump.apex_miss"])
        jump = report["measurements"]["jump"]
        self.assertAlmostEqual(jump["expected_apex_s"], .65)
        self.assertAlmostEqual(jump["checks"]["apex_miss"]["value"], 1.25)

    def test_stiff_takeoff_and_landing(self):
        self.data["height_mm"][[2, 3, 9, 10, 11]] = 99
        self.assertTrue({"jump.crouch", "jump.landing_dip"} <= set(self.check()["failed"]))

    def test_reset_on_last_frame_and_velocity_pop(self):
        self.data["tips_Cape"][-3, 0, 0] = 6
        self.data["tips_Hair"][-2, 1, 1] = .9
        self.data["tips_Beard"][1, 0, 0] = 2
        self.assertEqual(set(self.check()["failed"]), {
            "jump.return_Cape", "jump.seam_speed_Hair", "jump.seam_speed_Beard"})

    def test_still_hem_does_not_hide_a_snapping_fold(self):
        self.plan["layers"]["Cape"].update(bend_deg=.1, hem_deg=.1)
        panel = self.data["panel_Cape"] = np.zeros((15, 3, 3, 3))
        panel[:, :, :, 0] = np.arange(3)
        panel[:, :, :, 1] = -np.arange(3)[:, None]
        panel[8, 2, 1, 2] = 2
        self.assertTrue(self.check()["sampled_checks_passed"])
        panel[-2, 1, 1, 2] = 3
        self.assertEqual(set(self.check()["failed"]), {"jump.return_Cape", "jump.seam_speed_Cape"})

    def test_dense_sample_near_touchdown_uses_actual_time_delta(self):
        for key, a in list(self.data.items()):
            if a.ndim:
                self.data[key] = np.insert(a, 9, a[8], axis=0)
        self.data["seconds"][9] = .805
        self.data["height_mm"][9] = 109.25
        report = self.check()
        self.assertTrue(report["sampled_checks_passed"])
        change = report["measurements"]["jump"]["checks"]["touchdown_speed_change"]
        self.assertAlmostEqual(change["value"], 0)

    def test_contacts_cannot_be_hidden_by_a_good_flight(self):
        self.data["gap_hair_cape"][2] = -.237
        self.data["gap_beard_clasp"][9] = -.01
        self.data["gap_cuff_R"][10] = .5
        self.assertEqual(set(self.check()["failed"]), {"gap_hair_cape", "gap_beard_clasp", "gap_cuff_R"})

    def test_missing_foot_uncovered_interval_and_flight_plant(self):
        left = self.jump["feet"].pop("L")
        with self.assertRaisesRegex(ValueError, "both"):
            self.check()
        self.jump["feet"]["L"] = left
        left["plants_s"]["flat"][1] = .2
        with self.assertRaisesRegex(ValueError, "Missing planted"):
            self.check()
        left["plants_s"]["push"] = [.2, .5]
        with self.assertRaisesRegex(ValueError, "within ground"):
            self.check()

    def test_missing_event_or_impossible_order(self):
        for t in (.401, .8, 0, float("nan")):
            with self.subTest(t=t), self.assertRaises(ValueError):
                self.jump["takeoff_s"] = t
                self.check()

    def test_reject_incomplete_evidence(self):
        self.data["sole_R"][6] = np.nan
        with self.assertRaises(ValueError):
            self.check()
        self.data["sole_R"][6] = 10
        self.data["plant_L_roll"] = np.zeros((15, 3))
        with self.assertRaisesRegex(ValueError, "ground-plane"):
            self.check()
        del self.data["plant_L_roll"]
        with self.assertRaises(KeyError):
            self.check()


if __name__ == "__main__":
    unittest.main()
