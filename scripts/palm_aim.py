"""Measure a sampled open-palm gesture. See references/spellcasting.md."""

import numpy as np


def straight_flight(*, origin, forward, centers):
    """Measure the core against a fixed launch ray, including the release sample."""
    start, direction, path = (np.asarray(v) for v in (origin, forward, centers))
    if (start.shape != (3,) or direction.shape != (3,) or path.ndim != 2
            or path.shape[1] != 3 or len(path) < 2):
        raise ValueError("Provide a launch point, direction and at least two XYZ samples")
    if any(v.dtype.kind not in "iuf" or not np.isfinite(v).all() for v in (start, direction, path)):
        raise ValueError("Flight coordinates must be finite numbers")
    scale = np.linalg.norm(direction)
    if not np.isfinite(scale) or scale == 0:
        raise ValueError("Missing firing direction")
    axis = direction / scale
    offset = path.astype(float) - start
    along = offset @ axis
    drift = np.linalg.norm(offset - along[:, None] * axis, axis=1)
    return {
        "launch_offset": float(np.linalg.norm(offset[0])),
        "max_drift": float(drift.max()),
        "worst_index": int(drift.argmax()),
        "min_step": float(np.diff(along).min()),
        "distance": float(along[-1]),
    }


def measure(*, side, wrist, fingers, aim, forward):
    """Use right-handed world axes and the same length unit for all positions."""
    if side not in ("left", "right"):
        raise ValueError("Specify the character's left or right hand")

    def points(data, shape):
        values = np.asarray(data)
        if values.shape != shape or values.dtype.kind not in "iuf" or not np.isfinite(values).all():
            raise ValueError(f"Expected finite coordinates shaped {shape}")
        return values.astype(float)

    def unit(v):
        size = np.linalg.norm(v)
        if size == 0 or not np.isfinite(size):
            raise ValueError("Missing direction or degenerate palm")
        return v / size

    hand = points(fingers, (5, 4, 3))
    along = unit(hand[1, 0] - points(wrist, (3,)))
    across = hand[0, 0] - hand[3, 0]
    normal = unit(np.cross(along, unit(across)))
    if side == "right":
        normal = -normal
    links = np.diff(hand, axis=1)
    lengths = np.linalg.norm(links, axis=-1)
    if (lengths == 0).any() or not np.isfinite(lengths).all():
        raise ValueError("Missing or invalid finger segment")

    # Check intermediate joints as well as tips. A finger can return to the
    # palm plane after a pronounced bend in the middle.
    offsets = (hand[:4, 1:] - hand[:4, :1]) @ normal
    tips = hand[:4, -1] - hand[:4, 0]
    total = lengths[:4].sum(axis=1)
    alignment = float(normal @ unit(points(aim, (3,))))
    return {
        "normal": normal.tolist(),
        "aim_error_deg": float(np.degrees(np.arccos(np.clip(alignment, -1, 1)))),
        "forward_dot": float(normal @ unit(points(forward, (3,)))),
        "reach": (tips @ along / total).tolist(),
        "straightness": (np.linalg.norm(tips, axis=1) / total).tolist(),
        "depth": np.max(np.abs(offsets), axis=1).tolist(),
        "thumb_gap_widths": float(np.linalg.norm(hand[4, -1] - hand[0, -1]) / np.linalg.norm(across)),
    }
