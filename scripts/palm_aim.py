"""Measure a sampled open-palm gesture. See references/spellcasting.md."""

import numpy as np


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
