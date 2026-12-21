"""Check ten distinct base revisions and recompute per-view errors from isolated masks."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image
from reference_masks import LIMITS, TAIL_ANGLES, TAIL_PAIRS, compare

MINIMUM = 10
VIEWS = ("front", "profile", "back")
MODES = ("paint", "clay")
NOTES = ("defect", "cause", "change", "comparison", "regression", "next")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    require(path.is_file() and path.stat().st_size, f"Missing or empty: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def plan(root):
    source = root / "plan.json"
    data = read(source)
    checks = data["checks"]
    require(isinstance(checks, dict) and checks, "Missing mask inventory")
    for key, kind in checks.items():
        require(key.isascii() and key.replace("-", "").isalnum() and kind in LIMITS,
                f"Invalid mask entry: {key}")
    for view in VIEWS:
        require(checks.get("body-" + view) == "body", f"Missing body-{view}")
    require(data["anatomy"] in ("humanoid", "custom"), "Specify anatomy")
    if data["anatomy"] == "humanoid":
        for view in ("front", "profile"):
            require(checks.get("face-" + view) == "face", f"Missing face-{view}")
        for side in ("left", "right"):
            for kind in ("hand", "foot", "finger", "toe"):
                for index in range(1, 6 if kind in ("finger", "toe") else 2):
                    prefix = f"{kind}-{side}-{index}-"
                    require(any(k.startswith(prefix) and v == kind for k, v in checks.items()),
                            f"Missing view for {prefix}")
    else:
        require(str(data.get("anatomy_notes") or "").strip(), "Document anatomy and absences")
    require(isinstance(data.get("hair"), bool), "Specify whether hair is present")
    if data["hair"]:
        for view in VIEWS:
            require(checks.get("hair-" + view) == "hair", f"Missing hair-{view}")
    # Leave signed legacy inventories intact. New plans declare the layers
    # independently, including a beard on a head without scalp hair.
    if "beard" in data:
        require(isinstance(data["beard"], bool), "Specify whether a beard is present")
        if data["beard"]:
            for view in ("front", "profile"):
                require(checks.get("beard-" + view) == "beard", f"Missing beard-{view}")
        for name, kind in checks.items():
            if kind == "beard" or name.startswith("beard-"):
                require(data["beard"] and kind == "beard",
                        f"Check the beard declaration and mask kind for {name}")
    # Existing tailless plans can omit tails. A partial or undeclared tail is never sufficient.
    tails = data.get("tails", 0)
    require(type(tails) is int and tails >= 0, "Specify a nonnegative tail count")
    required = {f"tail-{i}-{role.replace('_', '-')}" for i in range(1, tails + 1) for role in TAIL_ANGLES}
    require(all(checks.get(k) == "tail" for k in required), "Supply seven masks per tail")
    for name, kind in checks.items():
        if kind == "tail" or name.startswith("tail-"):
            require(kind == "tail" and any(name.startswith(f"tail-{i}-") for i in range(1, tails + 1)),
                    f"Check the declared tail count and mask kind for {name}")
    for i in range(1, tails + 1):
        for left, right in TAIL_PAIRS:
            with Image.open(root / "reference" / f"tail-{i}-{left}.png") as a, \
                 Image.open(root / "reference" / f"tail-{i}-{right}.png") as b:
                require(compare("tail", a, b, opposing=True)["status"] != "conflict",
                        f"Tail {i}: opposing {left}/{right} references conflict")
    hashes = [digest(source), digest(root / "registration.txt")]
    hashes.extend(digest(root / "reference" / (key + ".png")) for key in sorted(checks))
    return checks, hashlib.sha256("".join(hashes).encode()).hexdigest()


def evidence(folder):
    assets = list(folder.glob("model.*"))
    require(len(assets) == 1, f"{folder}: save one model.* asset")
    model = digest(assets[0])
    images = {}
    for name in ["sheet", "details", "wipe", "ids", "turn"] + [
            f"{view}-{mode}" for view in VIEWS for mode in MODES]:
        with Image.open(folder / (name + ".png")) as image:
            rgb = image.convert("RGB")
            require(any(lo != hi for lo, hi in rgb.getextrema()), f"Blank {folder}/{name}")
            images[name] = hashlib.sha256(rgb.tobytes()).hexdigest()
    renders = [images[f"{v}-{m}"] for v in VIEWS for m in MODES]
    require(len(set(renders)) == 6, f"{folder}: repeated views or material modes")
    return model, images


def assess(root):
    checks, registration = plan(root)
    folders = sorted((p for p in root.iterdir() if p.is_dir() and p.name.isdecimal()),
                     key=lambda p: int(p.name))
    models, renders, critiques = set(), set(), set()
    require(folders, "Missing baseline 000")
    for i, folder in enumerate(folders):
        require(folder.name == f"{i:03}", f"Expected {i:03}")
        model, images = evidence(folder)
        require(model not in models, f"{folder}: reused model")
        models.add(model)
        shots = tuple(images[f"{v}-{m}"] for v in VIEWS for m in MODES)
        require(shots not in renders, f"{folder}: unchanged captures")
        renders.add(shots)
        notes = read(folder / "review.json")
        require(notes["registration"] == registration and notes["model"] == model
                and notes["images"] == images, f"{folder}: stale evidence")
        critique = tuple(notes[k].strip() for k in NOTES)
        require(all(critique) and critique not in critiques, f"{folder}: missing or copied critique")
        critiques.add(critique)
    result = {"revisions": i, "minimum": MINIMUM, "model": model, "action": "continue critique"}
    if i < MINIMUM:
        return result
    scores, failures = {}, []
    for key, kind in sorted(checks.items()):
        for mode in MODES:
            name = f"{key}-{mode}"
            path = folder / "masks" / (name + ".png")
            require(notes["masks"][name] == digest(path), f"{name}: stale mask")
            with Image.open(root / "reference" / (key + ".png")) as a, Image.open(path) as b:
                score = compare(kind, a, b)
            scores[name] = score
            if score["status"] != "within_limit":
                failures.append(name)
    for key in ("identity", "anatomy", "contacts", "attachments", "surface", "reload"):
        if notes["visual"].get(key) is not True:
            failures.append(key)
    require(isinstance(notes["open"], list), "List unresolved defects")
    failures.extend(notes["open"])
    result.update(scores=scores, failures=failures,
                  action="repair" if failures else "verify specialist reports")
    return result


def release(directory, summary):
    """Check a full base or the recorded base of a derived costume or rig."""
    scope = summary.get("static_review")
    if scope is None:
        return  # Existing signed reviews and non-character studies.
    require(isinstance(scope, dict), "Expected static_review object")
    if scope.get("scope") == "focused":
        require(isinstance(scope.get("reason"), str) and scope["reason"].strip(),
                "Describe the limited repair or review")
        return
    require(scope.get("scope") in ("base", "derived"), "Expected base, derived or focused")
    result = assess(directory / "static-reviews")
    require(result["action"] == "verify specialist reports",
            f"Base review blocked: {result.get('failures') or result['action']}")
    expected = (summary["capture"]["asset_sha"] if scope["scope"] == "base"
                else scope["base_sha"])
    require(result["model"] == expected, "Reviewed base differs from selected asset")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--fingerprint", metavar="NNN", help="Print evidence hashes only")
    args = parser.parse_args()
    try:
        if args.fingerprint:
            require(args.fingerprint.isdecimal(), "Use a numbered folder")
            folder = args.root / args.fingerprint
            model, images = evidence(folder)
            print(json.dumps({"registration": plan(args.root)[1], "model": model, "images": images,
                                  "masks": {p.stem: digest(p) for p in (folder / "masks").glob("*.png")}},
                             indent=2))
            return
        result = assess(args.root)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    if result["action"] != "verify specialist reports":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
