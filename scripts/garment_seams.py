"""Check paired material edges on the exported garment, independent of body clearance."""
from collections import Counter
import hashlib
import json
import math

import numpy as np


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def times(spec):
    """Union of the actual key times, half steps and extra probes, in seconds."""
    if not isinstance(spec, dict) or spec.get("motion") not in ("linear", "sampled"):
        raise ValueError("Declare linear final vertices or sampled playback")
    keys, extra = spec.get("keys"), spec.get("extra", [])
    if (type(spec.get("loop")) is not bool or not isinstance(keys, list) or len(keys) < 2
            or not isinstance(extra, list) or not all(map(number, keys + extra))
            or keys != sorted(set(keys)) or keys[0] < 0
            or any(t < keys[0] or t > keys[-1] for t in extra)):
        raise ValueError("Expected ordered clip keys, loop flag and in-range probes")
    mid = [(a+b)/2 for a, b in zip(keys, keys[1:])]
    result = sorted(set(keys + mid + extra))
    if len(result) < 2*len(keys)-1 or not all(map(number, result)):
        raise ValueError("Missing distinct midpoints")
    return result


def policy(plan, counts):
    if not isinstance(plan, dict):
        raise ValueError("Inventory sewn edges or explain seams.absent")
    if set(plan) == {"absent"}:
        if not isinstance(plan["absent"], str) or len(plan["absent"].strip()) < 12:
            raise ValueError("Explain why this layer has no sewn joins to test")
        return
    if set(plan) != {"joins", "clips"}:
        raise ValueError("Declare joins and clips together, or explain seams.absent separately")
    joins, clips = plan["joins"], plan["clips"]
    if not isinstance(joins, dict) or not joins or not isinstance(clips, dict):
        raise ValueError("Expected nonempty seam joins and clip schedules")
    if counts.get("rest") != 1 or set(clips) != set(counts) - {"rest"}:
        raise ValueError("Cover rest and all garment clips")
    for clip, spec in clips.items():
        if len(times(spec)) != counts[clip]:
            raise ValueError(clip + ": include every key, midpoint and extra pose")
    for name, join in joins.items():
        if (not isinstance(name, str) or not name.strip() or not isinstance(join, dict)
                or not number(join.get("limit_mm")) or join["limit_mm"] < 0):
            raise ValueError("Name each join and set its nonnegative closure tolerance in mm")
        for side in ("a", "b"):
            edge = join.get(side)
            ids = edge.get("ids") if isinstance(edge, dict) else None
            if (not isinstance(ids, list) or len(ids) < 2 or not isinstance(edge.get("mesh"), str)
                    or not edge["mesh"].strip() or any(type(i) is not int or i < 0 for i in ids)
                    or len(set(ids)) < 2 or len(set(ids)) != len(ids) - (ids[0] == ids[-1])):
                raise ValueError(f"{name}/{side}: expected an ordered material edge")
        if len(join["a"]["ids"]) != len(join["b"]["ids"]):
            raise ValueError(name + ": pair every vertex along the join")


def directions(edge, faces, welded):
    """Every step must be a real edge with precisely the expected incident faces."""
    ids = edge["ids"]
    wanted = set(zip(ids, ids[1:]))
    reverse = {(j, i) for i, j in wanted}
    if wanted & reverse:
        raise ValueError("Edge doubles back on itself")
    if edge["mesh"] not in faces:
        raise ValueError("Missing seam mesh " + edge["mesh"])
    tri = np.asarray(faces[edge["mesh"]])
    if tri.ndim != 2 or tri.shape[1] != 3 or tri.dtype.kind not in "iu" or not len(tri) or tri.min() < 0:
        raise ValueError("Expected triangle indices")
    near = tri[np.isin(tri, ids).sum(axis=1) >= 2]
    count = Counter(zip(near.ravel(), np.roll(near, -1, axis=1).ravel()))
    signs = {(count[i, j], count[j, i]) for i, j in wanted}
    if welded and signs == {(1, 1)}:
        return 0
    if not welded and signs in ({(1, 0)}, {(0, 1)}):
        return 1 if signs == {(1, 0)} else -1
    raise ValueError("Skipped, doubled, missing or inconsistently wound edge on " + edge["mesh"])


def fingerprint(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True, allow_nan=False).encode()).hexdigest()


def measure(plan, faces, poses, *, mm_per_unit):
    """poses maps clip to (time, {mesh: final XYZ array}) iterables. Rest uses time 0."""
    if not number(mm_per_unit) or mm_per_unit <= 0:
        raise ValueError("Supply a positive conversion to mm")
    if not isinstance(plan, dict) or not isinstance(plan.get("clips"), dict):
        raise ValueError("Supply the seam plan with clip schedules")
    counts = {"rest": 1, **{k: len(times(s)) for k, s in plan["clips"].items()}}
    policy(plan, counts)
    if set(poses) != set(counts):
        raise ValueError("Missing or unexpected seam clip")
    report = {"plan_sha": fingerprint(plan), "joins": {}}
    sizes = {}
    for name, join in plan["joins"].items():
        a, b = join["a"], join["b"]
        welded = a == b
        if directions(a, faces, welded) != -directions(b, faces, welded):
            raise ValueError(name + ": the two face boundaries must run in opposite directions")
        report["joins"][name] = {}
    for clip, samples in poses.items():
        spec = plan["clips"].get(clip)
        expected = [0] if spec is None else times(spec)
        tracks = {name: [] for name in plan["joins"]}
        for t, vertices in samples:
            if not number(t):
                raise ValueError("Invalid pose time")
            for name, join in plan["joins"].items():
                pair = []
                for edge in (join["a"], join["b"]):
                    mesh = edge["mesh"]
                    if mesh not in vertices:
                        raise ValueError(f"{name}/{clip}: missing {mesh} at {t}s")
                    v = np.asarray(vertices[mesh])
                    if (v.ndim != 2 or v.shape[1] != 3 or len(v) != sizes.setdefault(mesh, len(v))
                            or max(edge["ids"]) >= len(v)):
                        raise ValueError(mesh + ": missing or changed material vertices")
                    pair.append(v[edge["ids"]].astype(float) * mm_per_unit)
                tracks[name].append((t, pair))
        for name, track in tracks.items():
            if [t for t, pair in track] != expected:
                raise ValueError(f"{name}/{clip}: missing or reordered poses")
            xyz = np.array([pair for t, pair in track])
            if not np.isfinite(xyz).all() or np.any(np.linalg.norm(np.diff(xyz, axis=2), axis=3) == 0):
                raise ValueError(f"{name}/{clip}: invalid or collapsed edge")
            if spec and spec["motion"] == "linear":
                # Only for final positions affine in time between the union of all keys.
                keys = spec["keys"]
                ix = np.searchsorted(expected, keys)
                lo = np.searchsorted(keys, expected, side="right").clip(1, len(keys)-1) - 1
                a, b = ix[lo], ix[lo+1]
                t = np.array(expected)
                u = ((t-t[a])/(t[b]-t[a]))[:, None, None, None]
                if not np.allclose(xyz, xyz[a] + u*(xyz[b]-xyz[a]), rtol=0, atol=1e-7):
                    raise ValueError(f"{name}/{clip}: final vertices do not follow linear keys")
            gap = np.linalg.norm(xyz[:, 0] - xyz[:, 1], axis=2)
            rows = [dict(time=t, pair=int(d.argmax()), peak_mm=float(d.max()))
                    for t, d in zip(expected, gap)]
            result = dict(rows=rows)
            if spec and spec["loop"]:
                result["wrap_mm"] = float(np.linalg.norm(xyz[-1]-xyz[0], axis=2).max())
            report["joins"][name][clip] = result
    return report


def inspect(plan, counts, report):
    """Reject missing coverage and the worst individual opening, even on a single frame."""
    policy(plan, counts)
    if "absent" in plan:
        if report is not None:
            raise ValueError("Unexpected evidence on a layer with no joins")
        return
    if (not isinstance(report, dict) or report.get("plan_sha") != fingerprint(plan)
            or not isinstance(report.get("joins"), dict) or set(report["joins"]) != set(plan["joins"])):
        raise ValueError("Missing seam evidence or changed edge pairing, schedule or limits")
    for name, join in plan["joins"].items():
        clips = report["joins"][name]
        if not isinstance(clips, dict) or set(clips) != set(counts):
            raise ValueError(name + ": incomplete seam clips")
        for clip, result in clips.items():
            spec = plan["clips"].get(clip)
            expected = [0] if spec is None else times(spec)
            rows = result.get("rows") if isinstance(result, dict) else None
            label = f"{name}/{clip}"
            if not isinstance(rows, list) or len(rows) != counts[clip]:
                raise ValueError(label + ": missing seam frames")
            for t, row in zip(expected, rows):
                if (not isinstance(row, dict) or not number(row.get("time")) or row["time"] != t
                        or type(row.get("pair")) is not int or not 0 <= row["pair"] < len(join["a"]["ids"])
                        or not number(row.get("peak_mm")) or row["peak_mm"] < 0):
                    raise ValueError(f"{label}: invalid seam evidence at {t}s")
            worst = max(rows, key=lambda r: r["peak_mm"])
            if worst["peak_mm"] > join["limit_mm"]:
                raise ValueError(f"{label} at {worst['time']}s pair {worst['pair']}: "
                                 f"{worst['peak_mm']:.6g} mm exceeds {join['limit_mm']} mm")
            if spec and spec["loop"]:
                wrap = result.get("wrap_mm")
                if not number(wrap) or not 0 <= wrap <= join["limit_mm"]:
                    raise ValueError(label + ": loop does not close")
