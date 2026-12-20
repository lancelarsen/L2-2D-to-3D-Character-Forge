"""Verify the separate hair-free head history before styling and on the delivered asset."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

from face_check import box, kind_of, measure, meets_head_target, verify
from fit import read, require, sha
from static_reviews import MINIMUM, NOTES


ROLES = {"front": {"front"}, "rear": {"rear"},
         "profile": {"left_profile", "right_profile"},
         "three-quarter": {"left_three_quarter", "right_three_quarter"}}


def check_features(views):
    for key, view in views.items():
        require(view.get("landmarks") and view.get("profiles") and view.get("regions"),
                f"{key}: register held-out landmarks, profiles and local regions")
        require("bounds" not in view.get("silhouette", {}),
                f"{key}: include the complete head and neck")


def matched_views(config):
    views = config["views"]
    require(kind_of(config) == "face" and config.get("stage") == "bare_head",
            "Use a dedicated bare_head face plan")
    require(config.get("subject", "").strip(), "Name the head in subject")
    for role, names in ROLES.items():
        require(names.intersection(views), f"Missing registered hair-free {role} reference")
    check_features(views)
    return views


def pixels(path, frame=None):
    with Image.open(path) as im:
        if frame is not None:
            x, y, w, h = box(frame)
            # Compare the visible portion of padded frames without allocating the padding.
            crop = (max(0, x), max(0, y), min(im.width, x + w), min(im.height, y + h))
            require(crop[2] > crop[0] and crop[3] > crop[1], f"{path}: frame outside source")
            im = im.crop(crop)
        # Premultiply to ignore invisible RGB in transparent pixels.
        return im.size, hashlib.sha256(im.convert("RGBA").convert("RGBa").tobytes()).digest()


def artwork(plan, views):
    return {key: pixels(plan.parent / spec["source"], spec.get("frame"))
            for key, spec in views.items()}


def captures(config, keys, folder, art):
    """Reject repeated angles, copied artwork and reuse of a paint pass as clay."""
    batches = []
    for suffix in (".png", "-clay.png"):
        batch = tuple(pixels(folder / (config["cameras"][key] + suffix)) for key in keys)
        require(len(set(batch)) == len(keys), f"{folder}: duplicate capture angles ({suffix})")
        require(art.isdisjoint(batch), f"{folder}: artwork and renders must be independent")
        batches.append(batch)
    require(set(batches[0]).isdisjoint(batches[1]), f"{folder}: capture paint and clay separately")
    return batches


def check_result(folder, report, views):
    notes = read(folder / "face-notes.json")
    verify(report, notes)
    for key, note in notes["checks"].items():
        require(note["decision"] == "pass", f"{folder}: unresolved {key}")
    for key in views:
        for finish in ("paint", "clay"):
            score = report["views"][key]["silhouette"][finish]["candidate"]
            require(meets_head_target(score),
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
    art = set(artwork(plan, views).values())

    for index, folder in enumerate(folders):
        require(folder.name == f"{index:03}", f"Expected head revision {index:03}")
        model = folder / config["model"]
        require(model.is_file() and model.stat().st_size, f"{folder}: missing saved head")
        digest = sha(model)
        require(digest not in models, f"{folder}: reused model")
        models.add(digest)
        _, clay = captures(config, views, folder, art)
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
    require(len(art) == len(views), "Repeated hair-free reference frame")
    if body_history is not None:
        for body in body_history.glob("[0-9][0-9][0-9]/model.*"):
            require(sha(body) not in models, f"{body}: cannot count a body revision as a head revision")
    token = check_result(folder, result, views)
    if asset_sha is not None:
        delivery = root / "delivery"
        captures(config, views, delivery, art)
        saved = measure(plan, baseline, delivery)
        require(saved["captures"]["candidate"]["model"] == asset_sha,
                "Recapture the delivered asset with hair hidden")
        require(saved == read(delivery / "face-report.json"), "Stale hair-off delivery report")
        check_result(delivery, saved, views)
        require(read(delivery / "face-notes.json").get("bare_review_id") == token,
                "Compare the delivered head to the current verified bare revision")
    return dict(subject=config["subject"], revisions=len(critiques), bare_review_id=token,
                minimum_iou=result["minimum_iou"])


def verify_pair(root, subject, asset_sha, plan, candidate, body_history=None):
    """Require the verified construction study before accepting the restored portrait."""
    bare = read(root / "plan.json")
    styled = read(plan)
    name = styled.get("subject")
    require(isinstance(name, str) and name.strip() and (subject is None or name == subject),
            "Name the same face in subject on both plans")
    delivery = root / "delivery"
    if bare.get("naturally_hairless") is True:
        require(plan.resolve() == (root / "plan.json").resolve() and
                candidate.resolve() == delivery.resolve(),
                "Use the single unobstructed study and delivery for a naturally hairless subject")
        return assess(root, name, asset_sha, body_history)
    require(styled.get("stage") != "bare_head" and candidate.resolve() != delivery.resolve(),
            "Supply a separate restored portrait")
    views = styled["views"]
    for role, names in ROLES.items():
        require(names.intersection(views, bare["views"]), f"Missing matching styled {role} view")
    check_features(views)
    result = assess(root, name, asset_sha, body_history)
    require(styled.get("bare_review_id") == result["bare_review_id"],
            "Bind the styled plan to the current bare_review_id before fitting hair")
    base_art = artwork(root / "plan.json", bare["views"])
    styled_art = artwork(plan, views)
    shared = sorted(set(views).intersection(bare["views"]))
    same = {k for k in shared if base_art[k] == styled_art[k]}
    reasons = styled.get("unchanged_style_views", {})
    require(isinstance(reasons, dict) and set(reasons) == same and len(same) < len(shared)
            and all(isinstance(s, str) and s.strip() for s in reasons.values()),
            "Supply distinct matched 2D artwork. Explain unaffected angles in unchanged_style_views")
    base_frames, styled_frames = set(base_art.values()), set(styled_art.values())
    require(len(styled_frames) == len(views) and len(base_frames & styled_frames) == len(same),
            "Do not reuse reference frames across angles")
    art = base_frames | styled_frames
    hidden = captures(bare, shared, delivery, art)
    shown = captures(styled, shared, candidate, art)
    hidden_frames = set(hidden[0] + hidden[1])
    for batch in shown:
        for key, frame in zip(shared, batch):
            require(key in same or frame not in hidden_frames,
                    f"{key}: recapture the restored style separately in both paint and clay")
    return result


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
