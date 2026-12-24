import unittest

import numpy as np

from crossings import proper_crossings


class FoldTests(unittest.TestCase):
    def setUp(self):
        self.sheet = np.array([[0., 0., 0.], [3., 0., 0.], [0., 3., 0.]])
        self.blade = np.array([[.8, .9, -1.], [.8, .9, 1.], [4., 3., .3]])
        self.faces = np.arange(6).reshape(2, 3)

    def test_crossed_fold_is_independent_of_scale_orientation_and_order(self):
        p = np.vstack([self.sheet, self.blade])
        for factor in [1.e-6, 1., 1.e6]:
            for f in [self.faces, self.faces[:, ::-1], self.faces[::-1]]:
                self.assertEqual(proper_crossings(p * factor, f).tolist(), [[0, 1]])

    def test_contact_shared_vertex_and_coplanar_are_excluded(self):
        for other in [self.sheet + [.1, .1, 0.], self.blade + [0., 0., 1.],
                      self.sheet + [0., 0., 1.e-6], self.blade + [3., 0., 0.]]:
            self.assertEqual(proper_crossings(np.vstack([self.sheet, other]), self.faces).shape, (0, 2))
        shared = np.array([[0, 1, 2], [0, 3, 4]])
        self.assertFalse(proper_crossings(np.vstack([self.sheet, self.blade]), shared).size)

    def test_returns_face_ids_through_odd_and_large_box_levels(self):
        count = 9107
        sheets = self.sheet + 8 * np.arange(count)[:, None, None] * np.array([1., 0., 0.])
        # Two crossings separated by many clean, spatially disjoint components.
        vertices = np.vstack([sheets.reshape(-1, 3), self.blade, self.blade + [8 * (count - 1), 0., 0.]])
        f = np.arange(len(vertices)).reshape(-1, 3)
        self.assertEqual(proper_crossings(vertices, f).tolist(), [[0, count], [count - 1, count + 1]])

    def test_closed_edges_do_not_exclude_crossings(self):
        # Two tetrahedra pass through one another, each with two faces per edge.
        solid = np.array([[0., 0., 0.], [2., 0., 0.], [0., 2., 0.], [0., 0., 2.]])
        faces = np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]])
        p = np.vstack((solid, solid + [.25, .25, .25]))
        f = np.vstack((faces, faces + 4))
        self.assertEqual(proper_crossings(p, f).tolist(), [[3, 4], [3, 5], [3, 6]])
        self.assertEqual(proper_crossings(solid, faces).shape, (0, 2))

    def test_rejects_invalid_data(self):
        p = np.vstack([self.sheet, self.blade])
        for bad in [self.faces - 1, self.faces + 1, [[0, 0, 1]], self.faces * 1., []]:
            with self.assertRaises(ValueError):
                proper_crossings(p, bad)
        for bad in [p[:, :2], np.full_like(p, np.nan), np.zeros_like(p)]:
            with self.assertRaises(ValueError):
                proper_crossings(bad, self.faces)
        for eps in [-.1, 1., np.nan]:
            with self.assertRaises(ValueError):
                proper_crossings(p, self.faces, tolerance=eps)


if __name__ == "__main__":
    unittest.main()
