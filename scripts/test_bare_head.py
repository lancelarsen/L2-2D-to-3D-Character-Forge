"""Hair-free head evidence tests using synthetic captures."""
import shutil
import unittest

import test_face_check
from bare_head import assess
from face_check import FACE_CHECKS, measure, verify_release
from fit import read, save, sha
from static_reviews import NOTES


class BareHeadTest(unittest.TestCase):
    def setUp(self):
        fixture = test_face_check.FaceTest()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.f = fixture
        self.root = fixture.root / "head"
        self.root.mkdir()
        self.plan = self.root / "plan.json"
        cfg = fixture.config
        cfg.update(stage="bare_head", subject="Face")
        cfg["cameras"]["rear"] = "rear"
        keys = ["front", "right_profile", "right_three_quarter", "rear"]
        cfg["views"] = {k: dict(fixture.view, source=k + ".png") for k in keys}
        cfg["visual_only"] = {k: "No corresponding art" for k in cfg["cameras"] if k not in keys}
        save(self.plan, cfg)
        from PIL import Image
        for i, key in enumerate(keys):
            with Image.open(fixture.root / "art.png") as im:
                im.putpixel((6, 3), (81 + i, 40, 20, 255))
                im.save(self.root / (key + ".png"))
        for index in range(11):
            self.make(f"{index:03}", index)

    def make(self, name, index):
        folder = self.root / name
        folder.mkdir()
        (folder / "figure.bin").write_bytes(str(index).encode())
        for i, key in enumerate(self.f.config["cameras"]):
            capture = self.f.im.copy()
            capture.putpixel((3, 1), (81 + i, 40, 20, 255))
            capture.save(folder / (key + ".png"))
            capture.putpixel((4, 1), (120 + index, 110, 100, 255))
            capture.save(folder / (key + "-clay.png"))
        save(folder / "landmarks.json", {k: {"pupil": [4, 4]} for k in self.f.config["views"]})
        if not index:
            return
        report = measure(self.plan, self.root / "000", folder)
        save(folder / "face-report.json", report)
        save(folder / "critique.json", dict(review_id=report["review_id"],
                                           **{k: f"{name} inspected {k}" for k in NOTES}))
        checks = {k: dict(decision="pass", observed="Observed a distinct matched feature for " + k)
                  for k in FACE_CHECKS}
        save(folder / "face-notes.json", dict(review_id=report["review_id"], checks=checks))

    def test_delivery_is_bound_to_verified_head_and_asset(self):
        result = assess(self.root)
        self.assertEqual(result["revisions"], 10)
        self.make("delivery", 11)
        folder = self.root / "delivery"
        digest = sha(folder / "figure.bin")
        with self.assertRaisesRegex(ValueError, "current verified"):
            assess(self.root, "Face", digest)
        path = folder / "face-notes.json"
        save(path, dict(read(path), bare_review_id=result["bare_review_id"]))
        assess(self.root, "Face", digest)
        with self.assertRaisesRegex(ValueError, "delivered asset"):
            assess(self.root, "Face", "different")

    def test_nine_and_duplicate_clay_do_not_count(self):
        shutil.move(self.root / "010", self.root / "hold")
        with self.assertRaisesRegex(ValueError, "10 separate"):
            assess(self.root)
        shutil.move(self.root / "hold", self.root / "010")
        for file in (self.root / "009").glob("*-clay.png"):
            shutil.copyfile(file, self.root / "010" / file.name)
        with self.assertRaisesRegex(ValueError, "no change"):
            assess(self.root)

    def test_reused_body_history_is_blocked(self):
        body = self.root / "static-reviews/001"
        body.mkdir(parents=True)
        shutil.copyfile(self.root / "001/figure.bin", body / "model.glb")
        with self.assertRaisesRegex(ValueError, "body revision"):
            assess(self.root, body_history=body.parent)

    def test_full_release_requires_both_studies_for_same_export(self):
        token = assess(self.root)["bare_review_id"]
        self.make("delivery", 11)
        path = self.root / "delivery/face-notes.json"
        save(path, dict(read(path), bare_review_id=token))
        with self.assertRaisesRegex(ValueError, "another face"):
            assess(self.root, "Different")
        styled = test_face_check.FaceTest()
        styled.setUp()
        self.addCleanup(styled.doCleanups)
        (styled.after / "figure.bin").write_bytes(b"11")
        report = styled.report()
        save(styled.after / "face-report.json", report)
        notes = dict(read(path), review_id=report["review_id"])
        save(styled.after / "face-notes.json", notes)
        paths = dict(bare_head=str(self.root), plan="plan.json", baseline="a", candidate="b")
        study = dict(anatomy={"Face": {}}, portrait_reviews={"Face": paths})
        capture = dict(asset_sha=sha(styled.after / "figure.bin"))
        verify_release(study, {"Face"}, styled.root, capture)
        (self.root / "delivery/figure.bin").write_bytes(b"12")
        with self.assertRaisesRegex(ValueError, "delivered asset"):
            verify_release(study, {"Face"}, styled.root, capture)

    def test_missing_rear(self):
        config = read(self.plan)
        del config["views"]["rear"]
        save(self.plan, config)
        with self.assertRaisesRegex(ValueError, "rear"):
            assess(self.root)

    def test_visual_defect_blocks_perfect_outline(self):
        path = self.root / "010/face-notes.json"
        notes = read(path)
        notes["checks"]["identity"]["decision"] = "fix"
        save(path, notes)
        with self.assertRaisesRegex(ValueError, "identity"):
            assess(self.root)

    def test_single_pass_never_directs_bare_head_to_delivery(self):
        from face_passes import assess as compare
        result = compare(self.plan, self.root / "000", [self.root / "001"])
        self.assertIn("bare_head.py", result["action"])

    def test_target_is_stricter_than_hard_limit(self):
        from bare_head import check_result
        folder = self.root / "010"
        report = read(folder / "face-report.json")
        counts = report["views"]["rear"]["silhouette"]["clay"]["candidate"]
        counts.update(intersection=975, union=1000, iou=.975)
        with self.assertRaisesRegex(ValueError, "rear clay"):
            check_result(folder, report, self.f.config["views"])

    def test_changed_reference_is_stale(self):
        shutil.copyfile(self.root / "front.png", self.root / "rear.png")
        with self.assertRaisesRegex(ValueError, "stale"):
            assess(self.root)
