"""Verify the separate hair-free head history before styling and on the delivered asset."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

from face_check import kind_of, measure, verify
from fit import read, require, sha
from reference_masks import LIMITS
from static_reviews import MINIMUM, NOTES


def matched_views(config):
    views = config["views"]
    require(kind_of(config) == "face" and config.get("stage") == "bare_head",
            "Use a dedicated bare_head face plan")
    require(config.get("subject", "").strip(), "Name the head in subject")
    for role, names in {"front": {"front"}, "rear": {"rear"},
                        "profile": {"left_profile", "right_profile"},
                        "three-quarter": {"left_three_quarter", "right_three_quarter"}}.items():
        require(names.intersection(views), f"Missing registered hair-free {role} reference")
    for key, view in views.items():
        require(view.get("landmarks") and view.get("profiles") and view.get("regions"),
                f"{key}: register held-out landmarks, profiles and local regions")
        require("bounds" not in view.get("silhouette", {}),
                f"{key}: include the complete bare head and neck")
    return views


def pixels(path):
    with Image.open(path) as im:
        return hashlib.sha256(im.convert("RGBA").tobytes()).digest()


def check_result(folder, report, views):
    notes = read(folder / "face-notes.json")
    verify(report, notes)
    for key, note in notes["checks"].items():
        require(note["decision"] == "pass", f"{folder}: unresolved {key}")
    for key in views:
        for finish in ("paint", "clay"):
            score = report["views"][key]["silhouette"][finish]["candidate"]
            require(100 * (score["union"] - score["intersection"]) <= LIMITS["face"][0] * score["union"],
                    f"{folder}: {key} {finish} misses the face target")
    return report["review_id"]


def assess(root, subject=None, asset_sha=None, body_history=None):
    plan, baseline = root / "plan.json", root / "000"
    config = read(plan)
    views = matched_views(config)
    require(subject is None or config["subject"] == subject, "Bare head belongs to another face")
    folders = sorted((p for p in root.iterdir() if p.is_dir() and p.name.isdecimal()),
                     key=lambda p: int(p.name))
    require(len(folders) > MINIMUM, f"Need 000 plus {MINIMUM} separate bare-head revisions")
    models, renders, critiques = set(), set(), set()

    def clay_set(folder):
        return tuple(pixels(folder / (config["cameras"][key] + "-clay.png")) for key in views)

    for index, folder in enumerate(folders):
        require(folder.name == f"{index:03}", f"Expected head revision {index:03}")
        model = folder / config["model"]
        require(model.is_file() and model.stat().st_size, f"{folder}: missing saved head")
        digest = sha(model)
        require(digest not in models, f"{folder}: reused model")
        models.add(digest)
        clay = clay_set(folder)
        require(len(set(clay)) == len(views), f"{folder}: duplicate clay angles")
        require(clay not in renders, f"{folder}: no change to registered clay")
        renders.add(clay)
        if not index:
            continue
        result = measure(plan, baseline, folder)
        require(result == read(folder / "face-report.json"), f"{folder}: stale head report")
        notes = read(folder / "critique.json")
        require(notes.get("review_id") == result["review_id"], f"{folder}: stale critique")
        require(all(isinstance(notes.get(k), str) and notes[k].strip() for k in NOTES),
                f"{folder}: supply {', '.join(NOTES)}")
        critique = tuple(notes[k].strip() for k in NOTES)
        require(critique not in critiques, f"{folder}: repeated critique")
        critiques.add(critique)
    # A single sheet is fine, but each view needs its own source frame.
    frames = {(result["views"][key]["reference_sha256"], tuple(view.get("frame", [])))
              for key, view in views.items()}
    require(len(frames) == len(views), "Repeated hair-free reference frame")
    if body_history is not None:
        for body in body_history.glob("[0-9][0-9][0-9]/model.*"):
            require(sha(body) not in models, f"{body}: cannot count a body revision as a head revision")
    token = check_result(folder, result, views)
    if asset_sha is not None:
        delivery = root / "delivery"
        require(len(set(clay_set(delivery))) == len(views), "Duplicate delivery clay angles")
        saved = measure(plan, baseline, delivery)
        require(saved["captures"]["candidate"]["model"] == asset_sha,
                "Recapture the delivered asset with hair hidden")
        require(saved == read(delivery / "face-report.json"), "Stale hair-off delivery report")
        check_result(delivery, saved, views)
        require(read(delivery / "face-notes.json").get("bare_review_id") == token,
                "Compare the delivered head to the current verified bare revision")
    return dict(subject=config["subject"], revisions=len(critiques), bare_review_id=token,
                minimum_iou=result["minimum_iou"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--asset", type=Path, help="Also verify the hair-off delivery against this export")
    args = parser.parse_args()
    try:
        asset_sha = sha(args.asset) if args.asset else None
        print(json.dumps(assess(args.root, asset_sha=asset_sha), indent=2))
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
