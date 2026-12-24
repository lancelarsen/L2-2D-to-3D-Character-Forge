import unittest

import numpy as np
import trimesh

from junctions import inspect_junction


class JunctionTests(unittest.TestCase):
    def setUp(self):
        self.host = trimesh.creation.box().triangles
        self.branch = trimesh.creation.box(extents=[.29, .16, 1.79]).triangles+[.082, -.123, 0.]

    def test_one_exit_both_orders_and_scales(self):
        child = self.branch+[0., 0., .83]
        for scale in (1., .0001, 1000.):
            for a, b in ((self.host, child), (child[::-1], self.host[:, ::-1])):
                out = inspect_junction(a*scale, b*scale)
                self.assertTrue(out['single'])
                self.assertEqual(out['loops'], [out['pairs']])
                self.assertGreater(out['pairs'], 4)

    def test_through_whole_parent(self):
        out = inspect_junction(self.host, self.branch)
        self.assertEqual(len(out['loops']), 2)
        self.assertEqual(sum(out['loops']), out['pairs'])
        self.assertFalse(out['single'])
        self.assertFalse(out['unresolved'])

    def test_disjoint_inside_and_coplanar(self):
        for child in (self.branch+3., self.branch*.2):
            out = inspect_junction(self.host, child)
            self.assertFalse(out['single'])
            self.assertEqual(out['pairs'], 0)
        out = inspect_junction(self.host, self.host+[0., 0., 1.])
        self.assertTrue(out['unresolved'])
        self.assertFalse(out['single'])

    def test_vertex_hit_is_not_an_ordinary_exit(self):
        child = self.branch+[0., .125, .84]
        child[:, :, 1] -= child[0, 0, 1]-child[0, 0, 0]
        result = inspect_junction(self.host, child)
        self.assertTrue(result['unresolved'])
        self.assertFalse(result['single'])

    def test_require_closed_and_valid(self):
        with self.assertRaises(ValueError):
            inspect_junction(self.host[:-1], self.branch)
        for invalid in (-1., 1., np.nan):
            with self.assertRaises(ValueError):
                inspect_junction(self.host, self.branch, tolerance=invalid)


if __name__ == '__main__':
    unittest.main()
