import unittest

import numpy as np
from rig_check import measure


class RigCheckTest(unittest.TestCase):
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
