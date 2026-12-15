"""Build a viewer from released reviews. Only the Sites workflow can deploy it."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import fit
import inspection

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "viewer"
PREFERENCES = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "l2-multiview-to-3d" / "sites.json"
SCHEMA = "l2-model-viewer/1"


def binding(project):
    if PREFERENCES.is_file():
        sites = fit.read(PREFERENCES)
        return next((settings for path, settings in sites.items()
                     if Path(path).is_absolute() and Path(path) == project.resolve()), None)
    return None


def queue_path(project):
    ident = hashlib.sha256(os.path.normcase(str(project.resolve())).encode()).hexdigest()[:24]
    return PREFERENCES.parent / ("pending-" + ident + ".json")


def save_queue(path, items):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)
    Path(f.name).replace(path)


def scheduled(project, site, complete):
    settings = binding(project)
    fit.require(settings and settings.get("after_verified_turn"), "No enabled publishing destination")
    manifest = fit.read(site / ".openai" / "hosting.json")
    fit.require(manifest["project_id"] == settings["project_id"], "Wrong Site for this project")
    path = queue_path(project)
    pending = fit.read(path) if path.exists() else {}
    if not pending:
        print("No model updates pending")
        return
    if complete:
        staged = fit.read(site / "dist" / "catalog.json")
        receipts = {item["id"]: item for item in staged["models"]}
        remaining = {key: v for key, v in pending.items()
                     if not v.get("staged") or v["staged"] != receipts.get(v["staged"]["id"])}
        save_queue(path, remaining)
        fit.require(not remaining, "A newer review is awaiting publication")
        print("Cleared matching updates for", settings["project_id"])
        return
    entries = []
    for job in pending.values():
        directory = Path(job["review"])
        fit.require(job["project_id"] == settings["project_id"]
                    and fit.sha(directory / "review.html") == job["digest"], "Review or destination changed")
        entries.append(directory)
    models = publish_files(site, entries, project)
    for job, item in zip(pending.values(), models):
        job["staged"] = item
    save_queue(path, pending)


def verified(directory, project):
    """Use the same signed-off snapshot for labels, renders and frame order."""
    plan = fit.read(directory / "inspection" / "plan.json")
    notes = fit.read(directory / "inspection" / "notes.json")
    page = (directory / "review.html").read_bytes()
    digest = hashlib.sha256(page).hexdigest()
    fit.require(digest == plan["comparison_sha256"] == notes["comparison_sha256"]
                and digest == fit.sha(directory / "inspection.html"), "Stale or changed review")
    fit.require(not plan["blockers"] and not inspection.findings(plan["checks"], notes["checks"]),
                "Unresolved inspection findings")
    marker = b"const data = "
    start = page.index(marker) + len(marker)
    data, _ = json.JSONDecoder().raw_decode(page[start:].decode("utf-8"))
    capture = data["capture"]
    fit.require(not capture["draft"] and capture == fit.read(directory / "capture.json"),
                "Expected the current saved model")
    fit.require(fit.sha(directory / "rig.json") == capture["rig_sha"], "Camera study changed")
    inspection.check_resources(capture, project)
    fit.require(len(capture["spin"]["frames"]) == 180 and capture["spin"]["step"] == 2,
                "Incomplete final turn")
    return data


def model(data, write, key=None, label=None, *, project=None):
    """Export current artwork, approved prompts, painted views and Spin."""
    c = data["capture"]
    name, _, group = data["title"].partition("|")
    slug = key or re.sub(r"[^a-z0-9]+", "-", Path(c["asset"]).stem.lower()).strip("-")
    fit.require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", slug) and
                not re.fullmatch(r"con|nul|prn|aux|com[0-9]|lpt[0-9]", slug), "Supply a simple --id")
    views, sheets, sources = [], [], {}

    def emit(digest, stem):
        uri = data["media"][digest]
        kind, payload = uri.split(",", 1)
        ext = {"data:image/png;base64": "png", "data:image/webp;base64": "webp",
               "data:image/jpeg;base64": "jpg"}[kind]
        raw = base64.b64decode(payload, validate=True)
        fit.require(hashlib.sha256(raw).hexdigest() == digest, "Image digest mismatch")
        return write(slug, f"{stem}.{ext}", digest, raw, uri)

    for view in data["views"]:
        ident = fit.ident(view["id"])
        if view.get("source") and view["source"] not in sources:
            sheets.append(emit(view["source"], f"art-{len(sheets)}"))
            sources[view["source"]] = len(sheets)-1
        fit.require(c["files"][ident + "-paint.png"] == view["paint"], "Unexpected model image")
        views.append(dict(id=ident, label=view["label"], src=emit(view["paint"], "view-" + ident)))
    fit.require(sheets, "A reference sheet is required")
    frames = [emit(h, f"turn-{i:03}") for i, h in enumerate(c["spin"]["frames"])]
    item = dict(id=slug, name=label or name.strip(), collection=re.sub(r"\s+\d+\.\d+\.\d+$", "", group.strip()),
                vertices=c["vertices"], triangles=c["triangles"], art=sheets, views=views, spin=frames)
    # Match the exact published sheet, even if the owner reorders the views
    # or later replaces a file under the same name.
    if project is not None:
        path = project / "viewer-prompts.json"
        if path.is_file():
            approved = fit.read(path)
            fit.require(isinstance(approved, dict), "Expected prompts keyed by artwork SHA-256")
            for digest, page in sources.items():
                if digest not in approved:
                    continue
                steps = approved[digest]
                fit.require(isinstance(steps, list) and steps and all(
                    isinstance(step, dict) and set(step) == {"title", "text"} and
                    all(isinstance(v, str) and v.strip() for v in step.values()) for step in steps
                ), "Each published prompt needs a title and text")
                item.setdefault("prompts", {})[str(page)] = steps
    return item


def pack_spin(folder, item):
    """Keep the first frame immediately visible. Serve the rest in small groups."""
    frames = item["spin"]
    for first in range(1, len(frames), 15):
        data, spans = bytearray(), []
        for i in range(first, min(len(frames), first + 15)):
            image = folder / f"turn-{i:03}.webp"
            raw = image.read_bytes()
            spans.append((i, len(data), len(raw)))
            data.extend(raw)
            image.unlink()
        name = f"spin-{first:03}.bin"
        (folder / name).write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()[:16]
        url = f"models/{item['id']}/{name}?v={digest}"
        for i, offset, length in spans:
            frames[i] = dict(pack=url, offset=offset, length=length)


def offline(directory, data, project=None):
    """Share the same UI offline, without a server, CDN or hosted account."""
    item = model(data, lambda slug, path, digest, raw, uri: uri, project=project)
    doc = (TEMPLATE / "index.html").read_text(encoding="utf-8")
    css = (TEMPLATE / "viewer.css").read_text(encoding="utf-8")
    js = (TEMPLATE / "viewer.js").read_text(encoding="utf-8")
    catalog = json.dumps({"models": [item]}, ensure_ascii=True).replace("<", "\\u003c")
    doc = doc.replace('<link rel="stylesheet" href="viewer.css">', "<style>" + css + "</style>")
    dest = directory / "viewer.html"
    pending = dest.with_suffix(".html.tmp")
    pending.write_text(doc.replace('<script src="viewer.js"></script>',
                                   "<script>window.gallery=" + catalog + ";\n" + js + "</script>"),
                       encoding="utf-8")
    pending.replace(dest)
    print("Local model viewer:", dest)


def finish(directory, project, data, local_only=False):
    offline(directory, data, project)
    if local_only:
        return
    site = binding(project)
    if site and site.get("after_verified_turn") and site.get("project_id"):
        path = queue_path(project)
        pending = fit.read(path) if path.exists() else {}
        pending[data["capture"]["asset"]] = dict(project_id=site["project_id"], review=str(directory.resolve()),
                                                digest=fit.sha(directory / "review.html"))
        save_queue(path, pending)
        print("End of turn: sync this verified model with the bound Codex Site",
              site["project_id"], "using references/publishing.md. Check the live version before reporting.")


def publish_files(site, entries, project, key=None, label=None):
    """Update only the selected IDs. Stage all assets before changing the gallery."""
    root = site.resolve()
    manifest = fit.read(root / ".openai" / "hosting.json")
    fit.require(manifest["static"]["directory"] == "dist" and manifest["project_id"], "Expected a static Site")
    target = root / "dist"
    fit.require(target.resolve() == target, "Use an ordinary dist directory")
    target.mkdir(exist_ok=True)
    index = target / "catalog.json"
    fit.require(index.is_file() or not any(target.iterdir()), "Refusing to replace an unrelated site")
    catalog = fit.read(index) if index.is_file() else {"schema": SCHEMA, "models": []}
    fit.require(catalog["schema"] == SCHEMA, "Unknown gallery schema")
    items = {m["id"]: m for m in catalog["models"]}
    with tempfile.TemporaryDirectory(dir=root) as temp:
        work = Path(temp)
        def write(slug, filename, digest, raw, uri):
            folder = work / slug
            folder.mkdir(exist_ok=True)
            # Transport encoding only. Preserve the source sheet and each exact Spin frame.
            if filename.startswith("view-") and filename.endswith(".png") and shutil.which("magick"):
                raw = subprocess.run(["magick", "png:-", "-strip", "-quality", "94", "webp:-"],
                                     input=raw, stdout=subprocess.PIPE, check=True).stdout
                fit.require(raw[8:12] == b"WEBP", "WebP encoding failed")
                filename = filename[:-4] + ".webp"
                digest = hashlib.sha256(raw).hexdigest()
            (folder / filename).write_bytes(raw)
            return f"models/{slug}/{filename}?v={digest[:16]}"

        updated = {}
        for directory in entries:
            item = model(verified(directory, project), write, key, label, project=project)
            slug = item["id"]
            fit.require(slug not in updated, "Duplicate model ID. Export individually with --id.")
            pack_spin(work / slug, item)
            updated[slug] = item
            items[slug] = item
        catalog["models"] = list(items.values())
        fit.save(work / "catalog.json", catalog)
        out = target / "models"
        fit.require(out.resolve() == out, "Do not follow a model directory link")
        out.mkdir(exist_ok=True)
        for slug in sorted(updated):
            dest = out / slug
            fit.require(dest.resolve() == dest, "Do not follow a model link")
            if dest.exists():
                dest.rename(work / (".old-" + slug))
            (work / slug).rename(dest)
        for file in ("viewer.js", "viewer.css", "index.html"):
            shutil.copyfile(TEMPLATE / file, target / file)
        (work / "catalog.json").replace(index)
    print("Prepared", ", ".join(sorted(updated)), "for Site", manifest["project_id"], "with", len(items), "models")
    return list(updated.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviews", nargs="*", type=Path)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--site", type=Path, help="Open static Sites checkout. Omit for local viewers.")
    parser.add_argument("--id", help="Stable URL slug for one model")
    parser.add_argument("--name", help="Public display name for one model")
    parser.add_argument("--binding", action="store_true", help="Read the local project publishing preference")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--sync", action="store_true", help="Stage queued reviews for the bound Site")
    action.add_argument("--complete", action="store_true", help="Clear staged reviews only after a verified deployment")
    args = parser.parse_args()
    if args.binding:
        print(json.dumps(binding(args.project)))
        return
    if args.sync or args.complete:
        if not args.site or args.reviews or args.id or args.name:
            parser.error("Use --sync or --complete with --site and --project only")
        scheduled(args.project, args.site, args.complete)
        return
    if not args.reviews or ((args.id or args.name) and (not args.site or len(args.reviews) != 1)):
        parser.error("Supply final review directories. Overrides apply to a single hosted model.")
    try:
        if args.site:
            publish_files(args.site, args.reviews, args.project, args.id, args.name)
        else:
            for directory in args.reviews:
                finish(directory, args.project, verified(directory, args.project))
    except (KeyError, ValueError, TypeError, OSError, subprocess.SubprocessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
