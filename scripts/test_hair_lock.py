import json
import struct
import tempfile
import unittest
from pathlib import Path

import numpy as np

from hair_lock import sweep_lock
from mesh_integrity import report


class HairLockTests(unittest.TestCase):
    def test_curl_is_closed_after_export(self):
        guide = [(0, 0, 0, .06), (.12, -.4, .06, .15), (-.1, -.85, .08, .12),
                 (.11, -1.23, .04, .08), (.09, -1.46, .07, .05),
                 (-.08, -1.56, .09, .02), (-.17, -1.49, .09, .006)]
        mesh = sweep_lock(guide, (0, 0, 1), twist=.55, phase=.86)
        self.assertTrue(mesh.is_volume)
        self.assertEqual(mesh.euler_number, 2)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "lock.glb"
            mesh.export(path)
            self.assertTrue(report(path)["passed"])
            glb = path.read_bytes()
            size, = struct.unpack_from("<I", glb, 12)
            document = json.loads(glb[20:20 + size])
            self.assertIn("NORMAL", document["meshes"][0]["primitives"][0]["attributes"])

    def test_taper_flattening_and_roll(self):
        guide = [(1, 2, 0, 1), (1, 2, 5, .1)]
        mesh = sweep_lock(guide, (0, 1, 0), depth=.5, twist=np.pi / 2,
                          ridge=0, sides=12, steps=10)
        rings = mesh.vertices[:-2].reshape(-1, 12, 3)
        np.testing.assert_allclose(np.ptp(rings[0], axis=0), [2, 1, 0])
        np.testing.assert_allclose(np.ptp(rings[-1], axis=0), [.1, .2, 0])
        np.testing.assert_allclose(mesh.vertices[-2:], np.array(guide)[:, :3])
        self.assertTrue(mesh.is_volume)

    def test_section_stays_aligned_through_inflection(self):
        guide = [(0, 0, 0, .1), (1, 1, 0, .15), (0, 2, 0, .13), (1, 3, 0, .01)]
        mesh = sweep_lock(guide, (0, 0, 1), ridge=0)
        rings = mesh.vertices[:-2].reshape(-1, 16, 3)
        self.assertTrue(np.all(rings[:, 4, 2] > 0))
        np.testing.assert_allclose(rings[::5].mean(axis=1), np.array(guide)[:, :3], atol=1e-10)

    def test_rejects_bad_caps_and_directions(self):
        a, b = (0, 0, 0, 1), (0, 1, 0, .2)
        for guide, front in [([a], (1, 0, 0)), ([a, a], (1, 0, 0)),
                             ([a, b, a], (1, 0, 0)), ([a, b], (0, 1, 0)),
                             ([a, (0, 1, 0, 0)], (1, 0, 0)),
                             ([a, (0, 1, np.nan, 1)], (1, 0, 0))]:
            with self.subTest(guide=guide), self.assertRaises(ValueError):
                sweep_lock(guide, front)
