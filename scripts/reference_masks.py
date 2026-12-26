"""Check aligned, isolated orthographic masks before modeling or after export."""
import argparse
import json
from PIL import Image, ImageOps

# Percent error target and exclusive ceiling.
LIMITS = {"object": (2, 5), "creature": (2, 5), "body": (2, 5), "leg": (2, 5), "face": (2, 3),
          **{name: (3, 5) for name in ("hair", "beard", "hand", "foot", "finger", "toe", "tail")}}


TAIL_ANGLES = ("front", "rear", "right", "left", "above", "below", "three_quarter")
TAIL_PAIRS = (("front", "rear"), ("right", "left"), ("above", "below"))


def evaluate(kind, intersection, union, opposing=False):
    if not 0 <= intersection <= union or not union:
        raise ValueError("Invalid silhouette counts")
    target, ceiling = LIMITS[kind]
    divisor = 2 if opposing else 1
    # Jaccard distance obeys the triangle inequality. A compatible pair
    # still needs landmark review and two independent export comparisons.
    delta = 100 * (union - intersection)
    result = dict(kind=kind, intersection=intersection, union=union,
                error_percent=delta / union, target_percent=target,
                exclusive_limit_percent=ceiling,
                worst_view_lower_bound_percent=delta / (union * divisor),
                status=("conflict" if opposing else "repair")
                if delta >= ceiling * union * divisor else
                ("review" if opposing else "within_limit"))
    # Reference-pair reports cannot measure an exported model. Keep existing
    # registration receipts stable, including exact counts at each boundary.
    if not opposing and kind in ("object", "creature", "body", "leg"):
        result.update(iou_percent=100 * intersection / union,
                      target_iou_percent=98, stretch_iou_percent=99,
                      target_met=delta <= target * union, stretch_met=delta <= union)
    return result


def compare(kind, first, second, opposing=False):
    def mask(im):
        if im.mode not in ("1", "L"):
            raise ValueError("Supply isolated grayscale masks")
        values = im.convert("L").point(lambda x: 255 if x >= 128 else 0)
        if values.getextrema() != (0, 255):
            raise ValueError("Empty or opaque mask")
        return values
    if first.size != second.size:
        raise ValueError("Register both masks on the same canvas")
    a, b = mask(first), mask(second)
    if opposing:
        b = ImageOps.mirror(b)
    from PIL import ImageChops
    return evaluate(kind, ImageChops.darker(a, b).histogram()[255],
                    ImageChops.lighter(a, b).histogram()[255], opposing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=LIMITS)
    parser.add_argument("first")
    parser.add_argument("second")
    parser.add_argument("--opposing", action="store_true", help="Mirror second reference horizontally")
    args = parser.parse_args()
    with Image.open(args.first) as first, Image.open(args.second) as second:
        result = compare(args.kind, first, second, args.opposing)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(result["status"] in ("conflict", "repair")))
