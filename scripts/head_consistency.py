"""Check fixed, opposite hair-free head drawings before fitting an orthographic model."""
import argparse
import json
from decimal import Decimal
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from reference_masks import LIMITS, evaluate


def foreground(path):
    with Image.open(path) as mask:
        if mask.mode not in ("1", "L"):
            raise ValueError("Use isolated, grayscale silhouette masks")
        data = np.asarray(mask.convert("L")) >= 128
    if not data.any() or data.all():
        raise ValueError(f"{path}: expected silhouette and background")
    return data


def aligned(front, rear, dx, dy, margin):
    """Translate the mirrored rear into the front frame. Keep every foreground pixel."""
    if front.shape != rear.shape:
        raise ValueError("Use equal canvas dimensions and scale")
    height, width = front.shape
    if abs(dx) >= width or abs(dy) >= height:
        raise ValueError("Registered frames must overlap")
    shape = (height + abs(dy) + 2 * margin, width + abs(dx) + 2 * margin)
    a, b = np.zeros(shape, bool), np.zeros(shape, bool)
    for out, src, x, y in ((a, front, -dx, -dy), (b, rear[:, ::-1], dx, dy)):
        i, j = max(0, y) + margin, max(0, x) + margin
        out[i:i + height, j:j + width] = src
    return a, b


def envelope(mask, radius):
    if radius == 0:
        return mask, mask
    edge = 2 * radius + 1
    image = Image.fromarray(mask.astype(np.uint8))
    return (np.asarray(image.filter(ImageFilter.MinFilter(edge)), bool),
            np.asarray(image.filter(ImageFilter.MaxFilter(edge)), bool))


def check(front, rear, dx=0, dy=0, uncertainty=0, *, min_iou=100 - LIMITS["face"][0]):
    if type(min_iou) not in (float, int) or not 0 < min_iou <= 100:
        raise ValueError("Provide the minimum outline IoU as a percentage above 0 and at most 100")
    if type(uncertainty) is not int or not 0 <= uncertainty <= 8:
        raise ValueError("Choose 0 to 8 whole pixels of outline uncertainty")
    if not all(type(x) is int for x in (dx, dy)):
        raise ValueError("Use integer reference offsets")
    a, b = aligned(foreground(front), foreground(rear), dx, dy, uncertainty)
    raw = evaluate("face", int((a & b).sum()), int((a | b).sum()), opposing=True)
    inside_a, outside_a = envelope(a, uncertainty)
    inside_b, outside_b = envelope(b, uncertainty)
    # With any outlines between these envelopes, at least these pixels disagree.
    # Upper bound their union, then apply the Jaccard distance triangle inequality.
    unavoidable = int(((inside_a & ~outside_b) | (inside_b & ~outside_a)).sum())
    largest_union = int((outside_a | outside_b).sum())
    # Compare counts before rounding. A bound exactly at the requested IoU
    # leaves the drawings eligible for review.
    target = 100 - Decimal(str(min_iou))
    return dict(rear_offset_px=[dx, dy], uncertainty_px=uncertainty,
                disagreement_percent=raw["error_percent"],
                exact_trace_lower_bound_percent=raw["worst_view_lower_bound_percent"],
                conservative_lower_bound_percent=50 * unavoidable / largest_union,
                target_percent=float(target), minimum_iou_percent=min_iou,
                exact_trace_worst_view_iou_ceiling_percent=100 - raw["worst_view_lower_bound_percent"],
                conservative_worst_view_iou_ceiling_percent=100 - 50 * unavoidable / largest_union,
                status="conflict" if 50 * unavoidable > target * largest_union else "review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("front", type=Path)
    parser.add_argument("rear", type=Path)
    parser.add_argument("--offset", type=int, nargs=2, default=(0, 0), metavar=("X", "Y"),
                        help="Shift the rear after reflection, positive right and down")
    parser.add_argument("--uncertainty", type=int, default=0, help="Trace tolerance in pixels")
    parser.add_argument("--min-iou", type=float, default=100 - LIMITS["face"][0],
                        help="Required outline overlap per view, in percent (default %(default)s)")
    args = parser.parse_args()
    try:
        result = check(args.front, args.rear, *args.offset, args.uncertainty,
                       min_iou=args.min_iou)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "conflict" else 0


if __name__ == "__main__":
    raise SystemExit(main())
