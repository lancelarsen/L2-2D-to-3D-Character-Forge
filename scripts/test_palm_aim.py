import unittest

import numpy as np

from palm_aim import measure


class PalmAimTests(unittest.TestCase):
    def setUp(self):
        hand = np.zeros((5, 4, 3))
        hand[:, :, 0] = np.array([-1, 0, 1, 2, -2])[:, None]
        hand[:, :, 1] = [3, 4, 5, 6]
        hand[4, :, 1] -= 2
        self.data = dict(side="left", wrist=[0, 0, 0], fingers=hand, aim=[0, 0, 2], forward=[0, 0, 1])

    def test_mirror_and_orientation(self):
        result = measure(**self.data)
        self.assertEqual(result["aim_error_deg"], 0)
        self.assertEqual(result["reach"], [1] * 4)
        self.assertEqual(result["depth"], [0] * 4)
        self.assertEqual(result["forward_dot"], 1)
        self.data["side"] = "right"
        self.assertEqual(measure(**self.data)["aim_error_deg"], 180)
        self.data["fingers"][:, :, 0] *= -1
        self.assertEqual(measure(**self.data)["aim_error_deg"], 0)

    def test_intermediate_bend_and_pinch(self):
        fingers = self.data["fingers"]
        fingers[2, 2, 2] = 1
        fingers[4, -1] = fingers[0, -1]
        result = measure(**self.data)
        self.assertEqual(result["thumb_gap_widths"], 0)
        self.assertEqual(result["depth"], [0, 0, 1, 0])
        self.assertLess(result["straightness"][2], 0.8)

    def test_bad_input(self):
        for key, value in (("side", "camera"), ("wrist", [0, 3, 0]), ("aim", [0, 0, 0]),
                           ("forward", [0, 1, np.nan]), ("fingers", np.zeros((5, 4, 3)))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                measure(**{**self.data, key: value})


if __name__ == "__main__":
    unittest.main()
