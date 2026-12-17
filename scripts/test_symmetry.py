import unittest
import numpy as np
from symmetry import measure


class MirrorTest(unittest.TestCase):
    def test_outline_alone_is_insufficient(self):
        xyz = [[[-1, 0, 0], [0, 1, 0], [1, 0, 0]]]
        mask = np.array([[0, 1, 0, 0, 1, 0]])
        self.assertTrue(measure(xyz, mask, .01)["passed"])
        self.assertFalse(measure(xyz, np.roll(mask, 1), .01)["passed"])
        xyz[0][1][0] = .1
        self.assertFalse(measure(xyz, mask, .01)["passed"])

    def test_paired_boot_in_joint_frames(self):
        # Mirrored toe and buckle with opposite ankle offsets removed.
        pair = np.array([[[-12., 1, 8], [-9, 4, 2], [9, 4, 2], [12, 1, 8]]])
        labels = [[1, 2, 2, 1]]
        self.assertTrue(measure(pair, labels, .01)["passed"])
        self.assertFalse(measure(pair, [[1, 2, 1, 1]], .01)["passed"])
        pair[0, 1, 2] += .25
        self.assertAlmostEqual(measure(pair, labels, .01)["max_offset"], .25)
        self.assertFalse(measure(pair, labels, .01)["passed"])

    def test_both_sides_can_clip(self):
        import io
        from symmetry import check
        for count in (0, 1, -1):
            f = io.BytesIO()
            np.savez(f, sha256="test", parts=["plate"], plate_tol=.01,
                     plate_xyz=[[[-1, 0, 0], [0, 1, 0], [1, 0, 0]]],
                     plate_labels=[[1, 1]], contacts=["left", "right"],
                     left_failures=count, right_failures=count)
            f.seek(0)
            if count < 0:
                self.assertRaises(ValueError, check, f)
            else:
                self.assertEqual(check(f)["passed"], count == 0)

    def test_uneven_relief(self):
        result = measure([[[-1, 0, .2], [0, 0, 0], [1, 0, 0]]], [[1, 1]], .01)
        self.assertAlmostEqual(result["max_offset"], .2)
        self.assertFalse(result["passed"])
