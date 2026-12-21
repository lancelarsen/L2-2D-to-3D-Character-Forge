import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from head_consistency import check


class HeadConsistencyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.front, self.rear = (Path(tmp.name) / name for name in ("front.png", "back.png"))
        self.a = Image.new("L", (100, 80))
        ImageDraw.Draw(self.a).rectangle((11, 12, 50, 61), fill=255)
        self.a.save(self.front)

    def test_fixed_offset_after_mirroring(self):
        b = Image.new("L", self.a.size)
        b.paste(ImageOps.mirror(self.a), (3, -4))
        b.save(self.rear)
        self.assertEqual(check(self.front, self.rear)["status"], "conflict")
        result = check(self.front, self.rear, 3, 4)
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["disagreement_percent"], 0)

    def test_uncertainty_never_changes_raw_evidence(self):
        b = self.a.copy()
        ImageDraw.Draw(b).rectangle((51, 12, 52, 61), fill=255)
        ImageOps.mirror(b).save(self.rear)
        raw = check(self.front, self.rear)
        self.assertEqual(raw["status"], "conflict")  # Lower bound between 2% and 3%.
        tolerant = check(self.front, self.rear, uncertainty=1)
        self.assertEqual(tolerant["status"], "review")
        self.assertEqual(raw["disagreement_percent"], tolerant["disagreement_percent"])

    def test_inclusive_target(self):
        ImageDraw.Draw(self.a).rectangle((11, 12, 58, 61), fill=255)
        self.a.save(self.front)
        ImageDraw.Draw(self.a).rectangle((11, 12, 60, 61), fill=255)
        ImageOps.mirror(self.a).save(self.rear)
        raw = check(self.front, self.rear)
        self.assertEqual(raw["conservative_lower_bound_percent"], 2)
        self.assertEqual(raw["status"], "review")

    def test_offset_does_not_erase_inconvenient_pixels(self):
        ImageOps.mirror(self.a).save(self.rear)
        result = check(self.front, self.rear, -48, 0, 2)
        self.assertEqual(result["status"], "conflict")
        self.assertEqual(result["disagreement_percent"], 100)

    def test_project_target_preserves_the_evidence(self):
        b = self.a.copy()
        ImageDraw.Draw(b).rectangle((51, 12, 51, 61), fill=255)
        ImageOps.mirror(b).save(self.rear)
        default = check(self.front, self.rear)
        strict = check(self.front, self.rear, min_iou=99)
        self.assertEqual(default["status"], "review")
        self.assertEqual(strict["status"], "conflict")
        self.assertEqual(strict["target_percent"], 1)
        self.assertEqual(strict["disagreement_percent"], default["disagreement_percent"])
        self.assertAlmostEqual(strict["exact_trace_worst_view_iou_ceiling_percent"], 100 - 50 / 41)
        tolerance = check(self.front, self.rear, uncertainty=1, min_iou=99)
        self.assertEqual(tolerance["status"], "review")
        self.assertEqual(tolerance["minimum_iou_percent"], 99)
        self.assertEqual(tolerance["conservative_worst_view_iou_ceiling_percent"], 100)

    def test_fractional_threshold_is_inclusive(self):
        b = self.a.copy()
        ImageDraw.Draw(b).rectangle((11, 12, 11, 61), fill=0)
        ImageOps.mirror(b).save(self.rear)
        self.assertEqual(check(self.front, self.rear, min_iou=98.75)["status"], "review")
        self.assertEqual(check(self.front, self.rear, min_iou=98.751)["status"], "conflict")

    def test_invalid_project_targets(self):
        ImageOps.mirror(self.a).save(self.rear)
        for value in [0, -1, 101, True, "99", float("nan"), float("inf")]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                check(self.front, self.rear, min_iou=value)

    def test_bad_inputs(self):
        for bad in (Image.new("L", self.a.size), Image.new("L", self.a.size, 255),
                    self.a.convert("RGB"), self.a.resize((99, 80))):
            bad.save(self.rear)
            with self.assertRaises(ValueError):
                check(self.front, self.rear)
        self.a.save(self.rear)
        for kw in (dict(uncertainty=-1), dict(uncertainty=1.5), dict(dx=100), dict(dy=0.5)):
            with self.assertRaises(ValueError):
                check(self.front, self.rear, **kw)
