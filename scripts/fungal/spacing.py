"""Find face pairs without a sufficient separating gap between two surfaces."""
import numpy as np

if __package__:
    from .crossings import _order
else:
    from crossings import _order


def _surface(triangles):
    tri = np.asarray(triangles, dtype=np.float64)
    if tri.ndim != 3 or tri.shape[1:] != (3, 3) or not len(tri) or not np.isfinite(tri).all():
        raise ValueError("Expected nonempty finite triangles with shape (F,3,3)")
    ab, ac = tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]
    if np.any(np.all(np.cross(ab, ac) == 0, axis=1)):
        raise ValueError("Remove degenerate triangles first")
    return tri


def _tree(t):
    index = _order(t.mean(axis=1))
    layers = [(t.min(axis=1)[index], t.max(axis=1)[index])]
    while len(layers[-1][0]) > 1:
        lo, hi = layers[-1]
        ix = np.arange(0, len(lo), 2)
        layers.append((np.minimum.reduceat(lo, ix), np.maximum.reduceat(hi, ix)))
    return index, layers


def _neighbors(a, b, limit):
    ia, ta = _tree(a)
    ib, tb = _tree(b)

    def visit(x, y, i, j):
        lo, hi = ta[x]
        low, high = tb[y]
        keep = np.all((lo[i] <= high[j]+limit) & (low[j] <= hi[i]+limit), axis=1)
        i, j = i[keep], j[keep]
        if not len(i):
            return
        if not x and not y:
            yield ia[i], ib[j]
            return
        for start in range(0, len(i), 8192):
            block = slice(start, start+8192)
            if x >= y:
                p = (i[block, None]*2+[0, 1]).ravel()
                valid = p < len(ta[x-1][0])
                yield from visit(x-1, y, p[valid], np.repeat(j[block], 2)[valid])
            else:
                q = (j[block, None]*2+[0, 1]).ravel()
                valid = q < len(tb[y-1][0])
                yield from visit(x, y-1, np.repeat(i[block], 2)[valid], q[valid])

    yield from visit(len(ta)-1, len(tb)-1, np.array([0]), np.array([0]))


def _unresolved(a, b, limit):
    # A gap in any unit projection is a lower bound for 3D separation.
    # Face normals and edge cross products handle transverse triangles.
    # In-plane normals also distinguish disjoint coplanar triangles.
    e, f = [np.roll(t, -1, axis=1)-t for t in (a, b)]
    n, m = [np.cross(t[:, 0], t[:, 1]) for t in (e, f)]
    axes = np.concatenate([n[:, None], m[:, None], np.cross(n[:, None], e),
                           np.cross(m[:, None], f),
                           np.cross(e[:, :, None], f[:, None]).reshape(len(a), 9, 3)], axis=1)
    size = np.linalg.norm(axes, axis=2)
    axes /= np.where(size > 0, size, 1)[..., None]
    x = np.einsum("ijk,ilk->ijl", axes, a)
    y = np.einsum("ijk,ilk->ijl", axes, b)
    gap = np.maximum(x.min(axis=2)-y.max(axis=2), y.min(axis=2)-x.max(axis=2))
    return np.flatnonzero(~np.any(gap > limit, axis=1))


def unresolved_pairs(first, second, *, clearance):
    """Return (first face, second face) pairs needing a closer spacing check.

    Supply two distinct triangle arrays (F,3,3) in a shared coordinate system.
    An empty result certifies a surface gap greater than clearance for the
    sampled mesh at rest, up to numerical precision. Returned pairs may be
    intersecting, touching, too close or simply lack a separating projection
    in the directions tested. Check containment of closed growths separately.
    """
    if np.ndim(clearance) or not np.isfinite(clearance) or clearance < 0:
        raise ValueError("Use a nonnegative finite clearance in mesh units")
    a, b = _surface(first), _surface(second)
    origin = a[0, 0]
    a, b = a-origin, b-origin
    scale = max(np.abs(a).max(), np.abs(b).max())
    limit = clearance+128*np.finfo(float).eps*scale
    hits = []
    for i, j in _neighbors(a, b, limit):
        ids = _unresolved(a[i], b[j], limit)
        if len(ids):
            hits.append(np.column_stack([i[ids], j[ids]]))
    if not hits:
        return np.empty((0, 2), dtype=np.intp)
    pairs = np.vstack(hits)
    return pairs[np.lexsort((pairs[:, 1], pairs[:, 0]))]
