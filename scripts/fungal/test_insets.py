import unittest
import numpy as np
import trimesh
from collars import inspect_collar
from insets import inspect_inset


class InsetTests(unittest.TestCase):
    def setUp(self):
        self.host = trimesh.creation.box(extents=(2., 2., 2.)).triangles
        self.rim = np.array([[.7, 0., .8], [0., .7, .8], [-.7, 0., .8], [0., -.7, .8]])

    def close(self, z):
        center = np.broadcast_to([0., 0., z], self.rim.shape)
        return np.stack([self.rim, np.roll(self.rim, 1, axis=0), center], axis=1)

    def test_buried_rim_can_hide_an_exposed_center(self):
        rows = np.array([self.rim, self.rim*1.6, self.rim-[0., 0., 1.6]])
        rows[1, :, 2] = 0.
        self.assertTrue(inspect_collar(self.host, rows, clearance=.01)["all_samples_match"])
        for z in (.996, 1., 1.08):
            report = inspect_inset(self.host, self.close(z), clearance=.01)
            self.assertFalse(report["all_inside"])
            self.assertEqual(report["inside"], 0)
            self.assertEqual({i for i, _ in report["unresolved_pairs"]}, set(range(4)))
        self.assertTrue(inspect_inset(self.host, self.close(.9), clearance=.01)["all_inside"])

    def test_all_vertices_inside_an_annulus_can_span_its_hole(self):
        host = trimesh.creation.annulus(r_min=.32, r_max=1., height=1., sections=24).triangles
        crossing = np.array([[[-.6, .05, 0.], [.58, .04, 0.], [.6, .25, .1]]])
        result = inspect_inset(host, crossing, clearance=.001)
        self.assertFalse(result["all_inside"])
        self.assertTrue(result["unresolved_pairs"])

    def test_mixed_faces_indices_and_units(self):
        patch = self.close(.87)
        patch[1] += [3., 0., 0.]
        patch[3, 2, 2] = 1.1
        for scale in (.001, 1., 1000.):
            result = inspect_inset(self.host[:, ::-1]*scale+30., patch*scale+30., clearance=.01*scale)
            self.assertEqual(result["outside"], [1])
            self.assertEqual(result["inside"], 2)
            self.assertFalse(result["all_inside"])
            self.assertEqual({i for i, _ in result["unresolved_pairs"]}, {3})
        outside = inspect_inset(self.host, patch[1:2], clearance=.01)
        self.assertFalse(outside["all_inside"])
        self.assertFalse(outside["unresolved_pairs"])

    def test_bad_inputs(self):
        patch = self.close(.9)
        for bad in (patch[0], patch[:0], patch*0., patch*np.nan):
            with self.assertRaises(ValueError):
                inspect_inset(self.host, bad, clearance=.04)
        for gap in (-1., float("nan"), float("inf"), [1.]):
            with self.assertRaises(ValueError):
                inspect_inset(self.host, patch, clearance=gap)
        with self.assertRaises(ValueError):
            inspect_inset(self.host[:-1], patch, clearance=.01)


if __name__ == "__main__":
    unittest.main()
