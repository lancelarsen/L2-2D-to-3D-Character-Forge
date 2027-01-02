"""Compare registered face, hand, foot or tail detail from any renderer. Visual decisions stay with the reviewer."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import painted_symmetry
import profile_curvature
from PIL import Image, ImageDraw
from reference_masks import LIMITS, TAIL_ANGLES, TAIL_PAIRS, evaluate
from fit import read, require, save, sha
from inspection import (
    FACE_ANGLES, FACE_CHECKS, HAND_ANGLES, HAND_CHECKS,
    FOOT_ANGLES, FOOT_CHECKS, TAIL_CHECKS, TAIL_JOIN_CHECKS, DETAIL_CHECKS, findings,
)

ANGLES = {"face": FACE_ANGLES, "hand": HAND_ANGLES, "foot": FOOT_ANGLES, "tail": TAIL_ANGLES}
CHECKS = {"face": FACE_CHECKS, "hand": {**HAND_CHECKS, **DETAIL_CHECKS},
          "foot": {**FOOT_CHECKS, **DETAIL_CHECKS},
          "tail": {**TAIL_CHECKS, **DETAIL_CHECKS}}


def kind_of(plan):
    kind = plan.get("kind", "face")
    require(kind in ANGLES, "Use face, hand, foot or tail for kind")
    return kind


def number(n, name, minimum=0):
    require(
        type(n) in (int, float) and math.isfinite(n) and n >= minimum,
        f"Expected a finite {name} >= {minimum}",
    )
    return n


def box(rect):
    require(isinstance(rect, list) and len(rect) == 4, "Use [x,y,width,height]")
    for v in rect:
        number(v, "coordinate", -math.inf)
    require(min(rect[2:]) > 0, "Box dimensions must be positive")
    return rect


def region_mask(spec, shape):
    """All coordinates on the original sheet, with right and bottom edges excluded."""
    h, w = shape
    x, y, dx, dy = box(spec["box"])
    require(
        all(type(v) is int for v in (x, y, dx, dy))
        and 0 <= x < x + dx <= w
        and 0 <= y < y + dy <= h,
        "Region outside sheet or noninteger box",
    )
    mask = np.zeros((h, w), bool)
    mask[y : y + dy, x : x + dx] = True
    if "polygon" in spec:
        points = spec["polygon"]
        require(
            len(points) >= 3
            and all(len(p) == 2 and 0 <= p[0] < w and 0 <= p[1] < h for p in points),
            "Invalid region polygon",
        )
        im = Image.new("1", (w, h))
        ImageDraw.Draw(im).polygon([tuple(p) for p in points], fill=1)
        mask &= np.asarray(im)
    require(mask.any(), "Empty reference region")
    return np.nonzero(mask)


def sample(image, frame, x, y):
    """Bilinear sampling with premultiplied alpha at reference pixel centers."""
    h, w = image.shape[:2]
    left, top, width, height = frame
    u = (x + 0.5 - left) * w / width - 0.5
    v = (y + 0.5 - top) * h / height - 0.5
    require(
        np.all((u >= -0.5) & (u < w - 0.5) & (v >= -0.5) & (v < h - 0.5)),
        "Region outside fixed portrait frame",
    )
    u, v = u.clip(0, w - 1), v.clip(0, h - 1)
    i, j = u.astype(int), v.astype(int)
    a = np.zeros(len(x))
    rgb = np.zeros((len(x), 3))
    for col, wx in [(i, 1 - u + i), (np.minimum(i + 1, w - 1), u - i)]:
        for row, wy in [(j, 1 - v + j), (np.minimum(j + 1, h - 1), v - j)]:
            pixel = image[row, col]
            weight = wx * wy * pixel[:, 3] / 255
            a += weight
            rgb += pixel[:, :3] * weight[:, None]
    return rgb / np.maximum(1e-10, a[:, None]), a >= 0.5


def stats(values, x, y):
    if not values.size:
        return {"n": 0, "mean": None, "p95": None, "max": None, "worst_xy": None}
    worst = values.argmax()
    return {
        "n": len(values),
        "mean": float(values.mean()),
        "p95": float(np.percentile(values, 95)),
        "max": float(values[worst]),
        "worst_xy": [float(x[worst]), float(y[worst])],
    }


def compare(errors, valid, x, y, limit, flags, key):
    a, b = valid
    both = a & b
    result = {
        "expected": len(x),
        "lost": int((a & ~b).sum()),
        "added": int((~a & b).sum()),
        "missing": int((~b).sum()),
    }
    for label, e, ok in zip(("baseline", "candidate"), errors, valid):
        result[label] = stats(e[both], x[both], y[both])
        result[label]["all_visible"] = stats(e[ok], x[ok], y[ok])
    threshold = number(limit["max_mean"], "max_mean")
    increase = number(limit["max_increase"], "max_increase")
    minimum = number(limit.get("min_coverage", 1), "min_coverage")
    require(0 < minimum <= 1, "min_coverage must be in (0,1]")
    if not both.any() or min(a.mean(), b.mean(), both.mean()) + 1e-10 < minimum:
        flags.append(f"{key}: insufficient shared coverage")
    if result["lost"] > number(limit.get("max_lost", 0), "max_lost"):
        flags.append(f"{key}: new missing samples")
    if b.any() and result["candidate"]["all_visible"]["mean"] > threshold:
        flags.append(f"{key}: mean exceeds limit")
    if (
        "max_peak" in limit
        and b.any()
        and errors[1][b].max() > number(limit["max_peak"], "max_peak")
    ):
        flags.append(f"{key}: peak exceeds limit")
    if both.any():
        result["delta"] = result["candidate"]["mean"] - result["baseline"]["mean"]
        if result["delta"] > increase:
            flags.append(f"{key}: regression")
    return result


def profile(images, frame, spec, flags, key):
    """Compare an exposed edge, scanning rows for side edges and columns for the underside."""
    left, top, width, height = frame
    points = np.asarray(spec["points"], float)
    boundary = spec["edge"]
    require(boundary in ("right", "left", "bottom"), "Profile edge must be left, right or bottom")
    underside = boundary == "bottom"
    require(underside or "stop_y" not in spec, "stop_y applies only to a bottom edge")
    # Transpose the scan, then report the worst point in the original sheet coordinates.
    if underside:
        stop = number(spec.get("stop_y", top + height), "stop_y", -math.inf)
        require(top < stop <= top + height, "stop_y outside camera frame")
        left, top, width, height = top, left, height, width
    require(
        points.ndim == 2
        and points.shape[1] == 2
        and len(points) >= 2
        and np.isfinite(points).all()
        and (np.diff(points[:, 0 if underside else 1]) > 0).all(),
        "Trace bottom points in increasing x order" if underside else "Trace profile points in increasing y order",
    )
    if underside:
        points = points[:, ::-1]
        require((points[:, 0] < stop).all(), "Place stop_y below the entire bottom trace")
    y = np.arange(math.ceil(points[0, 1]), math.floor(points[-1, 1]) + 1)
    x = np.interp(y, points[:, 1], points[:, 0])
    require(
        len(y) > 0
        and np.all(
            (x > left)
            & (x < left + width)
            & (y + 0.5 >= top)
            & (y + 0.5 < top + height)
        ),
        "Trace outside camera frame",
    )
    errors, valid, traces = [], [], []
    for image in images:
        if underside:
            image = image.swapaxes(0, 1)
        h, w = image.shape[:2]
        j = ((y + 0.5 - top) * h / height - 0.5).clip(0, h - 1)
        a = j.astype(int)
        rows = (1 - j + a)[:, None] * image[a, :, 3] + (j - a)[:, None] * image[
            np.minimum(a + 1, h - 1), :, 3
        ]
        rows = rows >= 127.5
        if underside and "stop_y" in spec:
            # Exclude shoulders beneath the chin. A filled cut edge is still a failed scan.
            end = math.floor((stop - left) * w / width)
            require(end > 0, "Empty bottom scan")
            rows = rows[:, :end]
        if boundary != "left":
            rows = rows[:, ::-1]
            edge = rows.shape[1] - rows.argmax(axis=1)
        else:
            edge = rows.argmax(axis=1)
        ok = rows.any(axis=1) & ~rows[:, 0]
        if not np.all(ok):
            flags.append(f"{key}: clipped or missing outline")
        errors.append(abs(left + edge * width / w - x))
        traces.append((-1 if boundary == "left" else 1) * edge * width / w)
        valid.append(ok)
    stations = y
    if underside:
        x, y = y, x
    result = compare(errors, valid, x, y, spec, flags, key)
    if "arc" in spec and np.all(valid):
        arc = profile_curvature.compare(stations, *traces, spec["arc"])
        flags.extend(f"{key}: {issue}" for issue in arc["issues"])
        result["arc"] = arc
    return result


def features(view, source, images, flags, key, clay):
    frame = box(view.get("frame", [0, 0, source.shape[1], source.shape[0]]))
    result = {"regions": {}, "profiles": {}}
    require(view["regions"], f"{key}: supply registered features")
    for name, spec in view["regions"].items():
        label = f"{key}/{name}"
        y, x = region_mask(spec, source.shape[:2])
        target = source[y, x]
        require(
            (target[:, 3] >= 128).all(),
            f"{label}: exclude transparent reference pixels",
        )
        rgb, valid = zip(*(sample(im, frame, x, y) for im in images))
        errors = [abs(c - target[:, :3]).mean(axis=1) for c in rgb]
        entry = compare(errors, valid, x, y, spec, flags, label)
        if "light" in spec:
            light = spec["light"]
            threshold = np.asarray(light["min_rgb"], float)
            require(
                threshold.shape == (3,)
                and np.all((threshold >= 0) & (threshold <= 255)),
                "Invalid min_rgb",
            )
            n = int((target[:, :3] >= threshold).all(axis=1).sum())
            hits = [
                int(((c >= threshold).all(axis=1) & ok).sum())
                for c, ok in zip(rgb, valid)
            ]
            entry["light"] = {"reference": n, "baseline": hits[0], "candidate": hits[1]}
            if abs(hits[1] - n) > number(light["max_difference"], "max_difference"):
                flags.append(f"{label}: light area changed")
        result["regions"][name] = entry
    for name, spec in view.get("profiles", {}).items():
        bottom = spec["edge"] == "bottom"
        require(
            all(
                (0 <= x < source.shape[1] and 0 <= y <= source.shape[0]) if bottom else
                (0 <= x <= source.shape[1] and 0 <= y < source.shape[0])
                for x, y in spec["points"]
            ),
            "Trace outside reference",
        )
        result["profiles"][name] = profile(images, frame, spec, flags, f"{key}/{name}")
        if bottom or "arc" in spec:
            result["profiles"][name]["clay"] = profile(clay, frame, spec, flags, f"{key}/{name}/clay")
    return result


def landmarks(view, coords, size, shape, flags, key):
    left, top, w, h = box(view.get("frame", [0, 0, shape[1], shape[0]]))
    distances = {}
    for name, spec in view["landmarks"].items():
        ref = np.asarray(spec["xy"], float)
        require(
            ref.shape == (2,)
            and np.isfinite(ref).all()
            and 0 <= ref[0] < shape[1]
            and 0 <= ref[1] < shape[0]
            and left <= ref[0] < left + w
            and top <= ref[1] < top + h,
            "Landmark outside reference",
        )
        item = {}
        for label, data in zip(("baseline", "candidate"), coords):
            point = np.asarray(data[key][name], float)
            require(
                point.shape == (2,) and np.all((point >= 0) & (point < size)),
                "Landmark outside capture",
            )
            delta = [left, top] + (point + 0.5) * [w, h] / size - 0.5 - ref
            item[label] = {
                "offset": delta.tolist(),
                "distance": float(np.linalg.norm(delta)),
            }
        if item["candidate"]["distance"] > number(spec["max_px"], "max_px"):
            flags.append(f"{key}/{name}: landmark displaced")
        distances[name] = item
    return distances


def meets_head_target(score):
    return 100 * (score["union"] - score["intersection"]) <= LIMITS["face"][0] * score["union"]


def silhouette(view, source, captures, directory, flags, key, kind, tail_masks=None, *, bare_head=False):
    """Use one reference grid for both exports. Only integer counts decide the gate."""
    left, top, width, height = box(view.get("frame", [0, 0, source.shape[1], source.shape[0]]))
    w, h = round(width), round(height)
    require(min(w, h) > 0, f"{key}: empty silhouette frame")
    spec = view.get("silhouette", {})
    require(isinstance(spec, dict) and not set(spec) - {"mask", "bounds", "reason"},
            f"{key}: invalid silhouette settings. The threshold is fixed.")
    summary = {}
    if "mask" in spec:
        path = directory / spec["mask"]
        with Image.open(path) as mask:
            require(mask.mode in ("1", "L") and mask.size == (w, h),
                    f"{key}: use a grayscale silhouette mask at reference frame size")
            ref = np.asarray(mask.convert("L")) >= 128
        summary["mask_sha256"] = sha(path)
    else:
        require(0 <= left and 0 <= top and left + width <= source.shape[1]
                and top + height <= source.shape[0],
                f"{key}: supply a silhouette mask for a padded frame")
        # Sample the registered portion of a transparent reference sheet.
        alpha = Image.fromarray(source[:, :, 3])
        ref = np.asarray(alpha.resize((w, h), Image.Resampling.BILINEAR,
                                      box=(left, top, left + width, top + height))) >= 128
    x, y, dx, dy = box(spec.get("bounds", [0, 0, w, h]))
    require(all(type(v) is int for v in (x, y, dx, dy)) and 0 <= x < x + dx <= w
            and 0 <= y < y + dy <= h, f"{key}: invalid silhouette bounds")
    if "bounds" in spec:
        require(isinstance(spec.get("reason"), str) and spec["reason"].strip(),
                f"{key}: document where the reference ends")
    window = np.s_[y:y + dy, x:x + dx]
    expected = ref[window]
    require(expected.any() and not expected.all(),
            f"{key}: empty or opaque reference. Supply an isolated silhouette mask")
    if tail_masks is not None:
        tail_masks[key] = expected.copy()
    summary["reference_pixels"] = int(expected.sum())
    for finish, images in captures.items():
        scores = summary[finish] = {}
        for label, image in zip(("baseline", "candidate"), images):
            alpha = Image.fromarray(image[:, :, 3])
            actual = np.asarray(alpha.resize((w, h), Image.Resampling.BILINEAR))[window] >= 128
            intersection = int(np.count_nonzero(actual & expected))
            union = int(np.count_nonzero(actual | expected))
            scores[label] = dict(intersection=intersection, union=union, iou=intersection / union)
            if label == "candidate":
                if bare_head and not meets_head_target(scores[label]):
                    flags.append(f"{key}/{finish}: bare head IoU {intersection / union:.4%} "
                                 f"({intersection}/{union}) must reach {100 - LIMITS['face'][0]}%")
                elif evaluate(kind, intersection, union)["status"] == "repair":
                    flags.append(f"{key}/{finish}: silhouette IoU {intersection / union:.4%} "
                                 f"({intersection}/{union}) must exceed {100 - LIMITS[kind][1]}%")
    return summary


def measure(plan, baseline, candidate):
    config = read(plan)
    photos = config["cameras"]
    views = config["views"]
    kind = kind_of(config)
    bare_head = kind == "face" and config.get("stage") == "bare_head"
    require(set(ANGLES[kind]) <= set(photos), f"Include all seven {kind} angles")
    if kind != "face":
        require(isinstance(config.get("subject"), str) and config["subject"].strip(),
                "Name the individual hand, foot or tail in subject")
        for key, view in views.items():
            require(view.get("landmarks") and view.get("profiles"),
                    f"{key}: include held-out landmarks and silhouette profiles")
    if kind == "tail":
        require(set(views) == set(photos), "Register every tail angle, including all seven required views")
        for key, view in views.items():
            require("bounds" not in view.get("silhouette", {}),
                    f"{key}: include the complete isolated tail, from root through tip")
    require(views and set(views) <= set(photos), "Register at least one matching view")
    unmatched = config.get("visual_only", {})
    require(isinstance(unmatched, dict) and set(unmatched) == set(photos) - set(views)
            and all(isinstance(s, str) and s.strip() for s in unmatched.values()),
            "Register every matched camera and explain each unmatched angle in visual_only")
    require(len(set(photos.values())) == len(photos), "Camera file stems must differ")
    result = {"plan_sha256": sha(plan), "captures": {}, "views": {}, "flags": []}
    need_points = any(v.get("landmarks") for v in views.values())
    for label, folder in (("baseline", baseline), ("candidate", candidate)):
        files = result["captures"][label] = {}
        model = folder / config["model"]
        require(model.is_file() and model.stat().st_size, f"{folder}: missing or empty model")
        files["model"] = sha(model)
        if need_points:
            files["landmarks"] = sha(folder / "landmarks.json")
    tail_masks = {} if kind == "tail" else None
    for key, stem in photos.items():
        images, clay = [], []
        size = None
        for label, folder in (("baseline", baseline), ("candidate", candidate)):
            for suffix in (".png", "-clay.png"):
                file = folder / (stem + suffix)
                result["captures"][label][stem + suffix] = sha(file)
                with Image.open(file) as im:
                    require(
                        im.mode == "RGBA" and (size is None or im.size == size),
                        f"{file}: expected registered, equal-size RGBA views",
                    )
                    size = im.size
                    a = np.asarray(im)
                    require((a[:, :, 3] >= 128).any(), f"{file}: blank capture")
                    if suffix == ".png":
                        images.append(a)
                    else:
                        clay.append(a)
        if key == "front" and kind == "face" and "painted_symmetry" in config:
            filename = stem + "-raw.png"
            alignment = painted_symmetry.compare(
                config["painted_symmetry"], baseline / filename, candidate / filename, size
            )
            result["painted_symmetry"] = alignment
            result["flags"].extend("front paint: " + flag for flag in alignment["flags"])
        if key not in views:
            continue
        view = views[key]
        reference = plan.parent / view["source"]
        with Image.open(reference) as im:
            source = np.asarray(im.convert("RGBA"))
        row = features(view, source, images, result["flags"], key, clay)
        row["silhouette"] = silhouette(view, source, {"paint": images, "clay": clay},
                                       plan.parent, result["flags"], key, kind, tail_masks,
                                       bare_head=bare_head)
        if view.get("landmarks"):
            coords = [read(p / "landmarks.json") for p in (baseline, candidate)]
            row["landmarks"] = landmarks(
                view, coords, size, source.shape, result["flags"], key
            )
        row["reference_sha256"] = sha(reference)
        result["views"][key] = row
    if kind == "tail":
        result["opposing"] = {}
        for first, second in TAIL_PAIRS:
            a, b = (tail_masks[k] for k in (first, second))
            require(a.shape == b.shape, f"Register {first} and {second} at one scale on equal frames")
            b = np.fliplr(b)
            score = evaluate(kind, int((a & b).sum()), int((a | b).sum()), opposing=True)
            result["opposing"][first + "/" + second] = score
            if score["status"] == "conflict":
                result["flags"].append(f"{first}/{second}: opposing tail references conflict")
    result["visual_only"] = unmatched
    result["minimum_iou"] = min(
        row["silhouette"][finish]["candidate"]["iou"]
        for row in result["views"].values() for finish in ("paint", "clay")
    )
    if kind != "face":
        result.update(kind=kind, subject=config["subject"])
    result["checks"] = CHECKS[kind]
    if bare_head:
        result["checks"] = dict(
            FACE_CHECKS,
            head_base="Compare the bare sculpt directly to all four 2D views in clay and paint. "
                      "Reject identity drift even when the outline passes.",
            attachments="Inspect the exposed scalp, ear roots, jaw, neck and nape. "
                        "Check for caps, baked hair shadows and gaps before styling.",
        )
    result["review_id"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()
    return result


def verify(result, notes):
    require(
        result["review_id"] == notes.get("review_id"),
        "Evidence changed. Reinspect the current captures.",
    )
    kind = result.get("kind", "face")
    cases = {k: {"require_pass": kind == "tail" and k in TAIL_JOIN_CHECKS} for k in CHECKS[kind]}
    issues = result["flags"] + findings(cases, notes["checks"])
    require(not issues, f"{kind.title()} review incomplete. " + " | ".join(issues))


def report_file(result):
    return result.get("kind", "face") + "-report.json"


def notes_file(result):
    return result.get("kind", "face") + "-notes.json"


def verify_saved(plan, baseline, candidate, notes, asset_sha=None, *, bare_head=None,
                 subject=None, body_history=None, focused=None):
    """Use the same head-first verification for standalone exports and Godot."""
    config = read(plan)
    is_face = kind_of(config) == "face"
    if bare_head is not None or focused is not None:
        require(is_face and asset_sha, "Head review options require a face and a delivery asset")
    if is_face and asset_sha:
        if focused is not None:
            require(isinstance(focused, str) and focused.strip() and bare_head is None,
                    "Explain the limited review separately from full head approval")
        else:
            from bare_head import verify_pair
            require(bare_head is not None, "Supply bare_head history with --bare-head before styled review")
            verify_pair(bare_head, subject, asset_sha, plan, candidate, body_history)
    result = measure(plan, baseline, candidate)
    require(
        read(candidate / report_file(result)) == result,
        "Stale report. Rebuild the report and inspect the new evidence.",
    )
    if asset_sha is not None:
        require(
            result["captures"]["candidate"]["model"] == asset_sha,
            "Review model differs from the delivered asset. Recapture the saved model.",
        )
    observations = read(notes)
    verify(result, observations)
    if bare_head is not None:
        for key in ("identity", "head_base", "curvature", "jawline", "attachments"):
            require(observations["checks"][key]["decision"] == "pass",
                    f"Unresolved {key} on delivered head")
    return result["review_id"]


def verify_release(study, face_names, directory, capture, limb_kinds=None):
    """Require one independent verified study per declared face, hand, foot or tail."""
    if capture.get("draft"):
        return
    require("anatomy" in study, "Declare anatomy in the study. Use {} for objects without faces, hands, feet or tails.")
    links = study.get("portrait_reviews", {})
    require(
        isinstance(links, dict) and set(links) == face_names,
        "Supply portrait_reviews for every face in anatomy. See references/faces.md.",
    )
    limb_kinds = limb_kinds or {}
    limbs = study.get("limb_reviews", {})
    require(isinstance(limbs, dict) and set(limbs) == set(limb_kinds),
            "Supply limb_reviews for each hand, foot and tail in anatomy.")
    require(not face_names.intersection(limb_kinds), "Use a distinct name for each anatomical part")
    used = set()
    for name, paths in {**links, **limbs}.items():
        require(isinstance(paths, dict), f"{name}: supply plan, baseline and candidate paths")
        plan, baseline, candidate = (
            directory / paths[key] for key in ("plan", "baseline", "candidate")
        )
        require(capture.get("asset_sha"), "Missing final asset digest.")
        config = read(plan)
        kind = kind_of(config)
        require(kind == limb_kinds.get(name, "face"), f"{name}: wrong review kind")
        if kind != "face":
            require(config.get("subject") == name, f"{name}: reused another limb's review")
        options = {}
        if kind == "face":
            scope = study.get("static_review", {})
            if scope.get("scope") == "focused" and "bare_head" not in paths:
                options["focused"] = scope.get("reason", "")
            else:
                require(isinstance(paths.get("bare_head"), str) and paths["bare_head"].strip(),
                        f"{name}: supply bare_head history before styled review")
                options.update(bare_head=directory / paths["bare_head"], subject=name,
                               body_history=directory / "static-reviews")
        review_id = verify_saved(
            plan, baseline, candidate, candidate / (kind + "-notes.json"), capture["asset_sha"],
            **options,
        )
        require(review_id not in used, f"{name}: reused another face's review")
        used.add(review_id)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--verify", type=Path, metavar="NOTES")
    parser.add_argument("--asset", type=Path, help="Verify against the exact delivered model file")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--bare-head", type=Path, help="Hair-free head history and delivery captures")
    mode.add_argument("--focused", metavar="REASON", help="Limited face check only, no styling approval")
    args = parser.parse_args()
    try:
        require(not args.asset or args.verify, "Use --asset with --verify")
        require(args.bare_head is None and args.focused is None or args.asset,
                "Use --bare-head or --focused with --verify and --asset")
        if args.verify:
            token = verify_saved(
                args.plan, args.baseline, args.candidate, args.verify,
                sha(args.asset) if args.asset else None,
                bare_head=args.bare_head, focused=args.focused,
                body_history=args.asset.parent / "static-reviews" if args.asset else None,
            )
            if args.focused is not None:
                print("Focused check only. No full head approval.", args.focused, token)
            elif not args.asset:
                print("Verified local observations only. No delivery approval.", token)
                if read(args.plan).get("stage") == "bare_head":
                    print("Single revision only. Run bare_head.py on the complete history before styling.")
            else:
                print("Verified", kind_of(read(args.plan)), "delivery", token)
        else:
            result = measure(args.plan, args.baseline, args.candidate)
            output = args.candidate / report_file(result)
            save(output, result)
            print(output, result["review_id"])
            for view, row in result["views"].items():
                for finish in ("paint", "clay"):
                    scores = row["silhouette"][finish]
                    print(view, finish, "IoU", f"{scores['baseline']['iou']:.4%}",
                          "->", f"{scores['candidate']['iou']:.4%}")
                for metric in ("regions", "profiles"):
                    for name, values in row[metric].items():
                        before, after = values["baseline"], values["candidate"]
                        print(
                            view,
                            metric,
                            name,
                            before["mean"],
                            "->",
                            after["mean"],
                            "n",
                            after["n"],
                        )
            require(
                not result["flags"], "Repair and retest. " + " | ".join(result["flags"])
            )
            print("Numerical checks passed. Visual review still required.")
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        IndexError,
        OverflowError,
    ) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
