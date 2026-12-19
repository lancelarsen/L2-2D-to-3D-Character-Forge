"""Check parent-local point drift or rigid segment vectors against bind lengths."""
import argparse
import json
from pathlib import Path

import numpy as np


def measure(data, tolerance, lengths=None):
    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a nonempty object of named channels")
    if (not isinstance(tolerance, (int, float, np.integer, np.floating))
            or isinstance(tolerance, bool) or not np.isfinite(tolerance) or tolerance < 0):
        raise ValueError("Expected a finite nonnegative tolerance")

    if lengths is not None:
        if not isinstance(lengths, dict) or lengths.keys() != data.keys():
            raise ValueError("Supply exactly one bind length for each sampled segment")
        for name, length in lengths.items():
            if (isinstance(length, bool) or not isinstance(length, (int, float))
                    or not np.isfinite(length) or length <= 0):
                raise ValueError(f"{name}: expected a positive finite bind length")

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
            if lengths is None:
                drift = np.hypot.reduce(xyz - xyz[0], axis=1)
            else:
                # Rotation changes direction. Only the distance must stay fixed.
                distances = np.hypot.reduce(xyz, axis=1)
                drift = np.abs(distances - lengths[name])
        if not np.isfinite(drift).all():
            raise ValueError(f"{name}: coordinates and drift must be finite")
        frame = int(drift.argmax())
        peak = float(drift[frame])
        channels[name] = dict(max_drift=peak, worst_frame=frame, passed=bool(peak <= tolerance))
        if lengths is not None:
            channels[name].update(bind_length=lengths[name], measured_length=float(distances[frame]))
    return dict(channels=channels, passed=all(c["passed"] for c in channels.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    parser.add_argument("--tolerance", type=float, required=True)
    parser.add_argument("--lengths", type=Path,
                        help="Bind lengths JSON. Samples must be joint-to-joint XYZ vectors.")
    args = parser.parse_args()
    try:
        lengths = None
        if args.lengths:
            lengths = json.loads(args.lengths.read_text(encoding="utf-8"))
            if not isinstance(lengths, dict):
                raise ValueError("Expected a JSON object of bind lengths")
        result = measure(json.loads(args.samples.read_text(encoding="utf-8")), args.tolerance, lengths)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
