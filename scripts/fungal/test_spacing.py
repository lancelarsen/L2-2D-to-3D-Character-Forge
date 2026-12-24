import unittest
import numpy as np
from spacing import unresolved_pairs


class Spacing(unittest.TestCase):
    def setUp(self):
        self.a = np.array([[[0., 0., 0.], [3., 0., 0.], [0., 3., 0.]]])
        self.b = np.array([[[.4, 1., -1.], [.4, .1, 1.], [1., .1, 1.]]])

    def test_transverse_coplanar_and_point_contact(self):
        for b in (self.b, self.a, self.a+[3., 0., 0.], self.a+[.1, .2, 0.]):
            np.testing.assert_array_equal(unresolved_pairs(self.a, b, clearance=0.), [[0, 0]])
        # Overlapping boxes with a diagonal gap on the common plane.
        self.assertEqual(unresolved_pairs(self.a, self.a+[2., 2., 0.], clearance=.6).shape, (0, 2))

    def test_threshold_is_strict_and_tracks_units(self):
        for scale in (.001, 1., 1000.):
            a = self.a*scale+[2., 1., 3.]
            b = a+[0., 0., .25*scale]
            self.assertEqual(len(unresolved_pairs(a, b, clearance=.249*scale)), 0)
            self.assertEqual(len(unresolved_pairs(b[:, ::-1], a, clearance=.25*scale)), 1)

    def test_original_indices_on_unequal_trees(self):
        a = np.vstack([self.a+[10.*i, 0., 0.] for i in range(7)])
        b = np.vstack([self.b+[10.*i, 0., 0.] for i in (5, 1, 5, 7, -1)])
        np.testing.assert_array_equal(unresolved_pairs(a, b, clearance=.1), [[1, 1], [5, 0], [5, 2]])
        np.testing.assert_array_equal(unresolved_pairs(b, a, clearance=.1), [[0, 5], [1, 1], [2, 5]])

    def test_rejects_bad_inputs(self):
        for bad in (self.a[0], self.a[:0], self.a*np.nan, self.a*0.):
            with self.assertRaises(ValueError):
                unresolved_pairs(self.a, bad, clearance=.01)
        for gap in (-1., float("nan"), float("inf"), [2.]):
            with self.assertRaises(ValueError):
                unresolved_pairs(self.a, self.b, clearance=gap)


if __name__ == "__main__":
    unittest.main()
