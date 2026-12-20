"""Measure a detail's visibility with and without a neighboring object.

Supply orthographic depth samples from a study adapter. Higher values face the
camera. Use negative infinity for an empty pixel. This measures occlusion.
Use separate triangle tests to establish interpenetration.
"""

import argparse
import json
import math
from pathlib import Path

import numpy as np


def measure(detail, carrier, neighbor, *, tolerance, min_visible, max_hidden):
    """Compare a trim or entire part to its own surface, then add one neighbor."""
    detail, carrier, neighbor = (
        np.asarray(v, dtype=float) for v in (detail, carrier, neighbor)
    )
    if (
        detail.ndim != 2
        or not detail.size
        or any(a.shape != detail.shape for a in (carrier, neighbor))
    ):
        raise ValueError("Use one nonempty registered grid for all three depth maps")
    for layer in (detail, carrier, neighbor):
        if np.any(np.isnan(layer) | np.isposinf(layer)):
            raise ValueError("Use finite depths or negative infinity for a miss")
    if (
        not math.isfinite(tolerance)
        or tolerance < 0
        or type(min_visible) is not int
        or min_visible < 1
        or not 0 <= max_hidden <= 1
    ):
        raise ValueError(
            "Check the depth tolerance, minimum sample count and hidden fraction"
        )
    target = np.isfinite(detail)
    isolated = target & (detail >= carrier)
    front = isolated & (neighbor > detail + tolerance)
    count = int(isolated.sum())
    lost = int(front.sum())
    fraction = lost / count if count else None
    worst = None
    if lost:
        offsets = neighbor[front] - detail[front]
        peak = int(offsets.argmax())
        row, column = np.argwhere(front)[peak]
        worst = {
            "row": int(row),
            "column": int(column),
            "depth_lead": float(offsets[peak]),
        }
    return {
        "samples": int(target.sum()),
        "buried_in_carrier": int(target.sum()) - count,
        "isolated": count,
        "hidden": lost,
        "visible": count - lost,
        "hidden_fraction": fraction,
        "worst": worst,
        "passed": bool(count - lost >= min_visible and fraction <= max_hidden),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "layers", type=Path, help="NPZ with detail, carrier and neighbor arrays"
    )
    cli.add_argument("--tolerance", required=True, type=float)
    cli.add_argument("--min-visible", required=True, type=int)
    cli.add_argument("--max-hidden", required=True, type=float)
    args = cli.parse_args()
    with np.load(args.layers, allow_pickle=False) as maps:
        result = measure(
            maps["detail"],
            maps["carrier"],
            maps["neighbor"],
            tolerance=args.tolerance,
            min_visible=args.min_visible,
            max_hidden=args.max_hidden,
        )
    print(json.dumps(result, allow_nan=False))
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
