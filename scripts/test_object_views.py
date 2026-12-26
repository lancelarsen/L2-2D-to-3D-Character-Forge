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
