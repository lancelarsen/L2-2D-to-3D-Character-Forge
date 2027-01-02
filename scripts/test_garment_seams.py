"""Exercise motion coverage at the same inspection entry point used for release."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import garment_check as check
import garment_seams as seams


class SeamTest(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "joins": {"back": {"a": {"mesh": "sleeve", "ids": [0, 1, 2]},
                               "b": {"mesh": "insert", "ids": [0, 1, 2]}, "limit_mm": .02}},
            "clips": {"Air": {"keys": [0, .4, 1], "extra": [.9], "loop": True, "motion": "linear"}}
        }
        self.counts = {"rest": 1, "Air": 6}
        self.faces = {"sleeve": np.array([[0, 1, 3], [1, 2, 3]]),
                      "insert": np.array([[1, 0, 3], [2, 1, 3]])}
        self.xyz = np.array([[0., 0, 0], [.03, 0, 0], [.06, 0, 0], [.03, .05, 0]])
        self.poses = {"rest": [self.frame(0)], "Air": [self.frame(t) for t in (0, .2, .4, .7, .9, 1)]}
        self.layer = dict(self.counts, fit={"free": "Free below the sleeve attachment"}, seams=self.plan)

    def frame(self, t):
        sleeve = self.xyz + [0, 0, np.interp(t, [0, .4, 1], [0, .02, 0])]
        insert = sleeve.copy()
        insert[-1] += [0, -.1, .04*t]
        return t, {"sleeve": sleeve, "insert": insert}

    def measure(self):
        return seams.measure(self.plan, self.faces, self.poses, mm_per_unit=1000)

    def test_review_and_gallery(self):
        spec = check.profile({"garments": {"robe": self.layer}})
        audit = SimpleNamespace(cases={})
        sample = dict(buried=0, minimum=2., maximum=4., count=10, dense=True)
        data = dict(asset_sha="mesh", support_zones={"robe": {}},
                    layers={"robe": {k: check.summarize([sample]*n) for k,n in self.counts.items()}})
        with tempfile.TemporaryDirectory() as tmp:
            def review():
                (Path(tmp)/"garment-results.json").write_text(json.dumps(data))
                return check.inspect(tmp, {"asset_sha": "mesh"}, spec, audit)
            with self.assertRaisesRegex(ValueError, "Missing seam"):
                review()
            data["seams"] = {"robe": self.measure()}
            self.assertEqual(len(review()), 64)
            self.assertTrue(audit.cases["seams/robe"]["require_pass"])
            # A stitch slides along the same perfectly flat surface at a midpoint.
            self.poses["Air"][1][1]["insert"][1, 0] += .001
            with self.assertRaisesRegex(ValueError, "linear"):
                self.measure()
            self.plan["clips"]["Air"]["motion"] = "sampled"
            data["seams"]["robe"] = self.measure()
            with self.assertRaisesRegex(ValueError, "0.2s pair 1: 1 mm"):
                review()

    def test_single_corner_at_extreme_and_loop_pop(self):
        self.plan["clips"]["Air"]["motion"] = "sampled"
        self.poses["Air"][-2][1]["insert"][2, 2] += .00003
        with self.assertRaisesRegex(ValueError, "0.9s pair 2"):
            seams.inspect(self.plan, self.counts, self.measure())
        self.poses["Air"][-2] = self.frame(.9)
        for vertices in self.poses["Air"][-1][1].values():
            vertices[:, 0] += .001
        with self.assertRaisesRegex(ValueError, "loop"):
            seams.inspect(self.plan, self.counts, self.measure())

    def test_inventory_and_coverage(self):
        for bad in (None, {}, {"absent": "none"}, {"joins": {}, "clips": {}},
                    dict(self.plan, absent="Cannot mark a declared seam absent")):
            with self.assertRaises(ValueError):
                check.profile({"garments": {"robe": dict(self.layer, seams=bad)}})
        complete = self.measure()
        for field, value in [("time", .0002), ("pair", 3), ("peak_mm", -1), ("peak_mm", float("nan"))]:
            report = copy.deepcopy(complete)
            report["joins"]["back"]["Air"]["rows"][0][field] = value
            with self.assertRaises(ValueError):
                seams.inspect(self.plan, self.counts, report)
        for key in ("rest", "Air"):
            report = copy.deepcopy(complete)
            report["joins"]["back"][key]["rows"].pop()
            with self.assertRaises(ValueError):
                seams.inspect(self.plan, self.counts, report)
        self.poses["Air"].pop(1)
        with self.assertRaisesRegex(ValueError, "missing or reordered"):
            self.measure()
        self.plan["joins"]["back"]["limit_mm"] = .05
        with self.assertRaisesRegex(ValueError, "changed"):
            seams.inspect(self.plan, self.counts, complete)

    def test_two_sides_static_and_missing_carrier(self):
        self.plan["clips"] = {}
        self.poses.pop("Air")
        self.plan["joins"]["opposite"] = copy.deepcopy(self.plan["joins"]["back"])
        self.plan["joins"]["opposite"]["b"]["mesh"] = "other"
        self.faces["other"] = self.faces["insert"]
        with self.assertRaisesRegex(ValueError, "missing other"):
            self.measure()
        self.poses["rest"][0][1]["other"] = self.xyz
        complete = self.measure()
        seams.inspect(self.plan, {"rest": 1}, complete)
        del complete["joins"]["opposite"]
        with self.assertRaisesRegex(ValueError, "Missing seam"):
            seams.inspect(self.plan, {"rest": 1}, complete)

    def test_wrong_boundary_and_weld(self):
        self.faces["insert"] = self.faces["sleeve"]
        with self.assertRaisesRegex(ValueError, "opposite"):
            self.measure()
        join = self.plan["joins"]["back"]
        join["b"] = join["a"]
        with self.assertRaisesRegex(ValueError, "edge"):
            self.measure()
        self.faces["sleeve"] = np.array([[0, 1, 3], [1, 2, 3], [1, 0, 4], [2, 1, 4]])
        for frames in self.poses.values():
            for _, meshes in frames:
                meshes["sleeve"] = np.vstack((meshes["sleeve"], [0., -.05, 0]))
        seams.inspect(self.plan, self.counts, self.measure())
        join["a"]["ids"] = [0, 2]
        with self.assertRaisesRegex(ValueError, "Skipped"):
            self.measure()

    def test_reject_invalid_pairings_and_pose_data(self):
        for ids in ([0, 1], [0, -1, 2], [0, 0, 2], [0, 1, 99]):
            self.plan["joins"]["back"]["b"]["ids"] = ids
            with self.assertRaises(ValueError):
                self.measure()
        self.plan["joins"]["back"]["b"]["ids"] = [0, 1, 2]
        self.poses["Air"][0][1]["insert"][1, 0] = np.nan
        with self.assertRaisesRegex(ValueError, "invalid"):
            self.measure()


if __name__ == "__main__":
    unittest.main()
