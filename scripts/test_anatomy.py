import tempfile
import unittest
from pathlib import Path

from anatomy import check, digest


class AnatomyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.asset = self.root / "figure.glb"
        self.asset.write_bytes(b"tested")
        self.plan = {
            "stage": "delivery",
            "motions": ["turn"],
            "checks": {
                "height": {
                    "kind": "ratio",
                    "target": [720, 90],
                    "tolerance": 0.01,
                    "source": "front",
                    "unit": "heads",
                },
                "ridge.L": {
                    "kind": "relief",
                    "target": 2,
                    "tolerance": 0.5,
                    "source": "study",
                    "unit": "mm",
                },
                "ridge.R": {
                    "kind": "relief",
                    "target": 2,
                    "tolerance": 0.5,
                    "source": "study",
                    "unit": "mm",
                },
            },
        }
        self.report = {
            "sha256": digest(self.asset),
            "values": {"height": [160, 20], "ridge.L": 2, "ridge.R": 2},
            "reviews": {},
        }
        for key in ["clay", "paint", "motion/turn"]:
            f = self.root / (key.replace("/", "_") + ".png")
            f.write_bytes(b"sample")
            self.report["reviews"][key] = {"file": f.name, "note": "checked", "passed": True}

    def evaluate(self):
        return check(self.plan, self.report, self.asset, self.root)

    def test_scale_and_limit(self):
        self.report["values"]["ridge.L"] = 1.5
        self.assertTrue(self.evaluate()["passed"])
        self.report["values"]["height"] = [170, 20]
        self.assertEqual(self.evaluate()["failed"], ["height"])

    def test_flat_both_sides_or_one_missing(self):
        self.report["values"].update({"ridge.L": 0, "ridge.R": 0})
        self.assertEqual(self.evaluate()["failed"], ["ridge.L", "ridge.R"])
        del self.report["values"]["ridge.R"]
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_stale_asset_and_missing_evidence(self):
        self.asset.write_bytes(b"replacement")
        with self.assertRaises(ValueError):
            self.evaluate()
        self.report["sha256"] = digest(self.asset)
        (self.root / "paint.png").unlink()
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_motion_cannot_be_skipped(self):
        self.report["reviews"]["motion/turn"]["passed"] = False
        self.assertFalse(self.evaluate()["passed"])
        del self.report["reviews"]["motion/turn"]
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_signed_chord(self):
        self.report["values"]["ridge.L"] = [5, 8, 7]
        self.report["values"]["ridge.R"] = [7, 8, 5]
        self.assertTrue(self.evaluate()["passed"])
        self.report["values"]["ridge.L"] = [5, 4, 7]
        self.assertEqual(self.evaluate()["failed"], ["ridge.L"])
        self.report["values"]["ridge.L"] = [5, 7]
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_bad_input(self):
        for value in ([10, 0], [-10, 3], [True, 1], [1, float("nan")], None):
            self.report["values"]["height"] = value
            with self.assertRaises(ValueError):
                self.evaluate()

    def test_paint_cannot_stand_in_for_relief(self):
        for label in ("ridge.L", "ridge.R"):
            self.plan["checks"][label]["kind"] = "appearance"
        with self.assertRaises(ValueError):
            self.evaluate()
