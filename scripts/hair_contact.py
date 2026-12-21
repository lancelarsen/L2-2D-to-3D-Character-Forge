"""Audit signed clearance grids for one hanging layer at rest and after release."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np


def longest_run(mask):
    edges = np.diff(np.r_[False, mask, False].astype(int))
    return int(np.max(np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1), initial=0))


def measure(grid, origin, step, bands, gap, coverage, area, moving=False):
    """Use nearest separation at matched lateral positions, counting missing rows."""
    if grid.ndim != 2 or not grid.size or grid.dtype.kind != "f" or np.isinf(grid).any():
        raise ValueError("Expected a floating-point grid in mm, with NaN only outside overlap")
    if not np.isfinite(grid).any():
        raise ValueError("No comparable surfaces")
    depth = np.where(np.isnan(grid), np.inf, grid)
    nearest = depth.min(axis=1)
    row = int(np.argmin(nearest))
    failures = []
    if nearest[row] < 0:
        failures.append("penetration")
    near = (depth >= 0) & (depth <= gap)
    contact = (nearest >= 0) & (nearest <= gap)
    heights = origin + np.arange(len(nearest)) * step
    results = []
    for index, (lo, hi) in enumerate(bands):
        take = (heights >= lo) & (heights <= hi)
        if take.sum() < 2:
            raise ValueError(f"Band {index + 1} has fewer than two rows")
        values = nearest[take]
        supported = 100 * int(contact[take].sum()) / len(values)
        patch = float(near[take].sum()) * step**2
        # An uncovered row contributes no support, even when adjacent rows touch.
        median = float(np.median(values))
        if not moving and (median > gap or supported < coverage or patch < area):
            failures.append(f"band {index + 1} lacks support")
        results.append(
            {
                "heights_mm": [lo, hi],
                "rows": len(values),
                "missing_rows": int(np.isinf(values).sum()),
                "median_mm": median if math.isfinite(median) else None,
                "nearby_percent": supported,
                "contact_patch_mm2": patch,
            }
        )
    span = (heights >= bands[0][0]) & (heights <= bands[-1][1])
    return {
        "minimum_mm": float(nearest[row]),
        "minimum_height_mm": float(heights[row]),
        "penetration_samples": int((depth < 0).sum()),
        "bands": results,
        "longest_unsupported_run_mm": step * longest_run(~contact[span]),
        "failures": failures,
    }


def audit(model, plan, samples):
    config = json.loads(plan.read_text(encoding="utf-8-sig"))
    origin, step = config["origin_mm"], config["step_mm"]
    gap, coverage, area = (
        config[k] for k in ("max_gap_mm", "min_coverage_percent", "min_patch_mm2")
    )
    bands = config["bands_mm"]
    states = config["states"]
    if not isinstance(bands, list) or not bands:
        raise ValueError("List the support bands in ascending order")
    for value in [origin, step, gap, coverage, area, *(v for pair in bands for v in pair)]:
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("Expected finite dimensions and thresholds")
    if not (step > 0 and gap > 0 and 0 < coverage <= 100 and area > 0):
        raise ValueError("Invalid scale or contact thresholds")
    scope = config.get("scope", "motion")
    if scope not in ("static", "motion"):
        raise ValueError("Choose static or motion coverage")
    if scope == "static":
        if states != {"rest": "rest"}:
            raise ValueError("A static plan measures rest only")
    elif (
        not isinstance(states, dict)
        or states.get("rest") != "rest"
        or "moving" not in states.values()
        or "released" not in states.values()
    ):
        raise ValueError("Include rest, moving and naturally released samples")
    if any(role not in ("released", "moving") for name, role in states.items() if name != "rest"):
        raise ValueError("Label additional samples moving or released")
    if model.stat().st_size == 0:
        raise ValueError("Empty model")
    sha = hashlib.sha256(model.read_bytes()).hexdigest()
    results = {}
    with np.load(samples, allow_pickle=False) as data:
        if data["asset_sha256"].item() != sha:
            raise ValueError("Samples belong to a different export")
        if set(data.files) != set(states) | {"asset_sha256"}:
            raise ValueError("Sample states differ from the plan")
        shape = data["rest"].shape
        end = origin + (shape[0] - 1) * step if len(shape) == 2 else origin
        previous = -math.inf
        for lo, hi in bands:
            if not origin <= lo < hi <= end or lo <= previous:
                raise ValueError("Bands must be disjoint, ordered and inside the grid")
            previous = hi
        for name, role in states.items():
            grid = data[name]
            if grid.shape != shape:
                raise ValueError(f"{name} grid differs from rest")
            results[name] = measure(
                grid, origin, step, bands, gap, coverage, area, role == "moving"
            )
    failed = [key for key, item in results.items() if item["failures"]]
    review = "review intervals and visible locks"
    if scope == "motion":
        review += " and verify motion and recovery"
    return {
        "scope": scope,
        "asset_sha256": sha,
        "plan": config,
        "results": results,
        "failed_states": failed,
        "action": "repair" if failed else review,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("model", "plan", "samples"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.model, args.plan, args.samples)
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    return int(bool(result["failed_states"]))


if __name__ == "__main__":
    raise SystemExit(main())
