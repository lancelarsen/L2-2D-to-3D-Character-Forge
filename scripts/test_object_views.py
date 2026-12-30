import json
from pathlib import Path
import tempfile
import unittest
from PIL import Image
from object_views import check_views, audit


class ObjectViews(unittest.TestCase):
    def setUp(self):
        self.views = ["front", "side", "rear", "oblique"]
        self.scores = dict.fromkeys(self.views, (100000, 100000))

    def test_strict_at_full_precision(self):
        for kind in ("creature", "object"):
            for n in (94999, 95000, 95001):
                self.scores["side"] = n, 100000
                report = check_views(kind, self.views, self.scores)
                self.assertEqual(report["silhouettes_pass"], n > 95000)
                self.assertEqual(report["failed"], [] if n > 95000 else ["side"])

    def test_no_lost_or_repeated_angles(self):
        for required in (self.views[:-1], self.views + ["top"], self.views + ["side"]):
            with self.assertRaises(ValueError):
                check_views("object", required, self.scores)
        for bad in [(95.0, 100), (0, 0), (101, 100)]:
            with self.assertRaises(ValueError):
                check_views("object", self.views, dict(self.scores, side=bad))

    def test_requested_minimum_is_inclusive_per_view(self):
        for target in (98, 98.5, 99, 100):
            hit = int(1000 * target)
            for offset in (-1, 0):
                scores = dict(self.scores, oblique=(hit + offset, 100000))
                report = check_views("creature", self.views, scores, minimum_iou_percent=target)
                self.assertEqual(report["silhouettes_pass"], offset == 0)
                self.assertEqual(report["failed"], ["oblique"] if offset else [])
                self.assertEqual(report["views"]["oblique"]["minimum_met"], offset == 0)

    def test_invalid_minimum_cannot_weaken_the_check(self):
        for value in (95, 0.98, True, "99", 101, float("nan")):
            with self.assertRaises(ValueError):
                check_views("object", self.views, self.scores, minimum_iou_percent=value)

    def test_protected_view_regression_above_target(self):
        scores = dict(self.scores, side=(99001, 100000))
        for old, regressed in [((991, 1000), True), ((99001, 100000), False), ((99, 100), False)]:
            report = check_views("creature", self.views, scores, minimum_iou_percent=99,
                                 protected={"side": old})
            self.assertEqual(report["failed"], ["side"] if regressed else [])
            self.assertEqual(report["views"]["side"]["regressed"], regressed)
        for bad in ({"above": (1, 2)}, {"rear": (1, 0)}, {"side": (1.0, 2)}):
            with self.assertRaises(ValueError):
                check_views("creature", self.views, scores, protected=bad)

    def test_duplicate_and_missing_plan_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.json"
            for bad in ('{"views":{"left":{}, "left":{}}}', '{"minimum_iou_percent":null,"views":{}}'):
                path.write_text(bad)
                with self.assertRaises(ValueError):
                    audit(path)

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shape = Image.new("L", (110, 110))
            shape.paste(255, (3, 3, 103, 103))
            shape.save(root / "a.png")
            shape.paste(0, (3, 3, 8, 103))
            shape.save(root / "b.png")
            plan = root / "plan.json"
            pairs = {k: dict(reference="a.png", render="a.png") for k in self.views}
            pairs["rear"]["render"] = "b.png"
            plan.write_text(json.dumps(dict(kind="object", required=self.views, views=pairs)))
            self.assertEqual(audit(plan)["failed"], ["rear"])
            shape.paste(255, (3, 3, 5, 103))
            shape.save(root / "b.png")
            self.assertTrue(audit(plan)["silhouettes_pass"])
            pairs["rear"]["protected_render"] = "a.png"
            plan.write_text(json.dumps(dict(kind="object", required=self.views, views=pairs)))
            self.assertEqual(audit(plan)["views"]["rear"]["change_pp"], -3.0)
            self.assertEqual(audit(plan)["failed"], ["rear"])
            del pairs["rear"]["protected_render"]
            plan.write_text(json.dumps(dict(kind="object", required=self.views, views=pairs,
                                            minimum_iou_percent=98)))
            self.assertEqual(audit(plan)["failed"], ["rear"])
