import json
import tempfile
import unittest
from pathlib import Path

import static_reviews as reviews
from PIL import Image


class StaticReviews(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        root = self.root = self.directory / "static-reviews"
        (root / "reference").mkdir(parents=True)
        (root / "registration.txt").write_text("orthographic 20x10")
        self.checks = {"body-" + view: "body" for view in reviews.VIEWS}
        self.checks["face-front"] = "face"
        (root / "plan.json").write_text(json.dumps({
            "anatomy": "custom", "anatomy_notes": "statue", "hair": False, "checks": self.checks}))
        self.mask = Image.new("L", (20, 10))
        self.mask.paste(255, (0, 0, 10, 10))
        for key in self.checks:
            self.mask.save(root / "reference" / (key + ".png"))
        self.token = reviews.plan(root)[1]
        for i in range(10):
            self.save(i)

    def save(self, i, missing=0):
        folder = self.root / f"{i:03}"
        (folder / "masks").mkdir(parents=True)
        (folder / "model.glb").write_bytes(f"fixture {i}".encode())
        for j, name in enumerate(["sheet", "details", "wipe", "ids", "turn"] + [
                f"{v}-{m}" for v in reviews.VIEWS for m in reviews.MODES]):
            im = self.mask.copy()
            im.putpixel((0, 0), i * 12 + j + 1)
            im.save(folder / (name + ".png"))
        model, images = reviews.evidence(folder)
        notes = {key: f"{key} {i}" for key in reviews.NOTES}
        notes.update(registration=self.token, model=model, images=images, masks={}, open=[],
                     visual=dict.fromkeys(["identity", "anatomy", "contacts", "attachments", "surface", "reload"], True))
        if i >= 10:
            for key in self.checks:
                for mode in reviews.MODES:
                    name = f"{key}-{mode}"
                    im = self.mask.copy()
                    if name == "face-front-clay":
                        for x in range(missing):
                            im.putpixel((x, 0), 0)
                    path = folder / "masks" / (name + ".png")
                    im.save(path)
                    notes["masks"][name] = reviews.digest(path)
        (folder / "review.json").write_text(json.dumps(notes))
        return model

    def test_ten_then_repair_and_match_export(self):
        summary = {"static_review": {"scope": "base"}, "capture": {}}
        with self.assertRaisesRegex(ValueError, "continue critique"):
            reviews.release(self.directory, summary)
        summary["capture"]["asset_sha"] = self.save(10, 3)
        with self.assertRaisesRegex(ValueError, "face-front-clay"):
            reviews.release(self.directory, summary)
        digest = self.save(11, 2)
        with self.assertRaisesRegex(ValueError, "differs"):
            reviews.release(self.directory, summary)
        summary["capture"]["asset_sha"] = digest
        reviews.release(self.directory, summary)
        summary["static_review"] = {"scope": "derived", "base_sha": digest}
        reviews.release(self.directory, summary)
        (self.root / "011/masks/body-front-paint.png").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            reviews.release(self.directory, summary)

    def test_reuse_and_stale_registration(self):
        (self.root / "009/model.glb").write_bytes(b"fixture 1")
        with self.assertRaisesRegex(ValueError, "reused"):
            reviews.assess(self.root)
        (self.root / "registration.txt").write_text("camera changed")
        with self.assertRaisesRegex(ValueError, "stale"):
            reviews.assess(self.root)

    def test_visual_failure_blocks_despite_perfect_masks(self):
        self.save(10)
        path = self.root / "010/review.json"
        data = reviews.read(path)
        data["visual"]["identity"] = False
        path.write_text(json.dumps(data))
        self.assertEqual(reviews.assess(self.root)["failures"], ["identity"])

    def test_beard_only_requires_separate_front_and_profile_masks(self):
        path = self.root / "plan.json"
        data = reviews.read(path)
        data["beard"] = True
        for view in ("front", "profile"):
            name = "beard-" + view
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, name):
                reviews.plan(self.root)
            data["checks"][name] = "beard"
            self.mask.save(self.root / "reference" / (name + ".png"))
        path.write_text(json.dumps(data))
        self.assertEqual(reviews.plan(self.root)[0], data["checks"])
        data["beard"] = False
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "declaration"):
            reviews.plan(self.root)

    def test_missing_digit_inventory(self):
        path = self.root / "plan.json"
        data = reviews.read(path)
        data.update(anatomy="humanoid")
        data["checks"]["face-profile"] = "face"
        data["checks"]["hand-left-1-palm"] = "hand"
        data["checks"]["foot-left-1-sole"] = "foot"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "finger-left"):
            reviews.plan(self.root)
