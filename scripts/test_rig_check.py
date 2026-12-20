import unittest

import numpy as np
from rig_check import check_pairs, measure


class RigCheckTest(unittest.TestCase):
    def test_stable_motion_can_conceal_a_bad_bind(self):
        lengths = {"a": 3, "b": 4, "c": 5, "d": 4, "spine": 1}
        samples = {k: [[0, n, 0], [n, 0, 0]] for k, n in lengths.items()}
        self.assertTrue(measure(samples, 0, lengths)["passed"])
        pairs = {"upper": ["a", "b"], "lower": ["c", "d"]}
        result = check_pairs(lengths, pairs, 0)
        self.assertFalse(result["passed"])
        self.assertEqual(result["pairs"]["upper"]["difference"], 1)
        self.assertEqual(result["pairs"]["upper"]["shortfall_percent"], 25)
        self.assertEqual(result["unchecked"], ["spine"])
        self.assertFalse(result["pairs"]["lower"]["passed"])

    def test_bind_symmetry_control_and_threshold(self):
        lengths = {"left": 100, "right": 101, "other": 99}
        pairs = {"wing": ["left", "right"]}
        self.assertTrue(check_pairs(lengths, pairs, 1)["passed"])
        self.assertFalse(check_pairs(lengths, pairs, .999)["passed"])
        self.assertTrue(check_pairs({"left": 5, "right": 5}, pairs, 0)["passed"])

    def test_missing_or_ambiguous_pairs_fail(self):
        for pairs in (None, {}, {"": ["a", "b"]}, {"p": "ab"}, {"p": ["a"]},
                      {"p": ["a", "a"]}, {"p": ["a", "x"]}, {"p": ["a", None]},
                      {"p": ["a", "b"], "q": ["b", "a"]}):
            with self.subTest(pairs=pairs), self.assertRaises(ValueError):
                check_pairs({"a": 2, "b": 2}, pairs, 0)
        for length in (0, -1, np.inf, np.nan, True, "1"):
            with self.subTest(length=length), self.assertRaises(ValueError):
                check_pairs({"a": length, "b": 1}, {"p": ["a", "b"]}, 0)
        for tolerance in (-1, np.inf, np.nan, True, None):
            with self.subTest(tolerance=tolerance), self.assertRaises(ValueError):
                check_pairs({"a": 1, "b": 1}, {"p": ["a", "b"]}, tolerance)

    def test_rotations_preserve_bind_lengths(self):
        data = {"thigh": [[3, 4, 0], [0, 0, -5]], "shin": [[0, 2, 0], [-2, 0, 0]]}
        result = measure(data, .001, {"shin": 2, "thigh": 5})
        self.assertTrue(result["passed"])
        for name in data:
            self.assertEqual(result["channels"][name]["worst_frame"], 0)

    def test_elongation_and_compression_against_bind_length(self):
        for length in (3, 1):
            for frame in (0, 1):
                with self.subTest(length=length, frame=frame):
                    vectors = [[2, 0, 0], [2, 0, 0]]
                    vectors[frame] = [length, 0, 0]
                    result = measure({"shin": vectors}, .001, {"shin": 2})
                    self.assertFalse(result["passed"])
                    self.assertEqual(result["channels"]["shin"]["worst_frame"], frame)

    def test_invalid_bind_lengths(self):
        data = {"shin": [[2, 0, 0]] * 2}
        for lengths in ({}, {"thigh": 2}, {"shin": 2, "thigh": 1},
                        {"shin": 0}, {"shin": -1}, {"shin": np.nan}, {"shin": np.inf}):
            with self.subTest(lengths=lengths), self.assertRaises(ValueError):
                measure(data, .001, lengths)

    def test_thigh_socket_drifts_despite_constant_limb_lengths(self):
        socket = np.array([[0, 0, 0], [0, .001, 0], [.003, .004, 0]])
        knee = socket + [0, -1, 0]
        ankle = knee + [0, -1, 0]
        for segment in (knee - socket, ankle - knee):
            np.testing.assert_allclose(np.linalg.norm(segment, axis=1), 1)
        result = measure({"thigh socket in pelvis": socket}, .001)
        self.assertFalse(result["passed"])
        channel = result["channels"]["thigh socket in pelvis"]
        self.assertEqual(channel["worst_frame"], 2)
        self.assertAlmostEqual(channel["max_drift"], .005)

    def test_rigid_plate_points_in_shin_space(self):
        result = measure({"plate: upper in shin": [[1, 2, 3]] * 3,
                          "plate: lower in shin": [[1, -2, 3]] * 3}, 0)
        self.assertTrue(result["passed"])
        for channel in result["channels"].values():
            self.assertEqual(channel["max_drift"], 0)
            self.assertEqual(channel["worst_frame"], 0)

    def test_invalid_samples_and_tolerance(self):
        point = [[0, 0, 0]]
        for data in (None, {}, {"": point}, {"a": []}, {"a": point}, {"a": [0, 0, 0]},
                     {"a": [[0, 0]]}, {"a": [[True, 0, 0]]}, {"a": [[0, np.nan, 0]]},
                     {"a": [[0, 0, np.inf]]}, {"a": point * 2, "b": point * 3}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                measure(data, .001)
        for tolerance in (-1, np.nan, np.inf):
            with self.subTest(tolerance=tolerance), self.assertRaises(ValueError):
                measure({"a": point * 2}, tolerance)


if __name__ == "__main__":
    unittest.main()
