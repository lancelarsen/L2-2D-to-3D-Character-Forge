"""Measure dents in one planar contour expected to be convex."""

import numpy as np


def _chain(points):
    """Return the lower hull in traversal order, dropping interior edge points."""
    hull = []
    for x, y in points:
        while len(hull) >= 2:
            ax, ay = hull[-2]
            bx, by = hull[-1]
            if (bx - ax) * (y - ay) > (by - ay) * (x - ax):
                break
            hull.pop()
        hull.append((x, y))
    return hull[:-1]


def inward_depth(points):
    """Return distance to the convex hull for each sample, in input units.

    Supply one complete, isolated outer contour in orthonormal plane coordinates.
    Keep the original order to locate peaks and select a sector after measuring.
    Intentional grooves also register. The caller sets the acceptable relief.
    """
    samples = np.asarray(points, dtype=float)
    if samples.ndim != 2 or samples.shape[1] != 2 or not np.isfinite(samples).all():
        raise ValueError("Expected finite 2D coordinates")
    ordered = np.unique(samples, axis=0).tolist()
    hull = np.asarray(_chain(ordered) + _chain(reversed(ordered)))
    if len(hull) < 3:
        raise ValueError("Section must enclose an area")

    # Inside a convex polygon, the closest supporting line gives the depth.
    # Work relative to one vertex to preserve small offsets far from the origin.
    edges = np.roll(hull, -1, axis=0) - hull
    normals = np.column_stack((-edges[:, 1], edges[:, 0]))
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    offsets = np.sum((hull - hull[0]) * normals, axis=1)
    result = np.empty(len(samples))
    for first in range(0, len(samples), 256):
        block = samples[first:first + 256] - hull[0]
        distances = block @ normals.T - offsets
        result[first:first + len(block)] = distances.min(axis=1)
    return np.maximum(0.0, result)
