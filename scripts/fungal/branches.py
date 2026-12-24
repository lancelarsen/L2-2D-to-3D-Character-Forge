"""Check spacing and nesting between the distinct shells of branching growths."""
import numpy as np

if __package__:
    from .anchors import embedded
    from .collars import _host
    from .spacing import unresolved_pairs
else:
    from anchors import embedded
    from collars import _host
    from spacing import unresolved_pairs


def inspect_branches(shells, parents, *, clearance):
    """Inspect non-junction pairs in a forest of closed, non-self-intersecting shells.

    Supply one array of (F,3,3) triangles per branch in common units. Each
    parent is a shell index or -1 for a root. Only direct parent-child joins
    are exempt. Check those joins, self-crossings and motion separately.
    """
    if np.ndim(clearance) or not np.isfinite(clearance) or clearance < 0:
        raise ValueError("Use a nonnegative finite gap in mesh units")
    items = list(shells)
    count = len(items)
    links = np.asarray(parents)
    if (not count or links.shape != (count,) or links.dtype.kind not in 'iu'
            or np.any(links < -1) or np.any(links >= count)):
        raise ValueError("Specify an integer parent or -1 for each shell")
    # Only a forest allows skipping one pair per non-root.
    visited = set()
    for i in range(count):
        path = set()
        while i >= 0 and i not in visited:
            if i in path:
                raise ValueError("Cyclic branch attachment")
            path.add(i)
            i = int(links[i])
        visited.update(path)

    tri = [_host(item)[0] for item in items]
    lo = np.array([t.min(axis=(0, 1)) for t in tri])
    hi = np.array([t.max(axis=(0, 1)) for t in tri])
    extent = np.max(hi.max(0)-lo.min(0))
    limit = clearance + 128*np.finfo(float).eps*extent
    unresolved, nested = [], []
    tested = 0
    for i in range(count):
        possible = np.all((lo[i] <= hi[:i]+limit) & (lo[:i] <= hi[i]+limit), axis=1)
        for j in np.flatnonzero(possible).tolist():
            if links[j] == i or links[i] == j:
                continue
            tested += 1
            hits = unresolved_pairs(tri[j], tri[i], clearance=clearance)
            if len(hits):
                unresolved.append([j, i, hits.tolist()])
                continue
            # A connected closed surface disjoint from its neighbor is on
            # one side throughout. Test both possible directions of nesting.
            for inner, outer in ((i, j), (j, i)):
                if np.all(lo[inner] >= lo[outer]) and np.all(hi[inner] <= hi[outer]):
                    if embedded(tri[outer], tri[inner][0, :1])[0]:
                        nested.append([inner, outer])
    joins = int(np.count_nonzero(links >= 0))
    return {
        "shells": count,
        "joins_excluded": joins,
        "pairs": count*(count-1)//2-joins,
        "overlapping_boxes": tested,
        "unresolved": unresolved,
        "nested": nested,
        "clear": not unresolved and not nested,
    }
