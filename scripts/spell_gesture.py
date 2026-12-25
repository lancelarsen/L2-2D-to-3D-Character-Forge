"""Compare a cast with its approved stroke, fist, release and carry.

See references/spellcasting.md. Supply matched samples from the evaluated
character. The caller chooses tolerances and checks the actual surfaces.
"""

import numpy as np


def _array(data, name):
    a = np.asarray(data)
    if a.dtype.kind not in "ifu" or not a.size or not np.isfinite(a).all():
        raise ValueError(f"Expected finite numeric {name}")
    return a.astype(float)


def _rotations(data):
    q = _array(data, "quaternions")
    if q.ndim == 0 or q.shape[-1] != 4:
        raise ValueError("Expected XYZW quaternions")
    length = np.linalg.norm(q, axis=-1, keepdims=True)
    if not np.isfinite(length).all() or (length == 0).any():
        raise ValueError("Invalid rotation")
    return q / length


def _angles(a, b):
    # q and -q describe the same pose. The chord stays accurate near zero.
    chord = np.minimum(np.linalg.norm(a - b, axis=-1), np.linalg.norm(a + b, axis=-1))
    return np.degrees(4 * np.arcsin(np.clip(chord / 2, 0, 1)))


def _worst_finger(closed_xyzw, fingers_xyzw, samples):
    closed, actual = _rotations(closed_xyzw), _rotations(fingers_xyzw)
    if closed.ndim != 2 or actual.shape != (samples, *closed.shape):
        raise ValueError("Provide a reference and a sample for every digit joint at every mark")
    angles = _angles(closed, actual)
    frame, joint = np.unravel_index(angles.argmax(), angles.shape)
    return {"degrees": float(angles[frame, joint]), "sample": int(frame), "joint": int(joint)}


def trace_fist(*, target_mm, ink_mm, knuckles_mm, offset_mm, closed_xyzw, fingers_xyzw):
    """Compare N ordered samples in the drawing frame and J local digit joints.

    target_mm and ink_mm are the intended and observed light tip. offset_mm
    is the declared vector from the knuckle landmark to the light. Compare
    one approved closed pose (J, 4) to all evaluated rotations (N, J, 4).
    """
    target = _array(target_mm, "stroke")
    ink = _array(ink_mm, "light positions")
    fist = _array(knuckles_mm, "knuckle positions")
    offset = _array(offset_mm, "light offset")
    if (
        target.ndim != 2
        or target.shape[1] != 3
        or len(target) < 3
        or offset.shape != (3,)
        or target.shape != ink.shape
        or target.shape != fist.shape
        or not np.any(np.diff(target, axis=0))
    ):
        raise ValueError("Expected a moving stroke with matching N by 3 positions and one XYZ offset")

    def worst(delta):
        error = np.linalg.norm(delta, axis=1)
        i = int(error.argmax())
        return {"mm": float(error[i]), "sample": i}

    return {
        "fist_to_path": worst(fist + offset - target),
        "ink_to_path": worst(ink - target),
        "ink_to_fist": worst(ink - (fist + offset)),
        "finger": _worst_finger(closed_xyzw, fingers_xyzw, len(target)),
    }


def grip_delta(*, baseline, candidate):
    """Compare one matched pair of loaded poses, using named vectors in each group."""
    groups = {"positions_mm", "rotations_xyzw"}
    if any(not isinstance(row, dict) or set(row) != groups for row in (baseline, candidate)):
        raise ValueError("Supply both named positions_mm and rotations_xyzw")
    result = {}
    for group in sorted(groups):
        ref, pose = baseline[group], candidate[group]
        if not isinstance(ref, dict) or not isinstance(pose, dict) or not ref or ref.keys() != pose.keys():
            raise ValueError(f"Missing or mismatched landmarks in {group}")
        names = list(ref)
        if any(not isinstance(key, str) or not key.strip() for key in names):
            raise ValueError("Name every loaded landmark")
        a, b = (_array([row[name] for name in names], group) for row in (ref, pose))
        if a.shape != b.shape or a.ndim != 2:
            raise ValueError("Expected one vector per landmark")
        if group == "positions_mm":
            if a.shape[1] != 3:
                raise ValueError("Expected XYZ positions")
            errors = np.linalg.norm(a - b, axis=1)
            unit = "mm"
        else:
            errors = _angles(_rotations(a), _rotations(b))
            unit = "degrees"
        i = int(errors.argmax())
        result[unit] = {"max": float(errors[i]), "landmark": names[i]}
    return result


def _observations(times_s, open_mask, max_gap_s):
    source = np.asarray(times_s)
    times = _array(source, "sample times")
    mask = np.asarray(open_mask)
    gap = _array(max_gap_s, "maximum sampling gap")
    if (
        times.ndim != 1
        or len(times) < 2
        or np.any(np.diff(times) <= 0)
        or mask.dtype.kind != "b"
        or mask.shape != times.shape
        or gap.ndim
        or gap <= 0
    ):
        raise ValueError(
            "Supply ordered times, matching Boolean samples and a positive gap"
        )
    # Preserve the precision of the input clock. A float32 animation track
    # retains its rounding error after conversion to float64 for subtraction.
    dtype = source.dtype if source.dtype.kind == "f" else np.dtype(np.float64)
    resolution = float(np.spacing(dtype.type(np.max(abs(times)))))
    if resolution >= gap:
        raise ValueError("Use clip-relative times precise enough to distinguish consecutive samples")
    limit = float(gap) + resolution + np.spacing(float(gap))
    return times, mask, np.diff(times) <= limit


def confirmed_hold(*, times_s, open_mask, max_gap_s):
    """Seconds continuously open through the last sample, which must be release."""
    times, mask, adjacent = _observations(times_s, open_mask, max_gap_s)
    start = len(times) - 1
    while start and mask[start] and mask[start - 1] and adjacent[start - 1]:
        start -= 1
    return float(times[-1] - times[start])


def charge_release(*, times_s, push_index, release_index, closed_xyzw, fingers_xyzw,
                   open_mask, max_gap_s):
    """Measure the final mark, closed hold, push and flat-palm follow-through.

    Start times_s at the last mark. Include the exact push and release, then
    at least one follow-through pose. Supply local digit rotations from the
    last mark through push onset inclusive. open_mask covers the entire run
    and combines the project's finger, thumb and outward palm tests.
    """
    times, mask, adjacent = _observations(times_s, open_mask, max_gap_s)
    for index in (push_index, release_index):
        if isinstance(index, bool) or not isinstance(index, (int, np.integer)):
            raise ValueError("Use integer sample indices for push and release")
    push, release = int(push_index), int(release_index)
    if not 0 < push < release < len(times) - 1:
        raise ValueError("Include the final mark, push, release and follow-through in order")
    gaps = np.flatnonzero(~adjacent)
    if gaps.size:
        raise ValueError(f"Missing cast coverage after sample {gaps[0]}")

    # A good release frame cannot make up for an earlier pinch or an
    # immediate collapse. Count only consecutive valid poses at the event.
    start = stop = release
    while start > push and mask[start] and mask[start - 1]:
        start -= 1
    while stop + 1 < len(times) and mask[stop] and mask[stop + 1]:
        stop += 1
    early = np.flatnonzero(mask[:push + 1])
    return {
        "hold_s": float(times[push] - times[0]),
        "finger": _worst_finger(closed_xyzw, fingers_xyzw, push + 1),
        "early_open_sample": int(early[0]) if early.size else None,
        "push_s": float(times[release] - times[push]),
        "open_at_release": bool(mask[release]),
        "confirmed_s": float(times[release] - times[start]),
        "follow_s": float(times[stop] - times[release]),
    }
