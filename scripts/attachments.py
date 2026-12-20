"""Test a registered attachment contour and its direction in source pixels.

Each array holds one first-hit depth per source row (or column), measured
from the same crop boundary. A missing hit is NaN. Never align a part locally.
"""

import math

import numpy as np


def measure(reference, candidate, depth, limits):
    """Compare complete profiles, including both ends of every chord."""
    a, b = (np.asarray(trace, dtype=float) for trace in (reference, candidate))
    if a.ndim != 1 or a.shape != b.shape or not a.size:
        raise ValueError("Use two equally sized, nonempty profile traces")
    if type(depth) is not int or depth < 2:
        raise ValueError("Use the full scan depth in source pixels")
    keys = {"mean_px", "p95_px", "peak_px", "span_px", "angle_deg"}
    if not isinstance(limits, dict) or set(limits) != keys:
        raise ValueError(f"Set the five transition limits: {sorted(keys)}")
    if not all(
        type(v) in (int, float) and math.isfinite(v) and v > 0 for v in limits.values()
    ):
        raise ValueError("Use finite positive transition limits")
    span = limits["span_px"]
    if (
        type(span) is not int
        or span < 2
        or len(a) <= 2 * span
        or limits["angle_deg"] > 180
    ):
        raise ValueError(
            "Use a span of at least two pixels, two full spans and a valid angle"
        )

    # Reject even shared misses. A clipped contour can look perfectly straight.
    finite = np.isfinite(a) & np.isfinite(b)
    covered = finite & (a > 0) & (b > 0) & (a < depth) & (b < depth)
    result = {"samples": len(a), "paired": int(covered.sum()), "passed": False}
    if not covered.all():
        result.update(
            missing=int((~finite).sum()),
            clipped=int((finite & ~covered).sum()),
            first_invalid=int(np.flatnonzero(~covered)[0]),
        )
        return result

    def direction(trace):
        return np.degrees(np.arctan2(trace[span:] - trace[:-span], span))

    gaps = np.abs(a - b)
    angles = np.abs(direction(a) - direction(b))
    errors = {
        "mean_px": float(gaps.mean()),
        "p95_px": float(np.percentile(gaps, 95)),
        "peak_px": float(gaps.max()),
        "angle_deg": float(angles.max()),
    }
    failed = [key for key, error in errors.items() if error >= limits[key]]
    result.update(
        errors,
        worst_index=int(gaps.argmax()),
        angle_start=int(angles.argmax()),
        failed=failed,
        passed=not failed,
    )
    return result
