import unittest
from copy import deepcopy

import numpy as np
from spell_gesture import charge_release, confirmed_hold, grip_delta, trace_fist


class SpellGestureTests(unittest.TestCase):
    def setUp(self):
        triangle = np.array([[120, -80, 0], [-120, -80, 0], [0, 120, 0], [120, -80, 0]])
        fist = np.tile([0.0, 0.0, 0.0, 1.0], (15, 1))
        self.stroke = {
            "target_mm": triangle,
            "ink_mm": triangle.copy(),
            "offset_mm": [0, 0, 27],
            "knuckles_mm": triangle - [0, 0, 27],
            "closed_xyzw": fist,
            "fingers_xyzw": np.tile(fist, (4, 1, 1)),
        }
        self.loaded = {
            "positions_mm": {"wrist": [40, 730, 25], "tip": [40, 30, 25], "crown": [40, 1980, 25]},
            "rotations_xyzw": {"socket": [0, 0, 0, 1], "thumb": [0, 0, 1, 1]},
        }

    def test_offset_matches_but_both_miss_peak(self):
        self.stroke["knuckles_mm"][2, 1] -= 19
        self.stroke["ink_mm"][2, 1] -= 19
        result = trace_fist(**self.stroke)
        self.assertEqual(result["ink_to_fist"]["mm"], 0)
        self.assertEqual(result["ink_to_path"], {"mm": 19, "sample": 2})
        self.assertEqual(result["fist_to_path"], result["ink_to_path"])

    def test_late_ink_and_one_finger_unfolds(self):
        self.stroke["ink_mm"][1] = self.stroke["ink_mm"][0]
        self.stroke["fingers_xyzw"][1] *= -2
        self.stroke["fingers_xyzw"][2, 14] = [1, 0, 0, 1]
        result = trace_fist(**self.stroke)
        self.assertEqual(result["fist_to_path"]["mm"], 0)
        self.assertEqual(result["ink_to_fist"], {"mm": 240, "sample": 1})
        self.assertAlmostEqual(result["finger"]["degrees"], 90)
        self.assertEqual((result["finger"]["sample"], result["finger"]["joint"]), (2, 14))

    def test_open_z_and_reversed_trace(self):
        z = np.array([[-130, 100, 0], [90, 160, 0], [-85, -25, 0], [108, 25, 0], [-52, -170, 0]])
        self.stroke.update(
            target_mm=z,
            ink_mm=z,
            knuckles_mm=z - [0, 0, 27],
            fingers_xyzw=np.tile(self.stroke["closed_xyzw"], (5, 1, 1)),
        )
        self.assertEqual(trace_fist(**self.stroke)["fist_to_path"]["mm"], 0)
        self.stroke["target_mm"] = z[::-1]
        self.assertGreater(trace_fist(**self.stroke)["fist_to_path"]["mm"], 200)

    def test_moving_staff_and_opening_thumb_are_independent(self):
        cast = deepcopy(self.loaded)
        cast["rotations_xyzw"]["socket"] = [0, 0, 0, -3]
        for xyz in cast["positions_mm"].values():
            xyz[0] += 7
        moved = grip_delta(baseline=self.loaded, candidate=cast)
        self.assertEqual(moved["mm"]["max"], 7)
        self.assertEqual(moved["degrees"]["max"], 0)
        cast = deepcopy(self.loaded)
        cast["rotations_xyzw"]["thumb"] = [0, 0, 0, 1]
        opened = grip_delta(baseline=self.loaded, candidate=cast)
        self.assertEqual(opened["mm"]["max"], 0)
        self.assertEqual(opened["degrees"]["landmark"], "thumb")
        self.assertAlmostEqual(opened["degrees"]["max"], 90)

    def test_release_requires_an_unbroken_hold(self):
        args = {"times_s": np.arange(364, 377) / 100, "open_mask": [True] * 13, "max_gap_s": 0.01}
        self.assertAlmostEqual(confirmed_hold(**args), 0.12)
        args["open_mask"][6] = False
        self.assertAlmostEqual(confirmed_hold(**args), 0.05)
        args["times_s"] = np.delete(args["times_s"], 6)
        args["open_mask"].pop(6)
        self.assertAlmostEqual(confirmed_hold(**args), 0.05)
        args["open_mask"][-1] = False
        self.assertEqual(confirmed_hold(**args), 0)

    def test_incomplete_or_invalid_evidence(self):
        for bad in (
            {"offset_mm": 0},
            {"ink_mm": [[0, 0, 0]]},
            {"knuckles_mm": [[np.nan] * 3] * 4},
            {"closed_xyzw": np.zeros((15, 4))},
            {"fingers_xyzw": np.zeros((1, 1, 4))},
            {"target_mm": np.ones((4, 3))},
        ):
            with self.subTest(field=next(iter(bad))), self.assertRaises(ValueError):
                trace_fist(**{**self.stroke, **bad})
        cast = deepcopy(self.loaded)
        del cast["rotations_xyzw"]["thumb"]
        with self.assertRaises(ValueError):
            grip_delta(baseline=self.loaded, candidate=cast)
        for times, mask in (([0, 1], [1, 1]), ([1, 1], [True, True]), ([0, 1], [True])):
            with self.assertRaises(ValueError):
                confirmed_hold(times_s=times, open_mask=mask, max_gap_s=0.1)

    def test_float32_track_preserves_ticks_and_detects_a_missing_frame(self):
        self.assertEqual(confirmed_hold(times_s=[0, 1], open_mask=[True, True], max_gap_s=1), 1)
        times = np.arange(0, 101, 10, dtype=np.float32) / 1000
        self.assertAlmostEqual(confirmed_hold(times_s=times, open_mask=[True] * 11, max_gap_s=0.01), 0.1)
        self.assertAlmostEqual(
            confirmed_hold(times_s=np.delete(times, 5), open_mask=[True] * 10, max_gap_s=0.01), 0.04
        )


class ChargeReleaseTests(unittest.TestCase):
    def cast(self, hold=300):
        release = hold + 42
        closed = np.tile([0., 0., 0., 1.], (15, 1))
        return dict(
            times_s=np.arange(234, 234 + release + 28, dtype=np.float32) / 100,
            push_index=hold, release_index=release, max_gap_s=.01,
            closed_xyzw=closed, fingers_xyzw=np.tile(-closed, (hold + 1, 1, 1)),
            open_mask=np.arange(release + 28) >= release - 12,
        )

    def test_only_the_closed_hold_gets_longer(self):
        for hold in (100, 300):
            result = charge_release(**self.cast(hold))
            self.assertAlmostEqual(result["hold_s"], hold / 100, places=6)
            self.assertAlmostEqual(result["push_s"], .42, places=6)
            self.assertEqual(result["finger"]["degrees"], 0)
            self.assertIsNone(result["early_open_sample"])
            self.assertTrue(result["open_at_release"])
            self.assertAlmostEqual(result["confirmed_s"], .12, places=6)
            self.assertAlmostEqual(result["follow_s"], .27, places=6)

    def test_one_open_thumb_during_hold_or_at_either_boundary(self):
        for sample in (0, 151, 300):
            data = self.cast()
            data["fingers_xyzw"][sample, 14] = [0, 0, 1, 1]
            result = charge_release(**data)
            self.assertAlmostEqual(result["finger"]["degrees"], 90)
            self.assertEqual(result["finger"]["joint"], 14)
            self.assertEqual(result["finger"]["sample"], sample)

    def test_premature_open_pinch_and_early_recoil_are_independent(self):
        data = self.cast()
        release = data["release_index"]
        mask = data["open_mask"]
        mask[80] = True
        mask[release - 5] = mask[release + 3] = False
        result = charge_release(**data)
        self.assertEqual(result["early_open_sample"], 80)
        self.assertTrue(result["open_at_release"])
        self.assertAlmostEqual(result["confirmed_s"], .04, places=6)
        self.assertAlmostEqual(result["follow_s"], .02, places=6)
        mask[release] = False
        result = charge_release(**data)
        self.assertFalse(result["open_at_release"])
        self.assertEqual((result["confirmed_s"], result["follow_s"]), (0, 0))

    def test_incomplete_charge_cannot_pass_on_duration_alone(self):
        data = self.cast()
        for update in ({"push_index": 0}, {"push_index": 300.5}, {"release_index": 300},
                       {"release_index": len(data["times_s"]) - 1},
                       {"fingers_xyzw": data["fingers_xyzw"][:-1]},
                       {"open_mask": data["open_mask"][1:]}):
            with self.subTest(field=next(iter(update))), self.assertRaises(ValueError):
                charge_release(**{**data, **update})
        data["times_s"][151:] += .01
        with self.assertRaisesRegex(ValueError, "coverage after sample 150"):
            charge_release(**data)


if __name__ == "__main__":
    unittest.main()
