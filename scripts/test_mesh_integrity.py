import tempfile
import unittest
from pathlib import Path

import trimesh

from mesh_integrity import inspect_mesh, report


class MeshChecks(unittest.TestCase):
    def test_closed(self):
        self.assertTrue(inspect_mesh(trimesh.creation.box())["passed"])

    def test_missing_face(self):
        mesh = trimesh.creation.box()
        mesh.faces = mesh.faces[:-1]
        result = inspect_mesh(mesh)
        self.assertFalse(result["watertight"])
        self.assertEqual(result["open_edges"], 3)
        self.assertFalse(result["passed"])

    def test_flipped_face(self):
        mesh = trimesh.creation.box()
        mesh.faces[0] = mesh.faces[0, ::-1]
        result = inspect_mesh(mesh)
        self.assertTrue(result["watertight"])
        self.assertFalse(result["consistent_winding"])
        self.assertFalse(result["passed"])

    def test_collapsed_edge(self):
        mesh = trimesh.creation.box()
        mesh.vertices[mesh.faces[0, 0]] = mesh.vertices[mesh.faces[0, 1]]
        result = inspect_mesh(mesh)
        self.assertEqual(result["degenerate_triangles"], 2)
        self.assertFalse(result["passed"])

    def test_export_keeps_bad_part(self):
        scene = trimesh.Scene()
        scene.add_geometry(trimesh.creation.box(), geom_name="solid")
        bad = trimesh.creation.box()
        bad.faces = bad.faces[[*range(12), 0]]
        scene.add_geometry(bad, geom_name="duplicate")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mixed.glb"
            scene.export(str(path))
            result = report(path)
        self.assertEqual(result["parts"]["duplicate"]["nonmanifold_edges"], 3)
        self.assertFalse(result["passed"])
