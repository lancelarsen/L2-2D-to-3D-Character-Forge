"""Run the optional graphical smoke test by setting FORGE_TEST_GODOT."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np
from PIL import Image

import fit
import inspection
import skin_check


class SkinTests(unittest.TestCase):
    def test_scope(self):
        self.assertFalse(skin_check.profile({})["required"])
        self.assertTrue(skin_check.profile({"anatomy": {"arm": {}}})["required"])
        self.assertTrue(skin_check.profile({"skin": {"pattern": "scales"}})["required"])
        with self.assertRaises(ValueError):
            skin_check.profile({"skin": {"absent": "skip"}})

    def test_separate_light_color_and_shape(self):
        flat = Image.new("RGB", (100, 100), "#ab6249")
        mark = flat.copy()
        mark.paste((76, 31, 27), (46, 35, 53, 66))
        mask = np.ones((100, 100), dtype=bool)
        result = skin_check.signals(mark, mark, flat, mask)
        self.assertTrue(result["color"]["peaks"])
        self.assertFalse(result["clay"]["peaks"])
        self.assertTrue(skin_check.signals(mark, flat, flat, mask)["light"]["peaks"])
        self.assertTrue(skin_check.signals(mark, flat, mark, mask)["clay"]["peaks"])
        mask[35:66, 46:53] = False
        self.assertFalse(skin_check.signals(mark, mark, flat, mask)["color"]["peaks"])
        with self.assertRaisesRegex(ValueError, "Too little skin"):
            skin_check.signals(mark, mark, flat, mask & False)

    def test_color_transitions(self):
        # A linear ramp and a hidden marking should produce no false alarms.
        mask = np.ones((120, 120), dtype=bool)
        ramp = np.repeat(np.arange(120, dtype=np.uint8)[:, None], 120, axis=1)
        flat = Image.fromarray(ramp + 60).convert("RGB")
        self.assertFalse(skin_check.signals(flat, flat, flat, mask)["transition"]["peaks"])
        for band in (30, -30):
            rgb = np.asarray(flat).copy()
            rgb[52:68, :, 0] = rgb[52:68, :, 0].astype(int) + band
            mark = Image.fromarray(rgb)
            for view in (mark, mark.transpose(Image.Transpose.TRANSPOSE)):
                self.assertTrue(skin_check.signals(view, view, flat, mask)["transition"]["peaks"])
            visible = mask.copy()
            visible[52:68] = False
            self.assertFalse(skin_check.signals(mark, mark, flat, visible)["transition"]["peaks"])

    def test_review_and_gallery_recheck(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/"skin"
            folder.mkdir()
            frame = {}
            for key in ("raw", "paint", "clay", "mask"):
                file = folder/(key+".png")
                Image.new("RGB", (48, 48), "white" if key == "mask" else "brown").save(file)
                frame[key] = [file.name, fit.sha(file)]
            frames = [dict(frame, yaw=a, pitch=p) for p in (0, -35, 35)
                      for a in range(0, 360, 15 if not p else 90)]
            capture = dict(asset_sha="a", skin=dict(asset_sha="a", frames=frames))
            audit = inspection.Inspection(root, False)
            digest = skin_check.inspect(root, capture, audit)
            # The plan must serialize exactly as it will be read for verification.
            self.assertEqual(json.loads(json.dumps(audit.cases)), audit.cases)
            self.assertEqual(len(audit.cases), 8)
            self.assertEqual(skin_check.inspect(root, capture), digest)
            self.assertEqual(skin_check.inspect(root, capture, inspection.Inspection(root, True)), digest)
            self.assertTrue(inspection.findings(audit.cases, {k: {} for k in audit.cases}))
            with self.assertRaisesRegex(ValueError, "different asset"):
                skin_check.inspect(root, dict(capture, asset_sha="b"))
            frames.append(frames[0])
            with self.assertRaisesRegex(ValueError, "complete skin turn"):
                skin_check.inspect(root, capture)
            frames.pop()
            t = frames.pop()
            with self.assertRaisesRegex(ValueError, "complete skin turn"):
                skin_check.inspect(root, capture)
            frames.append(t)
            (folder/"mask.png").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Stale skin capture"):
                skin_check.inspect(root, capture)

    @unittest.skipUnless(os.getenv("FORGE_TEST_GODOT"), "Requires a graphical Godot 4 installation")
    def test_live_capture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"project.godot").write_text('config_version=5\n')
            (root/"model.tscn").write_text(
                '[gd_scene load_steps=3 format=3]\n[sub_resource type="StandardMaterial3D" id="A"]\n'
                'resource_name = "Skin"\nalbedo_color = Color(0.6,0.3,0.25,1)\n'
                '[sub_resource type="SphereMesh" id="B"]\nmaterial = SubResource("A")\n'
                '[node name="Model" type="MeshInstance3D"]\nmesh = SubResource("B")\n')
            cam = dict(basis=np.eye(3).tolist(), size=[128, 128], near=.1, far=10, height=1.3, eye=[0, 0, 3])
            rig = dict(asset="res://model.tscn", material="", render_scale=1, cameras={"front": cam},
                       spin=dict(start="front", axis=[0, 1, 0], pivot=None), skin=skin_check.profile({}))
            fit.save(root/"rig.json", rig)
            subprocess.run([os.environ["FORGE_TEST_GODOT"], "--path", tmp, "--xr-mode", "off",
                            "--position", "-2000,-2000", "--resolution", "64x64",
                            "--rendering-method", "gl_compatibility", "--script",
                            str(Path(__file__).with_name("capture.gd").resolve()), "--", tmp],
                           check=True, timeout=230)
            capture = fit.read(root/"capture.json")
            self.assertEqual(len(capture["skin"]["frames"]), 32)
            digest = skin_check.inspect(root, capture, inspection.Inspection(root, False))
            self.assertEqual(skin_check.inspect(root, capture), digest)
