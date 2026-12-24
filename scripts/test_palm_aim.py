import unittest

import numpy as np

from palm_aim import measure, straight_flight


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

    def test_straight_shot_from_offset_palm(self):
        args = dict(origin=[4, 8, 1], forward=[0, 0, 3])
        shot = straight_flight(**args, centers=[[4, 8, 1], [4, 8, 2], [4, 8, 5]])
        self.assertEqual(shot["max_drift"], 0)
        self.assertEqual(shot["distance"], 4)
        self.assertGreater(shot["min_step"], 0)
        # The final point is on target, but the shot started late, moved
        # sideways and down, then reversed. Check the entire flight.
        miss = straight_flight(**args, centers=[[4, 8, 2], [7, 4, 7], [4, 8, 5]])
        self.assertEqual(miss["launch_offset"], 1)
        self.assertEqual(miss["max_drift"], 5)
        self.assertEqual(miss["worst_index"], 1)
        self.assertLess(miss["min_step"], 0)

    def test_incomplete_flight(self):
        for bad in ([[0, 0, 1]], [[0, 0, 1], [0, np.nan, 2]]):
            with self.assertRaises(ValueError):
                straight_flight(origin=[0, 0, 1], forward=[0, 0, 1], centers=bad)


if __name__ == "__main__":
    unittest.main()
