"""Strict edge-through-face tests on a single triangulated growth. NumPy only."""

import numpy as np


def _order(points):
    # Interleave the coordinates to group nearby triangle centers. This only
    # orders the boxes. All geometric comparisons use the full precision data.
    span = np.ptp(points, axis=0)
    relative = (points - points.min(axis=0)) / np.where(span > 0, span, 1)
    cells = np.rint(relative * 1023).astype(np.uint32)
    code = np.zeros(len(cells), np.uint32)
    for bit in range(10):
        for axis in range(3):
            code |= ((cells[:, axis] >> bit) & 1) << (3 * bit + axis)
    return code.argsort(kind="stable")


def _candidates(tri):
    order = _order(tri.mean(axis=1))
    levels = [(tri.min(axis=1)[order], tri.max(axis=1)[order])]
    while len(levels[-1][0]) > 1:
        low, high = levels[-1]
        indices = np.arange(0, len(low), 2)
        levels.append((np.minimum.reduceat(low, indices, axis=0),
                       np.maximum.reduceat(high, indices, axis=0)))

    def visit(level, a, b):
        # Each distinct pair descends once, including on non-power-of-two meshes.
        if level == 0:
            different = a != b
            if different.any():
                yield order[a[different]], order[b[different]]
            return
        low, high = levels[level - 1]
        for start in range(0, len(a), 16384):
            block = slice(start, start + 16384)
            i = (2 * a[block, None] + [0, 0, 1, 1]).ravel()
            j = (2 * b[block, None] + [0, 1, 0, 1]).ravel()
            take = (i <= j) & (j < len(low))
            i, j = i[take], j[take]
            keep = np.all((low[i] <= high[j]) & (low[j] <= high[i]), axis=1)
            if keep.any():
                yield from visit(level - 1, i[keep], j[keep])

    yield from visit(len(levels) - 1, np.array([0]), np.array([0]))


def _dot(x, y):
    return np.einsum("...i,...i->...", x, y)


def _pierces(a, b, eps):
    # Intersect each directed edge of A with the plane of B. The finite edge
    # must straddle it and hit strictly inside all three half-planes of B.
    normal = np.cross(b[:, 1] - b[:, 0], b[:, 2] - b[:, 0])
    distances = _dot(a - b[:, :1], normal[:, None])
    end = np.roll(distances, -1, axis=1)
    rows, edge = np.where((distances < 0) != (end < 0))
    result = np.zeros(len(a), bool)
    if not len(rows):
        return result
    d = distances[rows, edge]
    ratio = d / (d - end[rows, edge])
    start = a[rows, edge]
    hits = start + ratio[:, None] * (a[rows, (edge + 1) % 3] - start)
    n = normal[rows]
    valid = (eps < ratio) & (ratio < 1 - eps)
    limit = eps * _dot(n, n)
    for k in range(3):
        p = b[rows, k]
        side = np.cross(b[rows, (k + 1) % 3] - p, hits - p)
        valid &= _dot(side, n) > limit
    result[rows[valid]] = True
    return result


def proper_crossings(vertices, faces, *, tolerance=1e-9):
    """Return sorted pairs of face indices that pierce in one indexed shell.

    Input positions have shape (N,3). Each (F,3) integer face refers to those
    positions. Use one coordinate system and check each growth individually.
    Tolerance excludes the given fraction near edge ends and barycentric
    boundaries. Contacts, coplanar overlaps and pairs sharing any vertex are
    outside the test. Absence of hits does not certify a solid or joint.
    """
    v = np.asarray(vertices, dtype=np.float64)
    f = np.asarray(faces)
    if v.ndim != 2 or v.shape[1] != 3 or not len(v) or not np.isfinite(v).all():
        raise ValueError("Supply finite 3D vertices")
    if f.ndim != 2 or f.shape[1] != 3 or f.dtype.kind not in "iu" or not len(f):
        raise ValueError("Supply indexed triangles")
    if f.min() < 0 or f.max() >= len(v) or not 0 <= tolerance < 1/3:
        raise ValueError("Invalid index or tolerance")
    # Work at unit scale so the same test applies to micrometers and meters.
    span = np.ptp(v, axis=0).max()
    if not np.isfinite(span) or span == 0:
        raise ValueError("Invalid bounds")
    tri = ((v - v.min(axis=0)) / span)[f]
    if not np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]).any(axis=1).all():
        raise ValueError("Resolve degenerate triangles first")
    found = []
    for a, b in _candidates(tri):
        independent = ~(f[a, :, None] == f[b, None, :]).any(axis=(1, 2))
        i, j = a[independent], b[independent]
        if not len(i):
            continue
        first, second = tri[i], tri[j]
        hit = _pierces(first, second, tolerance) | _pierces(second, first, tolerance)
        if hit.any():
            found.append(np.column_stack((np.minimum(i, j), np.maximum(i, j)))[hit])
    if not found:
        return np.empty((0, 2), dtype=np.intp)
    pairs = np.vstack(found)
    return pairs[np.lexsort((pairs[:, 1], pairs[:, 0]))]
