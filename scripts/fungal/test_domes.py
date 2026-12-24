import unittest

import numpy as np

from domes import inspect_dome


class DomeTests(unittest.TestCase):
    def setUp(self):
        self.arc = np.array([[[[1., -1., 0.], [2., -3., 0.]],
                              [[-1., -1., 0.], [-2., -3., 0.]]]])
        self.pole = np.zeros(3)
        self.axis = np.array([0., 1., 0.])

    def inspect(self, data, allowance=.125):
        return inspect_dome(self.pole, data, self.axis, allowance=allowance)

    def test_regular_dome_and_exact_allowance(self):
        self.assertFalse(self.inspect(self.arc)["rising_paths"])
        self.arc[0, :, 0, 1] = .125
        report = self.inspect(self.arc)
        self.assertFalse(report["recessed_sections"])
        self.assertEqual(report["deepest"], .125)
        self.assertEqual(self.inspect(self.arc, .124)["recessed_sections"], [0])

    def test_translation_rotation_and_unequal_shoulders(self):
        points = np.repeat(self.arc, 2, axis=0)
        points[1, :, 0, 1] = [1., 2.]
        points[1, 0, -1, 0] = 5.
        fixed = self.inspect(points)
        actual = inspect_dome([2., 1., -5.], points[..., [2, 0, 1]] + [2., 1., -5.],
                              [0., 0., 7.], allowance=.125)
        self.assertEqual(fixed, actual)
        self.assertEqual(fixed["recessed_sections"], [1])
        self.assertEqual(fixed["deepest_section"], 1)
        self.assertEqual(fixed["deepest"], 1.)
        self.assertEqual(fixed["largest_outward_rise"], 2.)

    def test_tilt_and_upturned_rim_stay_separate(self):
        self.arc[0, 1, 0, 1] = 1.
        self.arc[0, 0, 1, 1] = -.3
        report = self.inspect(self.arc)
        self.assertEqual(report["deepest"], 0.)
        self.assertEqual(report["rising_paths"], [[0, 0], [0, 1]])
        self.assertFalse(report["recessed_sections"])

    def test_malformed_or_unopposed_paths(self):
        for data in (self.arc[0], self.arc[:0], self.arc[:, :1],
                     self.arc[:, :, :1], abs(self.arc), self.arc * np.nan):
            with self.assertRaises(ValueError):
                self.inspect(data)
        for axis in ([0., 0., 0.], [0., 1.], [1., 0., 0.], [1., 0., np.inf]):
            with self.assertRaises(ValueError):
                inspect_dome(self.pole, self.arc, axis, allowance=0.)
        for value in (-1., np.inf, np.nan, [.5]):
            with self.assertRaises(ValueError):
                self.inspect(self.arc, value)


if __name__ == "__main__":
    unittest.main()
