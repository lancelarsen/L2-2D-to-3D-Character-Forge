"""Check both inset edges and the exposed crest of a raised collar."""
import numpy as np
from trimesh.triangles import closest_point

if __package__:
    from .anchors import embedded
else:
    from anchors import embedded


def _host(triangles):
    tri = np.asarray(triangles, dtype=np.float64)
    if tri.ndim != 3 or tri.shape[1:] != (3, 3) or len(tri) < 4 or not np.isfinite(tri).all():
        raise ValueError("Supply triangles from one finite closed host")
    if np.any(np.linalg.norm(np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]), axis=1) == 0):
        raise ValueError("Remove degenerate host triangles")
    vertices, inverse = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    faces = inverse.reshape(-1, 3)
    edges = np.stack([faces, np.roll(faces, -1, axis=1)], axis=2).reshape(-1, 2)
    order = np.lexsort(np.sort(edges, axis=1).T)
    pair = edges[order]
    if len(edges) % 2 or not np.array_equal(pair[::2], pair[1::2, ::-1]):
        raise ValueError("Use a closed host with consistent winding")
    unique_pairs = np.sort(pair[::2], axis=1)
    if np.any(np.all(unique_pairs[1:] == unique_pairs[:-1], axis=1)):
        raise ValueError("Each host edge must belong to exactly two faces")
    # Require connectivity through edges, even when two shells share a point.
    adjacent = np.empty(len(edges), dtype=int)
    adjacent[order] = order.reshape(-1, 2)[:, ::-1].ravel() // 3
    adjacent = adjacent.reshape(-1, 3).tolist()
    seen = {0}
    todo = [0]
    while todo:
        for j in adjacent[todo.pop()]:
            if j not in seen:
                seen.add(j)
                todo.append(j)
    if len(seen) != len(faces):
        raise ValueError("Provide one host at a time")
    return tri, vertices


def _distances(tri, vertices, points):
    # The nearest vertex is an upper bound on distance to the surface.
    # Test all faces whose boxes can reach the sample within that radius.
    lo, hi = tri.min(axis=1), tri.max(axis=1)
    ids, samples = [], []
    for i, point in enumerate(points):
        delta = vertices-point
        bound = np.einsum("ij,ij->i", delta, delta).min()
        offset = np.maximum(np.maximum(lo-point, point-hi), 0.)
        near = np.flatnonzero(np.einsum("ij,ij->i", offset, offset) <= np.nextafter(bound, np.inf))
        ids.append(near)
        samples.append(np.full(len(near), i))
    result = np.full(len(points), np.inf)
    indices, owners = np.concatenate(ids), np.concatenate(samples)
    for start in range(0, len(owners), 65536):
        part = slice(start, start+65536)
        x = points[owners[part]]
        closest = closest_point(tri[indices[part]], x)
        np.minimum.at(result, owners[part], np.linalg.norm(closest-x, axis=1))
    if not np.isfinite(result).all():
        raise ValueError("Cannot measure distance to host")
    return result


def inspect_collar(triangles, rows, *, clearance):
    """Check three ordered sample rings on one closed, nonintersecting host.

    Pass (F,3,3) host triangles and (3,N,3) samples in the same coordinates.
    Rows are the first inset edge, exposed ridge and second inset edge.
    Clearance is the minimum resolved gap in model units. A touch is ambiguous.
    This checks supplied positions only. Independently check crossings, gaps
    between samples, neighboring shells and visibility in the full sculpture.
    """
    tri, vertices = _host(triangles)
    rings = np.asarray(rows, dtype=np.float64)
    if rings.ndim != 3 or rings.shape[0] != 3 or rings.shape[1] < 3 or rings.shape[2] != 3:
        raise ValueError("Supply two edges and a ridge with matching angular samples")
    if not np.isfinite(rings).all() or not np.isfinite(clearance) or clearance < 0:
        raise ValueError("Use finite positions and a nonnegative clearance")
    if any(len(np.unique(row, axis=0)) < 3 for row in rings):
        raise ValueError("A ring needs at least three distinct positions")
    scale = np.max(np.ptp(vertices, axis=0))
    origin = vertices[0]
    tri = (tri-origin)/scale
    points = (rings.reshape(-1, 3)-origin)/scale
    inside = embedded(tri, points).reshape(3, -1)
    gap = _distances(tri, (vertices-origin)/scale, points).reshape(3, -1)*scale
    ambiguous = gap <= max(clearance, 64*np.finfo(float).eps*scale)
    correct = (inside == np.array([True, False, True])[:, None]) & ~ambiguous
    return {
        "samples_per_row": rings.shape[1],
        "matches": correct.sum(axis=1).tolist(),
        "minimum_distance": gap.min(axis=1).tolist(),
        "too_close": [np.flatnonzero(row).tolist() for row in ambiguous],
        "wrong_side": [np.flatnonzero(row).tolist() for row in ~correct & ~ambiguous],
        "all_samples_match": bool(correct.all()),
    }
