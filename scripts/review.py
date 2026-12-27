"""Prepare the AI inspection, then verify the agent's findings before handoff."""
import argparse
import base64
import json
from pathlib import Path
import subprocess
import zipfile

import numpy as np
from PIL import Image

import attachments
import face_check
import fit
import gallery
import inspection
import scores
import static_reviews
import skin_check
import garment_check


def line_scan(region, mode, pixels, scale, threshold, mask=None):
    """Locate the first occupied edge in each source column or row."""
    x, y, w, h = (k * scale for k in region)
    part = pixels[y:y+h, x:x+w]
    visible = part[:, :, 3] >= 128 if mask is None else mask[y:y+h, x:x+w].copy()
    if threshold is not None:
        op, value = threshold
        fit.require(op in ("above", "below") and 0 <= value <= 255, "Invalid mask threshold")
        rgb = part[:, :, :3]
        visible &= (rgb.max(axis=2) > value if op == "above" else rgb.min(axis=2) < value)
    elif np.all(visible):
        raise ValueError(f"Opaque sample at {region}: provide a threshold or a wider region")
    fit.require(mode in ("top", "bottom", "left", "right"), "Unknown edge")
    if mode in ("left", "right"):
        visible = visible.T
    h, w = visible.shape
    # Group subpixel columns without losing tips in a supersampled render.
    occupied = visible.reshape(h, w//scale, scale).any(axis=2)
    if mode in ("top", "left"):
        first = occupied.argmax(axis=0) / scale
    else:
        first = (h - occupied[::-1].argmax(axis=0)) / scale
    first[~occupied.any(axis=0)] = np.nan
    return first


def compare(detail, source, render, scale, mask=None, prior=None):
    region = fit.box(detail.get("sample_box", detail["box"]), source.shape[1::-1])
    edge = detail["edge"]
    a = line_scan(region, edge, source, 1, detail.get("threshold"),
                  None if "threshold" in detail else mask)
    b = line_scan(region, edge, render, scale, detail.get("render_threshold"))
    older = None if prior is None else line_scan(region, edge, prior, scale, detail.get("render_threshold"))
    scan = scores.scan(a, b, older, region, edge in ("top", "bottom"))
    if scan:
        detail["score"] = scan
    both = np.isfinite(a) & np.isfinite(b)
    missing = int((np.isfinite(a) & ~np.isfinite(b)).sum())
    extra = int((np.isfinite(b) & ~np.isfinite(a)).sum())
    result = {"paired": int(both.sum()), "missing": missing, "extra": extra,
              "empty": int((~np.isfinite(a) & ~np.isfinite(b)).sum())}
    if "transition" in detail:
        depth = region[3] if edge in ("top", "bottom") else region[2]
        result["transition"] = attachments.measure(a, b, depth, detail["transition"])
    if not both.any():
        return dict(result, status="No Comparable Edge")
    diff = b[both] - a[both]
    gaps = np.abs(diff)
    largest = int(np.flatnonzero(both)[gaps.argmax()])
    x, y = region[:2]
    vertical = edge in ("top", "bottom")
    limit, mean_limit = detail.get("limit_px"), detail.get("mean_limit_px")
    fit.require(all(v is None or (np.isfinite(v) and v >= 0) for v in (limit, mean_limit)), "Invalid limit")
    status = "Unrated" if limit is None and mean_limit is None else "Within Tolerance"
    if (missing or extra or (limit is not None and gaps.max() > limit) or
            (mean_limit is not None and gaps.mean() > mean_limit)):
        status = "Review"
    if "transition" in result:
        if not result["transition"]["passed"]:
            status = "Review"
        elif status == "Unrated":
            status = "Within Tolerance"
    return dict(result, status=status, mean_px=float(gaps.mean()), p95_px=float(np.percentile(gaps, 95)),
                max_px=float(gaps.max()), worst_sample=int((x if vertical else y)+largest),
                worst_delta_px=float(b[largest]-a[largest]))


def load_pixels(path, media):
    digest = fit.sha(path)
    with Image.open(path) as img:
        mime = Image.MIME[img.format]
        fit.require(mime in ("image/png", "image/jpeg", "image/webp"), f"Use PNG, JPG or WebP: {path}")
        if digest not in media:
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            media[digest] = f"data:{mime};base64,{encoded}"
        return digest, np.asarray(img.convert("RGBA"))


def include_spin(directory, capture, media, audit, baseline):
    spin = capture.get("spin", {})
    frames = spin.get("frames", [])
    count = 36 if capture.get("draft") and directory.name != "baseline" else 180
    fit.require(len(frames) == count and spin.get("step") == 360 / count,
                "Missing or incomplete Spin. Recapture with --project and --godot.")
    w, h = spin["size"]
    motion = []
    for index, expected in enumerate(frames):
        path = directory / "spin" / f"{index:03}.webp"
        fit.require(path.is_file(), f"Missing {path.name} in spin. Recapture.")
        digest, pixels = load_pixels(path, media)
        fit.require(digest == expected, f"Spin {index}: frame changed. Recapture.")
        fit.require(pixels.shape[:2] == (h, w) and pixels[:, :, 3].any(),
                    f"Spin {index}: blank frame or wrong dimensions")
        audit.frame(index, pixels)
        if baseline:
            motion.append(baseline.turn(spin, index, pixels))
    return motion


def review(study_file, directory, verify=False, project=None, previous=None, local_only=False):
    study = fit.read(study_file)
    rig = fit.read(directory / "rig.json")
    capture = fit.read(directory / "capture.json")
    fit.require(fit.sha(study_file) == rig["study_sha"], "Study changed. Refit and capture.")
    fit.require(fit.sha(directory / "rig.json") == capture["rig_sha"], "Stale camera setup. Recapture.")
    scale = rig["render_scale"]
    fit.require([v["id"] for v in study["views"]] == list(rig["cameras"]), "Inconsistent view list")
    fit.require(capture["asset"] == rig["asset"] and capture["material"] == rig["material"],
                "Capture is for a different asset or material")
    baseline = scores.Baseline(previous, directory, rig) if previous else None
    media, views = {}, []
    audit = inspection.Inspection(directory, verify)
    for view in study["views"]:
        name = view["id"]
        cam = rig["cameras"][name]
        w, h = cam["size"]
        item = {"id": name, "label": view.get("label", name), "size": [w, h], "details": []}
        source = mask = None
        if "source" in cam:
            digest, sheet = load_pixels(Path(cam["source"]), media)
            fit.require(digest == cam["source_sha"], f"{name}: reference changed. Refit and capture.")
            x, y = cam["box"][:2]
            source = sheet[y:y+h, x:x+w]
            mask = inspection.outline(source, view.get("outline", study.get("defaults", {}).get("outline")))
            item.update(source=digest, offset=[x, y])
        for mode in ("clay", "paint"):
            f = f"{name}-{mode}.png"
            key, image = load_pixels(directory / f, media)
            fit.require(key == capture["files"][f], f"{f} changed. Recapture.")
            fit.require(image.shape[:2] == (h*scale, w*scale), f"{f} has wrong dimensions")
            fit.require(image[:, :, 3].max() > 0, f"{f} is blank")
            item[mode] = key
            if mode == "paint":
                render = image
            else:
                clay = image
        prior = None
        if baseline:
            f = f"{name}-paint.png"
            item["previous"], prior = load_pixels(baseline.root / f, media)
            fit.require(item["previous"] == baseline.capture["files"][f] and prior.shape == render.shape,
                        f"{name}: previous model capture changed or dimensions differ")
        studies = cam.get("studies", [])
        item["studies"] = []
        for study_ref in studies:
            digest, _ = load_pixels(Path(study_ref["source"]), media)
            fit.require(digest == study_ref["source_sha"], "Changed supplemental study")
            item["studies"].append(dict(name=study_ref["name"], box=study_ref["view_box"],
                                        inspect=study_ref["inspect"], art=digest, crop=study_ref["source_box"]))
        for spec in view.get("details", []):
            detail = dict(spec)
            fit.box(spec["box"], cam["size"])
            if "transition" in spec:
                fit.require("edge" in spec, f"{name}: a transition needs a registered edge")
                x, y, width, height = spec["box"]
                u, v, a, b = fit.box(spec.get("sample_box", spec["box"]), cam["size"])
                fit.require(x <= u and y <= v and u+a <= x+width and v+b <= y+height,
                            f"{name}: show the entire transition scan inside its detail crop")
            if "edge" in spec:
                fit.require(source is not None, f"{name} has no source for edge analysis")
                detail["measurement"] = compare(detail, source, render, scale, mask, prior)
                print(name, detail["name"], detail["measurement"])
            item["details"].append(detail)
        fit.require(cam.get("surface_checks", {}) == view.get("surface_checks", {}),
                    f"{name}: refit the surface checks before capture")
        scores.surfaces(view, item, capture, baseline.capture if baseline else None)
        scores.regions(source, mask, render, prior, item, scale)
        views.append(item)
        fit.require(len(studies) == len(view.get("studies", study.get("defaults", {}).get("studies", []))),
                    f"{name}: refit with all supplemental studies")
        audit.view(item, source, render, clay, mask, scale, rig["points"], studies)
    motion = include_spin(directory, capture, media, audit, baseline)
    audit.spin(capture["spin"], motion)
    audit.anatomy(study.get("anatomy", {}))
    audit.attachments(study.get("attachments", {}))
    title = study.get("title", "Model Review")
    if capture.get("project_version") and study.get("show_project_version"):
        title += " " + str(capture["project_version"])
    summary = {"title": title, "views": views,
               "capture": capture, "points": rig["points"], "scale": scale}
    inventory = garment_check.profile(study)
    fit.require(inventory == rig.get("garments"), "Refit the garment inventory")
    garment_sha = garment_check.inspect(directory, capture, inventory, audit)
    if garment_sha:
        summary["garment_evidence"] = garment_sha
    options = skin_check.profile(study)
    if options["required"] or options.get("absent"):
        fit.require(rig.get("skin") == options, "Refit the study for skin inspection")
        if options.get("absent"):
            fit.require(capture.get("skin", {}).get("absent") == options["absent"], "Recheck skin scope")
        else:
            fit.require(capture.get("skin", {}).get("frames"), "Missing skin captures")
    if "skin" in rig:
        fit.require(capture.get("skin"), "Recapture the skin inventory")
    evidence = skin_check.inspect(directory, capture, audit)
    if evidence:
        summary["skin_evidence"] = evidence
    if study.get("anatomy") or "static_review" in study:
        scope = study.get("static_review", {"scope": "base"})
        fit.require(isinstance(scope, dict), "Expected static_review object")
        summary["static_review"] = scope
    if baseline:
        summary.update(baseline=baseline.info, motion=motion)
    if not verify:
        fit.save(directory / "measurements.json", summary)
    template = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    data = json.dumps(dict(summary, media=media), allow_nan=False).replace("<", r"\u003c")
    content = template.replace("/*STUDY_DATA*/", data).encode("utf-8")
    dest = directory / "inspection.html"
    if verify:
        face_check.verify_release(study, audit.face_names, directory, capture, audit.limb_kinds)
        audit.verify(summary, content, project)
        if capture.get("draft"):
            print("Preview inspection passed. Bake and inspect the saved asset separately.")
            return
        static_reviews.release(directory, summary)
        dest = directory / "review.html"
    else:
        audit.prepare(content)
    pending = dest.with_suffix(".html.tmp")
    pending.write_bytes(content)
    pending.replace(dest)
    print(dest)
    if verify:
        gallery.finish(directory, project, dict(summary, media=media), local_only)


def archive_release(directory):
    """Do not leave an earlier deliverable in the new capture's handoff slot."""
    release = directory / "review.html"
    if not release.is_file():
        return
    previous = directory / "inspection.html"
    digest = fit.sha(release)
    fit.require(previous.is_file() and fit.sha(previous) == digest,
                "This folder contains a separate review.html. Capture into a new working folder.")
    folder = directory / "inspection" / "previous"
    folder.mkdir(parents=True, exist_ok=True)
    release.replace(folder / f"{digest}.html")
    viewer = directory / "viewer.html"
    if viewer.is_file():
        viewer.replace(folder / f"{digest}-viewer.html")


def run(args):
    path, directory = args.study.resolve(), args.out.resolve()
    fit.require(not args.verify or (args.project and not args.godot and not args.draft),
                "Verify with --project and --verify, without --godot or --draft")
    if args.package:
        fit.require(args.verify, "Use --package with --verify on the saved model.")
        inspection.check_packages(fit.read(directory / "capture.json"), args.project, args.package)
    standard = directory.parent / "baseline"
    if not args.baseline and directory != standard and (standard / "capture.json").is_file():
        args.baseline = standard
    if args.baseline:
        fit.require(args.baseline.resolve() != directory, "Use a separate directory to preserve the baseline")
    if args.godot:
        fit.require(directory != standard or not (directory / "capture.json").exists(),
                    "Preserve the baseline. Start a new revision in a separate parent folder.")
        fit.require(args.project and (args.project / "project.godot").is_file(), "Specify --project")
        fit.require(not (directory / "capture.json").exists() or
                    bool(fit.read(directory / "capture.json").get("draft")) == bool(args.draft),
                    "Save previews and final renders in separate folders")
        archive_release(directory)
        fit.run(path, directory)
        script = Path(__file__).resolve().with_name("capture.gd")
        cmd = [str(args.godot), "--path", str(args.project.resolve()), "--xr-mode", "off",
               "--fixed-fps", "60", "--resolution", "420x300", "--script", str(script), "--", str(directory)]
        if args.draft:
            cmd.append(args.draft)
        proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=args.timeout)
        print(proc.stdout, proc.stderr)
        fit.require(proc.returncode == 0 and not any(t in proc.stderr + proc.stdout for t in
                    ("SCRIPT ERROR:", "SHADER ERROR:", "ERROR:")), "Capture failed. Inspect Godot messages.")
    else:
        fit.require(not args.draft, "Set --godot to capture new renders")
    review(path, directory, args.verify, args.project, args.baseline, args.local_only)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("study", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("--godot", help="Godot 4 console executable for a fresh review")
    cli.add_argument("--project", type=Path)
    cli.add_argument("--draft", help="Trusted res:// sculpt implementing sculpt() and bake(0)")
    cli.add_argument("--baseline", type=Path, help="Prior capture directory with matching cameras and references")
    cli.add_argument("--verify", action="store_true", help="Check the inspection and release only a reviewed final asset")
    cli.add_argument("--local-only", action="store_true", help="Skip the project publication queue")
    cli.add_argument("--package", type=Path, action="append",
                     help="Check for the saved mesh bytes in a ZIP/APK or uncompressed file. Repeat per export.")
    cli.add_argument("--timeout", type=int, default=180)
    try:
        run(cli.parse_args())
    except (KeyError, TypeError, ValueError, OSError, subprocess.TimeoutExpired, zipfile.BadZipFile) as e:
        cli.error(str(e))
