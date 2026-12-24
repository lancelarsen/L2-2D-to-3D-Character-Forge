"""Verify that every supplied closing triangle lies inside its own host."""
import numpy as np

if __package__:
    from .anchors import embedded
    from .collars import _host
    from .spacing import _surface, unresolved_pairs
else:
    from anchors import embedded
    from collars import _host
    from spacing import _surface, unresolved_pairs


def inspect_inset(host, faces, *, clearance):
    """Check an inset patch against a single closed, non-self-intersecting shell.

    Both arrays contain (F,3,3) triangles from the saved mesh in common units.
    Test each patch triangle for separation from the complete host surface.
    A separated triangle is connected, so its centroid determines its side.
    A patch may contain several disconnected ends. Use only faces meant to
    be wholly inside. Side walls can intentionally intersect their host.

    Returned indices refer to the supplied arrays. Unresolved pairs (patch,
    host) may touch, cross or lack a proven gap. Inspect them in section.
    This check does not establish patch coverage, winding or self-clearance.
    """
    if np.ndim(clearance) or not np.isfinite(clearance) or clearance < 0:
        raise ValueError("Use a finite nonnegative clearance in model units")
    tri, vertices = _host(host)
    patch = _surface(faces)
    origin = vertices[0]
    scale = np.abs(vertices-origin).max()
    tri = (tri-origin)/scale
    patch = (patch-origin)/scale
    hits = unresolved_pairs(patch, tri, clearance=clearance/scale)
    clear = np.ones(len(patch), dtype=bool)
    clear[hits[:, 0]] = False
    candidates = np.flatnonzero(clear)
    outside = []
    if len(candidates):
        inside = embedded(tri, patch[clear].mean(axis=1))
        outside = candidates[~inside].tolist()
    return {
        "faces": len(patch),
        "inside": len(candidates)-len(outside),
        "outside": outside,
        "unresolved_pairs": hits.tolist(),
        "all_inside": not outside and not len(hits),
    }
