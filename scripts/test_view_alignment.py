import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from view_alignment import inspect, verify


class TestAlignment(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "check.json"
        Image.new("RGB", (900, 1000), "grey").save(self.root / "art.png")
        mask = Image.new("L", (300, 1000))
        mask.paste(255, (60, 50, 240, 950))
        mask.paste(255, (30, 100, 60, 500))
        mask.save(self.root / "front.png")
        mask.save(self.root / "profile.png")
        mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(self.root / "rear.png")
        self.views = {name: dict(image="art.png", bounds=[i*300, i*300+300], center=i*300+150,
                                 top=50, floor=950, mask=name+".png")
                      for i, name in enumerate(("front", "profile", "rear"))}
        self.points = {str(y): dict(front=[90, y], rear=[810, y], profile=[432, y])
                       for y in (200, 400, 600, 700)}
        self.data = dict(views=self.views, landmarks=self.points,
                         widths={"cuff": dict(front=120, rear=122)},
                         review=dict.fromkeys(["camera", "pose", "handedness", "layers", "oblique"], "checked"))

    def check(self):
        self.path.write_text(json.dumps(self.data))
        return inspect(self.path)

    def test_registered_and_changed(self):
        result = self.check()
        self.assertFalse(result["issues"])
        saved = self.root / "result.json"
        saved.write_text(json.dumps(result))
        self.assertEqual(result, verify(self.path, saved))
        Image.new("RGB", (900, 1000), "white").save(self.root / "art.png")
        with self.assertRaises(ValueError):
            verify(self.path, saved)

    def test_every_pair(self):
        self.points["400"]["rear"][1] += 8
        self.points["400"]["profile"][1] -= 8
        issues = self.check()["issues"]
        self.assertEqual(len(issues), 1)
        self.assertIn("height", issues[0])

    def test_single_profile_is_protected(self):
        saved = self.root / "result.json"
        saved.write_text(json.dumps(self.check()))
        with Image.open(self.root / "profile.png") as im:
            changed = im.copy()
        changed.putpixel((52, 248), 0)
        changed.save(self.root / "profile.png")
        with self.assertRaisesRegex(ValueError, "changed"):
            verify(self.path, saved)
        Image.new("L", (300, 1000)).save(self.root / "profile.png")
        with self.assertRaisesRegex(ValueError, "foreground"):
            self.check()
        del self.views["profile"]["mask"]
        self.assertFalse(self.check()["issues"])

    def test_wrong_side_count_span_and_scale(self):
        self.points["200"]["rear"][0] = 690
        self.data["widths"]["cuff"]["rear"] = 160
        self.data["counts"] = {"studs": dict(front=4, profile=5, rear="hidden by coat")}
        self.views["rear"]["top"] = 85
        failures = str(self.check()["issues"])
        for key in ["lateral", "width", "count", "scale"]:
            self.assertIn(key, failures)

    def test_invalid_inputs(self):
        for value in (None, False, [90, float("nan")], [340, 200], [1]):
            self.points["200"]["front"] = value
            with self.assertRaises(ValueError):
                self.check()

    def test_missing_or_reused_panel(self):
        self.views["rear"]["bounds"] = [100, 900]
        with self.assertRaises(ValueError):
            self.check()
        del self.views["rear"]
        with self.assertRaises(ValueError):
            self.check()

    def test_bad_mask(self):
        self.views["rear"]["mask"] = "front.png"
        self.assertIn("outline", str(self.check()["issues"]))
