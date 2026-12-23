"""Audit sampled landmarks, signed surface distances and a low carry on an exported prop.

Use evaluated geometry in millimetres. See references/held-props.md for the arrays.
This helper measures the samples supplied by the project, not unsampled collisions.
"""

import numpy as np
from stride_checks import numbers, sample_times


def measure(
    *,
    keys_s,
    times_s,
    wrist_world,
    bind_mm,
    points_mm,
    pad_gaps_mm,
    clearances_mm,
    floor_mm,
    low_mask,
    low_band_mm,
    pad_limit_mm,
    rigid_limit_mm,
    clearance_mm,
    flight_mask=None,
    minimum_lift_mm=None,
):
    """One clip and loadout. Include independent hand contact and collision evidence."""
    times = numbers(times_s, 1)
    keys = numbers(keys_s, 1)
    required = sample_times(keys)
    if np.any(np.diff(times) <= 0) or times[0] != keys[0] or times[-1] != keys[-1]:
        raise ValueError("Sample times must increase over the complete clip")
    slots = np.searchsorted(times, required)
    nearest = np.minimum(abs(times[slots] - required), abs(times[np.maximum(slots - 1, 0)] - required))
    if np.any(nearest > min(1e-7, np.diff(required).min() / 4)):
        raise ValueError("Missing animation key or midpoint")

    def series(values):
        a = numbers(values, 1)
        if len(a) != len(times):
            raise ValueError("Provide evidence for every sample")
        return a

    def selected(values):
        a = np.asarray(values)
        if a.dtype.kind != "b" or a.shape != times.shape or not a.any():
            raise ValueError("Expected a nonempty Boolean phase mask")
        return a

    def extreme(a, mask=None, *, minimum=False):
        idx = np.arange(len(a)) if mask is None else np.flatnonzero(mask)
        i = int(idx[(np.argmin if minimum else np.argmax)(a[idx])])
        return {"mm": float(a[i]), "sample": i, "seconds": float(times[i])}

    def bounds(table, lower, upper=None):
        if not isinstance(table, dict) or not table:
            raise ValueError("Supply named contact and clearance traces")
        out = {}
        for name, values in table.items():
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Expected a named surface")
            a = series(values)
            out[name] = {
                "min": extreme(a, minimum=True),
                "max": extreme(a),
                "passed": bool(a.min() >= lower and (upper is None or a.max() <= upper)),
            }
        return out

    lo, hi = numbers(low_band_mm, 1)
    limits = numbers([pad_limit_mm, rigid_limit_mm, clearance_mm], 1)
    if lo <= 0 or hi < lo or np.any(limits <= 0):
        raise ValueError("Use a positive low carry band and positive limits in mm")
    floor = series(floor_mm)
    low = selected(low_mask)
    if (flight_mask is None) != (minimum_lift_mm is None):
        raise ValueError("Supply flight samples and required rise together")
    at_floor = extreme(floor, minimum=True)
    high = extreme(floor, low)
    tip = {
        "min": at_floor,
        "low_carry_max": high,
        "peak": extreme(floor),
        "passed": bool(at_floor["mm"] > 0 and floor[low].min() >= lo and high["mm"] <= hi),
    }
    if flight_mask is not None:
        air = selected(flight_mask)
        (lift,) = numbers([minimum_lift_mm], 1)
        if (
            lift <= 0
            or np.any(air & low)
            or not low[: air.argmax()].any()
            or not low[np.flatnonzero(air)[-1] + 1 :].any()
        ):
            raise ValueError("Identify low carry before and after flight, with a positive required rise")
        tip["flight_peak"] = extreme(floor, air)
        tip["rise_mm"] = tip["flight_peak"]["mm"] - high["mm"]
        tip["passed"] &= bool(tip["rise_mm"] >= lift)

    mount, bind, world = numbers(wrist_world, 3), numbers(bind_mm, 2), numbers(points_mm, 3)
    if (
        mount.shape != (len(times), 4, 4)
        or bind.shape[1] != 3
        or world.shape != (len(times), len(bind), 3)
        or np.linalg.matrix_rank(bind - bind[0]) < 3
    ):
        raise ValueError("Provide wrist transforms and at least four noncoplanar prop landmarks")
    rot = mount[:, :3, :3]
    if (
        not np.allclose(mount[:, 3], [0, 0, 0, 1], atol=1e-7, rtol=0)
        or not np.allclose(rot.transpose(0, 2, 1) @ rot, np.eye(3), atol=1e-5, rtol=0)
        or np.any(np.linalg.det(rot) <= 0)
    ):
        raise ValueError("A scaled, reflected or sheared wrist cannot certify a rigid mount")
    # Keep the original scale. Fitting a fresh transform per frame would hide slip.
    local = (world - mount[:, None, :3, 3]) @ rot
    error = np.linalg.norm(local - bind, axis=-1)
    peak = extreme(error.max(axis=1))
    peak["landmark"] = int(error[peak["sample"]].argmax())
    # Separate a sliding but rigid object from an assembly that changes shape.
    span_error = np.zeros(len(times))
    for i in range(len(bind) - 1):
        rest = np.linalg.norm(bind[i + 1 :] - bind[i], axis=1)
        spans = np.linalg.norm(world[:, i + 1 :] - world[:, i : i + 1], axis=2)
        span_error = np.maximum(span_error, np.max(abs(spans - rest), axis=1))
    if not np.isfinite(error).all() or not np.isfinite(span_error).all():
        raise ValueError("Nonfinite derived distances")
    spans = extreme(span_error)
    pads = bounds(pad_gaps_mm, 0, pad_limit_mm)
    clear = bounds(clearances_mm, clearance_mm)
    passed = (
        tip["passed"]
        and max(peak["mm"], spans["mm"]) <= rigid_limit_mm
        and all(d["passed"] for d in [*pads.values(), *clear.values()])
    )
    return {
        "samples": len(times),
        "mount_error": peak,
        "span_error": spans,
        "tip": tip,
        "pads": pads,
        "clearances": clear,
        "passed": bool(passed),
    }
