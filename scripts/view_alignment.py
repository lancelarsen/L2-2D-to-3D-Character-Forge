"""Compare the source drawings with one another before fitting any geometry."""
import argparse
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path

from PIL import Image

from reference_masks import compare


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def inspect(path):
    """Use raw pixels in a common orthographic frame. No fitting or rescaling."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    views = data["views"]
    pairs = [("front", "rear")]
    if "opposite" in views:
        pairs.append(("profile", "opposite"))
    require(set(views) in ({"front", "profile", "rear"},
                           {"front", "profile", "rear", "opposite"}), "Need the three primary views")
    hashes = {}
    checks, hidden, failures = [], [], []
    panels, sizes = {}, {}
    for name, v in views.items():
        image = v["image"]
        if image not in hashes:
            file = path.parent / image
            hashes[image] = hashlib.sha256(file.read_bytes()).hexdigest()
            with Image.open(file) as im:
                sizes[image] = im.size
                im.verify()
        w, h = sizes[image]
        x0, x1 = v["bounds"]
        require(all(number(x) for x in (x0, x1, v["center"], v["top"], v["floor"]))
                and 0 <= x0 < v["center"] < x1 <= w
                and 0 <= v["top"] < v["floor"] < h, f"{name}: invalid framing")
        for prev, (sha, a, b) in panels.items():
            require(sha != hashes[image] or x0 >= b or x1 <= a, f"{prev}/{name}: reused panel")
        panels[name] = hashes[image], x0, x1
    heights = {n: v["floor"] - v["top"] for n, v in views.items()}
    height = heights["front"]

    def check(key, a, b, x, y, limit):
        delta = abs(x - y)
        row = dict(feature=key, views=[a, b], values=[x, y], delta=delta, tolerance=limit)
        checks.append(row)
        if delta > limit:
            failures.append(f"{key} {a}/{b}: {delta:.3f} exceeds {limit:.3f}")

    for a, b in combinations(views, 2):
        check("scale", a, b, heights[a], heights[b], .01 * height)
        # Baselines on the same sheet should line up even before registration.
        if panels[a][0] == panels[b][0]:
            check("baseline", a, b, views[a]["floor"], views[b]["floor"], .01 * height)

    def visible(feature, values):
        require(set(values) == set(views), f"{feature}: supply each view or explain occlusion")
        shown = {}
        for n, value in values.items():
            if isinstance(value, str) and value.strip():
                hidden.append(dict(feature=feature, view=n, reason=value))
            else:
                shown[n] = value
        require(len(shown) >= 2, f"{feature}: need two comparable measurements")
        return shown

    require(len(data["landmarks"]) >= 3, "Need independent upper, middle and lower landmarks")
    coverage = dict.fromkeys(views, 0)
    opposed = 0
    for key, values in data["landmarks"].items():
        points = visible(key, values)
        for n, point in points.items():
            v = views[n]
            require(isinstance(point, list) and len(point) == 2 and all(map(number, point))
                    and v["bounds"][0] <= point[0] < v["bounds"][1]
                    and 0 <= point[1] < sizes[v["image"]][1], f"{key}/{n}: invalid point")
            coverage[n] += 1
        for a, b in combinations(points, 2):
            check(key + " height", a, b, views[a]["floor"] - points[a][1],
                  views[b]["floor"] - points[b][1], .01 * height)
        for a, b in pairs:
            if a in points and b in points:
                opposed += 1
                check(key + " lateral", a, b, points[a][0] - views[a]["center"],
                      views[b]["center"] - points[b][0], .01 * height)
    require(min(coverage.values()) >= 3 and opposed, "Insufficient shared landmarks")

    require(data["widths"], "Supply an opposing silhouette span")
    for key, values in data["widths"].items():
        require(tuple(sorted(values)) in [tuple(sorted(p)) for p in pairs],
                f"{key}: never compare width to depth")
        a, b = values
        x, y = values[a], values[b]
        require(all(number(w) and 0 < w <= views[n]["bounds"][1] - views[n]["bounds"][0]
                    for n, w in values.items()), f"{key}: invalid width")
        check(key + " width", a, b, x, y, max(2, .05 * max(x, y)))

    for key, values in data.get("counts", {}).items():
        items = visible(key, values)
        require(all(type(v) is int and v >= 0 for v in items.values()), f"{key}: invalid count")
        for a, b in combinations(items, 2):
            check(key + " count", a, b, items[a], items[b], 0)

    # A single profile has no opposing mask, but still defines the 3D depth target.
    targets = {}
    for name, view in views.items():
        if "mask" not in view:
            require(not any(name in pair for pair in pairs), f"{name}: missing comparison mask")
            continue
        file = view["mask"]
        buf = path.parent / file
        hashes[file] = hashlib.sha256(buf.read_bytes()).hexdigest()
        with Image.open(buf) as im:
            require(im.mode in ("1", "L"), "Use isolated grayscale masks")
            require(im.getbbox() is not None and im.getextrema()[0] == 0,
                    f"{name}: mask needs a foreground and black background")
            targets[name] = im.copy()
    silhouettes = {}
    for a, b in pairs:
        result = compare(data.get("kind", "body"), targets[a], targets[b], opposing=True)
        silhouettes[f"{a}/{b}"] = result
        if result["status"] == "conflict" or result["error_percent"] >= result["exclusive_limit_percent"]:
            failures.append(f"{a}/{b} outline needs reconciliation ({result['status']})")

    for field in ("camera", "pose", "handedness", "layers", "oblique"):
        note = data["review"][field]
        require(isinstance(note, str) and note.strip(), f"Missing visual review: {field}")
    return dict(status="repair" if failures else "ready_for_recheck", issues=failures,
                manifest_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                inputs=hashes, measurements=checks, silhouettes=silhouettes, hidden=hidden,
                review=data["review"])


def verify(path, receipt):
    result = inspect(path)
    require(result["status"] == "ready_for_recheck", "Resolve the 2D conflicts first")
    require(result == json.loads(receipt.read_text(encoding="utf-8-sig")),
            "Reference inputs or measurements changed. Recheck the drawings.")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    out = parser.add_mutually_exclusive_group()
    out.add_argument("--save", type=Path)
    out.add_argument("--verify", type=Path)
    args = parser.parse_args()
    try:
        report = verify(args.manifest, args.verify) if args.verify else inspect(args.manifest)
        if args.save:
            with args.save.open("x", encoding="utf-8") as handle:
                json.dump(report, handle, indent=2)
        print(json.dumps(report if not (args.save or args.verify) else
                         {k: report[k] for k in ("status", "issues", "silhouettes")}, indent=2))
        raise SystemExit(int(bool(report["issues"])))
    except (ValueError, TypeError, KeyError, IndexError, OSError) as error:
        parser.error(str(error))
