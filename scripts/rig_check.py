"""Check XYZ point drift from frame zero in rigid parent-local space."""
import argparse
import json
from pathlib import Path

import numpy as np


def measure(data, tolerance):
    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a nonempty object of named channels")
    if (not isinstance(tolerance, (int, float, np.integer, np.floating))
            or isinstance(tolerance, bool) or not np.isfinite(tolerance) or tolerance < 0):
        raise ValueError("Expected a finite nonnegative tolerance")

    channels = {}
    frames = None
    for name, samples in data.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Expected a nonempty channel name")
        xyz = np.asarray(samples, dtype=object)
        if (xyz.ndim != 2 or xyz.shape[1] != 3 or len(xyz) < 2
                or any(isinstance(v, bool) or not isinstance(v, (int, float, np.integer, np.floating))
                       for v in xyz.flat)):
            raise ValueError(f"{name}: expected at least two rows of numeric XYZ coordinates")
        if frames is not None and len(xyz) != frames:
            raise ValueError(f"{name}: all channels must have the same frame count")
        frames = len(xyz)
        xyz = xyz.astype(float)
        with np.errstate(over="ignore", invalid="ignore"):
            drift = np.hypot.reduce(xyz - xyz[0], axis=1)
        if not np.isfinite(drift).all():
            raise ValueError(f"{name}: coordinates and drift must be finite")
        frame = int(drift.argmax())
        peak = float(drift[frame])
        channels[name] = dict(max_drift=peak, worst_frame=frame, passed=bool(peak <= tolerance))
    return dict(channels=channels, passed=all(c["passed"] for c in channels.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    parser.add_argument("--tolerance", type=float, required=True)
    args = parser.parse_args()
    try:
        result = measure(json.loads(args.samples.read_text(encoding="utf-8")), args.tolerance)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
