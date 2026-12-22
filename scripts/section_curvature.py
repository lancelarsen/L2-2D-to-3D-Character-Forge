"""Measure paired skin cross sections in a shared, registered coordinate system.

Use X for transverse position about zero, Y for slice level and increasing Z
toward the front. See references/faces.md for the protocol and limits.
"""
import argparse
import json
from pathlib import Path

import numpy as np


def _cut(triangles, level):
    """One half-open plane cut, including intersections exactly on a vertex."""
    below = triangles[:, :, 1] <= level
    keep = below.any(axis=1) & ~below.all(axis=1)
    if not keep.any():
        raise ValueError(f"no section at {level}")
    a = triangles[keep]
    b = a[:, [1, 2, 0]]
    cross = (a[:, :, 1] <= level) != (b[:, :, 1] <= level)
    # The adjacent triangle usually lists the shared edge in reverse.
    # Order both cuts identically to prevent sub-ulp gaps at the join.
    left, right = a[cross], b[cross]
    low = (left[:, 1] < right[:, 1])[:, None]
    a, b = np.where(low, left, right), np.where(low, right, left)
    t = (level - a[:, 1]) / (b[:, 1] - a[:, 1])
    return (a + t[:, None] * (b - a))[:, [0, 2]].reshape(-1, 2, 2)


def _half(segments, sign, stations, level):
    """Find the exterior envelope on one side and its continuous peak."""
    a, b = segments.transpose(1, 0, 2)
    x, z = sign * a[:, 0], a[:, 1]
    dx, dz = sign * (b[:, 0] - a[:, 0]), b[:, 1] - z
    lo, hi = np.minimum(z, b[:, 1]), np.maximum(z, b[:, 1])
    # Check every span, even holes between sampled stations. Include a
    # midline crossing as a breakpoint if the segment switches sides.
    crosses = x * (x + dx) < 0
    seams = z[crosses] - x[crosses] * dz[crosses] / dx[crosses]
    bounds = np.unique(np.clip(np.r_[lo, hi, seams], stations[0], stations[-1]))
    depth = np.unique(np.r_[stations, bounds, .5 * (bounds[1:] + bounds[:-1])])
    widths = []
    for pos in depth:
        hit = (lo <= pos) & (hi >= pos) & (dz != 0)
        values = x[hit] + dx[hit] * (pos - z[hit]) / dz[hit]
        width = values.max(initial=0.)
        if width <= 0:
            raise ValueError(f"missing side {sign:+} at level {level}, depth {pos}")
        widths.append(width)
    widths = np.asarray(widths)
    span = depth[np.isclose(widths, widths.max(), rtol=1e-10, atol=0.)]
    w = widths[np.searchsorted(depth, stations)]
    # Signed inverse circumradius at interior stations. Positive is convex.
    d = np.column_stack((np.diff(stations), np.diff(w)))
    n = np.linalg.norm(d, axis=1)
    chord = np.linalg.norm(d[1:] + d[:-1], axis=1)
    turn = d[:-1, 1] * d[1:, 0] - d[:-1, 0] * d[1:, 1]
    curvature = 2 * turn / (n[1:] * n[:-1] * chord)
    return dict(width=w.tolist(), peak_width=float(widths.max()),
                peak_depth=[float(span[0]), float(span[-1])],
                front_fraction=float(w[-1] / widths.max()),
                curvature=curvature.tolist())


def measure(vertices, faces, levels, stations, *, peak_window=None,
            front_limit=None, symmetry_limit=None, curvature_floor=None):
    """Return widths, peak intervals, taper and signed curvature for both halves.

    All bounds are optional and supplied by the caller. Without bounds this
    function reports observations only. Missing coverage is an error.
    """
    points = np.asarray(vertices, dtype=float)
    indices = np.asarray(faces)
    levels, stations = (np.asarray(s, dtype=float) for s in (levels, stations))
    if (points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all()
            or indices.ndim != 2 or indices.shape[1] != 3 or not indices.size
            or indices.dtype.kind not in 'iu' or indices.min() < 0 or indices.max() >= len(points)):
        raise ValueError("expected finite Nx3 vertices and valid Mx3 triangle indices")
    for s in (levels, stations):
        if s.ndim != 1 or len(s) < 3 or not np.isfinite(s).all() or not np.all(np.diff(s) > 0):
            raise ValueError("use at least three finite, increasing levels and depth stations")
    if peak_window is not None and not (stations[0] < peak_window[0] <= peak_window[1] < stations[-1]):
        raise ValueError("bracket the expected peak inside the sampled range")
    if front_limit is not None and not 0 < front_limit <= 1:
        raise ValueError("front limit must be a fraction in (0, 1]")
    if symmetry_limit is not None and not 0 <= symmetry_limit < np.inf:
        raise ValueError("expected a finite nonnegative symmetry limit")
    if curvature_floor is not None and not np.isfinite(curvature_floor):
        raise ValueError("expected a finite signed curvature floor")

    triangles = points[indices]
    rows, issues = [], []
    for level in levels:
        cut = _cut(triangles, level)
        sides = {}
        for name, sign in [('negative_x', -1), ('positive_x', 1)]:
            side = sides[name] = _half(cut, sign, stations, level)
            first, last = side['peak_depth']
            if first == stations[0] or last == stations[-1]:
                issues.append(f"{level} {name} peak at scan boundary")
            elif peak_window is not None and (first < peak_window[0] or last > peak_window[1]):
                issues.append(f"{level} {name} peak outside window")
            if front_limit is not None and side['front_fraction'] > front_limit:
                issues.append(f"{level} {name} too wide forward")
            if curvature_floor is not None and min(side['curvature']) < curvature_floor:
                issues.append(f"{level} {name} curvature below floor")
        delta = np.subtract(sides['negative_x']['width'], sides['positive_x']['width'])
        error = float(np.abs(delta).max())
        if symmetry_limit is not None and error > symmetry_limit:
            issues.append(f"{level} width mismatch")
        rows.append(dict(level=float(level), max_pair_error=error, **sides))
    return dict(depth=stations.tolist(), sections=rows, issues=issues,
                limits=dict(peak_window=peak_window, front_limit=front_limit,
                            symmetry_limit=symmetry_limit, curvature_floor=curvature_floor))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mesh', type=Path, help='NPZ with vertices and faces of the isolated surface')
    p.add_argument('--levels', type=float, nargs='+', required=True)
    p.add_argument('--stations', type=float, nargs='+', required=True)
    p.add_argument('--peak-window', type=float, nargs=2)
    p.add_argument('--front-limit', type=float)
    p.add_argument('--symmetry-limit', type=float)
    p.add_argument('--curvature-floor', type=float, help='minimum signed curvature in inverse length units')
    args = vars(p.parse_args())
    try:
        with np.load(args.pop('mesh'), allow_pickle=False) as mesh:
            report = measure(mesh['vertices'], mesh['faces'], **args)
    except (ValueError, KeyError, OSError) as e:
        p.error(str(e))
    print(json.dumps(report, indent=2, allow_nan=False))
    return int(bool(report['issues']))


if __name__ == '__main__':
    raise SystemExit(main())
