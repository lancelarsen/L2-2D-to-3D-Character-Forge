"""Compare paired bind lengths or verify socket drift and rigid motion."""
import argparse
import json
from pathlib import Path

import numpy as np


def validate_tolerance(tolerance):
    if (not isinstance(tolerance, (int, float, np.integer, np.floating))
            or isinstance(tolerance, bool) or not np.isfinite(tolerance) or tolerance < 0):
        raise ValueError("Expected a finite nonnegative tolerance")


def validate_lengths(lengths):
    if not isinstance(lengths, dict) or not lengths:
        raise ValueError("Supply a nonempty map of segment lengths")
    for name, length in lengths.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Expected a nonempty segment name")
        if (isinstance(length, bool) or not isinstance(length, (int, float))
                or not np.isfinite(length) or length <= 0):
            raise ValueError(f"{name}: expected a positive finite bind length")


def check_pairs(lengths, pairs, tolerance):
    """Compare corresponding rigid segments separately, before posing."""
    validate_tolerance(tolerance)
    validate_lengths(lengths)
    if not isinstance(pairs, dict) or not pairs:
        raise ValueError("Expected a nonempty map of named left/right segment pairs")
    used = set()
    results = {}
    for label, pair in pairs.items():
        if (not isinstance(label, str) or not label.strip() or not isinstance(pair, list)
                or len(pair) != 2 or not all(isinstance(n, str) and n in lengths for n in pair)):
            raise ValueError(f"{label}: supply [left, right] with two known segment names")
        left, right = pair
        if left == right or used.intersection(pair):
            raise ValueError(f"{label}: each paired segment must be distinct and used once")
        used.update(pair)
        a, b = lengths[left], lengths[right]
        difference = abs(a - b)
        results[label] = {
            "left": left, "right": right, "left_length": a, "right_length": b,
            "difference": difference, "shortfall_percent": difference / max(a, b) * 100,
            "passed": bool(difference <= tolerance),
        }
    return {
        "pairs": results, "unchecked": sorted(set(lengths) - used),
        "passed": all(p["passed"] for p in results.values()),
    }


def measure(data, tolerance, lengths=None):
    if not isinstance(data, dict) or not data:
        raise ValueError("Expected a nonempty object of named channels")
    validate_tolerance(tolerance)
    if lengths is not None:
        validate_lengths(lengths)
        if lengths.keys() != data.keys():
            raise ValueError("Supply exactly one bind length for each sampled segment")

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
        channels[name] = {"max_drift": peak, "worst_frame": frame, "passed": bool(peak <= tolerance)}
        if lengths is not None:
            channels[name].update(bind_length=lengths[name], measured_length=float(distances[frame]))
    return {"channels": channels, "passed": all(c["passed"] for c in channels.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path, help="XYZ samples, or bind lengths with --pairs")
    parser.add_argument("--tolerance", type=float, required=True)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--pairs", type=Path, help="Compare bind lengths using a JSON map of [left, right] names")
    modes.add_argument("--lengths", type=Path,
                        help="Bind lengths JSON. Samples must be joint-to-joint XYZ vectors.")
    args = parser.parse_args()
    try:
        lengths = None
        if args.lengths:
            lengths = json.loads(args.lengths.read_text(encoding="utf-8-sig"))
            if not isinstance(lengths, dict):
                raise ValueError("Expected a JSON object of bind lengths")
        data = json.loads(args.samples.read_text(encoding="utf-8-sig"))
        if args.pairs:
            pairs = json.loads(args.pairs.read_text(encoding="utf-8-sig"))
            result = check_pairs(data, pairs, args.tolerance)
        else:
            result = measure(data, args.tolerance, lengths)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
