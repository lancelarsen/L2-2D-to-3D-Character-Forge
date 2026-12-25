import unittest

import numpy as np
from profile_curvature import compare, envelope, inspect


class TestProfileCurvature(unittest.TestCase):
    def test_projection_and_reversed_winding(self):
        vertices = [[-2, 0, 1], [2, 0, 1], [1, 2, 2], [0, 2, 1]]
        faces = np.array([[0, 1, 2], [0, 2, 3]])
        for f in (faces, faces[:, ::-1]):
            for direction, expected in [([1, 0], [2, 1.5, 1]), ([-1, 0], [2, 1, 0]),
                                        ([0, 2], [1, 1.5, 2])]:
                np.testing.assert_allclose(envelope(vertices, f, [0, 1, 2], direction), expected)

    def test_gap_between_samples(self):
        with self.assertRaisesRegex(ValueError, "coverage"):
            envelope([[0, y, 1] for y in [0, .1, .2, .3, .5, 1]],
                     [[0, 1, 2], [3, 4, 5]], [0, .5, 1], [1, 0])

    def test_retreat_and_local_dent(self):
        x = np.arange(7)
        z = np.sqrt(x + 1)
        spec = dict(radius=1, trend="rising", max_turn=10, max_dent=.05, max_retreat=.02)
        self.assertFalse(compare(x, z, z+3, spec)["issues"])
        bad = z.copy()
        bad[3] -= .35
        result = compare(x, z, bad, spec)
        self.assertEqual(len(result["issues"]), 3)
        self.assertEqual(result["candidate"]["dent"]["station"], 3)
        self.assertNotIn("retreat", inspect(x, bad, radius=2))
        self.assertEqual(inspect(x, -z, radius=2, trend="falling")["retreat"]["value"], 0)

    def test_invalid_inputs(self):
        for x, z, radius in [([0, 1, 2], [0, 1, np.nan], 1),
                             ([0, 1, 1], [0, 1, 2], 1), ([0, 1, 2], [1, 2, 3], 2)]:
            with self.assertRaises(ValueError):
                inspect(x, z, radius=radius)
        for spec in [dict(radius=1), dict(radius=1, max_turn=20, max_dent=np.inf),
                     dict(radius=1, max_turn=20, max_dent=1, max_retreat=.1)]:
            with self.assertRaises(ValueError):
                compare(*([np.arange(4)]*3), spec)
