"""Synthetic matched and deliberately defective face reviews, without private assets."""

import shutil
import tempfile
import unittest
from pathlib import Path

from face_check import FACE_ANGLES, FACE_CHECKS, measure, verify, verify_release
from face_passes import assess
from fit import save, sha
from inspection import Inspection
from PIL import Image


class FaceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan = self.root / "plan.json"
        self.before = self.root / "a"
        self.after = self.root / "b"
        self.im = Image.new("RGBA", (12, 10))
        self.im.paste((80, 40, 20, 255), (2, 0, 10, 10))
        self.im.putpixel((4, 4), (255, 160, 90, 255))
        sheet = Image.new("RGBA", (20, 15), (10, 10, 10, 255))
        sheet.paste(self.im, (3, 2))
        sheet.save(self.root / "art.png")
        for folder in [self.before, self.after]:
            folder.mkdir()
            for k in FACE_ANGLES:
                self.im.save(folder / (k + ".png"))
                self.im.save(folder / (k + "-clay.png"))
            (folder / "figure.bin").write_bytes(b"model")
            save(folder / "landmarks.json", {"front": {"pupil": [4, 4]}})
        self.view = {
            "frame": [3, 2, 12, 10],
            "source": "art.png",
            "regions": {
                "eye": {
                    "box": [6, 5, 4, 4],
                    "max_mean": 20,
                    "max_increase": 1,
                    "light": {"min_rgb": [200, 90, 45], "max_difference": 0},
                }
            },
            "profiles": {
                k: {
                    "edge": k,
                    "points": [[x, 2], [x, 11]],
                    "max_mean": 0.5,
                    "max_increase": 0.5,
                }
                for k, x in [("left", 5), ("right", 13)]
            },
            "landmarks": {"pupil": {"xy": [7, 6], "max_px": 0.5}},
        }
        self.config = {
            "cameras": {k: k for k in FACE_ANGLES},
            "model": "figure.bin",
            "views": {"front": self.view},
            "visual_only": {k: "Only the front drawing is available" for k in FACE_ANGLES[1:]},
        }

    def report(self):
        save(self.plan, self.config)
        return measure(self.plan, self.before, self.after)

    def test_painted_shift_without_mesh_drift(self):
        self.config["painted_symmetry"] = dict(axis_px=6, search_px=2, bands={"tip": [2, 8, 0, 3, .5, 2]})
        raw = Image.new("RGB", self.im.size, (32, 32, 32))
        for x in (5, 6):
            raw.putpixel((x, 4), (240, 160, 100))
        raw.save(self.before / "front-raw.png")
        raw.save(self.after / "front-raw.png")
        matched = self.report()
        self.assertFalse(matched["flags"])
        shifted = Image.new("RGB", raw.size, (32, 32, 32))
        shifted.paste(raw, (1, 0))
        shifted.save(self.after / "front-raw.png")
        bad = self.report()
        self.assertIn("front paint: tip: off center", bad["flags"])
        self.assertNotEqual(matched["review_id"], bad["review_id"])
        self.assertEqual(bad["painted_symmetry"]["candidate"]["features"]["tip"]["offset_px"], 1)

    def test_local_turn_fails_even_when_mean_passes(self):
        spec = self.view["profiles"]["right"]
        spec["arc"] = dict(radius=2, trend="rising", max_dent=.1, max_turn=10, max_retreat=.1)
        self.assertIn("curvature", self.report()["checks"])
        self.im.putpixel((9, 5), (0, 0, 0, 0))
        self.im.save(self.after / "front-clay.png")
        flags = self.report()["flags"]
        self.assertTrue(any("right/clay: turn" in f for f in flags))
        self.assertFalse(any("right: " in f for f in flags))

    def test_jawline_needs_its_own_finding(self):
        report = self.report()
        self.assertIn("jawline", report["checks"])
        notes = {"review_id": report["review_id"], "checks": {
            k: {"decision": "pass", "observed": "Portrait observation about " + k}
            for k in report["checks"] if k != "jawline"
        }}
        with self.assertRaisesRegex(ValueError, "Inspection IDs changed"):
            verify(report, notes)
        notes["checks"]["jawline"] = {
            "decision": "fix", "observed": "A sharp step appears below the left jaw in profile."}
        with self.assertRaisesRegex(ValueError, "jawline"):
            verify(report, notes)

    def test_jawline_underside_is_checked_in_both_finishes(self):
        # The shoulder fills the last row. Stop in the gap above it.
        self.view["profiles"]["jawline"] = {
            "edge": "bottom", "points": [[7, 9], [11, 9]], "stop_y": 11,
            "max_mean": 1, "max_increase": 1, "max_peak": 0.5,
        }
        side = self.im.copy()
        side.paste((0, 0, 0, 0), (4, 7, 9, 9))
        side.getchannel("A").save(self.root / "jaw-mask.png")
        self.view["silhouette"] = {"mask": "jaw-mask.png"}
        for folder in (self.before, self.after):
            for suffix in (".png", "-clay.png"):
                side.save(folder / ("front" + suffix))
        clean = self.report()
        self.assertFalse(clean["flags"])
        for suffix, label in [("-clay.png", "/clay"), (".png", "")]:
            with self.subTest(finish=suffix):
                step = side.copy()
                step.putpixel((7, 6), (0, 0, 0, 0))
                step.save(self.after / ("front" + suffix))
                result = self.report()
                jaw = result["views"]["front"]["profiles"]["jawline"]
                sample = (jaw["clay"] if label else jaw)["candidate"]
                self.assertEqual(sample["worst_xy"], [10, 9])
                self.assertEqual(sample["max"], 1)
                self.assertAlmostEqual(sample["mean"], 0.2)
                self.assertEqual(result["flags"], ["front/jawline" + label + ": peak exceeds limit"])
                self.assertEqual((jaw if label else jaw["clay"])["candidate"]["max"], 0)
                side.save(self.after / ("front" + suffix))

    def test_bottom_edge_rejects_clipping_and_invalid_traces(self):
        spec = self.view["profiles"]["jawline"] = {
            "edge": "bottom", "points": [[7, 9], [11, 9]], "max_mean": 1, "max_increase": 1,
        }
        self.assertIn("front/jawline: clipped or missing outline", self.report()["flags"])
        spec["stop_y"] = 9
        with self.assertRaisesRegex(ValueError, "below"):
            self.report()
        spec["stop_y"] = 11
        spec["points"].reverse()
        with self.assertRaisesRegex(ValueError, "increasing x"):
            self.report()

    def test_styled_portrait_alone_cannot_clear_head_review(self):
        report = self.report()
        self.assertIn("head_base", report["checks"])
        notes = {"review_id": report["review_id"], "checks": {
            k: {"decision": "pass", "observed": "Portrait observation about " + k}
            for k in report["checks"] if k != "head_base"
        }}
        with self.assertRaisesRegex(ValueError, "Inspection IDs changed"):
            verify(report, notes)
        notes["checks"]["head_base"] = {
            "decision": "fix", "observed": "The exposed nape shows a circular seam below the ear."}
        with self.assertRaisesRegex(ValueError, "head_base"):
            verify(report, notes)

    def test_thresholds_require_visual_review_and_a_fixed_baseline(self):
        report = self.report()
        save(self.after / "face-report.json", report)
        summary = assess(self.plan, self.before, [self.after])
        self.assertEqual(summary["action"], "inspect paint and clay")
        self.assertFalse(summary["verified"])
        checks = {k: {"decision": "pass", "observed": "Portrait observation about " + k}
                  for k in FACE_CHECKS}
        notes = {"review_id": report["review_id"], "checks": checks}
        save(self.after / "face-notes.json", notes)
        self.assertEqual(assess(self.plan, self.before, [self.after])["action"], "verify delivery")
        checks["eyes"]["decision"] = "fix"
        save(self.after / "face-notes.json", notes)
        self.assertFalse(assess(self.plan, self.before, [self.after])["verified"])
        with self.assertRaisesRegex(ValueError, "duplicate pass"):
            assess(self.plan, self.before, [self.after, self.after])
        (self.before / "figure.bin").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "stale report"):
            assess(self.plan, self.before, [self.after])

    def test_plateau_does_not_waive_missing_iris(self):
        attempts = []
        self.im.putpixel((4, 4), (80, 40, 20, 255))
        for i in range(3):
            folder = self.root / str(i)
            shutil.copytree(self.after, folder)
            (folder / "figure.bin").write_bytes(bytes([i]))
            self.im.save(folder / "front.png")
            save(self.plan, self.config)
            save(folder / "face-report.json", measure(self.plan, self.before, folder))
            attempts.append(folder)
        summary = assess(self.plan, self.before, attempts)
        self.assertEqual(summary["action"], "check registration and change approach")
        self.assertFalse(summary["verified"])
        self.assertTrue(all(item["state"] == "repair" for item in summary["passes"]))

    def test_registration_and_visual_receipt(self):
        result = self.report()
        self.assertFalse(result["flags"])
        row = result["views"]["front"]
        self.assertEqual(row["regions"]["eye"]["candidate"]["mean"], 0)
        self.assertEqual(row["profiles"]["left"]["candidate"]["max"], 0)
        self.assertEqual(row["landmarks"]["pupil"]["candidate"]["distance"], 0)
        notes = {
            "review_id": result["review_id"],
            "checks": {
                k: {
                    "decision": "pass",
                    "observed": "Specific inspection evidence for " + k,
                }
                for k in FACE_CHECKS
            },
        }
        verify(result, notes)
        notes["checks"]["mouth"]["decision"] = "fix"
        with self.assertRaisesRegex(ValueError, "mouth"):
            verify(result, notes)
        self.im.putpixel((5, 1), (90, 49, 31, 255))
        self.im.save(self.after / "left_turn-clay.png")
        with self.assertRaisesRegex(ValueError, "Evidence changed"):
            verify(self.report(), notes)

    def test_single_speck_in_an_even_patch(self):
        self.view["regions"]["patch"] = {
            "box": [5, 2, 8, 3],
            "max_mean": 3,
            "max_increase": 3,
            "max_peak": 20,
        }
        self.assertFalse(self.report()["flags"])
        self.im.putpixel((8, 1), (0, 0, 0, 255))
        self.im.save(self.after / "front.png")
        report = self.report()
        self.assertEqual(report["flags"], ["front/patch: peak exceeds limit"])
        patch = report["views"]["front"]["regions"]["patch"]["candidate"]
        self.assertLess(patch["mean"], 3)
        self.assertEqual(patch["worst_xy"], [11, 3])

    def test_profile_light_is_independent_of_frontal_light(self):
        del self.config["visual_only"]["right_profile"]
        self.config["views"]["right_profile"] = {
            "source": "art.png",
            "frame": self.view["frame"],
            "regions": self.view["regions"],
        }
        self.im.putpixel((5, 4), (201, 99, 48, 255))
        self.im.save(self.after / "right_profile.png")
        self.assertIn("right_profile/eye: light area changed", self.report()["flags"])
        self.assertEqual(
            self.report()["views"]["front"]["regions"]["eye"]["light"]["candidate"], 1
        )

    def test_shifted_profile_and_landmark(self):
        moved = Image.new("RGBA", self.im.size)
        moved.paste(self.im, (1, 0))
        moved.save(self.after / "front.png")
        save(self.after / "landmarks.json", {"front": {"pupil": [5, 4]}})
        report = self.report()
        for row in report["views"]["front"]["profiles"].values():
            self.assertEqual(row["candidate"]["mean"], 1)
        self.assertIn("front/pupil: landmark displaced", report["flags"])

    def test_equal_whole_outline_hides_local_loss(self):
        self.im.putpixel((4, 4), (80, 40, 20, 255))
        self.im.save(self.after / "front.png")
        report = self.report()
        self.assertIn("front/eye: light area changed", report["flags"])
        self.assertIn("front/eye: regression", report["flags"])
        self.assertEqual(
            report["views"]["front"]["profiles"]["right"]["candidate"]["mean"], 0
        )
        self.im.paste((0, 0, 0, 0), (3, 3, 7, 7))
        self.im.save(self.after / "front.png")
        lost = self.report()
        self.assertIn("front/eye: insufficient shared coverage", lost["flags"])
        self.assertIsNone(lost["views"]["front"]["regions"]["eye"]["candidate"]["mean"])

    def test_saved_asset_requires_current_portraits(self):
        result = self.report()
        save(self.after / "face-report.json", result)
        notes = {
            "review_id": result["review_id"],
            "checks": {
                k: {"decision": "pass", "observed": "Specific inspection evidence for " + k}
                for k in FACE_CHECKS
            },
        }
        save(self.after / "face-notes.json", notes)
        study = {"anatomy": {"Face": {}}}
        capture = {"asset_sha": sha(self.after / "figure.bin")}
        with self.assertRaisesRegex(ValueError, "Declare anatomy"):
            verify_release({}, set(), self.root, capture)
        verify_release({"anatomy": {}}, set(), self.root, capture)
        verify_release(study, {"Face"}, self.root, {"draft": True})
        with self.assertRaisesRegex(ValueError, "portrait_reviews"):
            verify_release(study, {"Face"}, self.root, capture)
        paths = {"plan": "plan.json", "baseline": "a", "candidate": "b"}
        study["portrait_reviews"] = {"Face": paths}
        with self.assertRaisesRegex(ValueError, "bare_head"):
            verify_release(study, {"Face"}, self.root, capture)
        study["static_review"] = {"scope": "focused", "reason": "Eye detail evaluation only"}
        verify_release(study, {"Face"}, self.root, capture)
        with self.assertRaisesRegex(ValueError, "differs"):
            verify_release(study, {"Face"}, self.root, {"asset_sha": "different"})
        with self.assertRaisesRegex(ValueError, "reused"):
            verify_release(dict(study, portrait_reviews={"A": paths, "B": paths}),
                           {"A", "B"}, self.root, capture)
        notes["checks"]["eyes"]["decision"] = "fix"
        save(self.after / "face-notes.json", notes)
        with self.assertRaisesRegex(ValueError, "eyes"):
            verify_release(study, {"Face"}, self.root, capture)
        self.im.putpixel((4, 4), (10, 10, 10, 255))
        self.im.save(self.after / "front.png")
        with self.assertRaisesRegex(ValueError, "Stale report"):
            verify_release(study, {"Face"}, self.root, capture)

    def test_cameras_and_coordinates(self):
        self.view["regions"]["eye"]["box"] = [0, 0, 1, 1]
        with self.assertRaisesRegex(ValueError, "outside fixed"):
            self.report()
        self.config["cameras"].pop("left_profile")
        with self.assertRaisesRegex(ValueError, "seven"):
            self.report()

    def test_clipped_profile(self):
        self.im.paste((15, 10, 10, 255), (10, 0, 12, 3))
        self.im.save(self.after / "front.png")
        self.assertIn("front/right: clipped or missing outline", self.report()["flags"])

    def limb(self, kind):
        from face_check import ANGLES
        angles = ANGLES[kind]
        name = "Left " + kind.title()
        role = angles[0]
        self.config.update(kind=kind, subject=name, views={role: self.view},
                           visual_only={k: "No corresponding drawing" for k in angles[1:]},
                           cameras={key: stem for key, stem in zip(angles, FACE_ANGLES)})
        for folder in (self.before, self.after):
            save(folder / "landmarks.json", {role: {"pupil": [4, 4]}})
        return name

    def test_one_weak_angle_blocks_both_finishes_for_each_kind(self):
        for kind in ("face", "hand", "foot"):
            if kind != "face":
                self.limb(kind)
            other = list(self.config["cameras"])[1]
            del self.config["visual_only"][other]
            self.config["views"][other] = self.view
            for folder in (self.before, self.after):
                save(folder / "landmarks.json", {k: {"pupil": [4, 4]} for k in self.config["views"]})
            for suffix, finish in (("", "paint"), ("-clay", "clay")):
                with self.subTest(kind=kind, finish=finish):
                    file = self.after / (FACE_ANGLES[1] + suffix + ".png")
                    altered = self.im.copy()
                    # Remove eight interior pixels from 80, leaving both profile edges in place.
                    altered.paste((0, 0, 0, 0), (3, 8, 7, 10))
                    altered.save(file)
                    result = self.report()
                    self.assertEqual(result["minimum_iou"], .9)
                    self.assertEqual(len(result["flags"]), 1)
                    self.assertIn(other + "/" + finish + ": silhouette", result["flags"][0])
                    save(self.after / (kind + "-report.json"), result)
                    self.assertEqual(assess(self.plan, self.before, [self.after])["passes"][0]["state"],
                                     "repair")
                    altered.putpixel((3, 8), self.im.getpixel((3, 8)))
                    altered.save(file)
                    self.assertEqual(self.report()["minimum_iou"], 73 / 80)
                    self.assertTrue(self.report()["flags"])
                    altered = self.im.copy()
                    missing = 3 if kind == "face" else 4
                    altered.paste((0, 0, 0, 0), (3, 8, 3 + missing, 9))
                    altered.save(file)
                    self.assertTrue(self.report()["flags"])
                    altered.putpixel((3, 8), self.im.getpixel((3, 8)))
                    altered.save(file)
                    self.assertFalse(self.report()["flags"])
                    self.im.save(file)

    def test_silhouette_outside_reference_counts_and_mask_is_bound(self):
        path = self.root / "outline.png"
        self.view["silhouette"] = {"mask": path.name}
        mask = self.im.getchannel("A")
        mask.save(path)
        original = self.report()
        grown = self.im.copy()
        grown.paste((10, 10, 10, 255), (0, 0, 1, 10))
        grown.save(self.after / "front.png")
        self.assertEqual(self.report()["minimum_iou"], 80 / 90)
        self.im.save(self.after / "front.png")
        mask.putpixel((5, 8), 245)
        mask.save(path)
        self.assertNotEqual(original["review_id"], self.report()["review_id"])
        for invalid in (Image.new("L", mask.size), Image.new("L", mask.size, 255), mask.crop((1, 1, 4, 4))):
            invalid.save(path)
            with self.assertRaisesRegex(ValueError, "silhouette"):
                self.report()

    def test_no_silent_exclusion_or_lower_limit(self):
        self.view["silhouette"] = {"threshold": .6}
        with self.assertRaisesRegex(ValueError, "threshold"):
            self.report()
        del self.view["silhouette"]
        self.config["visual_only"].popitem()
        with self.assertRaisesRegex(ValueError, "visual_only"):
            self.report()

    def test_hand_and_foot_use_registered_error_limits_and_clay(self):
        for kind in ("hand", "foot"):
            with self.subTest(kind=kind):
                self.limb(kind)
                self.assertFalse(self.report()["flags"])
                self.view["landmarks"]["pupil"]["xy"] = [8, 6]
                self.assertIn("landmark displaced", str(self.report()["flags"]))
                self.view["landmarks"]["pupil"]["xy"] = [7, 6]
                profiles = self.view.pop("profiles")
                with self.assertRaisesRegex(ValueError, "profiles"):
                    self.report()
                self.view["profiles"] = profiles
                self.config["cameras"].popitem()
                with self.assertRaisesRegex(ValueError, "seven"):
                    self.report()

    def test_independent_hand_and_foot_release(self):
        for kind in ("hand", "foot"):
            with self.subTest(kind=kind):
                name = self.limb(kind)
                paths = {"plan": "plan.json", "baseline": "a", "candidate": "b"}
                entry = {key: f"detail/{stem}/part" for key, stem in self.config["cameras"].items()}
                audit = Inspection(self.root, True)
                audit.cases = {key: {"image": key} for key in entry.values()}
                study = {"anatomy": {name: entry}}
                audit.anatomy(study["anatomy"])
                self.assertEqual(audit.limb_kinds, {name: kind})
                self.assertFalse(audit.face_names)
                self.assertFalse(audit.blockers)
                capture = {"asset_sha": sha(self.after / "figure.bin")}
                report = self.report()
                save(self.after / (kind+"-report.json"), report)
                notes = {"review_id": report["review_id"], "checks": {
                    k: {"decision": "pass", "observed": f"Measured detailed observation of {k}"}
                    for k in report["checks"]}}
                save(self.after / (kind+"-notes.json"), notes)
                with self.assertRaisesRegex(ValueError, "limb_reviews"):
                    verify_release(study, set(), self.root, capture, audit.limb_kinds)
                study["limb_reviews"] = {name: paths}
                verify_release(study, set(), self.root, capture, audit.limb_kinds)
                self.assertEqual(assess(self.plan, self.before, [self.after])["action"], "verify delivery")
                if kind == "hand":
                    self.assertIn("sections", report["checks"])
                    self.assertIn(f"hand/{name}/sections", audit.cases)
                    prior = dict(notes["checks"])
                    del prior["sections"]
                    save(self.after / "hand-notes.json", dict(notes, checks=prior))
                    with self.assertRaisesRegex(ValueError, "Inspection IDs changed"):
                        verify_release(study, set(), self.root, capture, audit.limb_kinds)
                    save(self.after / "hand-notes.json", notes)
                with self.assertRaisesRegex(ValueError, "differs"):
                    verify_release(study, set(), self.root, {"asset_sha": "old"}, audit.limb_kinds)
                with self.assertRaisesRegex(ValueError, "reused"):
                    verify_release(dict(study, limb_reviews={"Right": paths}), set(), self.root,
                                   capture, {"Right": kind})
                with self.assertRaisesRegex(ValueError, "wrong review kind"):
                    verify_release(study, set(), self.root, capture, {name: "foot" if kind == "hand" else "hand"})
                save(self.after / (kind+"-notes.json"), dict(notes, checks={}))
                with self.assertRaisesRegex(ValueError, "Inspection IDs changed"):
                    verify_release(study, set(), self.root, capture, audit.limb_kinds)
                self.im.putpixel((4, 2), (190, 48, 17, 255))
                self.im.save(self.after / "front-clay.png")
                with self.assertRaisesRegex(ValueError, "stale report"):
                    assess(self.plan, self.before, [self.after])
                self.im.putpixel((4, 2), (80, 40, 20, 255))
                self.im.save(self.after / "front-clay.png")

    def test_foot_roles_cannot_be_mistaken_for_a_face(self):
        from inspection import FOOT_ANGLES
        audit = Inspection(self.root, True)
        refs = {k: f"detail/{k}/Heel" for k in FOOT_ANGLES}
        audit.cases = {key: {"image": key} for key in refs.values()}
        audit.anatomy({"Paw": refs})
        self.assertIn("foot/Paw/digits", audit.cases)
        self.assertNotIn("Paw", audit.face_names)
        with self.assertRaisesRegex(ValueError, "seven foot"):
            audit.anatomy({"Paw": dict(refs, sole=refs["outer"])})
        audit.anatomy({"RightFoot": list(refs.values())[:2]})
        self.assertTrue(audit.blockers)

    def test_inspection_roles_and_legacy(self):
        audit = Inspection(self.root, True)
        refs = {n: f"detail/A{i}/Head" for i, n in enumerate(FACE_ANGLES)}
        audit.cases = {name: {"image": str(i)} for i, name in enumerate(refs.values())}
        audit.anatomy({"Visage": refs})
        self.assertFalse(audit.blockers)
        self.assertIn("face/Visage/attachments", audit.cases)
        self.assertIn("face/Visage/jawline", audit.cases)
        self.assertNotIn("hand/Visage/gesture", audit.cases)
        with self.assertRaisesRegex(ValueError, "separate cameras"):
            audit.anatomy({"Other": {**refs, "left_turn": refs["front"]}})
        audit.anatomy({"Face": list(refs.values())[:2]})
        self.assertTrue(audit.blockers)
