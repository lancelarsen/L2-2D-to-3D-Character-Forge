"""Check one exported gait and outfit against planned clearance and motion samples."""

import argparse
import hashlib
import json
import math
from pathlib import Path
from zipfile import BadZipFile
from zlib import error as ZlibError

import numpy as np

from deformation import cloth


def unique_fields(items):
    fields = {}
    for key, value in items:
        if key in fields:
            raise ValueError(f"Duplicate field {key}")
        fields[key] = value
    return fields


def numbers(data, ndim):
    a = np.asarray(data)
    if a.ndim != ndim or not a.size or a.dtype.kind not in "fiu" or not np.isfinite(a).all():
        raise ValueError(f"Expected a finite, nonempty {ndim}D numeric array")
    return a.astype(float)


def sample_times(keys):
    """Pass the sorted union of relevant channel times, including both loop endpoints."""
    keys = numbers(keys, 1)
    if len(keys) < 2 or keys[0] != 0 or np.any(np.diff(keys) <= 0):
        raise ValueError("Key times must start at zero and increase to the loop duration")
    times = np.sort(np.r_[keys, keys[:-1] + np.diff(keys) / 2])
    if np.any(np.diff(times) <= 0):
        raise ValueError("Key times are too close to sample a midpoint")
    return times


def separating_gap(a, b, axis):
    """Lower bound in input units for two triangle sets. NaN means further testing is needed."""
    a, b, axis = numbers(a, 2), numbers(b, 2), numbers(axis, 1)
    length = np.linalg.norm(axis)
    if a.shape[1] != 3 or b.shape[1] != 3 or axis.size != 3 or not 0 < length < math.inf:
        raise ValueError("Supply XYZ vertices and a nonzero separating direction")
    x, y = a @ (axis / length), b @ (axis / length)
    gap = max(x.min() - y.max(), y.min() - x.max())
    return float(gap) if gap > 0 else math.nan


def check_times(times, keys):
    times = numbers(times, 1)
    wanted = sample_times(keys)
    # Accept denser captures. A single sample cannot serve as both key and midpoint.
    tol = min(1e-7 * wanted[-1], np.diff(wanted).min() / 4)
    idx = np.searchsorted(times, wanted - tol)
    if (np.any(np.diff(times) <= 0) or abs(times[0]) > tol or
            abs(times[-1] - wanted[-1]) > tol or idx[-1] >= len(times) or
            np.any(np.abs(times[idx] - wanted) > tol)):
        raise ValueError("Include every key, midpoint and loop endpoint in time order")
    return times


def limit(value, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (positive and not value):
        raise ValueError("Choose finite nonnegative tolerances and positive motion floors")
    return value


def audit(asset, plan, samples):
    """Audit time-aligned samples for the declared pairs and moving layers only."""
    names = list(samples.keys())
    if len(names) != len(set(names)):
        raise ValueError("Duplicate sample arrays")
    keys = plan["keys_s"]
    gaps, layers = plan["clearance_mm"], plan["layers"]
    if set(plan) != {"clip", "setup", "keys_s", "clearance_mm", "layers"}:
        raise ValueError("Check plan fields")
    if not isinstance(gaps, dict) or not gaps or not isinstance(layers, dict):
        raise ValueError("List the required pairs and any moving layers")
    if any(not str(k).strip() for k in [*gaps, *layers]):
        raise ValueError("Use named pairs and layers")
    if asset.stat().st_size == 0:
        raise ValueError("Empty asset")
    digest = hashlib.sha256()
    with asset.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    sha = digest.hexdigest()
    tags = {"asset_sha256": sha, "clip": plan["clip"], "setup": plan["setup"]}
    for tag, value in tags.items():
        captured = np.asarray(samples[tag])
        if (not isinstance(value, str) or not value.strip() or
                captured.ndim != 0 or captured.item() != value):
            raise ValueError(f"Mismatched {tag}")
    times = check_times(samples["seconds"], keys)
    expected = set(tags) | {"seconds"}
    failed, measurements = [], {}

    def read(key, ndim):
        expected.add(key)
        a = numbers(samples[key], ndim)
        if len(a) != len(times) or (ndim >= 3 and a.shape[-1] != 3):
            raise ValueError(f"Check sample count or XYZ coordinates for {key}")
        return a

    def record(key, value, i, threshold, minimum=False):
        value, i = float(value), int(i)
        if not math.isfinite(value):
            raise ValueError(f"Invalid metric for {key}")
        passed = value >= threshold if minimum else value <= threshold
        measurements[key] = dict(value_mm=value, threshold_mm=threshold, frame=i,
                                 time_s=float(times[i]), phase=float(times[i] / times[-1]))
        if not passed:
            failed.append(key)

    for name, minimum in gaps.items():
        key = "gap_" + name
        values = read(key, 1)
        record(key, values.min(), values.argmin(), limit(minimum), minimum=True)

    for name, spec in layers.items():
        fields = {"pin_mm", "travel_mm", "seam_mm"}
        if not isinstance(spec, dict) or set(spec) not in (fields, fields | {"bend_deg", "hem_deg"}):
            raise ValueError(f"Check the motion thresholds for {name}")
        pins = read("pins_" + name, 3)
        tips = read("tips_" + name, 3)
        drift = np.linalg.norm(pins, axis=-1).max(1)
        travel = np.linalg.norm(tips - tips[0], axis=-1).max(1)
        record("pin_" + name, drift.max(), drift.argmax(), limit(spec["pin_mm"]))
        record("travel_" + name, travel.max(), travel.argmax(),
               limit(spec["travel_mm"], positive=True), minimum=True)
        loop_points = [pins, tips]
        if "bend_deg" in spec:
            key = "panel_" + name
            panel = read(key, 4)
            loop_points.append(panel.reshape(len(times), -1, 3))
            metrics = cloth(panel, limit(spec["bend_deg"], True), limit(spec["hem_deg"], True))
            measurements[key] = metrics
            if not metrics["passed"]:
                failed.append(key)
        last = len(times) - 1
        seam = max(np.linalg.norm(p[-1] - p[0], axis=-1).max() for p in loop_points)
        record("seam_" + name, seam, last, limit(spec["seam_mm"]))
    if set(samples.keys()) != expected:
        raise ValueError("Sample inventory differs from the plan")
    return {**tags, "frames": len(times), "duration_s": float(times[-1]), "keys": len(keys),
            "measurements": measurements, "failed": failed, "sampled_checks_passed": not failed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("asset", "plan", "samples"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
        with args.samples.open("rb") as stream, np.load(stream, allow_pickle=False) as data:
            result = audit(args.asset, plan, data)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, ValueError, TypeError, AttributeError, OSError, OverflowError,
            EOFError, BadZipFile, ZlibError, np.linalg.LinAlgError) as error:
        parser.error(str(error))
    return int(bool(result["failed"]))


if __name__ == "__main__":
    raise SystemExit(main())
