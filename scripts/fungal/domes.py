"""Measure depressions between opposing shoulders of an intended dome."""

import numpy as np


def inspect_dome(center, sections, axis, *, allowance):
    """Inspect sampled surface paths in model units.

    Each section has two ordered paths from near the center to opposite
    edges. Samples need not be equally spaced or have the same radii.
    Supply the local outward axis and exclude attached scales. An isolated
    rising side may indicate a tilt. A bilateral rise indicates a low center
    relative to both shoulders. Neither measurement tests mesh validity.
    """
    pole = np.asarray(center, dtype=float)
    rays = np.asarray(sections, dtype=float)
    normal = np.asarray(axis, dtype=float)
    if pole.shape != (3,) or normal.shape != (3,):
        raise ValueError("Expected a 3D center and axis")
    if (rays.ndim != 4 or rays.shape[1] != 2 or rays.shape[3] != 3
            or not rays.shape[0] or rays.shape[2] < 2):
        raise ValueError("Expected pairs of 3D paths with at least two samples per side")
    if not all(np.isfinite(a).all() for a in (pole, normal, rays)):
        raise ValueError("Expected finite geometry")
    if not np.isscalar(allowance) or not np.isfinite(allowance) or allowance < 0.:
        raise ValueError("Expected a nonnegative finite allowance")
    length = np.linalg.norm(normal)
    if not np.isfinite(length) or not length:
        raise ValueError("The local axis must have a finite nonzero length")
    up = normal / length
    offset = rays - pole
    height = offset @ up
    radial = offset[:, :, -1] - height[:, :, -1, None] * up
    if (np.sum(radial[:, 0] * radial[:, 1], axis=1) >= 0.).any():
        raise ValueError("Section ends must extend to opposite sides of the axis")
    levels = np.concatenate((np.zeros((*height.shape[:2], 1)), height), axis=2)
    bilateral = levels.max(axis=2).min(axis=1)
    rise = (levels - np.minimum.accumulate(levels, axis=2)).max(axis=2)
    return {
        "sections": len(rays),
        "allowance": float(allowance),
        "deepest": float(bilateral.max()),
        "deepest_section": int(bilateral.argmax()),
        "recessed_sections": np.flatnonzero(bilateral > allowance).tolist(),
        "largest_outward_rise": float(rise.max()),
        "rising_paths": np.argwhere(rise > allowance).tolist(),
    }
