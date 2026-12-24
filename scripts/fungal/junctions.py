"""Trace closed intersection curves at a parent-child junction."""
import numpy as np

if __package__:
    from .collars import _host
    from .crossings import _dot
    from .spacing import unresolved_pairs
else:
    from collars import _host
    from crossings import _dot
    from spacing import unresolved_pairs


def _ends(a, b, ids, side, eps):
    # One node is a pierced edge and the opposing face. This identifier
    # survives traversing that edge in reverse on its adjacent triangle.
    n = np.cross(b[:, 1]-b[:, 0], b[:, 2]-b[:, 0])
    dist = _dot(a-b[:, :1], n[:, None])
    other = np.roll(dist, -1, axis=1)
    row, edge = np.where((dist < 0) != (other < 0))
    t = dist[row, edge]
    t = t/(t-other[row, edge])
    start = a[row, edge]
    end = a[row, (edge+1) % 3]
    pos = start+t[:, None]*(end-start)
    normal = n[row]
    keep = (t > eps) & (t < 1-eps)
    limit = eps*_dot(normal, normal)
    for k in range(3):
        origin = b[row, k]
        half = np.cross(b[row, (k+1) % 3]-origin, pos-origin)
        keep &= _dot(half, normal) > limit
    for i in np.flatnonzero(keep):
        x, y = sorted((tuple(start[i]), tuple(end[i])))
        yield int(row[i]), (side, x, y, int(ids[row[i]]))


def inspect_junction(parent, child, *, tolerance=1e-9):
    """Count closed cuts between two closed, connected triangle surfaces.

    Pass (F,3,3) arrays in one coordinate system. Check self-intersections
    separately. Tolerance excludes a fraction near edge ends and triangle
    boundaries. Ambiguous contacts, incomplete graphs and coplanar pairs
    prevent a single-opening result. A single opening still requires the
    correct end inside the parent and the intended tip outside.
    """
    if np.ndim(tolerance) or not 0 <= tolerance < 1/3:
        raise ValueError("Use a fractional tolerance in [0,1/3)")
    p, q = _host(parent)[0], _host(child)[0]
    candidates = unresolved_pairs(p, q, clearance=0.)
    i, j = candidates.T
    ends = [[] for _ in range(len(candidates))]
    for row, key in _ends(p[i], q[j], j, 0, tolerance):
        ends[row].append(key)
    for row, key in _ends(q[j], p[i], i, 1, tolerance):
        ends[row].append(key)

    graph = {}
    uncertain = []
    for pair, points in zip(candidates, ends):
        if len(points) != 2 or points[0] == points[1]:
            uncertain.append(pair.tolist())
            continue
        a, b = points
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)

    loops = []
    incomplete = 0
    while graph:
        stack = [next(iter(graph))]
        closed = True
        length = 0
        while stack:
            current = stack.pop()
            if current in graph:
                adjacent = graph.pop(current)
                closed &= len(adjacent) == 2
                length += 1
                stack.extend(adjacent)
        if closed:
            loops.append(length)
        else:
            incomplete += 1
    single = len(loops) == 1 and not uncertain and not incomplete
    return dict(single=single, loops=sorted(loops), incomplete=incomplete,
                unresolved=uncertain, pairs=len(candidates))
