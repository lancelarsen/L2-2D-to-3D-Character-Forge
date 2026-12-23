"""Hair-free head evidence tests using synthetic captures."""
import shutil
import subprocess
import sys
from pathlib import Path
import unittest

from PIL import Image

import test_face_check
from bare_head import assess, matched_views
from face_check import FACE_CHECKS, measure, verify_release, verify_saved
from fit import read, save, sha
from static_reviews import NOTES


class ExamplePlanTest(unittest.TestCase):
    def test_bare_head_template_has_matching_views(self):
        plan = read(Path(__file__).resolve().parents[1] / "assets/example-face.json")
        views = matched_views(plan)
        self.assertEqual(plan["views"]["right_profile"]["profiles"]["jawline"]["edge"], "bottom")
        self.assertEqual(len(views), 4)
        self.assertEqual(set(plan["cameras"]), {*test_face_check.FACE_ANGLES, "rear"})
        self.assertEqual(set(plan["visual_only"]), set(plan["cameras"]) - set(views))
        for index, spec in enumerate(views.values()):
            x = 256 * index
            self.assertEqual(spec["frame"], [x, 0, 256, 256])
            for region in spec["regions"].values():
                u, v, w, h = region["box"]
                self.assertTrue(x <= u < u + w <= x + 256 and 0 <= v < v + h <= 256)
            for point in spec["landmarks"].values():
                u, v = point["xy"]
                self.assertTrue(x <= u < x + 256 and 0 <= v < 256)
            for contour in spec["profiles"].values():
                self.assertTrue(all(x < u < x + 256 and 0 <= v < 256 for u, v in contour["points"]))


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
            capture.putpixel((3, 1), (91 + i, 40, 20, 255))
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

    def paired(self):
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
        styled.config.update(subject="Face", bare_review_id=token)
        styled.config["cameras"]["rear"] = "rear"
        keys = self.f.config["views"]
        styled.config["views"] = {k: dict(styled.view, source=k + ".png") for k in keys}
        styled.config["visual_only"] = self.f.config["visual_only"]
        for i, key in enumerate(keys):
            with Image.open(styled.root / "art.png") as im:
                im.putpixel((6, 3), (141 + i, 40, 20, 255))
                im.save(styled.root / (key + ".png"))
            for folder in (styled.before, styled.after):
                capture = styled.im.copy()
                for offset, suffix in enumerate((".png", "-clay.png")):
                    capture.putpixel((3, 1), (160 + i + 10 * offset, 40, 20, 255))
                    capture.save(folder / (key + suffix))
        for folder in (styled.before, styled.after):
            save(folder / "landmarks.json", {k: {"pupil": [4, 4]} for k in keys})
        save(styled.after / "face-notes.json", read(path))
        self.refresh(styled)
        return styled

    def refresh(self, styled):
        report = styled.report()
        save(styled.after / "face-report.json", report)
        path = styled.after / "face-notes.json"
        save(path, dict(read(path), review_id=report["review_id"]))

    def check_pair(self, styled):
        return verify_saved(styled.plan, styled.before, styled.after, styled.after / "face-notes.json",
                            sha(styled.after / "figure.bin"), bare_head=self.root)

    def test_full_release_requires_both_studies_for_same_export(self):
        styled = self.paired()
        paths = dict(bare_head=str(self.root), plan="plan.json", baseline="a", candidate="b")
        study = dict(anatomy={"Face": {}}, portrait_reviews={"Face": paths})
        capture = dict(asset_sha=sha(styled.after / "figure.bin"))
        verify_release(study, {"Face"}, styled.root, capture)
        (self.root / "delivery/figure.bin").write_bytes(b"12")
        with self.assertRaisesRegex(ValueError, "delivered asset"):
            verify_release(study, {"Face"}, styled.root, capture)

    def test_standalone_delivery_requires_the_same_evidence(self):
        styled = self.paired()
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("face_check.py")),
               styled.plan, styled.before, styled.after, "--verify",
               styled.after / "face-notes.json", "--asset", styled.after / "figure.bin"]
        missing = subprocess.run(cmd, capture_output=True, text=True)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("--bare-head", missing.stderr)
        focused = subprocess.check_output(cmd + ["--focused", "Inspect eyelid detail"], text=True)
        self.assertIn("No full head approval", focused)
        approved = subprocess.check_output(cmd + ["--bare-head", self.root], text=True)
        self.assertIn("Verified face delivery", approved)

    def test_styled_plan_requires_current_bare_id_and_four_matched_views(self):
        styled = self.paired()
        config = read(styled.plan)
        save(styled.plan, dict(config, bare_review_id="previous"))
        with self.assertRaisesRegex(ValueError, "bare_review_id"):
            self.check_pair(styled)
        del config["views"]["rear"]
        save(styled.plan, config)
        with self.assertRaisesRegex(ValueError, "styled rear"):
            self.check_pair(styled)

    def test_reused_art_and_restored_captures(self):
        styled = self.paired()
        old = (styled.root / "front.png").read_bytes()
        shutil.copyfile(self.root / "front.png", styled.root / "front.png")
        with self.assertRaisesRegex(ValueError, "distinct matched 2D artwork"):
            self.check_pair(styled)
        (styled.root / "front.png").write_bytes(old)
        for file in (self.root / "delivery").glob("*-clay.png"):
            shutil.copyfile(file, styled.after / file.name)
        with self.assertRaisesRegex(ValueError, "restored style"):
            self.check_pair(styled)

    def test_transparent_rgb_is_not_a_revision(self):
        for path in (self.root / "009").glob("*-clay.png"):
            with Image.open(path) as im:
                im.putpixel((0, 0), (120, 40, 10, 0))
                im.save(self.root / "010" / path.name)
        with self.assertRaisesRegex(ValueError, "no change"):
            assess(self.root)

    def test_each_visible_style_view_needs_new_paint_and_clay(self):
        styled = self.paired()
        with Image.open(self.root / "delivery/front-clay.png") as im:
            im.putpixel((0, 0), (7, 10, 20, 0))
            im.save(styled.after / "front-clay.png")
        self.refresh(styled)
        with self.assertRaisesRegex(ValueError, "front: recapture"):
            self.check_pair(styled)

    def test_documented_unaffected_rear_of_bearded_head(self):
        styled = self.paired()
        shutil.copyfile(self.root / "rear.png", styled.root / "rear.png")
        for name in ("rear.png", "rear-clay.png"):
            shutil.copyfile(self.root / "delivery" / name, styled.after / name)
        styled.config["unchanged_style_views"] = {"rear": "Bald scalp, beard hidden behind neck"}
        self.refresh(styled)
        self.check_pair(styled)

    def test_styled_landmarks_and_profiles_required(self):
        styled = self.paired()
        for key in ("landmarks", "profiles"):
            removed = styled.config["views"]["front"].pop(key)
            save(styled.plan, styled.config)
            with self.assertRaisesRegex(ValueError, "held-out landmarks"):
                self.check_pair(styled)
            styled.config["views"]["front"][key] = removed

    def test_reject_unresolved_final_identity(self):
        styled = self.paired()
        path = styled.after / "face-notes.json"
        notes = read(path)
        notes["checks"]["identity"].update(decision="inferred",
                                           resolution="Estimate from the original styled portrait")
        save(path, notes)
        with self.assertRaisesRegex(ValueError, "identity"):
            self.check_pair(styled)

    def test_reject_unresolved_final_jawline(self):
        styled = self.paired()
        path = styled.after / "face-notes.json"
        notes = read(path)
        notes["checks"]["jawline"].update(decision="inferred",
                                           resolution="The beard covers the corner in the final portrait.")
        save(path, notes)
        with self.assertRaisesRegex(ValueError, "jawline"):
            self.check_pair(styled)

    def test_empty_models_are_invalid(self):
        styled = self.paired()
        for folder in (styled.before, styled.after, self.root / "delivery"):
            path = folder / "figure.bin"
            previous = path.read_bytes()
            path.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "empty model"):
                if folder == self.root / "delivery":
                    self.check_pair(styled)
                else:
                    measure(styled.plan, styled.before, styled.after)
            path.write_bytes(previous)

    def test_naturally_hairless_still_requires_verified_delivery(self):
        save(self.plan, dict(read(self.plan), naturally_hairless=True))
        for index in range(1, 11):
            folder = self.root / f"{index:03}"
            report = measure(self.plan, self.root / "000", folder)
            save(folder / "face-report.json", report)
            for file in ("face-notes.json", "critique.json"):
                save(folder / file, dict(read(folder / file), review_id=report["review_id"]))
        token = assess(self.root)["bare_review_id"]
        self.make("delivery", 11)
        folder = self.root / "delivery"
        notes = folder / "face-notes.json"
        args = (self.plan, self.root / "000", folder, notes, sha(folder / "figure.bin"))
        with self.assertRaisesRegex(ValueError, "current verified"):
            verify_saved(*args, bare_head=self.root)
        save(notes, dict(read(notes), bare_review_id=token))
        verify_saved(*args, bare_head=self.root)

    def test_reference_cannot_be_a_copy_of_the_baseline(self):
        with Image.open(self.root / "front.png") as art:
            with Image.open(self.root / "000/front.png") as original:
                art.paste(original, (3, 2))
            art.save(self.root / "front.png")
        with self.assertRaisesRegex(ValueError, "independent"):
            assess(self.root)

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

    def test_progress_report_flags_975_before_final_approval(self):
        from face_passes import assess as compare
        folder = self.root / "010"
        path = folder / "rear-clay.png"
        with Image.open(path) as im:
            # Two missing pixels in an eighty-pixel mask leave 97.5% overlap.
            im.putpixel((5, 7), (0, 0, 0, 0))
            im.putpixel((5, 8), (0, 0, 0, 0))
            im.save(path)
        report = measure(self.plan, self.root / "000", folder)
        self.assertEqual(report["minimum_iou"], .975)
        self.assertIn("must reach 98%", report["flags"][0])
        save(folder / "face-report.json", report)
        result = compare(self.plan, self.root / "000", [folder])
        self.assertEqual(result["passes"][0]["state"], "repair")

    def test_target_is_stricter_than_hard_limit(self):
        from bare_head import check_result
        folder = self.root / "010"
        report = read(folder / "face-report.json")
        counts = report["views"]["rear"]["silhouette"]["clay"]["candidate"]
        counts.update(intersection=975, union=1000, iou=.975)
        with self.assertRaisesRegex(ValueError, "rear clay"):
            check_result(folder, report, self.f.config["views"])

    def test_exact_target_passes_for_each_finish(self):
        from bare_head import check_result
        folder = self.root / "010"
        report = read(folder / "face-report.json")
        for row in report["views"].values():
            for finish in ("paint", "clay"):
                score = row["silhouette"][finish]["candidate"]
                score.update(intersection=980, union=1000, iou=.98)
        check_result(folder, report, self.f.config["views"])

    def test_changed_reference_is_stale(self):
        shutil.copyfile(self.root / "front.png", self.root / "rear.png")
        with self.assertRaisesRegex(ValueError, "stale"):
            assess(self.root)
