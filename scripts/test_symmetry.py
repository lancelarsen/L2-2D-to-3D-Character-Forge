import unittest
import numpy as np
from symmetry import measure


class MirrorTest(unittest.TestCase):
    def test_outline_alone_is_insufficient(self):
        xyz = [[[-1, 0, 0], [0, 1, 0], [1, 0, 0]]]
        mask = np.array([[0, 1, 0, 0, 1, 0]])
        self.assertTrue(measure(xyz, mask, .01)["passed"])
        self.assertFalse(measure(xyz, np.roll(mask, 1), .01)["passed"])
        xyz[0][1][0] = .1
        self.assertFalse(measure(xyz, mask, .01)["passed"])

    def test_uneven_relief(self):
        result = measure([[[-1, 0, .2], [0, 0, 0], [1, 0, 0]]], [[1, 1]], .01)
        self.assertAlmostEqual(result["max_offset"], .2)
        self.assertFalse(result["passed"])
