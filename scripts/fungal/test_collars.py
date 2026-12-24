import unittest
import numpy as np
import trimesh
from collars import inspect_collar


class Collars(unittest.TestCase):
    def setUp(self):
        self.host = trimesh.creation.box(extents=(2., 2., 2.)).triangles
        self.rows = np.array([[[r, 0., z], [0., r, z], [-r, 0., z], [0., -r, z]]
                             for r, z in ((.8, .2), (1.1, 0.), (.82, -.2))])

    def test_contact_alone_cannot_prove_exposure(self):
        self.rows[1, 2, 0] = -.9
        self.rows[2, 0, 0] = 1.1
        result = inspect_collar(self.host, self.rows, clearance=.01)
        self.assertFalse(result["all_samples_match"])
        self.assertEqual(result["matches"], [4, 3, 3])
        self.assertEqual(result["wrong_side"], [[], [2], [0]])

    def test_on_surface_and_shallow_clearance(self):
        self.rows[1, 0, 0] = 1.
        self.rows[1, 3, 1] = -1.001
        self.rows[0, 2, 0] = -.999
        result = inspect_collar(self.host, self.rows, clearance=.005)
        self.assertEqual(result["too_close"], [[2], [0, 3], []])
        self.assertEqual(result["wrong_side"], [[], [], []])
        self.assertFalse(result["all_samples_match"])

    def test_units_orientation_and_translation(self):
        for scale in (.001, 1., 1000.):
            offset = np.array([4., -2., 1.])
            result = inspect_collar(self.host[:, ::-1]*scale+offset,
                                    self.rows*scale+offset, clearance=.02*scale)
            self.assertTrue(result["all_samples_match"])
            np.testing.assert_allclose(result["minimum_distance"], np.array([.2, .1, .18])*scale)

    def test_input_contract(self):
        reversed_face = self.host.copy()
        reversed_face[1] = reversed_face[1, ::-1]
        for sample in (self.host[:-1], reversed_face, np.vstack([self.host, self.host + 4.])):
            with self.assertRaises(ValueError):
                inspect_collar(sample, self.rows, clearance=.01)
        for rows in (self.rows[:2], self.rows[:, :2], np.zeros_like(self.rows), self.rows*np.nan):
            with self.assertRaises(ValueError):
                inspect_collar(self.host, rows, clearance=.01)
        for gap in (-1., float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                inspect_collar(self.host, self.rows, clearance=gap)

    def test_four_incident_faces(self):
        # Two closed boxes touch along one edge, with opposite winding on
        # each pair of incident faces. Winding alone cannot detect the seam.
        host = np.vstack([self.host, self.host + [2., 2., 0.]])
        with self.assertRaises(ValueError):
            inspect_collar(host, self.rows, clearance=.01)


if __name__ == "__main__":
    unittest.main()
