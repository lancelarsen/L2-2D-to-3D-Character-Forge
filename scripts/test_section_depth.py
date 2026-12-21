import unittest

import numpy as np

from section_depth import inward_depth


class SectionDepthTests(unittest.TestCase):
    def test_closed_round_section(self):
        angle = np.linspace(0, 2 * np.pi, 1001)[:-1]
        xy = np.column_stack((4 * np.cos(angle), np.sin(angle)))
        np.testing.assert_allclose(inward_depth(xy), 0, atol=1e-12)

    def test_dent_and_collinear_rim(self):
        xy = np.array([[0, 0], [2, 0], [2, 2], [1, 1.5], [0, 2], [0, 1], [0, 0]])
        expected = np.array([0, 0, 0, .5, 0, 0, 0])
        np.testing.assert_allclose(inward_depth(xy), expected)
        mirrored = xy[::-1] * [-2, 2] + [1e6, 3]
        np.testing.assert_allclose(inward_depth(mirrored), 2 * expected[::-1])

    def test_sloped_edge(self):
        # The line x + y = 4 bounds the section above the recessed vertex.
        depth = inward_depth([[0, 0], [4, 0], [1.5, 1.5], [0, 4]])
        self.assertAlmostEqual(depth[2], 1 / np.sqrt(2))

    def test_unmeasurable_section(self):
        for xy in ([], [[0, 0]], [[1, 1], [2, 2], [5, 5]],
                   [[0, 0], [1, 0], [0, np.nan]], np.zeros((10, 3))):
            with self.subTest(xy=xy), self.assertRaises(ValueError):
                inward_depth(xy)


if __name__ == "__main__":
    unittest.main()
