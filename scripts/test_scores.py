"""Run with python -B scripts/test_scores.py. No engine or project files needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

import fit
import inspection
import review
import scores


class SnapshotTests(unittest.TestCase):
    def test_matched_probes_and_zero_baseline(self):
        samples = np.array([[5, 2], [5, 20]], float)
        result = scores.measure("Silhouette", samples, samples+[2, 0], samples+[4, 0])
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["current"]["mean"], 2.)
        self.assertEqual(result["previous"]["mean"], 4.)
        self.assertEqual(result["improvement"], 50.)
        worse = scores.measure("Silhouette", samples, samples+[3, 0], samples+[2, 0])
        self.assertTrue(worse["regressed"])
        self.assertEqual(worse["improvement"], -50.)
        zero = scores.measure("Silhouette", samples, samples+[2, 0], samples)
        self.assertTrue(zero["regressed"])
        self.assertNotIn("improvement", zero)
        self.assertIsNone(scores.measure("Silhouette", samples, samples[:0])["current"])

    def test_exterior_and_real_gaps(self):
        mask = np.zeros((30, 30), bool)
        mask[4:26, 4:26] = True
        mask[10:12, 10:12] = False
        mask[:13, 20:22] = False
        filled = scores.exterior(mask)
        self.assertTrue(filled[11, 11])
        self.assertFalse(filled[11, 20])
        self.assertFalse(filled[0, 0])
        self.assertFalse(mask[11, 11])

    def test_scan_coverage_and_units(self):
        art = np.zeros((8, 12, 4), np.uint8)
        art[:, 1:5, 3] = 255
        older = np.repeat(np.repeat(art, 2, axis=1), 2, axis=0)
        current = older.copy()
        older[:, 10:18, 3] = 255
        current[:, 10:14, 3] = 255
        older[:2] = 0
        current[-2:] = 0
        d = dict(edge="right", box=[0, 0, 12, 8], mean_limit_px=3)
        m = review.compare(d, art, current, 2, prior=older)
        self.assertEqual((m["paired"], m["missing"], m["status"]), (7, 1, "Review"))
        s = d["score"]
        self.assertEqual((s["count"], s["excluded"], s["improvement"]), (6, 2, 50))
        self.assertEqual(s["current"]["worst"], [5, 1.5])
        self.assertEqual(s["current"]["p95"], 2.)

    def test_regions_and_evidence_types(self):
        img = np.zeros((40, 40, 4), np.uint8)
        img[5:35, 5:35] = 255
        img[10:30, 20:30, :3] = 30
        item = dict(size=[40, 40], details=[dict(box=[10, 10, 20, 20], metric="detail")])
        scores.regions(img, img[:, :, 3] > 0, img, None, item, 1)
        self.assertEqual(item["score"]["kind"], "Silhouette")
        self.assertNotIn("improvement", item["score"])
        s = item["details"][0]["score"]
        self.assertEqual((s["kind"], s["current"]["mean"]), ("Detail Edges", 0))
        scores.regions(None, None, img, img, item, 1)
        self.assertTrue(item["score"]["change"])
        self.assertNotIn("improvement", item["score"])

    def test_regression_requires_explanation(self):
        note = dict(decision="pass", observed="The new cuff clears the wrist in profile.")
        cases = {"cuff": {"score": {"regressed": True, "current": {"mean": 4.}}}}
        self.assertTrue(inspection.findings(cases, {"cuff": note}))
        note["resolution"] = "The raised trim moves the lower edge by one pixel."
        self.assertFalse(inspection.findings(cases, {"cuff": note}))

    def test_camera_and_frame_integrity(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"spin").mkdir()
            frame = root/"spin"/"000.webp"
            img = np.zeros((24, 24, 4), np.uint8)
            img[6:18, 6:18] = 255
            Image.fromarray(img).save(frame, lossless=True)
            rig = dict(render_scale=1, cameras=dict(Front=dict(size=[24, 24], height=.2)))
            fit.save(root/"rig.json", rig)
            spin = dict(start="Front", axis=[0, 1, 0], pivot=[0, 0, 0],
                        step=10, size=[24, 24], height=.2, frames=[fit.sha(frame)])
            fit.save(root/"capture.json", dict(rig_sha=fit.sha(root/"rig.json"), spin=spin))
            old = scores.Baseline(root, root/"out", rig)
            self.assertEqual(old.turn(spin, 0, img)["current"]["mean"], 0.)
            self.assertIsNone(old.turn(dict(spin, step=2), 1, img))
            frame.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                old.turn(spin, 0, img)
            rig["cameras"]["Front"]["height"] = .3
            with self.assertRaises(ValueError):
                scores.Baseline(root, root/"out", rig)


if __name__ == "__main__":
    unittest.main()
