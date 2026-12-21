import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from hair_contact import audit


class ContactTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.model = self.root / "test.glb"
        self.model.write_bytes(b"one export")
        self.plan = {
            "origin_mm": 10,
            "step_mm": 0.5,
            "bands_mm": [[10, 12], [14, 16], [18, 20]],
            "max_gap_mm": 3,
            "min_coverage_percent": 60,
            "min_patch_mm2": 3,
            "states": {"rest": "rest", "gust": "moving", "after": "released"},
        }
        self.grids = {
            "asset_sha256": hashlib.sha256(self.model.read_bytes()).hexdigest(),
            "rest": np.full((21, 6), 1.5),
            "gust": np.full((21, 6), 15.0),
            "after": np.full((21, 6), 1.51),
        }

    def run_check(self):
        plan, samples = self.root / "check.json", self.root / "surfaces.npz"
        plan.write_text(json.dumps(self.plan))
        np.savez(samples, **self.grids)
        result = audit(self.model, plan, samples)
        json.dumps(result, allow_nan=False)
        return result

    def test_static_requires_explicit_scope_and_cannot_claim_motion(self):
        self.plan["states"] = {"rest": "rest"}
        self.grids.pop("after")
        self.grids.pop("gust")
        with self.assertRaisesRegex(ValueError, "moving"):
            self.run_check()
        self.plan["scope"] = "static"
        result = self.run_check()
        self.assertEqual(result["scope"], "static")
        self.assertEqual(result["failed_states"], [])
        self.grids["rest"][:] = 4.4
        self.assertEqual(self.run_check()["failed_states"], ["rest"])
        self.plan["states"]["gust"] = "moving"
        with self.assertRaisesRegex(ValueError, "rest only"):
            self.run_check()

    def test_lift_and_return(self):
        result = self.run_check()
        self.assertEqual(result["failed_states"], [])
        band = result["results"]["rest"]["bands"][0]
        self.assertEqual((band["nearby_percent"], band["contact_patch_mm2"]), (100, 7.5))
        self.assertEqual(result["results"]["gust"]["longest_unsupported_run_mm"], 10.5)

    def test_floating_lock_and_failed_recovery(self):
        self.grids["rest"][:] = 23.4
        self.grids["after"][8:13] = 4.4
        result = self.run_check()
        self.assertEqual(result["failed_states"], ["rest", "after"])
        self.assertEqual(result["results"]["rest"]["penetration_samples"], 0)

    def test_touching_line_or_one_point_cannot_pass(self):
        self.grids["rest"][:, 1:] = 9
        self.grids["after"][:5] = np.nan
        self.grids["after"][0, 0] = 1
        result = self.run_check()
        self.assertEqual(result["failed_states"], ["rest", "after"])
        band = result["results"]["after"]["bands"][0]
        self.assertEqual(band["nearby_percent"], 20)
        self.assertIsNone(band["median_mm"])

    def test_penetration_between_bands_and_lifted_tips(self):
        self.grids["gust"][6, 2] = -0.1
        self.grids["rest"][5:8] = 8
        result = self.run_check()
        self.assertEqual(result["failed_states"], ["gust"])
        self.assertEqual(result["results"]["gust"]["minimum_height_mm"], 13)
        self.assertEqual(result["results"]["rest"]["longest_unsupported_run_mm"], 1.5)

    def test_incomplete_states_or_stale_model(self):
        saved = self.grids.pop("after")
        with self.assertRaisesRegex(ValueError, "states"):
            self.run_check()
        self.grids["after"] = saved
        self.model.write_bytes(b"new export")
        with self.assertRaisesRegex(ValueError, "different export"):
            self.run_check()

    def test_bad_coverage_is_not_zero_clearance(self):
        self.grids["after"][:] = np.nan
        with self.assertRaisesRegex(ValueError, "No comparable"):
            self.run_check()
        self.grids["after"] = np.ones((20, 6))
        with self.assertRaisesRegex(ValueError, "differs"):
            self.run_check()

    def test_freeze_bands_and_thresholds(self):
        for field, invalid in (
            ("bands_mm", [[9, 10]]),
            ("bands_mm", [[11, 14], [13, 15]]),
            ("min_patch_mm2", 0),
            ("max_gap_mm", float("nan")),
            ("step_mm", -1),
            ("states", {"rest": "rest"}),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                old = self.plan[field]
                self.plan[field] = invalid
                try:
                    self.run_check()
                finally:
                    self.plan[field] = old
