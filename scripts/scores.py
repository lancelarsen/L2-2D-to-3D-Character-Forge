"""Fixed image-space probes, shared by the previous and updated captures."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import fit


def exterior(mask):
    """Exclude enclosed backdrop-colored patches in a thresholded opaque drawing."""
    patch = Image.fromarray(np.pad(mask.astype(np.uint8), 1)).copy()
    ImageDraw.floodfill(patch, (0, 0), 2)
    return np.asarray(patch)[1:-1, 1:-1] != 2


def contour(mask):
    # Pixel faces, not the rectangular edge of a detail crop.
    y, x = np.nonzero(mask[:, 1:] != mask[:, :-1])
    v, u = np.nonzero(mask[1:] != mask[:-1])
    return np.vstack((np.column_stack((x+1., y+.5)), np.column_stack((u+.5, v+1.))))


def strokes(image, visible, size):
    """Local contrast maxima on the interior, a diagnostic for painted regions."""
    gray = np.asarray(Image.fromarray(image).convert('L').resize(size, Image.Resampling.LANCZOS), np.float32)
    if min(gray.shape) < 5:
        return np.empty((0, 2))
    # Mild separable smoothing removes isolated noise. Find peaks across strokes.
    for axis in [0, 1]:
        gray = (np.roll(gray, 1, axis) + 2*gray + np.roll(gray, -1, axis)) * .25
    dy, dx = np.gradient(gray)
    power = np.hypot(dx, dy)
    ok = np.ones_like(gray, bool)
    ok[:2] = ok[-2:] = ok[:, :2] = ok[:, -2:] = False
    for axis in [0, 1]:
        if visible is not None:
            for delta in (-2, -1, 0, 1, 2):
                ok &= np.roll(visible, delta, axis)
        along = (np.abs(dx) > np.abs(dy)) == (axis == 1)
        ok &= ~along | ((power > np.roll(power, 1, axis)) & (power >= np.roll(power, -1, axis)))
    return power, ok & (power >= 4.)


def points(field, box):
    if not isinstance(field, tuple):
        return field
    power, ok = field
    x, y, w, h = box
    region = power[y:y+h, x:x+w]
    mask = ok[y:y+h, x:x+w]
    if not mask.any():
        return np.empty((0, 2))
    # Keep the same maximum edge density in the artwork and each rendering.
    limit = max(8, round(w*h*.027))
    ids = np.flatnonzero(mask)
    if len(ids) > limit:
        ids = ids[np.argsort(-region.ravel()[ids], kind="stable")[:limit]]
    j, i = np.unravel_index(np.sort(ids), mask.shape)
    return np.column_stack((i+x+.5, j+y+.5))


def probes(ref, count):
    # Deterministic, evenly spaced samples, independent of either model's fit.
    if len(ref) <= count:
        return ref
    ids = np.floor((np.arange(count)+.5) * len(ref)/count).astype(int)
    return ref[ids]


def stats(ref, target):
    if not len(ref) or not len(target):
        return None
    xs, ys = np.ascontiguousarray(target.T, dtype=np.float32)
    values = []
    for start in range(0, len(ref), 64):
        block = ref[start:start+64].astype(np.float32)
        sq = (block[:, 0, None]-xs)**2 + (block[:, 1, None]-ys)**2
        values.extend(sq.min(axis=1))
    distances = np.sqrt(values, dtype=np.float64)
    return summary(ref, distances)


def summary(ref, distances):
    return dict(mean=float(distances.mean()), maximum=float(distances.max()),
                p95=float(np.percentile(distances, 95)), worst=ref[distances.argmax()].tolist())


def measure(kind, samples, current, previous=None, *, change=False, units="source px"):
    result = dict(kind=kind, count=len(samples), units=units, change=change)
    result["current"] = stats(samples, current)
    if previous is not None:
        result["previous"] = stats(samples, previous)
    return delta(result)


def delta(result):
    if result.get("previous") and result["current"]:
        old, new = result["previous"]["mean"], result["current"]["mean"]
        if old > 0:
            result["improvement"] = 100 * (old-new) / old
        result["regressed"] = new > old + 1e-6
    return result


def scan(a, b, previous, region, vertical):
    """Compare both models on exactly the same rows or columns of artwork."""
    ok = np.isfinite(a) & np.isfinite(b)
    if previous is not None:
        ok &= np.isfinite(previous)
    if not ok.any():
        return None
    xy = np.column_stack((np.flatnonzero(ok) + .5, a[ok]))
    xy = (xy if vertical else xy[:, ::-1]) + region[:2]
    result = dict(kind="Edge Scan", units="source px", change=False, count=len(xy),
                  excluded=int(len(a)-len(xy)), current=summary(xy, np.abs(a[ok]-b[ok])))
    if previous is not None:
        result["previous"] = summary(xy, np.abs(a[ok]-previous[ok]))
    return delta(result)


def regions(source, mask, render, prior, item, scale):
    """Use the artwork's fixed probes. With no artwork measure displacement only."""
    w, h = item["size"]
    images = [img for img in (source, prior, render) if img is not None]
    if len(images) < 2:
        return
    contours, fields = [], []
    for i, img in enumerate(images):
        if i == 0 and source is not None:
            visible = mask
            if mask is not None and (source[:, :, 3] >= 128).all():
                visible = exterior(mask)
            outline = contour(visible) if visible is not None else np.empty((0, 2))
        else:
            shape = img[:, :, 3] >= 128
            outline = contour(shape)/scale
            visible = shape.reshape(h, scale, w, scale).any(axis=(1, 3))
        contours.append(outline)
        fields.append(strokes(img, visible, (w, h)))
    for region in [item] + item["details"] + item.get("studies", []):
        if region.get("score", {}).get("kind") == "Edge Scan":
            continue
        box = region.get("box", [0, 0, w, h])
        x, y, rw, rh = box
        art = contours[0]
        inside = ((art[:, 0] >= x) & (art[:, 0] < x+rw) &
                  (art[:, 1] >= y) & (art[:, 1] < y+rh))
        ref = art[inside]
        use_strokes = region.get("metric") == "detail" or len(ref) < max(8, min(rw, rh)*.55)
        if use_strokes:
            candidates = [points(field, box) for field in fields]
            ref = candidates[0]
        else:
            candidates = contours
        kind = "Detail Edges" if use_strokes else "Silhouette"
        region["score"] = measure(kind, probes(ref, 512), candidates[-1],
                                  candidates[1] if len(candidates) == 3 else None, change=source is None,
                                  units="view px" if source is None else "source px")


def surface_result(spec, raw):
    """Keep every scan line. A missing layer is a failure, never a zero gap."""
    x, y, w, h = spec["box"]
    if "after" not in spec:
        n = raw["hits"]
        fit.require(type(n) is int and 0 <= n <= w*h, "Invalid visible surface count")
        return dict(count=w*h, hits=n, passed=n >= spec.get("min_hits", w*h))
    vertical = spec.get("edge", "top") in ("top", "bottom")
    count, length = (w, h) if vertical else (h, w)
    raw_gaps = raw["gaps"]
    fit.require(len(raw_gaps) == count and all(type(v) is int and -1 <= v <= length-2 for v in raw_gaps),
                "Missing or invalid surface scan lines")
    gaps = np.asarray(raw_gaps)
    hits = int(((gaps >= 0) & (gaps <= spec["within_px"])).sum())
    result = dict(count=count, hits=hits, missing=int((gaps < 0).sum()), passed=False)
    if not result["missing"]:
        result.update(mean=float(gaps.mean()), p95=float(np.percentile(gaps, 95)),
                      maximum=int(gaps.max()), worst=int(gaps.argmax())+(x if vertical else y),
                      passed=hits >= spec.get("min_hits", count) and int(gaps.max()) <= spec["max_px"])
    return result


def surfaces(view, item, capture, previous):
    """Attach independent first-hit diagnostics alongside ordinary outline scores."""
    name = view["id"]
    checks = view.get("surface_checks", {})
    now = capture.get("surfaces", {}).get(name, {})
    prior = previous.get("surfaces", {}).get(name, {}) if previous else None
    fit.require(now.keys() == checks.keys() and (prior is None or prior.keys() == checks.keys()),
                f"{name}: missing or different surface checks. Recapture both versions.")
    for label, spec in checks.items():
        current = surface_result(spec, now[label])
        result = dict(name=label, spec=spec, current=current)
        if prior is not None:
            old = result["previous"] = surface_result(spec, prior[label])
            if "mean" in old and "mean" in current:
                delta(result)
            else:
                result["regressed"] = current["hits"] < old["hits"]
        region = item
        if "detail" in spec:
            region = next(d for d in item["details"] if d["name"] == spec["detail"])
        region.setdefault("surfaces", []).append(result)


class Baseline:
    """Immutable capture metadata and checked pixels. Never substitute a missing older pose."""
    def __init__(self, root, directory, rig):
        self.root = Path(root).resolve()
        fit.require(self.root != directory.resolve(), "Capture a baseline separately before editing")
        self.capture = fit.read(self.root / "capture.json")
        old = fit.read(self.root / "rig.json")
        fit.require(self.capture["rig_sha"] == fit.sha(self.root / "rig.json"), "Baseline rig changed")
        fit.require(old["render_scale"] == rig["render_scale"], "Match the baseline render scale")
        rules = lambda r: {k: v["surface_checks"] for k, v in r["cameras"].items() if v.get("surface_checks")}
        fit.require(rules(old) == rules(rig), "Surface checks changed. Recheck both assets with identical rules.")
        for key, view in rig["cameras"].items():
            before = old["cameras"].get(key, {})
            for k in ("size", "basis", "eye", "height", "distance", "fov", "near", "far", "source_sha", "box"):
                fit.require(view.get(k) == before.get(k), f"{key}: match the prior camera and artwork ({k})")
        self.info = {"version": self.capture.get("project_version", ""),
                     "capture_sha": fit.sha(self.root / "capture.json"),
                     "asset_sha": self.capture.get("asset_sha"), "draft": bool(self.capture.get("draft"))}

    def turn(self, spin, index, pixels):
        old = self.capture["spin"]
        angle = index * spin["step"]
        fit.require(all(old[k] == spin[k] for k in ("start", "axis", "pivot")),
                    "Spin comparison needs the same fixed pivot, starting camera and axis")
        if angle % old["step"]:
            return None  # Never interpolate a previous frame for a missing angle.
        n = int(angle / old["step"])
        path = self.root / "spin" / f"{n:03}.webp"
        fit.require(fit.sha(path) == old["frames"][n], f"Changed baseline frame at {angle} degrees")
        with Image.open(path) as image:
            visible = np.asarray(image.convert("RGBA"))[:, :, 3] >= 128
        # Project the old contour into the new frame using known orthographic
        # calibration. Do not fit, warp or recenter either model independently.
        old_center = np.asarray(old["size"])/2
        center = np.asarray(spin["size"])/2
        ratio = old["height"] / spin["height"] * spin["size"][1] / old["size"][1]
        ref = (probes(contour(visible), 192)-old_center)*ratio + center
        return measure("Silhouette", ref, contour(pixels[:, :, 3] >= 128), change=True, units="frame px")
