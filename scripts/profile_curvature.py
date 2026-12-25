"""Local outline checks on isolated mesh projections and registered image edges."""
import numpy as np


def envelope(vertices, faces, stations, outward):
    """Maximum outward support at each station along Y, in the original units.

    The caller isolates the surface and rotates it into the sampling frame.
    Outward is an XZ direction. Reject gaps even between successive samples.
    """
    p, f = np.asarray(vertices, float), np.asarray(faces)
    s, d = np.asarray(stations, float), np.asarray(outward, float)
    if (p.ndim != 2 or p.shape[1] != 3 or not np.isfinite(p).all()
            or f.ndim != 2 or f.shape[1] != 3 or not f.size or f.dtype.kind not in "iu"
            or f.min() < 0 or f.max() >= len(p)):
        raise ValueError("expected finite XYZ vertices and indexed triangles")
    if (s.ndim != 1 or s.size < 3 or not np.isfinite(s).all() or (np.diff(s) <= 0).any()
            or d.shape != (2,) or not np.isfinite(d).all() or not np.linalg.norm(d)):
        raise ValueError("use increasing stations and a nonzero XZ direction")
    height = p[:, 1]
    depth = p[:, [0, 2]] @ (d / np.linalg.norm(d))
    a, b = f.ravel(), f[:, [1, 2, 0]].ravel()
    # Each edge crosses a horizontal plane at most once unless it lies in it.
    swap = height[a] > height[b]
    a, b = np.where(swap, b, a), np.where(swap, a, b)
    lo, hi = height[a], height[b]
    keep = (hi >= s[0]) & (lo <= s[-1])
    order = np.flatnonzero(keep)[np.argsort(lo[keep])]
    lo, hi, a, b = (v[order] for v in (lo, hi, a, b))
    if (not len(a) or lo[0] > s[0] or hi.max() < s[-1]
            or np.any(lo[1:] > np.maximum.accumulate(hi)[:-1])):
        raise ValueError("missing arc coverage")
    out = []
    for t in s:
        m = (lo <= t) & (t <= hi)
        start, end = depth[a[m]], depth[b[m]]
        length = hi[m] - lo[m]
        w = np.divide(t - lo[m], length, out=np.zeros_like(length), where=length > 0)
        out.append(np.where(length == 0, np.maximum(start, end), start + w * (end - start)).max())
    return np.array(out)


def inspect(stations, depth, *, radius, trend="either"):
    """Find local concavity, abrupt turns and retreat on an expected smooth arc."""
    s, z = np.asarray(stations, float), np.asarray(depth, float)
    if (type(radius) is not int or radius < 1 or s.ndim != 1 or z.shape != s.shape
            or len(s) < 2 * radius + 1 or not np.isfinite([s, z]).all()
            or np.any(np.diff(s) <= 0) or trend not in ("either", "rising", "falling")):
        raise ValueError("invalid arc, radius or trend")
    a, c = slice(None, -2 * radius), slice(2 * radius, None)
    b = slice(radius, -radius)
    slope = z[radius:] - z[:-radius]
    angle = np.degrees(np.arctan2(slope, s[radius:] - s[:-radius]))
    turn = angle[:-radius] - angle[radius:]
    chord = z[a] + (z[c] - z[a]) * (s[b] - s[a]) / (s[c] - s[a])
    sag = z[b] - chord

    def peak(values, axis):
        i = int(np.argmax(values))
        return dict(value=float(values[i]), station=float(axis[i]))

    result = dict(dent=peak(np.maximum(-sag, 0), s[b]), turn=peak(abs(turn), s[b]),
                  sag=sag.tolist(), signed_turn=turn.tolist())
    if trend != "either":
        v = z if trend == "rising" else -z
        result["retreat"] = peak(np.maximum.accumulate(v) - v, s)
    return result


def compare(stations, baseline, candidate, spec):
    """Keep the local constraints independent of silhouette and mean position error."""
    params = dict(radius=spec["radius"], trend=spec.get("trend", "either"))
    rows = [inspect(stations, z, **params) for z in (baseline, candidate)]
    limits = {"dent", "turn"}
    if params["trend"] != "either":
        limits.add("retreat")
    keys = {"radius", "trend"} | {"max_" + k for k in limits}
    if set(spec) - keys:
        raise ValueError("unknown arc threshold or retreat without a declared trend")
    issues = []
    for k in sorted(limits):
        value = spec.get("max_" + k)
        if type(value) not in (int, float) or not np.isfinite(value) or value < 0:
            raise ValueError("supply a finite nonnegative max_" + k)
        hit = rows[1][k]
        if hit["value"] > value:
            issues.append(f"{k} exceeds limit at {hit['station']:g}")
    return dict(baseline=rows[0], candidate=rows[1], issues=issues)
