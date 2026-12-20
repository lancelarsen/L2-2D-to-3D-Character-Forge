"""Measure visible hinge landmarks on an evaluated skin in a moving joint frame."""

import argparse
import json
from pathlib import Path

import numpy as np

AXES = ("axial", "lateral", "depth")


def numbers(value, field, *shapes):
    raw = np.asarray(value, dtype=object)
    if raw.shape not in shapes or any(type(x) not in (int, float) for x in raw.flat):
        raise ValueError(f"{field}: expected numeric dimensions {shapes}")
    result = raw.astype(float)
    if not np.isfinite(result).all():
        raise ValueError(f"{field}: expected finite values")
    return result


def unit(vectors, field, frames):
    length = np.linalg.norm(vectors, axis=1)
    bad = np.flatnonzero(length < 1e-8)
    if bad.size:
        raise ValueError(f"{field}: undefined axis at {frames[bad[0]]}")
    return vectors / length[:, None]


def dot(a, b):
    return np.sum(a * b, axis=1)


def measure(name, joint, frames):
    if not isinstance(joint, dict) or not joint:
        raise ValueError(f"{name}: supply a nonempty joint object")
    rows = (len(frames), 3)

    def read(key, *shapes):
        return numbers(joint.get(key), f"{name}.{key}", *shapes)

    target = read("target", (3,), rows)
    tolerance = read("tolerance", (3,))
    bend = float(read("min_bend_degrees", ()))
    slide = float(read("min_slide", ()))
    if np.any(tolerance < 0) or slide < 0 or not 0 < bend < 180:
        raise ValueError(f"{name}: use nonnegative limits and a bend range between 0 and 180")

    pivot = read("pivot", rows)
    offset = read("surface", rows) - pivot
    upper = unit(read("proximal", rows) - pivot, name + ".proximal", frames)
    lower = unit(pivot - read("distal", rows), name + ".distal", frames)
    # Both axes point toward the proximal joint. A pole or authored side axis
    # keeps the frame well defined even when the two segments are straight.
    axis = unit(upper + lower, name + ".bisector", frames)
    side = unit(read("lateral", rows), name + ".lateral", frames)
    side = unit(side - dot(side, axis)[:, None] * axis, name + ".lateral", frames)
    axes = [axis, side, np.cross(side, axis)]
    actual = np.column_stack([dot(offset, vector) for vector in axes])
    errors = np.abs(actual - target)
    angles = np.degrees(np.arccos(np.clip(dot(upper, lower), -1, 1)))
    span = float(np.ptp(angles))
    # Constant projection on either rigid segment indicates a stuck landmark.
    travel = {
        key: float(np.ptp(dot(offset, vector)))
        for key, vector in (("proximal", upper), ("distal", lower))
    }
    failures = []
    worst = {}
    for i, label in enumerate(AXES):
        row = int(errors[:, i].argmax())
        worst[label] = {
            "frame": frames[row],
            "offset": float(actual[row, i]),
            "error": float(errors[row, i]),
            "tolerance": float(tolerance[i]),
        }
        if errors[row, i] > tolerance[i]:
            failures.append(label)
    if span < bend:
        failures.append("insufficient bend range")
    for segment, distance in travel.items():
        if distance < slide:
            failures.append(f"insufficient movement relative to {segment}")
    return {
        "bind_offset": actual[0].tolist(),
        "worst": worst,
        "travel": travel,
        "bend_range_degrees": span,
        "failures": failures,
        "passed": not failures,
    }


def labels(values, field):
    if (
        not isinstance(values, list)
        or not values
        or not all(isinstance(x, str) and x.strip() for x in values)
        or len(set(values)) != len(values)
    ):
        raise ValueError(f"{field}: supply distinct nonempty names")
    return values


def check(data, files=None):
    if not isinstance(data, dict) or data.get("units") not in ("m", "cm", "mm"):
        raise ValueError("Declare units as m, cm or mm")
    if files is not None and (not files or data.get("files") != files):
        raise ValueError("Landmark source hashes differ from the captured files")
    required = labels(data.get("required"), "required")
    frames = labels(data.get("frames"), "frames")
    if frames[0] != "Bind" or len(frames) < 2:
        raise ValueError("Start with Bind and include motion frames")
    joints = data.get("joints")
    if not isinstance(joints, dict) or set(required) != joints.keys():
        raise ValueError("Supply exactly the joints in the required inventory")
    with np.errstate(over="raise", invalid="raise"):
        results = {key: measure(key, joints[key], frames) for key in required}
    return {
        "units": data["units"],
        "frames": len(frames),
        "joints": results,
        "passed": all(item["passed"] for item in results.values()),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    args = parser.parse_args()
    try:
        report = check(json.loads(args.samples.read_text(encoding="utf-8-sig")))
    except (ValueError, OSError, OverflowError, FloatingPointError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, allow_nan=False))
    raise SystemExit(0 if report["passed"] else 1)
