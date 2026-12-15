"""Regression tests for interior joins, coverage, and the identity of the delivered mesh."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

from PIL import Image

import fit
import inspection
import scores


class SurfaceTests(unittest.TestCase):
    seam = dict(box=[12, 20, 4, 30], after="Lid", target="Case", within_px=1, max_px=3, min_hits=3)
    badge = dict(box=[12, 36, 4, 5], target="Badge", min_hits=12)

    def test_gap_limits_and_axes(self):
        gaps = dict(gaps=[0, 1, 2, 1])
        good = scores.surface_result(self.seam, gaps)
        self.assertTrue(good["passed"])
        self.assertEqual((good["hits"], good["worst"], good["mean"]), (3, 14, 1.))
        side = dict(self.seam, edge="right", box=[12, 20, 30, 4])
        self.assertEqual(scores.surface_result(side, gaps)["worst"], 22)
        for values in ([0, 0, 0, 4], [0, 1, 2, 2], [0, 0, -1, 0]):
            self.assertFalse(scores.surface_result(self.seam, dict(gaps=values))["passed"])
        missing = scores.surface_result(self.seam, dict(gaps=[0, 0, -1, 0]))
        self.assertEqual(missing["missing"], 1)
        self.assertNotIn("mean", missing)
        with self.assertRaises(ValueError):
            scores.surface_result(self.seam, dict(gaps=[0, 0, 0]))

    def test_hidden_badge_blocks_handoff_even_with_a_closed_seam(self):
        view = dict(id="Case", surface_checks={"Fit": self.seam, "Badge": self.badge})
        now = dict(surfaces={"Case": {"Fit": dict(gaps=[0]*4), "Badge": dict(hits=8)}})
        before = dict(surfaces={"Case": {"Fit": dict(gaps=[5]*4), "Badge": dict(hits=15)}})
        item = {}
        scores.surfaces(view, item, now, before)
        seam, badge = item["surfaces"]
        self.assertEqual(seam["improvement"], 100.)
        self.assertTrue(badge["regressed"])
        self.assertFalse(badge["current"]["passed"])
        with TemporaryDirectory() as tmp:
            audit = inspection.Inspection(Path(tmp), False)
            audit.sheet("view/Case", Image.new("RGB", (32, 32)), **item)
            self.assertEqual(len(audit.blockers), 1)
            self.assertIn("Badge", audit.blockers[0])
            note = dict(observed="The badge remains partly hidden under the lid.", decision="pass")
            self.assertTrue(inspection.findings(audit.cases, {"view/Case": note}))
        with self.assertRaises(ValueError):
            scores.surfaces(view, {}, now, {"surfaces": {}})

    def test_coordinate_systems_and_bad_rules(self):
        def validate(spec):
            return fit.surface_checks(dict(surface_checks={"Fit": spec}), [10, 25], 2, {})
        self.assertIn("Fit", validate(dict(self.seam, grid="render")))
        for spec in (self.seam, dict(self.seam, grid="render", min_hits=5),
                     dict(self.seam, grid="render", target="Lid"),
                     dict(self.seam, grid="render", max_px=0),
                     dict(self.seam, grid="render", by="part"),
                     dict(self.seam, grid="render", misspelled_limit=3)):
            with self.assertRaises(ValueError):
                validate(spec)

    def test_same_geometry_required_on_a_paired_bake(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "preview").mkdir()
            script = root / "head.gd"
            script.write_bytes(b"source")
            uri, digest = "res://head.gd", fit.sha(script)
            model = dict(asset="res://case.res", material="", rig_sha="rig", parts={"Lid": "new"})
            draft = dict(model, draft=dict(sculpt=uri, script_sha=digest), resources={uri: digest})
            fit.save(root / "preview/capture.json", draft)
            final = dict(model, draft={})
            inspection.check_bake(root / "final", final, root)
            with self.assertRaises(ValueError):
                inspection.check_bake(root / "final", dict(final, parts={"Lid": "old"}), root)
            script.write_bytes(b"revised")
            with self.assertRaises(ValueError):
                inspection.check_bake(root / "final", final, root)

    def test_packaged_model_matches_saved_resource(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "case.res"
            source.write_bytes(b"this revision")
            uri, digest = "res://case.res", fit.sha(source)
            cap = dict(draft={}, asset=uri, asset_sha=digest, material="", resources={uri: digest})
            package, binary = root / "game.apk", root / "game.exe"
            binary.write_bytes(b"prefix" + source.read_bytes() + b"suffix")
            with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as z:
                z.write(source, "assets/case.res")
            inspection.check_packages(cap, root, [binary, package])
            binary.write_bytes(b"older")
            with zipfile.ZipFile(package, "w") as z:
                z.writestr("assets/case.res", b"older")
            for stale in (binary, package):
                with self.assertRaises(ValueError):
                    inspection.check_packages(cap, root, [stale])


if __name__ == "__main__":
    unittest.main()
