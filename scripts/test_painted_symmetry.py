import unittest

import numpy as np

from painted_symmetry import measure


class PaintedFeatureTest(unittest.TestCase):
    def setUp(self):
        self.rgba = np.full((6, 30, 4), 60, dtype=np.uint8)
        self.rgba[:, :, 3] = 255
        self.plan = dict(axis_px=15, search_px=4, bands={"highlight": [1, 5, 0, 9, 0.5, 5]})

    def check_band(self):
        return measure(self.rgba, self.plan)["highlight"]

    def test_signed_shift_and_half_pixel(self):
        for x in (12, 14, 15, 17):
            self.rgba[:, :, :3] = 60
            self.rgba[:, x, :3] = 100
            row = self.check_band()
            self.assertEqual(row["offset_px"], x + 0.5 - 15)
            self.assertEqual("off center" in row["reasons"], x in (12, 17))

    def test_centered_pair_with_different_colors(self):
        self.rgba[:, 8:10, :3] = 200
        self.rgba[:, 20:22, :3] = 150
        row = self.check_band()
        self.assertEqual(row["offset_px"], 0)
        self.assertIn("unequal paint", row["reasons"])

    def test_flat_or_clipped(self):
        self.assertTrue(self.check_band()["reasons"])
        self.rgba[1, 8, 3] = 0
        with self.assertRaises(ValueError):
            self.check_band()
        self.plan["axis_px"] = 10
        with self.assertRaises(ValueError):
            self.check_band()

    def test_odd_width(self):
        self.plan["axis_px"] = 15.5
        self.rgba[:, 15, :3] = 160
        self.assertEqual(self.check_band()["offset_px"], 0)
