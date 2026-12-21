import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from reference_set import inspect


class ReferenceSetTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        roles = [
            "hero",
            "construction",
            "hands",
            "feet",
            "portrait",
            "bare_head",
            "outfits",
            "equipment",
            "poses",
        ]
        self.items = {k: k + ".png" for k in roles}
        for i, name in enumerate(self.items.values()):
            img = Image.new("RGB", (16, 12))
            img.putpixel((i, 1), (30, 40, 50))
            img.save(self.root / name)

    def audit(self):
        path = self.root / "plan.json"
        path.write_text(json.dumps(self.items))
        return inspect(path)

    def test_files_are_only_ready_for_review(self):
        result = self.audit()
        self.assertEqual(len(result["files"]), 9)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["action"], "review views and exceptions")

    def test_collect_all_missing_or_unusable_anatomy(self):
        self.items.pop("hands")
        self.items["bare_head"] = []
        (self.root / "feet.png").write_bytes(b"unreadable")
        Image.new("RGBA", (7, 7)).save(self.root / "construction.png")
        self.assertEqual(
            {s.split(":")[0] for s in self.audit()["problems"]},
            {"hands", "bare_head", "feet", "construction"},
        )

    def test_reencoded_duplicate_and_extra_outfit(self):
        with Image.open(self.root / "portrait.png") as img:
            img.save(self.root / "bare_head.png", compress_level=0)
        self.items["outfits"] = ["outfits.png", "missing.png"]
        result = self.audit()
        self.assertEqual(result["action"], "repair")
        self.assertEqual(len(result["problems"]), 2)
        self.assertIn("repeats portrait", result["problems"][0])

    def test_exemptions_need_a_reason_and_stay_visible(self):
        self.items["equipment"] = {"not_applicable": "No detachable equipment or effects"}
        self.assertIn("equipment", self.audit()["not_applicable"])
        self.items["feet"] = {"not_applicable": " "}
        self.items["construction"] = {"not_applicable": "No time"}
        self.assertEqual(len(self.audit()["problems"]), 2)
