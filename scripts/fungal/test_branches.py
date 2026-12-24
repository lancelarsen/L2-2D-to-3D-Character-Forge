import unittest

import numpy as np
import trimesh

from branches import inspect_branches


class BranchTests(unittest.TestCase):
    def setUp(self):
        self.box = trimesh.creation.box().triangles

    def test_only_direct_parent_is_exempt(self):
        t = self.box
        out = inspect_branches([t, t+.3, t+.6, t+8.], [-1, 0, 1, -1], clearance=.02)
        self.assertEqual((out['pairs'], out['overlapping_boxes']), (4, 1))
        self.assertEqual([r[:2] for r in out['unresolved']], [[0, 2]])
        self.assertFalse(out['clear'])
        self.assertEqual(out['joins_excluded'], 2)

    def test_siblings_and_earlier_child(self):
        t = self.box
        out = inspect_branches([t, t+.1, t+.2], [2, 2, -1], clearance=0.)
        self.assertEqual([r[:2] for r in out['unresolved']], [[0, 1]])
        self.assertTrue(out['unresolved'][0][2])

    def test_nesting_both_orders_and_flipped_winding(self):
        small, large = self.box*.25, self.box[:, ::-1]
        for parts, pair in (([small, large], [0, 1]), ([large, small], [1, 0])):
            out = inspect_branches(parts, [-1, -1], clearance=.01)
            self.assertFalse(out['clear'])
            self.assertEqual(out['nested'], [pair])
            self.assertFalse(out['unresolved'])

    def test_touching_clearance_and_gap(self):
        for delta, expected in ((1., False), (1.015, False), (1.05, True)):
            out = inspect_branches([self.box, self.box+[delta, 0, 0]], [-1, -1], clearance=.02)
            self.assertEqual(out['clear'], expected)

    def test_invalid_inputs_and_cycle(self):
        for parents in ([], [-1, 2], [0, -1], [1, 0], [-2, 0], [1., -1.]):
            with self.assertRaises(ValueError):
                inspect_branches([self.box, self.box], parents, clearance=.01)
        with self.assertRaises(ValueError):
            inspect_branches([self.box[:-1]], [-1], clearance=.01)
        for bad in (np.nan, -.01):
            with self.assertRaises(ValueError):
                inspect_branches([self.box], [-1], clearance=bad)


if __name__ == '__main__':
    unittest.main()
