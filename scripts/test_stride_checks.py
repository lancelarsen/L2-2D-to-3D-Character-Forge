from contextlib import redirect_stderr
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
