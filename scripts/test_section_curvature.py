import unittest

import numpy as np

from section_curvature import measure


def skin(negative, positive=None):
    v, f = [], []
    for sign, peak in [(-1, negative), (1, negative if positive is None else positive)]:
        for z in range(-2, 7):
            k = len(v)
            x = sign * (10 - (z - peak) ** 2 / 6)
            v.extend([[x, -2, z], [x, 2, z]])
            if z > -2:
                f.extend([[k - 2, k, k + 1], [k + 1, k - 1, k - 2]])
    return np.array(v), np.array(f)


class SectionCurvatureTests(unittest.TestCase):
    def scan(self, mesh, **kw):
        return measure(*mesh, [-1, 0, 1], [-2, 0, 2, 4, 6], **kw)

    def test_equal_outline_different_depth(self):
        before = self.scan(skin(4), peak_window=[0, 2], front_limit=.89)
        after = self.scan(skin(1), peak_window=[0, 2], front_limit=.89)
        self.assertEqual(len(before['issues']), 12)
        self.assertEqual(after['issues'], [])
        for report in (before, after):
            side = report['sections'][1]['positive_x']
            self.assertAlmostEqual(side['peak_width'], 10)
            self.assertTrue(all(k > 0 for k in side['curvature']))
        self.assertEqual(side['peak_depth'], [1, 1])  # Between sample stations.

    def test_independent_sides(self):
        r = self.scan(skin(1, 3), peak_window=[0, 2], symmetry_limit=.1)
        self.assertEqual(len(r['issues']), 6)
        self.assertIn('positive_x', r['issues'][0])
        self.assertGreater(r['sections'][0]['max_pair_error'], .1)

    def test_dent_away_from_peak(self):
        v, f = skin(1)
        v[(v[:, 2] == 4) & (v[:, 0] > 0), 0] -= 2
        r = self.scan((v, f), curvature_floor=0)
        self.assertEqual(len(r['issues']), 3)
        self.assertTrue(all('positive_x curvature' in i for i in r['issues']))

    def test_flat_peak_and_reversed_winding(self):
        v, f = skin(1)
        v[:, 0] = np.sign(v[:, 0]) * 5
        r = self.scan((v, f[:, ::-1]))
        self.assertEqual(len(r['issues']), 6)
        self.assertEqual(r['sections'][1]['negative_x']['peak_depth'], [-2, 6])
        self.assertEqual(r['sections'][1]['positive_x']['curvature'], [0, 0, 0])

    def test_missing_side_and_holes_between_samples(self):
        v, f = skin(2)
        for faces in [f[:16], np.delete(f, [6, 7], axis=0)]:
            with self.assertRaisesRegex(ValueError, 'missing side'):
                self.scan((v, faces))

    def test_bad_registration_or_bounds(self):
        v, f = skin(2)
        with self.assertRaises(ValueError):
            self.scan((v, f), peak_window=[0, 7])
        with self.assertRaises(ValueError):
            measure(v, f, [0, 1, 2], [0, 3, 3])
        with self.assertRaises(ValueError):
            self.scan((v, f - 1))


if __name__ == '__main__':
    unittest.main()
