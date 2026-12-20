import unittest

import numpy as np
from layer_check import measure


class LayerTest(unittest.TestCase):
    def probe(self, detail, carrier, neighbor, limit=0):
        return measure(
            [detail],
            [carrier],
            [neighbor],
            tolerance=0.1,
            min_visible=1,
            max_hidden=limit,
        )

    def test_partial_occlusion_and_neighbor_clearance(self):
        blocked = self.probe([4, 5], [2, 4], [7, 4])
        self.assertEqual(blocked["hidden_fraction"], 0.5)
        self.assertEqual(blocked["worst"], {"row": 0, "column": 0, "depth_lead": 3.0})
        self.assertFalse(blocked["passed"])
        self.assertTrue(self.probe([4, 5], [2, 4], [4.08, 4])["passed"])
        self.assertTrue(self.probe([4, 5], [2, 4], [7, 4], 0.5)["passed"])

    def test_hidden_or_deleted_trim_cannot_pass(self):
        lost = self.probe([4], [6], [2])
        self.assertEqual(lost["buried_in_carrier"], 1)
        self.assertIsNone(lost["hidden_fraction"])
        self.assertFalse(lost["passed"])
        self.assertFalse(self.probe([-np.inf], [4], [1])["passed"])
        self.assertFalse(self.probe([4], [3], [8], 1)["passed"])
        self.assertTrue(self.probe([4], [-np.inf], [-np.inf])["passed"])

    def test_invalid_registration_and_limits(self):
        for a, b, c in [([1], [2, 3], [4]), ([1], [np.nan], [2]), ([1], [0], [np.inf])]:
            with self.assertRaises(ValueError):
                self.probe(a, b, c)
        with self.assertRaises(ValueError):
            self.probe([4], [1], [2], 1.1)


if __name__ == "__main__":
    unittest.main()
