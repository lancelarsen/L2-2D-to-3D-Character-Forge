"""Exercise physical camera registration and small visible leg regions."""

import unittest

import numpy as np
from footprint import compare, margin
from PIL import Image


def trace(rows):
    return Image.fromarray(np.array(rows, dtype=np.uint8) * 255)


class FootprintTests(unittest.TestCase):
    def test_different_scales_crops_and_origins(self):
        top = trace([[0, 1, 1, 0, 1], [0, 0, 0, 0, 0]])
        # The ventral crop stops before the outer tip on the right of the top view.
        bottom = trace([[0, 1, 1, 0], [0, 0, 0, 0]]).resize(
            (8, 4), Image.Resampling.NEAREST
        )
        result = compare(top, bottom, (0.25, 1, 1), (7.5, 2, 0.5))
        self.assertEqual(result["common_extent_mm"], [4, 2])
        self.assertEqual(result["above_mm2"], 3)
        self.assertEqual(result["intersection_mm2"], 2)
        self.assertEqual(result["common_xor_mm2"], 0)
        self.assertEqual(result["status"], "review")

    def test_mirror_once_and_integrate_fractional_cells(self):
        top = trace([[0, 1, 0, 0]])
        bottom = trace([[0, 0, 1, 0]])
        self.assertEqual(
            compare(top, bottom, (0, 0, 1), (4, 0, 1))["common_xor_mm2"], 0
        )
        self.assertEqual(compare(top, top, (0, 0, 1), (4, 0, 1))["status"], "conflict")
        args = top, bottom, (0, 0, 1), (4.25, 0, 1)
        result = compare(*args)
        self.assertEqual(result["intersection_mm2"], 0.75)
        self.assertEqual(result["common_xor_mm2"], 0.5)
        self.assertEqual(result["weaker_view_upper_bound_pct"], 80)
        self.assertEqual(result["status"], "conflict")
        self.assertEqual(compare(*args, target=80)["status"], "review")

    def test_mask_and_registration_errors(self):
        a = trace([[0, 1, 0]])
        for invalid in (a.convert("RGB"), Image.new("L", (3, 1), 128), trace([[0, 0]])):
            with self.assertRaises(ValueError):
                compare(invalid, a, (0, 0, 1), (3, 0, 1))
        for camera in [(3, 0, 0), (9, 0, 1), (5, 0, 1), (3, float("nan"), 1)]:
            with self.assertRaises(ValueError):
                compare(a, a, (0, 0, 1), camera)

    def test_all_row_blocks(self):
        a = trace([[1, 0]] * 261)
        result = compare(a, a, (0, 0, 0.5), (2, 0, 0.5))
        self.assertEqual(result["common_xor_mm2"], 130.5)

    def test_count_margin_inclusive_before_display_rounding(self):
        self.assertEqual(margin(49, 50)["surplus_pixels_at_fixed_union"], 0)
        self.assertEqual(margin(50, 50)["surplus_pixels_at_fixed_union"], 1)
        self.assertEqual(margin(49, 50, 99)["status"], "repair")
        self.assertEqual(margin(48999, 50000)["status"], "repair")
        with self.assertRaises(ValueError):
            margin(0, 0)


if __name__ == "__main__":
    unittest.main()
