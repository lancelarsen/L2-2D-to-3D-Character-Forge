import copy
import json
import unittest

import inspection
import static_reviews
import test_face_check as faces
import test_static_reviews as static
from reference_masks import TAIL_ANGLES


class TailTests(unittest.TestCase):
    def study(self):
        t = faces.FaceTest()
        t.setUp()
        self.addCleanup(t.doCleanups)
        t.limb("tail")
        t.config["views"] = {k: copy.deepcopy(t.view) for k in TAIL_ANGLES}
        t.config["visual_only"] = {}
        for folder in (t.before, t.after):
            faces.save(folder / "landmarks.json", {k: {"pupil": [4, 4]} for k in TAIL_ANGLES})
        return t

    def test_all_seven_views_and_each_finish(self):
        t = self.study()
        result = t.report()
        self.assertFalse(result["flags"])
        self.assertEqual(len(result["opposing"]), 3)
        for k in TAIL_ANGLES:
            for suffix in ("", "-clay"):
                with self.subTest(view=k, finish=suffix):
                    path = t.after / (t.config["cameras"][k] + suffix + ".png")
                    im = t.im.copy()
                    im.paste((0, 0, 0, 0), (3, 8, 7, 9))
                    im.save(path)
                    result = t.report()
                    self.assertEqual(result["minimum_iou"], .95)
                    self.assertTrue(any(k + "/" in f and "silhouette" in f for f in result["flags"]))
                    t.im.save(path)

    def test_perfect_masks_still_need_profile_fit_and_stitching_reviews(self):
        report = self.study().report()
        self.assertEqual(report["minimum_iou"], 1)
        checks = {k: {"decision": "pass", "observed": f"Verified {k} on the reopened tail study."}
                  for k in report["checks"]}
        notes = {"review_id": report["review_id"], "checks": checks}
        faces.verify(report, notes)
        for key in ("root_profile", "garment_fit", "stitched_opening"):
            with self.subTest(key=key):
                original = checks.pop(key)
                with self.assertRaisesRegex(ValueError, "Inspection IDs changed"):
                    faces.verify(report, notes)
                for decision in ("fix", "inferred", "conflict"):
                    checks[key] = dict(original, decision=decision,
                                       resolution="The visible tail outline passed at every angle.")
                    with self.assertRaisesRegex(ValueError, key):
                        faces.verify(report, notes)
                checks[key] = original

    def test_inspection_checks_each_tail_independently(self):
        study = self.study()
        audit = inspection.Inspection(study.root, True)
        for name in ("Tail1", "Tail2"):
            views = {role: f"detail/{role}/{name}" for role in TAIL_ANGLES}
            audit.cases.update({ref: {"image": ref} for ref in views.values()})
            audit.anatomy({name: views})
        notes = {k: {"decision": "pass", "observed": f"Checked the installed model at {k}."}
                 for k in audit.cases}
        self.assertEqual(inspection.findings(audit.cases, notes), [])
        required = ("tail/Tail1/root_profile", "tail/Tail2/garment_fit",
                    "tail/Tail1/stitched_opening", "tail/Tail2/stitched_opening")
        for key in required:
            notes[key].update(decision="inferred", resolution="The opening was hidden by the outer coat.")
        issues = inspection.findings(audit.cases, notes)
        self.assertEqual(len(issues), len(required))
        for key in required:
            self.assertTrue(any(key in issue for issue in issues), key)

    def test_no_unmeasured_view_or_tip_crop(self):
        t = self.study()
        t.config["views"]["rear"]["silhouette"] = {"bounds": [0, 0, 11, 10]}
        with self.assertRaisesRegex(ValueError, "complete isolated tail"):
            t.report()
        del t.config["views"]["rear"]
        t.config["visual_only"]["rear"] = "No reverse"
        with self.assertRaisesRegex(ValueError, "Register every tail angle"):
            t.report()

    def test_opposing_conflict(self):
        t = self.study()
        im = t.im.getchannel("A")
        im.paste(0, (2, 0, 4, 10))
        im.save(t.root / "rear.png")
        t.config["views"]["rear"]["silhouette"] = {"mask": "rear.png"}
        self.assertTrue(any("opposing tail" in f for f in t.report()["flags"]))

    def test_static_inventory_per_tail(self):
        t = static.StaticReviews()
        t.setUp()
        self.addCleanup(t.doCleanups)
        plan = t.root / "plan.json"
        config = json.loads(plan.read_text())
        config["tails"] = 1
        for k in TAIL_ANGLES:
            key = "tail-1-" + k.replace("_", "-")
            config["checks"][key] = "tail"
            t.mask.save(t.root / "reference" / (key + ".png"))
            plan.write_text(json.dumps(config))
            if k != TAIL_ANGLES[-1]:
                with self.assertRaisesRegex(ValueError, "seven masks"):
                    static_reviews.plan(t.root)
        with self.assertRaisesRegex(ValueError, "opposing"):
            static_reviews.plan(t.root)
        for k in ("rear", "left", "below"):
            t.mask.transpose(0).save(t.root / "reference" / ("tail-1-" + k + ".png"))
        static_reviews.plan(t.root)
        for count in (0, 2, False, -1):
            config["tails"] = count
            plan.write_text(json.dumps(config))
            with self.assertRaises(ValueError):
                static_reviews.plan(t.root)
