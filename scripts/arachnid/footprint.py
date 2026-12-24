"""Check opposite orthographic drawings and report sensitivity of small leg masks."""

import argparse
import json
import math

import numpy as np
from PIL import Image


def margin(intersection, union, target=98):
    """Signed pixel surplus at fixed union. Compare integers before rounding."""
    if not 0 <= intersection <= union or union <= 0 or not 0 < target <= 100:
        raise ValueError("Invalid counts or target")
    surplus = intersection - (target * union + 99) // 100
    return {
        "intersection": intersection,
        "union": union,
        "iou_pct": 100 * intersection / union,
        "target_pct": target,
        "surplus_pixels_at_fixed_union": surplus,
        "status": "repair" if surplus < 0 else "review",
    }


def plane(image, camera, mirror):
    """The camera origin is in pixel-edge coordinates of the original crop."""
    x, y, step = camera
    if step <= 0 or not all(map(math.isfinite, camera)):
        raise ValueError("Use a finite origin and positive millimeters per pixel")
    if image.mode not in ("1", "L"):
        raise ValueError("Expected a black and white mask")
    values = np.asarray(image.convert("L"))
    if np.any((values != 0) & (values != 255)):
        raise ValueError("Freeze a binary trace before checking the registered drawing")
    mask = values != 0
    if not mask.any() or mask.all():
        raise ValueError("Missing foreground or background")
    if mirror:
        mask = mask[:, ::-1]
        x = image.width - x
    return (
        mask,
        (np.arange(image.width + 1) - x) * step,
        (np.arange(image.height + 1) - y) * step,
        float(mask.sum()) * step**2,
    )


def intervals(a, b):
    """Split just the shared crop at every native cell edge, without resizing."""
    if any(not np.isfinite(v).all() or np.any(np.diff(v) <= 0) for v in (a, b)):
        raise ValueError("Invalid projected cell boundaries")
    edges = np.union1d(a, b)
    edges = edges[(edges >= max(a[0], b[0])) & (edges <= min(a[-1], b[-1]))]
    if edges.size < 2:
        raise ValueError("Crops have no common area")
    # An interval ending on a boundary belongs to the preceding source pixel.
    return (
        np.diff(edges),
        np.searchsorted(a, edges[1:]) - 1,
        np.searchsorted(b, edges[1:]) - 1,
    )


def compare(above, below, dorsal, ventral, target=98):
    """A necessary condition only. Passing it never approves a pose or an export."""
    if not 0 < target <= 100:
        raise ValueError("Invalid target")
    a, x, y, area_a = plane(above, dorsal, False)
    b, u, v, area_b = plane(below, ventral, True)
    dx, i, j = intervals(x, u)
    dy, k, l = intervals(y, v)
    mismatch = common = 0.0
    for start in range(0, len(dy), 128):
        rows = slice(start, start + 128)
        p, q = a[np.ix_(k[rows], i)], b[np.ix_(l[rows], j)]
        mismatch += float(dy[rows] @ ((p != q) @ dx))
        common += float(dy[rows] @ ((p & q) @ dx))
    if not (mismatch or common):
        raise ValueError("The shared crop contains only background")

    # For IoU >= t, XOR(ref, prediction) <= area(ref) * (1-t)/t.
    # On the common crop both predictions must be the same physical footprint.
    total = area_a + area_b
    allowance = total * (100 - target) / target
    conflict = mismatch > allowance + 1e-12 * total
    return {
        "status": "conflict" if conflict else "review",
        "target_pct": target,
        "above_mm2": area_a,
        "below_mm2": area_b,
        "common_extent_mm": [float(dx.sum()), float(dy.sum())],
        "common_xor_mm2": mismatch,
        "intersection_mm2": common,
        "allowed_xor_mm2": allowance,
        "weaker_view_upper_bound_pct": 100 * total / (total + mismatch),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    pair = commands.add_parser(
        "pair", help="Mirror a ventral drawing onto a dorsal one"
    )
    pair.add_argument("above")
    pair.add_argument("below")
    for name in ("dorsal", "ventral"):
        pair.add_argument(
            "--" + name,
            nargs=3,
            type=float,
            required=True,
            metavar=("X", "Y", "MM_PER_PX"),
        )
    counts = commands.add_parser(
        "margin", help="Use raw pixel counts for one leg region"
    )
    counts.add_argument("intersection", type=int)
    counts.add_argument("union", type=int)
    for command in (pair, counts):
        command.add_argument(
            "--target", type=int, default=98, help="Minimum IoU in percent"
        )
    args = parser.parse_args()
    try:
        if args.command == "pair":
            with Image.open(args.above) as a, Image.open(args.below) as b:
                result = compare(a, b, args.dorsal, args.ventral, args.target)
        else:
            result = margin(args.intersection, args.union, args.target)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(result["status"] != "review")


if __name__ == "__main__":
    raise SystemExit(main())
