"""Verify complete mirrored surfaces, including what survives optimization and posing."""

import numpy as np


def _faces(indices, count):
    """Ignore face order and cyclic vertex order, preserve winding."""
    if (
        indices.ndim != 2
        or indices.shape[1] != 3
        or indices.dtype.kind not in "iu"
        or not len(indices)
        or indices.min() < 0
        or indices.max() >= count
        or len(np.unique(indices)) != count
    ):
        raise ValueError("Each mirrored vertex must occur in a valid triangle")
    if np.any(np.diff(np.sort(indices, axis=1), axis=1) == 0):
        raise ValueError("Repeated vertex in a triangle")
    order = (indices.argmin(axis=1)[:, None] + np.arange(3)) % 3
    canonical = np.take_along_axis(indices, order, axis=1)
    return canonical[np.lexsort(canonical.T[::-1])]


def _folded_seam(points, triangles):
    """Mirroring a midplane face duplicates it. A shared seam edge needs one face per half."""
    center = points[:, 0] == 0
    if not center.any():
        return False
    touching = center[triangles].sum(axis=1)
    if np.any(touching == 3):
        return True
    boundary = triangles[touching == 2]
    if not len(boundary):
        return False
    edges = np.sort(boundary[center[boundary]].reshape(-1, 2), axis=1)
    return len(np.unique(edges, axis=0)) != len(edges)


def _peak(a, b):
    return float(np.linalg.norm(a.astype(float, copy=False) - b, axis=-1).max())


def measure_pair(data, name):
    """Compare corresponding vertices in a common frame with X across the pair."""

    def get(key):
        field = f"{name}_{key}"
        if field not in data:
            raise ValueError(f"Missing {field} in final symmetry evidence")
        a = np.asarray(data[field])
        if a.dtype.kind not in "fiu" or not np.isfinite(a).all():
            raise ValueError(f"{field} must contain finite numbers")
        return a

    tol = get("tol")
    if tol.ndim or float(tol) < 0:
        raise ValueError(f"{name} needs a nonnegative position tolerance")
    pos = get("vertices")
    if pos.ndim != 3 or pos.shape[0] != 2 or pos.shape[1] < 3 or pos.shape[2] != 3:
        raise ValueError(f"{name} needs two full corresponding vertex arrays")
    count = pos.shape[1]
    if not (pos[0, :, 0].mean() > 0 > pos[1, :, 0].mean()):
        raise ValueError(f"{name} must sample opposite sides, positive X first")
    normals, paint, faces = get("normals"), get("paint"), get("faces")
    if normals.shape != pos.shape or np.any(abs(np.linalg.norm(normals, axis=2) - 1) > 0.01):
        raise ValueError(f"{name} needs one unit normal per vertex")
    if (
        paint.ndim != 3
        or paint.shape[:2] != pos.shape[:2]
        or paint.shape[2] not in (3, 4)
        or paint.min() < 0
        or paint.max() > 1
    ):
        raise ValueError(f"{name} needs normalized unlit RGB or RGBA per vertex")
    if faces.ndim != 3 or faces.shape[0] != 2:
        raise ValueError(f"{name} needs two complete triangle lists")

    flip = np.array([-1.0, 1.0, 1.0])
    errors = {
        "position": _peak(pos[0] * flip, pos[1]),
        "normal": _peak(normals[0] * flip, normals[1]),
        "paint": float(np.max(np.abs(paint[0].astype(float) - paint[1]))),
    }
    reverse = np.array_equal(_faces(faces[0], count), _faces(faces[1, :, ::-1], count))
    failures = [] if reverse else ["triangle correspondence or winding"]
    if any(_folded_seam(p, f) for p, f in zip(pos, faces, strict=True)):
        failures.append("folded mirror seam")
    pose_count = 0
    kind = str(data.get(name + "_kind", ""))
    if kind == "skinned":
        weights, posed = get("weights"), get("posed")
        if (
            weights.ndim != 3
            or weights.shape[:2] != pos.shape[:2]
            or not weights.shape[2]
            or weights.min() < 0
            or np.any(abs(weights.sum(axis=2, dtype=float) - 1) > 1e-5)
        ):
            raise ValueError(f"{name} needs paired bone weights in matching anatomical order")
        if (
            posed.ndim != 4
            or posed.shape[0] != 2
            or posed.shape[1] < 2
            or posed.shape[2:] != pos.shape[1:]
        ):
            raise ValueError(f"{name} needs two or more matched poses of both full surfaces")
        if _peak(posed[0, 1:], posed[0, 0]) <= float(tol):
            raise ValueError(f"{name} matched poses must exercise the joint")
        pose_count = posed.shape[1]
        errors["weight"] = float(np.max(np.abs(weights[0].astype(float) - weights[1])))
        errors["posed"] = _peak(posed[0] * flip, posed[1])
    elif kind != "static":
        raise ValueError(f"{name} must declare static or skinned")
    for key, error in errors.items():
        limit = float(tol) if key in ("position", "posed") else 1e-6
        if error > limit:
            failures.append(key)
    return {
        "vertices_per_side": count,
        "faces_per_side": faces.shape[1],
        "matched_poses": pose_count,
        "max_errors": errors,
        "failures": failures,
        "passed": not failures,
    }


def final_pairs(data, parts):
    required = np.asarray(data.get("required_parts", []))
    if (
        required.ndim != 1
        or required.dtype.kind != "U"
        or not len(required)
        or len(set(required)) != len(required)
        or set(required) != set(parts)
    ):
        raise ValueError("Final checks need the complete predeclared required_parts inventory")
    names = np.asarray(data.get("mirrored", []))
    if (
        names.ndim != 1
        or names.dtype.kind != "U"
        or len(set(names)) != len(names)
        or not set(names).issubset(parts)
    ):
        raise ValueError("Declare mirrored as a unique string vector of bilateral part names")
    if not len(names):
        reason = data.get("mirror_exemption")
        if reason is None or reason.ndim or reason.dtype.kind != "U" or not str(reason).strip():
            raise ValueError("Document why no part uses an exact mirror")
        return {"exemption": str(reason), "passed": True}
    pairs = {str(name): measure_pair(data, str(name)) for name in names}
    return {"pairs": pairs, "passed": all(pair["passed"] for pair in pairs.values())}
