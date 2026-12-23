import unittest

import numpy as np
from carry_check import measure


class CarryTests(unittest.TestCase):
    def setUp(self):
        # A wrist turns 90 degrees and travels. The prop follows without slipping.
        poses = np.repeat(np.eye(4)[None], 5, axis=0)
        poses[1:4, :3, :3] = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]
        poses[:, 1, 3] = [1020, 1025, 1300, 1025, 1020]
        bind = np.array([[0.0, 0, 0], [0, -1000, 0], [60, 500, 0], [-55, 500, 7], [0, 400, 25]])
        world = bind @ poses[:, :3, :3].transpose(0, 2, 1) + poses[:, None, :3, 3]
        self.args = {
            "keys_s": [0, 1, 2],
            "times_s": np.arange(5) / 2,
            "wrist_world": poses,
            "bind_mm": bind,
            "points_mm": world,
            "floor_mm": world[:, 1, 1].copy(),
            "pad_gaps_mm": {"thumb": [0.2] * 5, "palm": [0.4] * 5},
            "clearances_mm": {"cuff/cloth": [3] * 5},
            "low_band_mm": [10.0, 40.0],
            "low_mask": [True, True, False, True, True],
            "pad_limit_mm": 1.0,
            "clearance_mm": 2.0,
            "rigid_limit_mm": 0.01,
            "minimum_lift_mm": 100.0,
            "flight_mask": [False, False, True, False, False],
        }

    def test_rigid_and_airborne(self):
        report = measure(**self.args)
        self.assertTrue(report["passed"])
        self.assertEqual(report["tip"]["rise_mm"], 275)

    def test_rigid_slide_is_not_bending(self):
        self.args["points_mm"][1] += [4, 0, 0]
        result = measure(**self.args)
        self.assertFalse(result["passed"])
        self.assertEqual(result["span_error"]["mm"], 0)
        self.assertEqual(result["mount_error"]["seconds"], 0.5)

    def test_local_bend_between_keys(self):
        self.args["points_mm"][3, 2, 1] -= 9
        result = measure(**self.args)
        self.assertFalse(result["passed"])
        self.assertEqual(result["span_error"]["sample"], 3)
        self.assertEqual(result["mount_error"]["landmark"], 2)

    def test_bad_grip_and_cuff(self):
        self.args["pad_gaps_mm"]["thumb"][1] = 4
        self.args["pad_gaps_mm"]["palm"][2] = -0.1
        self.args["clearances_mm"]["cuff/cloth"][3] = 0
        report = measure(**self.args)
        self.assertFalse(report["passed"])
        self.assertFalse(report["pads"]["thumb"]["passed"])
        self.assertFalse(report["pads"]["palm"]["passed"])
        self.assertFalse(report["clearances"]["cuff/cloth"]["passed"])

    def test_hover_strike_or_pinned_tip(self):
        for frame, gap in [(0, 400), (3, 0), (2, -1), (2, 20), (4, 2)]:
            with self.subTest(frame=frame, gap=gap):
                args = dict(self.args, floor_mm=self.args["floor_mm"].copy())
                args["floor_mm"][frame] = gap
                self.assertFalse(measure(**args)["passed"])

    def test_missing_or_invalid_evidence(self):
        for override in [
            {"times_s": [0, 0.5, 1, 1.6, 2]},
            {"clearances_mm": {}},
            {"low_mask": [False] * 5},
            {"floor_mm": [20, 21, np.nan, 25, 30]},
            {"flight_mask": None},
            {"pad_gaps_mm": {"thumb": [0]}},
            {"bind_mm": np.zeros((5, 3))},
            {"rigid_limit_mm": 0},
        ]:
            with self.subTest(fields=override.keys()), self.assertRaises(ValueError):
                measure(**{**self.args, **override})

    def test_world_scale_cannot_cancel_out(self):
        self.args["wrist_world"][1, 1, 1] = 1.1
        self.args["points_mm"][1, 1, 1] -= 100.0
        with self.assertRaises(ValueError):
            measure(**self.args)


if __name__ == "__main__":
    unittest.main()
