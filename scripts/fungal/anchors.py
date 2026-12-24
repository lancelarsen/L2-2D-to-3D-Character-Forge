"""Evaluate attachment samples against one small closed host from a 3D asset."""
import numpy as np


def embedded(triangles, points):
    """Return which root points have winding magnitude one, in a common space.

    triangles is (F,3,3) for one closed, non-self-intersecting shell and points
    is (N,3). Call separately per host. Surface contact needs a distance test.
    """
    tri = np.asarray(triangles, dtype=np.float64)
    roots = np.asarray(points, dtype=np.float64)
    if tri.ndim != 3 or tri.shape[1:] != (3, 3) or len(tri) < 4:
        raise ValueError("Use the triangles of a single closed host")
    if roots.ndim != 2 or roots.shape[1] != 3 or not len(roots):
        raise ValueError("Supply one or more 3D root positions")
    if not np.isfinite(roots).all() or not np.isfinite(tri).all():
        raise ValueError("Nonfinite geometry")

    def dot(a, b):
        return np.einsum("...i,...i->...", a, b)

    # Sum oriented solid angles. Bound working storage when a host has
    # many triangles. Reversing all faces changes only the sign.
    batch = max(1, 100000 // len(tri))
    winding = np.zeros(len(roots))
    for start in range(0, len(roots), batch):
        span = slice(start, start + batch)
        a, b, c = (tri[None] - roots[span, None, None]).transpose(2, 0, 1, 3)
        na, nb, nc = (np.linalg.norm(v, axis=-1) for v in (a, b, c))
        den = na*nb*nc + dot(a, b)*nc + dot(b, c)*na + dot(c, a)*nb
        winding[span] = np.arctan2(dot(a, np.cross(b, c)), den).sum(axis=1) / (2*np.pi)
    return np.isclose(np.abs(winding), 1., rtol=0., atol=1e-6)
