from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np

from stride_checks import audit, main, sample_times, separating_gap


class StrideTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.asset = Path(tmp.name) / "character.glb"
        self.asset.write_bytes(b"independent test fixture")
        settings = dict(pin_mm=0.02, travel_mm=2, seam_mm=0.03)
        self.plan = {
            "clip": "Run", "setup": "cape on", "keys_s": [0, 0.3, 0.76],
            "clearance_mm": {"cuff_L": 1, "cuff_R": 1, "heel_cape": 1,
                             "hair_cape": 0, "beard_clasp": 0},
            "layers": {"hair": settings, "beard": settings,
                       "cape": dict(settings, bend_deg=0.1, hem_deg=0.1)},
        }
        self.data = dict(
            asset_sha256=np.array(hashlib.sha256(self.asset.read_bytes()).hexdigest()),
            clip=np.array("Run"), setup=np.array("cape on"),
            seconds=np.array([0, 0.15, 0.3, 0.53, 0.76])
        )
        for name in self.plan["clearance_mm"]:
            self.data["gap_" + name] = np.full(5, 3.)
        for name in self.plan["layers"]:
            self.data["pins_" + name] = np.zeros((5, 2, 3))
            tips = self.data["tips_" + name] = np.zeros((5, 3, 3))
            tips[:, :, 0] = np.arange(3)
            tips[:, :, 2] = np.array([0, 3, 6, -2, 0])[:, None]
        panel = self.data["panel_cape"] = np.zeros((5, 3, 3, 3))
        panel[:, :, :, 0] = np.arange(3)
        panel[:, :, :, 1] = -np.arange(3)[:, None]
        panel[:, 2, :, :] = self.data["tips_cape"] - [0, 2, 0]
        panel[1:4, 2, 1, 2] += 1

    def run_check(self):
        path = self.asset.with_suffix(".npz")
        np.savez(path, **self.data)
        with np.load(path, allow_pickle=False) as samples:
            result = audit(self.asset, self.plan, samples)
        json.dumps(result, allow_nan=False)
        return result

    def test_nonuniform_schedule_and_denser_capture(self):
        self.assertTrue(self.run_check()["sampled_checks_passed"])
        np.testing.assert_allclose(sample_times([0, .3, .76]), self.data["seconds"])
        for name, a in self.data.items():
            if a.ndim:
                self.data[name] = np.insert(a, 1, a[0], axis=0)
        self.data["seconds"][1] = .08
        self.assertEqual(self.run_check()["frames"], 6)

    def test_omitted_midpoint_or_seam(self):
        for bad in ([0, .1, .3, .53, .76], [0, .15, .3, .53, .75], [0, .15, .3, .3, .76]):
            self.data["seconds"] = np.array(bad)
            with self.assertRaisesRegex(ValueError, "midpoint"):
                self.run_check()

    def test_midpoint_hits_report_the_pair_side_and_phase(self):
        self.data["gap_cuff_R"][1] = .9
        self.data["gap_heel_cape"][3] = -4
        self.data["gap_beard_clasp"][1] = -.1
        self.data["gap_hair_cape"][2] = -.5
        report = self.run_check()
        self.assertFalse(report["sampled_checks_passed"])
        self.assertEqual(set(report["failed"]), {"gap_cuff_R", "gap_heel_cape",
                                                "gap_beard_clasp", "gap_hair_cape"})
        heel = report["measurements"]["gap_heel_cape"]
        self.assertEqual(heel["frame"], 3)
        self.assertAlmostEqual(heel["phase"], .53/.76)

    def test_separating_plane_for_overlapping_world_boxes(self):
        a = np.array([[0, 1, 0], [1, 0, 0], [.5, .5, 1]])
        b = a + [.25, .25, 0]
        self.assertTrue(np.isnan(separating_gap(a, b, [1, 0, 0])))
        self.assertAlmostEqual(separating_gap(b, a, [-4, -4, 0]), .5 / np.sqrt(2))
        with self.assertRaises(ValueError):
            separating_gap(a, b, [0, 0, 0])

    def test_unresolved_box_overlap_is_missing_evidence(self):
        self.data["gap_cuff_L"][1] = np.nan
        with self.assertRaisesRegex(ValueError, "finite"):
            self.run_check()

    def add_cloth(self):
        pairs = self.plan["cloth"] = {"heel_cape": {"free": "Trailing hem swings clear of heel"}}
        self.data["rest_gap_heel_cape"] = 62.
        for pair in ("cuff_L", "cuff_R"):
            edge = {"points": 50, "rest_mm": [10, 15, 20], "moving_mm": [14, 19, 24]}
            pairs[pair] = {"zones": {"edge": edge}}
            self.data["rest_gap_" + pair] = 2.
            self.data["rest_support_" + pair + ".edge"] = np.full(50, 7.)
            self.data["support_" + pair + ".edge"] = np.full((5, 50), 9.)

    def test_cloth_reports_rest_and_moving_support_independently(self):
        self.add_cloth()
        report = self.run_check()
        self.assertTrue(report["sampled_checks_passed"])
        row = report["measurements"]["cloth"]["cuff_L"]
        self.assertEqual(row["rest_mm"], 2)
        self.assertEqual(row["moving_check"], "gap_cuff_L")
        self.assertEqual(row["zones"]["edge"]["rest"]["median"]["value_mm"], 7)
        self.assertEqual(row["zones"]["edge"]["moving"]["p95"]["value_mm"], 9)

    def test_require_cloth_rejects_clearance_only_reports(self):
        plan = self.asset.with_suffix(".json")
        data = self.asset.with_suffix(".npz")
        command = ["stride_checks", "--require-cloth", str(self.asset), str(plan), str(data)]
        with patch("sys.argv", command), redirect_stdout(io.StringIO()):
            plan.write_text(json.dumps(self.plan))
            np.savez(data, **self.data)
            with redirect_stderr(io.StringIO()) as errors, self.assertRaises(SystemExit) as result:
                main()
            self.assertEqual(result.exception.code, 2)
            self.assertIn("Missing cloth plan", errors.getvalue())
            self.add_cloth()
            plan.write_text(json.dumps(self.plan))
            np.savez(data, **self.data)
            self.assertEqual(main(), 0)
            self.data["support_cuff_R.edge"][3] = 75
            np.savez(data, **self.data)
            self.assertEqual(main(), 1)

    def test_positive_clearance_cannot_hide_floating_cloth(self):
        self.add_cloth()
        self.data["rest_support_cuff_L.edge"][:] = 75
        self.data["support_cuff_R.edge"][1, 37] = 32
        report = self.run_check()
        self.assertFalse(report["sampled_checks_passed"])
        self.assertEqual(report["failed"], ["rest_support_cuff_L.edge.median",
                         "rest_support_cuff_L.edge.p95", "rest_support_cuff_L.edge.peak",
                         "support_cuff_R.edge.peak"])
        edge = report["measurements"]["cloth"]["cuff_R"]["zones"]["edge"]
        self.assertEqual(edge["moving"]["peak"], {
            "value_mm": 32, "threshold_mm": 24, "frame": 1, "time_s": .15, "point": 37})

    def test_local_p95_can_fail_with_passing_median_and_peak(self):
        self.add_cloth()
        self.data["support_cuff_L.edge"][3, :5] = 21
        self.assertEqual(self.run_check()["failed"], ["support_cuff_L.edge.p95"])

    def test_good_support_and_free_hem_still_require_clearance(self):
        self.add_cloth()
        self.data["rest_gap_cuff_R"] = -.5
        self.data["gap_cuff_L"][1] = -2.
        self.data["gap_heel_cape"][3] = -.1
        self.data["rest_gap_heel_cape"] = .25
        self.assertEqual(set(self.run_check()["failed"]), {
            "rest_gap_cuff_R", "gap_cuff_L", "gap_heel_cape", "rest_gap_heel_cape"})

    def test_lift_is_allowed_until_cloth_should_have_settled(self):
        self.add_cloth()
        self.plan["cloth"]["cuff_L"]["settled_s"] = .53
        self.data["support_cuff_L.edge"][1:3] = 13
        self.assertTrue(self.run_check()["sampled_checks_passed"])
        self.data["support_cuff_L.edge"][4] = 11
        report = self.run_check()
        self.assertEqual(report["failed"], ["settled_support_cuff_L.edge.median"])
        edge = report["measurements"]["cloth"]["cuff_L"]["zones"]["edge"]
        self.assertEqual(edge["settled"]["median"]["frame"], 4)
        for seconds in (.52, .76):
            self.plan["cloth"]["cuff_L"]["settled_s"] = seconds
            with self.assertRaisesRegex(ValueError, "settled time"):
                self.run_check()

    def test_missing_or_invalid_cloth_samples(self):
        self.add_cloth()
        for key, value in (("rest_gap_cuff_R", np.nan), ("rest_support_cuff_L.edge", np.ones(49)),
                           ("support_cuff_R.edge", np.ones((4, 50))),
                           ("support_cuff_R.edge", np.full((5, 50), -1.))):
            old = self.data[key]
            self.data[key] = value
            with self.assertRaises(ValueError):
                self.run_check()
            self.data[key] = old
        for key in ("rest_gap_cuff_L", "rest_support_cuff_R.edge", "support_cuff_L.edge"):
            value = self.data.pop(key)
            with self.assertRaises(KeyError):
                self.run_check()
            self.data[key] = value

    def test_cloth_plan_requires_named_clearances_and_ordered_limits(self):
        self.add_cloth()
        pairs = self.plan["cloth"]
        for bad in ({}, {"other": {"free": "unplanned"}}, {"cuff_R": {"free": ""}},
                    {"cuff_R": {"zones": {}}}):
            self.plan["cloth"] = bad
            with self.assertRaises(ValueError):
                self.run_check()
        self.plan["cloth"] = pairs
        for bad in ([10, 9, 12], [10, 15], [0, 15, np.inf], [-1, 10, 14]):
            pairs["cuff_L"]["zones"]["edge"]["rest_mm"] = bad
            with self.assertRaises(ValueError):
                self.run_check()

    def test_frozen_beard_and_sliding_hair(self):
        self.data["tips_beard"][:] = self.data["tips_beard"][0]
        self.data["pins_hair"][2, 1, 0] = .07
        self.assertEqual(set(self.run_check()["failed"]), {"travel_beard", "pin_hair"})

    def test_rigid_panel_and_locked_hem(self):
        p = self.data["panel_cape"]
        p[1:4, 2, 1, 2] -= 1
        result = self.run_check()
        self.assertEqual(result["failed"], ["panel_cape"])
        self.assertTrue(result["measurements"]["panel_cape"]["bend"]["passed"])
        self.assertFalse(result["measurements"]["panel_cape"]["hem"]["passed"])
        p[:] = p[0] + np.array([0, 2, 5, 2, 0])[:, None, None, None]
        self.assertFalse(self.run_check()["measurements"]["panel_cape"]["bend"]["passed"])

    def test_bad_loop_seam_inside_panel_and_on_tips(self):
        self.data["panel_cape"][-1, 1, 1, 1] += .3
        self.data["tips_hair"][-1, 2, 1] += .4
        self.assertEqual(set(self.run_check()["failed"]), {"seam_cape", "seam_hair"})

    def test_rejects_wrong_export_clip_or_configuration(self):
        for tag in ("asset_sha256", "clip", "setup"):
            old = self.data[tag]
            self.data[tag] = np.array("other")
            with self.assertRaisesRegex(ValueError, tag):
                self.run_check()
            self.data[tag] = old

    def test_rejects_unknown_pair_missing_pair_and_wrong_lengths(self):
        self.data["gap_unplanned"] = np.ones(5)
        with self.assertRaisesRegex(ValueError, "inventory"):
            self.run_check()
        self.data.pop("gap_unplanned")
        self.data.pop("gap_cuff_R")
        with self.assertRaises(KeyError):
            self.run_check()
        self.data["gap_cuff_R"] = np.ones(4)
        with self.assertRaisesRegex(ValueError, "sample count"):
            self.run_check()

    def test_invalid_evidence_exit_code(self):
        plan = self.asset.with_suffix(".json")
        data = self.asset.with_suffix(".npz")
        text = json.dumps(self.plan)
        with patch("sys.argv", ["stride_checks", str(self.asset), str(plan), str(data)]):
            def invalid():
                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
                    main()
                self.assertEqual(result.exception.code, 2)

            np.savez(data, **self.data)
            plan.write_text(text.replace('"cuff_L": 1', '"cuff_L": 4, "cuff_L": 1'))
            invalid()
            plan.write_text(text)
            data.write_bytes(data.read_bytes()[:-10])
            invalid()
            data.write_bytes(b"")
            invalid()
            np.savez(data, **self.data)
            duplicate = io.BytesIO()
            np.save(duplicate, np.full(5, 5.0))
            with ZipFile(data, "a") as archive, self.assertWarns(UserWarning):
                archive.writestr("gap_cuff_L.npy", duplicate.getvalue())
            invalid()
            self.data["clip"] = np.array(["Run"])
            np.savez(data, **self.data)
            invalid()

    def test_rejects_negative_clearance_or_zero_motion_floor(self):
        self.plan["clearance_mm"]["hair_cape"] = -2
        with self.assertRaises(ValueError):
            self.run_check()
        self.plan["clearance_mm"]["hair_cape"] = 0
        self.plan["layers"]["beard"]["travel_mm"] = 0
        with self.assertRaises(ValueError):
            self.run_check()


if __name__ == "__main__":
    unittest.main()
