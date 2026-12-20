"""Read-only, per-mesh topology checks on an exported asset."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import trimesh


def inspect_mesh(mesh):
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError("Expected a nonempty triangle mesh")
    if not np.isfinite(mesh.vertices).all():
        raise ValueError("Nonfinite vertex positions")
    counts = np.bincount(mesh.edges_unique_inverse)
    opened = int(np.count_nonzero(counts == 1))
    nonmanifold = int(np.count_nonzero(counts > 2))
    degenerate = int(np.count_nonzero(mesh.area_faces == 0))
    closed = bool(mesh.is_watertight)
    winding = bool(mesh.is_winding_consistent)
    return dict(watertight=closed, open_edges=opened, nonmanifold_edges=nonmanifold,
                degenerate_triangles=degenerate, consistent_winding=winding,
                triangles=len(mesh.faces),
                passed=closed and winding and not (opened or nonmanifold or degenerate))


def report(path):
    scene = trimesh.load(str(path), force="scene", process=False)
    if not scene.geometry:
        raise ValueError("No geometry in export")
    parts = {name: inspect_mesh(obj) for name, obj in scene.geometry.items()}
    return dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), parts=parts,
                passed=all(item["passed"] for item in parts.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    args = parser.parse_args()
    result = report(args.model)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
