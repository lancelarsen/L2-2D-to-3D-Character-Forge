"""Check sibling reference masks for a single visible-surface ID pass."""
from PIL import ImageChops


def _binary(image, size):
    if image.mode not in ("1", "L") or image.size != size:
        raise ValueError("Register grayscale masks on the same canvas")
    mask = image.convert("L").point(lambda n: 255 if n >= 128 else 0)
    if mask.getbbox() is None:
        raise ValueError("Supply a nonempty mask for each visible part")
    return mask


def inspect_siblings(parts, parent=None):
    """Inspect visible siblings. Omit hidden parts, parents and complete occluded shapes.

    Each entry maps a name to one mask in a shared view. Parent coverage is
    optional. Unassigned parent pixels can be intentional, e.g. fingers without
    the palm. An exact partition means each parent pixel belongs to exactly
    one sibling, with no additional pixels. It cannot establish correct labels.
    """
    if len(parts) < 2:
        raise ValueError("Supply two or more visible siblings")
    size = next(iter(parts.values())).size
    union = shared = None
    total = 0
    for image in parts.values():
        mask = _binary(image, size)
        total += mask.histogram()[255]
        if union is None:
            union = mask
            continue
        repeated = ImageChops.darker(mask, union)
        shared = repeated if shared is None else ImageChops.lighter(shared, repeated)
        union = ImageChops.lighter(union, mask)

    pixels = union.histogram()[255]
    duplicate = total - pixels
    # One visible label can hit at most one reference per pixel. Thus the
    # sum of misses is >= duplicate. At least one reference misses that
    # fraction of its own area. Its IoU error is at least as large.
    result = dict(part_count=len(parts), total_assignments=total,
                  union_pixels=pixels, shared_pixels=shared.histogram()[255],
                  duplicate_assignments=duplicate, disjoint=not duplicate,
                  worst_error_lower_bound_percent=100 * duplicate / total)
    if parent is not None:
        base = _binary(parent, size)
        gaps = ImageChops.subtract(base, union).histogram()[255]
        extra = ImageChops.subtract(union, base).histogram()[255]
        result.update(unassigned_parent_pixels=gaps, outside_parent_pixels=extra,
                      exact_partition=not (duplicate or gaps or extra))
    return result
