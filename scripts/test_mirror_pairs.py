"""Regression tests for final bilateral surface checks."""

import io
import unittest

import numpy as np
from symmetry import check


class TestMirrors(unittest.TestCase):
    def setUp(self):
        # A triangular patch. The fourth vertex is hidden from an outline test.
        left = np.array([[1.0, 0, 0], [2, 0, 0], [1, 1, 0], [1.2, 0.3, 0.02]])
        v = np.stack([left, left * [-1, 1, 1]])
        weights = np.full((2, 4, 2), 0.25)
        weights[:, :, 1] = 0.75
        bent = v.copy()
        bent[:, 1, 2] += 0.2
        self.sample = {
            "sha256": "abc",
            "parts": ["calf"],
            "required_parts": ["calf"],
            "mirrored": ["calf"],
            "calf_labels": [[1, 0, 1]],
            "calf_tol": 1e-6,
            "calf_xyz": [[[-1, 0, 0], [0, 0, 0], [1, 0, 0]]],
            "calf_kind": "skinned",
            "calf_vertices": v,
            "calf_normals": np.tile([0.0, 0.0, 1.0], (2, 4, 1)),
            "calf_paint": np.full((2, 4, 3), 0.5),
            "calf_faces": np.array(
                [[[0, 1, 3], [1, 2, 3], [2, 0, 3]], [[0, 2, 3], [0, 3, 1], [3, 2, 1]]]
            ),
            "calf_weights": weights,
            "calf_posed": np.stack([v, bent], axis=1),
        }

    def run_check(self, final=True, sha="abc"):
        stream = io.BytesIO()
        np.savez(stream, **self.sample)
        stream.seek(0)
        return check(stream, [sha], final=final)

    def test_reflection_accepts_reordered_triangles(self):
        self.assertTrue(self.run_check()["passed"])

    def test_static(self):
        self.sample["calf_kind"] = "static"
        for field in ("weights", "posed"):
            del self.sample["calf_" + field]
        self.assertTrue(self.run_check()["passed"])

    def test_rejects_wrong_export(self):
        with self.assertRaisesRegex(ValueError, "captured model"):
            self.run_check(sha="stale")

    def test_outline_only_is_diagnostic(self):
        del self.sample["required_parts"], self.sample["mirrored"]
        self.assertTrue(self.run_check(final=False)["passed"])
        with self.assertRaisesRegex(ValueError, "required_parts"):
            self.run_check()

    def test_missing_part(self):
        self.sample["required_parts"] = ["calf", "boot"]
        with self.assertRaisesRegex(ValueError, "required_parts"):
            self.run_check()

    def test_no_mirror_requires_reason(self):
        self.sample["mirrored"] = np.array([], dtype=str)
        with self.assertRaisesRegex(ValueError, "Document"):
            self.run_check()
        self.sample["mirror_exemption"] = "Only the asymmetrical shoe is in scope"
        self.assertTrue(self.run_check()["passed"])

    def test_missing_poses(self):
        del self.sample["calf_posed"]
        with self.assertRaisesRegex(ValueError, "calf_posed"):
            self.run_check()

    def test_duplicate_poses(self):
        posed = self.sample["calf_posed"]
        posed[:, 1] = posed[:, 0]
        with self.assertRaisesRegex(ValueError, "exercise"):
            self.run_check()

    def test_mirrored_center_faces_and_internal_edges(self):
        # Both halves can agree yet create a duplicate face or four faces on one edge.
        self.sample["calf_kind"] = "static"
        v = self.sample["calf_vertices"]
        v[:, [0, 2], 0] = 0
        self.assertTrue(self.run_check()["passed"])  # one shared boundary edge
        v[:, 2, 0] = [1, -1]
        v[:, 3, 0] = 0
        for center_face in (False, True):
            with self.subTest(center_face=center_face):
                if center_face:
                    v[:, 2, 0] = 0
                result = self.run_check()
                self.assertFalse(result["passed"])
                pair = result["mirrors"]["pairs"]["calf"]
                self.assertIn("folded mirror seam", pair["failures"])

    def test_missing_vertex(self):
        self.sample["calf_faces"][1, :, :] = [0, 1, 2]
        with self.assertRaisesRegex(ValueError, "valid triangle"):
            self.run_check()

    def test_surface_defects_despite_matching_outline(self):
        for field, index, replacement, defect in [
            ("vertices", (1, 3, 2), 0.1, "position"),
            ("normals", (1, 3, 2), -1.0, "normal"),
            ("paint", (1, 3, 0), 0.7, "paint"),
            ("weights", (1, 3), [0.75, 0.25], "weight"),
            ("posed", (1, 1, 3, 1), 0.7, "posed"),
            ("faces", (1, 0), [2, 0, 3], "triangle correspondence or winding"),
        ]:
            with self.subTest(field=field):
                arr = self.sample["calf_" + field]
                old = arr[index].copy()
                arr[index] = replacement
                result = self.run_check()
                arr[index] = old
                self.assertTrue(result["parts"]["calf"]["passed"])
                self.assertFalse(result["passed"])
                self.assertEqual(result["mirrors"]["pairs"]["calf"]["failures"], [defect])


if __name__ == "__main__":
    unittest.main()
