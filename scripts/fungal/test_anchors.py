import unittest
import numpy as np
from anchors import embedded


class GrowthTests(unittest.TestCase):
    def setUp(self):
        points = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]])
        self.host = points[[[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]]]

    def test_overlapping_hosts_and_detached_tip(self):
        second = self.host + [.3, 0, 0]
        roots = [[.4, .1, .1], [.1, .2, .2], [1.5, .2, .2]]
        np.testing.assert_array_equal(embedded(self.host, roots), [True, True, False])
        np.testing.assert_array_equal(embedded(second, roots), [True, False, False])

    def test_winding_units_and_batch_boundary(self):
        roots = np.tile([[.1, .1, .1], [.6, .6, .6]], (13000, 1))
        actual = embedded(1000*self.host[:, ::-1], 1000*roots)
        np.testing.assert_array_equal(actual, np.arange(len(roots)) % 2 == 0)

    def test_invalid_input(self):
        for roots in ([], [[1, 2]], [[1, np.nan, 1]]):
            with self.assertRaises(ValueError):
                embedded(self.host, roots)


if __name__ == "__main__":
    unittest.main()
