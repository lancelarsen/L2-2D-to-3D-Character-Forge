"""Test free fabric and articulated hands with material points from an evaluated mesh or rig."""
import argparse
import json
from pathlib import Path

import numpy as np


def points(data, ndim):
    p = np.asarray(data)
    if (p.ndim != ndim or p.shape[-1] != 3 or len(p) < 3 or
            p.dtype.kind not in "iuf" or not np.isfinite(p).all()):
        raise ValueError("Expected at least three frames of finite numeric XYZ samples")
    return p.astype(float)


def unit(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    if not np.isfinite(length).all() or (length == 0).any():
        raise ValueError("Coincident points or degenerate frame")
    return v / length


def angle(a, b):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b), axis=-1),
                                 np.sum(a * b, axis=-1)))


def shape_change(lines):
    """Remove the best rigid rotation per line. Unit edges ignore translation and edge growth."""
    edges = unit(np.diff(lines, axis=-2))
    rest = edges[0]
    u, _, vt = np.linalg.svd(rest.swapaxes(-1, -2) @ edges)
    # Reflections would let a folded 3D line reverse its handedness for free.
    u[..., -1] *= np.where(np.linalg.det(u @ vt) < 0, -1., 1.)[..., None]
    return np.sqrt(np.mean(angle(rest @ (u @ vt), edges) ** 2, axis=-1))


def movement(series, minimum):
    if not np.isfinite(minimum) or minimum <= 0:
        raise ValueError("Measure a positive angular floor above capture noise")
    p95 = float(np.percentile(series, 95))
    return {"p95_deg": p95, "peak_deg": float(series.max()),
            "peak_frame": int(series.argmax()), "minimum_deg": minimum, "passed": p95 >= minimum}


def cloth(samples, minimum, hem_minimum):
    panel = points(samples, 4)
    if min(panel.shape[1:3]) < 3:
        raise ValueError("Track at least three rows and three columns per panel")
    # Test one consistent material path over time, not a different winning column each frame.
    paths = shape_change(panel.swapaxes(1, 2))
    column = int(np.percentile(paths, 95, axis=0).argmax())
    bend = movement(paths[:, column], minimum)
    hem = movement(shape_change(panel[:, -1]), hem_minimum)
    return {"frames": len(panel), "strongest_column": column, "bend": bend, "hem": hem,
            "passed": bend["passed"] and hem["passed"]}


DIGITS = ("thumb", "index", "middle", "ring", "little")


def hand(samples, minimum, tolerance):
    if tolerance is None or not np.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Supply a finite nonnegative segment tolerance")
    xyz = points(samples, 3)
    if xyz.shape[1] != 21:
        raise ValueError("Track wrist and four landmarks for each of five digits")
    wrist = xyz[:, 0]
    digits = xyz[:, 1:].reshape(len(xyz), 5, 4, 3)
    # Express root directions in a moving palm frame so wrist motion cannot fake a curl.
    across = unit(digits[:, 1, 0] - digits[:, 4, 0])
    normal = unit(np.cross(across, digits[:, 1, 0] - wrist))
    basis = np.stack((across, np.cross(normal, across), normal), axis=-1)
    segments = np.diff(digits, axis=2)
    lengths = np.linalg.norm(segments, axis=-1)
    drift = abs(lengths - lengths[0])
    rays = unit(segments)
    base = rays[:, :, 0] @ basis
    turns = angle(rays[:, :, :-1], rays[:, :, 1:])
    checks = {}
    for i, name in enumerate(DIGITS):
        labels = ("CMC", "MCP", "IP") if i == 0 else ("MCP", "PIP", "DIP")
        changes = (angle(base[0, i], base[:, i]), *abs(turns[:, i] - turns[0, i]).T)
        for j, (label, change) in enumerate(zip(labels, changes)):
            result = movement(change, minimum)
            errors = drift[:, i, j]
            result.update(max_length_drift=float(errors.max()), drift_frame=int(errors.argmax()))
            result["passed"] = result["passed"] and bool(errors.max() <= tolerance)
            checks[f"{name}/{label}"] = result
    return {"frames": len(xyz), "joints": checks,
            "passed": all(item["passed"] for item in checks.values())}


def check(data, expected, measure):
    if (not isinstance(data, dict) or not expected or len(set(expected)) != len(expected)
            or any(not name.strip() for name in expected) or set(expected) != set(data)):
        raise ValueError("Supply exactly the expected names, once each")
    results = {name: measure(data[name]) for name in expected}
    return {"results": results, "passed": all(r["passed"] for r in results.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("hands", "cloth"))
    parser.add_argument("samples", type=Path, help="JSON mapping hand or panel names to frame arrays")
    parser.add_argument("--expect", nargs="+", required=True, help="Names from the inventory")
    parser.add_argument("--min-degrees", type=float, required=True, help="Minimum sustained shape change")
    parser.add_argument("--hem-degrees", type=float, help="Separate floor for the free edge of a panel")
    parser.add_argument("--tolerance", type=float, help="Maximum digit segment drift in capture units")
    args = parser.parse_args()
    try:
        samples = json.loads(args.samples.read_text(encoding="utf-8-sig"))
        if args.kind == "hands":
            if args.hem_degrees is not None:
                parser.error("--hem-degrees applies to cloth only")
            report = check(samples, args.expect, lambda s: hand(s, args.min_degrees, args.tolerance))
        else:
            if args.tolerance is not None:
                parser.error("--tolerance applies to hands only")
            hem = args.hem_degrees if args.hem_degrees is not None else args.min_degrees
            report = check(samples, args.expect, lambda s: cloth(s, args.min_degrees, hem))
    except (OSError, ValueError, OverflowError, np.linalg.LinAlgError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))
    raise SystemExit(0 if report["passed"] else 1)
