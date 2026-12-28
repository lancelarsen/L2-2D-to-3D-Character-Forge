"""Build visual evidence for the agent and check coverage before delivery.

The agent must inspect the images. Computed diagnostics never fill in a verdict.
"""
import hashlib
import mmap
import re
import zipfile
from io import BytesIO
from pathlib import Path

import fit
from reference_masks import TAIL_ANGLES
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def outline(source, settings):
    """Only use transparency or an explicitly calibrated plain backdrop."""
    alpha = source[:, :, 3] >= 128
    if settings is None:
        return alpha if alpha.any() and not alpha.all() else None
    fit.require(isinstance(settings, dict), "outline requires row_delta and border")
    margin = settings["border"]
    delta = settings["row_delta"]
    fit.require(type(margin) is int and 0 < 2 * margin < source.shape[1] and 0 < delta <= 255,
                "Invalid outline border or row_delta")
    rgb = source[:, :, :3].astype(np.int16)
    strips = np.concatenate((rgb[:, :margin], rgb[:, -margin:]), axis=1)
    background = np.median(strips, axis=1, keepdims=True)
    visible = alpha & (np.abs(rgb - background).max(axis=2) >= delta)
    # Suppress isolated background specks only in the diagnostic mask.
    mask = np.asarray(Image.fromarray(visible.astype(np.uint8)).filter(ImageFilter.MedianFilter(3))) > 0
    fit.require(mask.any() and not mask.all(), "Inspect the outline settings. No usable boundary.")
    return mask


def boundaries(art, model):
    """Report local outliers in source pixels without allowing a new alignment."""
    result = {}
    for name, a, b in (("left", art, model), ("right", art[:, ::-1], model[:, ::-1]),
                       ("top", art.T, model.T), ("bottom", art.T[:, ::-1], model.T[:, ::-1])):
        vis_a, vis_b = a.any(axis=1), b.any(axis=1)
        pairs = np.flatnonzero(vis_a & vis_b)
        row = {"paired": len(pairs), "missing": int((vis_a & ~vis_b).sum()), "extra": int((~vis_a & vis_b).sum())}
        if len(pairs):
            ds = (b.argmax(axis=1) - a.argmax(axis=1))[pairs]
            gaps = np.abs(ds)
            i = gaps.argmax()
            sign = -1 if name in ("bottom", "right") else 1
            row.update(mean_px=round(float(gaps.mean()), 2), p95_px=round(float(np.percentile(gaps, 95)), 2),
                       worst_sample=int(pairs[i]), worst_delta_px=sign * int(ds[i]))
        result[name] = row
    return result


def tile(image, size):
    scaled = image.resize(size, Image.Resampling.LANCZOS)
    bg = Image.new("RGB", size, "#211f25")
    bg.paste(scaled, mask=scaled.getchannel("A") if scaled.mode == "RGBA" else None)
    return bg


def grid(frames, columns):
    w, h = frames[0][1].size
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new("RGB", ((w + 6) * columns, (h + 26) * rows), "#141318")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for i, (label, img) in enumerate(frames):
        x, y = i % columns * (w + 6), i // columns * (h + 26)
        sheet.paste(img, (x, y + 22))
        draw.text((x + 4, y + 4), label, fill="#f4ca8d", font=font)
    return sheet


def panel(source, paint, clay, mask, scale, box):
    x, y, w, h = box
    ratio = min(480 / w, 800 / h, 4)
    size = max(1, round(w * ratio)), max(1, round(h * ratio))
    def crop(image, factor):
        return image.crop((x * factor, y * factor, (x+w) * factor, (y+h) * factor))

    model = tile(crop(paint, scale), size)
    geometry = tile(crop(clay, scale), size)
    if source is None:
        return grid([("Paint", model), ("Clay", geometry)], 2)
    artwork = tile(crop(source, 1), size)
    wipe = model.copy()
    wipe.paste(artwork.crop((0, 0, size[0] // 2, size[1])))
    panels = [("Artwork", artwork), ("Paint", model), ("Clay", geometry), ("Wipe 50%", wipe)]
    if mask is not None:
        panels.append(("Cyan art / orange model", crop(mask, 1).resize(size, Image.Resampling.NEAREST)))
    else:
        panels.append(("Overlay 50%", Image.blend(artwork, model, 0.5)))
    return grid(panels, 5 if size[0] <= 375 else 3)


def caption(image, score, study=False, surfaces=()):
    """Carry the same measurements on offline snapshots as in the interactive comparison."""
    text = "No matching baseline or usable reference edges. Inspect visually."
    if score and score.get("current"):
        kind = score["kind"]
        name = "mean shift" if score["change"] else "mean error"
        text = f"{kind}  |  {name} "
        if score.get("previous"):
            text += f"{score['previous']['mean']:.2f} to "
        text += f"{score['current']['mean']:.2f} {score['units']}  |  {score['count']} points"
        if "improvement" in score:
            change = score["improvement"]
            text += f"  |  {abs(change):.1f}% " + ("higher" if change < 0 else "lower" if change else "unchanged")
        elif score.get("previous"):
            text += "  |  zero baseline"
        text += f"  |  largest gap {score['current']['maximum']:.2f} px"
    if study and score:
        text = ("Camera crop only  |  " if score["change"] else "Registered main artwork only  |  ") + text
    font = ImageFont.load_default(size=15)
    lines = [text]
    for test in surfaces:
        def label(value):
            result = f"{value['hits']}/{value['count']}"
            if value.get("missing"):
                return result + f" ({value['missing']} missing)"
            if "mean" in value:
                result += f" (mean gap {value['mean']:.2f}, max {value['maximum']} px)"
            return result
        previous = label(test["previous"]) + " to " if test.get("previous") else ""
        status = "" if test["current"]["passed"] else "  |  REPAIR"
        grid = test["spec"].get("grid", "view")
        lines.append(f"{test['name']}  |  {grid} grid  |  {previous}{label(test['current'])}{status}")
    width = max(image.width, round(max(map(font.getlength, lines))) + 30)
    sheet = Image.new("RGB", (width, image.height + 37 + 21*len(surfaces)), "#141318")
    sheet.paste(image, ((width-image.width)//2, 0))
    draw = ImageDraw.Draw(sheet)
    for i, line in enumerate(lines):
        draw.text((10, image.height + 6 + 21*i), line, fill="#f4ca8d", font=font)
    return sheet


def check_resources(capture, project):
    resources = capture.get("resources", {})
    primary = capture["draft"].get("sculpt") or capture["asset"]
    digest = capture["draft"].get("script_sha") if capture["draft"] else capture.get("asset_sha")
    fit.require(digest and resources.get(primary) == digest, "Missing or inconsistent model hash. Recapture with --godot.")
    if capture["material"]:
        fit.require(capture.get("material_sha") and resources.get(capture["material"]) == capture["material_sha"],
                    "Missing or inconsistent material hash. Recapture with --godot.")
    for uri, expected in resources.items():
        fit.require(uri.startswith("res://"), "Expected a Godot resource")
        file = (project / uri[6:]).resolve()
        fit.require(project.resolve() in file.parents and file.is_file() and fit.sha(file) == expected,
                    f"{uri} changed or missing. Recapture and reinspect.")


def check_packages(capture, project, packages):
    """Confirm byte-preserving embedded meshes. Conversion needs a separate runtime check."""
    if not packages:
        return
    fit.require(not capture["draft"], "Verify packages against a saved model, never a preview.")
    check_resources(capture, project)
    relative = capture["asset"][6:]
    asset = (project / relative).read_bytes()
    fit.require(asset, "Empty model resource")
    for path in packages:
        if path.suffix.lower() in (".zip", ".apk"):
            with zipfile.ZipFile(path) as archive:
                names = [n for n in archive.namelist() if n in (relative, "assets/" + relative)]
                fit.require(len(names) == 1, f"{path}: expected one copy of {relative}")
                with archive.open(names[0]) as member:
                    match = member.read(len(asset)+1) == asset
        else:
            with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
                match = data.find(asset) >= 0
        fit.require(match, f"{path}: captured bytes absent. Check for an old build, conversion or compression.")
        print(f"{path}: contains captured {relative} ({capture['asset_sha']}).")


def check_bake(directory, capture, project):
    """Reject an old cast or changed sources in a paired, tagged bake."""
    preview = directory.parent / "preview" / "capture.json"
    if directory.name != "final" or capture["draft"] or not capture.get("parts") or not preview.is_file():
        return
    draft = fit.read(preview)
    if draft["asset"] != capture["asset"] or not draft["draft"]:
        return
    check_resources(draft, project)
    fit.require(draft["rig_sha"] == capture["rig_sha"] and draft.get("parts") == capture["parts"],
                "Saved part geometry or study differs from the preview. Recheck the sculpt and bake.")


FACE_ANGLES = ("front", "left_turn", "right_turn", "left_three_quarter", "right_three_quarter",
               "left_profile", "right_profile")

FACE_CHECKS = {
    "identity": "Compare age, expression, gaze and silhouette against the approved face at portrait and play scale. Verify shadow-free lighting in static views, orbit and playback. Reject dark bands that move across skin.",
    "structure": "Read the brow, cheeks, jaw and chin in clay. Compare depth and both profile outlines.",
    "curvature": (
        "Trace smooth arcs on both bare profiles, turns, crown, temples and nape. "
        "Record the worst local dent, turn and any unintended reversal against approved limits. "
        "Distinguish intentional features and occlusions. Recheck paint and clay after export."
    ),
    "jawline": (
        "Trace each jaw from below the ear through the angle to the chin and back into the throat. "
        "Compare bare profiles and turns in clay and paint with the drawing and the best approved pass. "
        "Record the worst view, any step, pinch or false shadow, and the result after export."
    ),
    "eyes": "Check each socket, lid, iris, pupil and catchlight from both sides. Look below the brow.",
    "nose": "Inspect bridge, tip, underside and nostril rims, or the corresponding snout or beak.",
    "mouth": "Trace the lip seam, corners, volume and chin transition. Look for doubled marks while turning.",
    "finish": "Follow pigment, markings and seams in neutral light. Check symmetry and preserve deliberate differences.",
    "head_base": "Show the head without hair against its study. Check the scalp, ear roots, jaw, neck and nape in clay and paint. Restore the style and compare the same views.",
    "attachments": "Inspect the hairline and attachments hidden and restored. Check roots, gaps and coverage.",
    "evidence": "Recheck the saved asset. Cite feature errors, missing coverage, fixes and the nearest good control.",
}


HAND_CHECKS = {
    "palm": "Trace the wrist and cuff into the palm. Compare the arch, heel, pads and thickness in clay.",
    "thumb": "Trace the thumb root, web, bends and pad. Verify side and opposition from both faces.",
    "digits": "Trace each separate digit from the knuckle arc through the bends. Inspect webs and gaps.",
    "sections": "Isolate every finger and thumb. Record shaft width and depth before, through and after each bend in neutral and the intended gesture. Reject unexplained thinning or swelling even when the outline passes.",
    "tips": "Check the edge view for pad volume, taper, nail beds, fingertip shape and ring seating.",
    "gesture": "Check the empty gesture, wrist line and contacts with props or effects hidden, then restored.",
}


HAND_ANGLES = ("palm", "back", "edge", "outer_edge", "palm_turn", "back_turn", "gesture")
FOOT_ANGLES = ("front", "rear", "outer", "inner", "above", "sole", "three_quarter")
TAIL_JOIN_CHECKS = {
    "root_profile": (
        "Trace the side outline from the body through the first tail bend. Check the exposed root "
        "and the dressed profile for a hump, dip or abrupt change in slope. Record the worst view "
        "and, for animation, the clip and phase."
    ),
    "garment_fit": (
        "Inspect each layer at the tail opening from the side, rear and three-quarter views. "
        "Check for bunching, a bulky rim, pinching or gaps at rest and through any delivered motion. "
        "Identify the layers checked or confirm that none crosses the root."
    ),
    "stitched_opening": (
        "Trace the fitted cutout and stitches around the entire hem of each layer, including the "
        "underside. In animated exports, check that the opening follows the tail base, the stitches "
        "stay sewn to the cloth and the fabric settles without pulling or clipping. Record the "
        "worst view and motion phase if applicable, or confirm no garment crosses this tail."
    ),
}
TAIL_CHECKS = {
    "root": "Check the attachment, emergence angle, skin continuity and clearance at the opening.",
    **TAIL_JOIN_CHECKS,
    "curve": "Trace the centerline and width at each bend from root to tip against the fixed pose.",
    "tip": "Compare taper, tip direction, spines, negative spaces and the reverse side.",
    "clearance": "Check the tail alone and attached, including clothing, legs, ground and self-contact.",
}
FOOT_CHECKS = {
    "ankle": "Follow the ankle through the heel. Check both transitions and any projecting bone or spur.",
    "structure": "Compare the arch, instep, heel volume and load-bearing surface from both sides and below.",
    "digits": "Count toes and trace each root, gap, bend, pad and nail or claw to its tip.",
    "contact": "Check actual support at heel strike, full load and toe-off. Verify the sole against the ground.",
    "layers": "Inspect exposed feet and repeat with footwear and cloth restored. Check clearance and attachment.",
}
DETAIL_CHECKS = {
    "finish": "Compare paint with clay. Look for seams, noisy highlights, missing detail and unintended asymmetry.",
    "evidence": "Record the worst feature, nearby control, changes and remaining uncertainty on the reopened asset.",
    "motion": "Inspect rest, the signature pose, intermediate bends and the return to rest. Identify untested motion.",
}


class Inspection:
    def __init__(self, directory, verify):
        self.directory = directory
        self.root = directory / "inspection"
        self.checking = verify
        self.cases = {}
        self.blockers = []
        self.thumbs = []
        self.areas = []
        self.face_names = set()
        self.limb_kinds = {}
        if not verify:
            self.root.mkdir(exist_ok=True)

    def sheet(self, key, image, **context):
        fit.require(key not in self.cases, f"Repeated inspection ID: {key}")
        file = f"{len(self.cases)+1:03}.png"
        score = context.get("score") or context.get("detail", {}).get("score")
        surfaces = context.get("detail", context).get("surfaces", [])
        for test in surfaces:
            if not test["current"]["passed"]:
                self.blockers.append(f"{key}: {test['name']} failed the visible surface check")
        if "degrees" not in context:
            image = caption(image, score, "study" in context, surfaces)
        stream = BytesIO()
        image.save(stream, format="PNG", compress_level=2)
        digest = hashlib.sha256(stream.getvalue()).hexdigest()
        path = self.root / file
        if self.checking:
            fit.require(path.is_file() and fit.sha(path) == digest, f"{key}: missing or changed inspection sheet")
        else:
            path.write_bytes(stream.getvalue())
        self.cases[key] = dict(image=file, sha256=digest, **context)

    def view(self, item, source, paint, clay, mask, scale, points, studies):
        name = item["id"]
        w, h = item["size"]
        art = Image.fromarray(source) if source is not None else None
        model, geometry = Image.fromarray(paint), Image.fromarray(clay)
        visible = paint[:, :, 3] >= 128
        shape = visible.reshape(h, scale, w, scale).any(axis=(1, 3))
        context = {"touches_border": bool(shape[[0, -1]].any() or shape[:, [0, -1]].any()),
                   "reference_fit": {k: v["status"] for k, v in points.items() if name in v["pixels"]},
                   "model_offset_px": {k: v["model_error_xy_px"][name] for k, v in points.items()
                                       if name in v.get("model_error_xy_px", {})}}
        if "score" in item:
            context["score"] = item["score"]
        if item.get("surfaces"):
            context["surfaces"] = item["surfaces"]
        overlay = None
        if mask is not None:
            context["outline"] = boundaries(mask, shape)
            colors = np.array([[33, 31, 37], [42, 205, 229], [249, 130, 78], [160, 158, 153]], dtype=np.uint8)
            overlay = Image.fromarray(colors[mask.astype(np.uint8) + 2 * shape])
        modes = ["Paint", "Clay", "Wipe"] if art is not None else ["Paint", "Clay", "Both"]
        self.sheet(f"view/{name}", panel(art, model, geometry, overlay, scale, [0, 0, w, h]),
                   modes=modes, **context)
        for detail in item["details"]:
            key = f"detail/{name}/{detail['name']}"
            measurement = detail.get("measurement", {})
            if (("limit_px" in detail or "mean_limit_px" in detail or "transition" in detail)
                    and measurement.get("status") != "Within Tolerance"):
                self.blockers.append(key + ": required edge tolerance or sample coverage failed")
            self.sheet(key, panel(art, model, geometry, overlay, scale, detail["box"]),
                       modes=modes, detail=detail)
        for study, region in zip(studies, item['studies']):
            path = Path(study["source"])
            fit.require(fit.sha(path) == study["source_sha"], f"{path}: detail study changed. Refit and capture.")
            x, y, w, h = study["source_box"]
            with Image.open(path) as img:
                ref = img.crop((x, y, x+w, y+h)).convert("RGBA")
            x, y, w, h = [v * scale for v in study["view_box"]]
            rect = (x, y, x+w, y+h)
            # Different poses can guide detail but do not support a registered wipe.
            frames = []
            for label, part in [("Separate study", ref), ("Paint", model.crop(rect)), ("Clay", geometry.crop(rect))]:
                factor = min(520 / part.width, 720 / part.height)
                size = max(1, round(part.width * factor)), max(1, round(part.height * factor))
                canvas = Image.new("RGB", (520, 720), "#211f25")
                canvas.paste(tile(part, size), ((520-size[0])//2, (720-size[1])//2))
                frames.append((label, canvas))
            self.sheet(f"study/{name}/{study['name']}", grid(frames, 3), study=study,
                       score=region.get("score"))

    def attachments(self, regions):
        """Connect registered root and control scans to independent fit evidence."""
        fit.require(isinstance(regions, dict), "Map each attachment to its four detail IDs")
        roles = ("profile", "control", "seat", "oblique")
        assigned = set()
        for name, refs in regions.items():
            fit.ident(name)
            fit.require(isinstance(refs, dict) and set(refs) == set(roles),
                        f"{name}: supply profile, control, seat and oblique detail IDs")
            ids = [refs[role] for role in roles]
            fit.require(all(isinstance(k, str) and k.startswith("detail/") and k in self.cases
                            for k in ids) and len(set(ids)) == 4,
                        f"{name}: supply four different existing detail crops")
            profile, control, seat, turn = (k.split("/")[1] for k in ids)
            fit.require(profile == control and len({profile, seat, turn}) == 3,
                        f"{name}: use one profile with a control and two other cameras")
            scans = [self.cases[k]["detail"] for k in ids[:2]]
            fit.require(all("transition" in d.get("measurement", {}) for d in scans)
                        and scans[0]["edge"] == scans[1]["edge"],
                        f"{name}: measure both transitions on the same edge")
            axis = 1 if scans[0]["edge"] in ("left", "right") else 0
            boxes = [s.get("sample_box", s["box"]) for s in scans]
            first, second = sorted(boxes, key=lambda box: box[axis])
            fit.require(first[axis] + first[axis+2] <= second[axis],
                        f"{name}: keep the control outside the root scan")
            fit.require(ids[0] not in assigned, f"{name}: supply a separate profile for each root")
            assigned.update(ids[:2])
            evidence = {k: self.cases[k]["image"] for k in ids}
            for test, prompt in (
                ("curve", "Compare departure, first bend, thickness and adjacent contour in paint and clay."),
                ("fit", "Check the seat, actual contact, clearance and crossings with layers hidden and restored."),
            ):
                self.cases[f"attachment/{name}/{test}"] = dict(evidence=evidence, views=refs, inspect=prompt)

        for key, case in self.cases.items():
            if "transition" in case.get("detail", {}):
                fit.require(key in assigned, f"{key}: include this scan in the attachment review")

    def anatomy(self, regions):
        """Require an independent cross-view decision for every declared face, hand, foot or tail."""
        fit.require(isinstance(regions, dict), "anatomy must map each feature to its inspection IDs")
        for name, entry in regions.items():
            # Camera roles identify faces and hands independently of the subject's language.
            mapped = isinstance(entry, dict)
            refs = list(entry.values()) if mapped else entry
            fit.require(name.strip() and isinstance(refs, list) and
                        all(isinstance(k, str) and k in self.cases and 'image' in self.cases[k] for k in refs),
                        f"{name}: use existing view, detail or study IDs")
            fit.require(len({k.split('/')[1] for k in refs}) >= 2 and
                        any(k.startswith(('study/', 'detail/')) for k in refs),
                        f"{name}: supply two camera angles and a close-up or study")
            evidence = {k: self.cases[k]['image'] for k in refs}
            self.cases[f"anatomy/{name}"] = {
                "evidence": evidence,
                "inspect": "Reinspect linked close-ups, pose, contact and expression across angles at native size.",
            }
            label = name.replace("_", " ")
            foot = bool((mapped and "sole" in entry) or
                        re.search(r"\bfoot\b|^(left|right)foot$", label, re.IGNORECASE))
            hand = bool((mapped and "palm" in entry) or
                        re.search(r"\bhand\b|^(left|right)hand$", label, re.IGNORECASE))
            tail = bool((mapped and "below" in entry) or
                        re.search(r"\btail(?:s|[0-9]+)?\b|^(left|right)tail$", label, re.IGNORECASE))
            face = bool((mapped and "front" in entry and not (hand or foot or tail)) or
                        re.search(r"\bface\b", label, re.IGNORECASE))
            fit.require(sum((foot, hand, face, tail)) <= 1, f"{name}: split mixed anatomy roles into separate entries")
            if face:
                self.face_names.add(name)
                if mapped:
                    fit.require(all(role in entry for role in FACE_ANGLES) and
                                len({entry[role].split("/")[1] for role in FACE_ANGLES}) == len(FACE_ANGLES),
                                f"{name}: assign all seven portrait roles to separate cameras")
                    self.cases[f"anatomy/{name}"]["views"] = entry
                    refs = [entry[role] for role in FACE_ANGLES]
                closeups = {k.split("/")[1] for k in refs if k.startswith(("study/", "detail/"))}
                if len(closeups) < len(FACE_ANGLES):
                    self.blockers.append(f"{name}: supply seven distinct portrait close-ups in paint and clay")
                for part, prompt in FACE_CHECKS.items():
                    self.cases[f"face/{name}/{part}"] = {"evidence": evidence, "inspect": prompt}
                continue
            if tail:
                fit.require(mapped and all(role in entry for role in TAIL_ANGLES) and
                            len({entry[role].split("/")[1] for role in TAIL_ANGLES}) == len(TAIL_ANGLES),
                            f"{name}: assign all seven tail roles to separate cameras")
                self.limb_kinds[name] = "tail"
                self.cases[f"anatomy/{name}"]["views"] = entry
                if not all(entry[role].startswith(("study/", "detail/")) for role in TAIL_ANGLES):
                    self.blockers.append(f"{name}: supply seven tail close-ups in paint and clay")
                for part, prompt in TAIL_CHECKS.items():
                    self.cases[f"tail/{name}/{part}"] = {
                        "evidence": evidence, "inspect": prompt, "require_pass": part in TAIL_JOIN_CHECKS,
                    }
                continue
            if foot:
                self.limb_kinds[name] = "foot"
                if mapped:
                    fit.require(all(role in entry for role in FOOT_ANGLES) and
                                len({entry[role].split("/")[1] for role in FOOT_ANGLES}) == len(FOOT_ANGLES),
                                f"{name}: assign all seven foot roles to separate cameras")
                    self.cases[f"anatomy/{name}"]["views"] = entry
                    refs = [entry[role] for role in FOOT_ANGLES]
                closeups = {k.split("/")[1] for k in refs if k.startswith(("study/", "detail/"))}
                if len(closeups) < len(FOOT_ANGLES):
                    self.blockers.append(f"{name}: supply seven distinct foot close-ups in paint and clay")
                for part, prompt in FOOT_CHECKS.items():
                    self.cases[f"foot/{name}/{part}"] = {"evidence": evidence, "inspect": prompt}
                continue
            if mapped:
                roles = ("palm", "back", "edge")
                fit.require(all(role in entry for role in roles) and
                            len({entry[role].split("/")[1] for role in roles}) == 3,
                            f"{name}: assign palm, back and edge to separate cameras")
                self.cases[f"anatomy/{name}"]["views"] = entry
            if mapped or hand:
                self.limb_kinds[name] = "hand"
                angles = {k.split("/")[1] for k in refs}
                closeups = {k.split("/")[1] for k in refs if k.startswith(("study/", "detail/"))}
                if len(angles) < 3 or len(closeups) < 2:
                    self.blockers.append(
                        f"{name}: include palm, back and edge cameras with details or studies from two angles")
                for part, prompt in HAND_CHECKS.items():
                    self.cases[f"hand/{name}/{part}"] = {"evidence": evidence, "inspect": prompt}

    def frame(self, index, pixels):
        alpha = pixels[:, :, 3]
        if alpha[[0, -1]].any() or alpha[:, [0, -1]].any():
            self.blockers.append(f"Spin frame {index} reaches the capture boundary")
        self.areas.append(int(np.count_nonzero(alpha >= 128)))
        h, w = alpha.shape
        factor = min(310 / w, 350 / h)
        self.thumbs.append(tile(Image.fromarray(pixels), (max(1, round(w * factor)), max(1, round(h * factor)))))

    def spin(self, spin, motion):
        step = int(spin["step"])
        areas = np.asarray(self.areas, dtype=float)
        jumps = np.abs(areas - np.roll(areas, 1)) / np.maximum(1, areas)
        for start in range(0, len(self.thumbs), 12):
            frames = self.thumbs[start:start+12]
            indexes = range(start, start + len(frames))
            angles = [i * step for i in indexes]
            warnings = []
            for i in indexes:
                if spin["frames"][i] == spin["frames"][i-1]:
                    warnings.append(f"{i*step} degrees repeats the preceding frame")
                if jumps[i] > max(0.05, 5 * np.median(jumps)):
                    warnings.append(f"{i*step} degrees has a large silhouette area change")
            labels = []
            for i in indexes:
                score = motion[i] if motion else None
                text = f"{i*step} degrees"
                if score and score["current"]:
                    text += f"  |  Shift {score['current']['mean']:.2f} px ({score['count']} points)"
                else:
                    text += "  |  No matching baseline"
                labels.append(text)
            self.sheet(f"spin/{angles[0]:03}-{angles[-1]:03}",
                       grid(list(zip(labels, frames)), 4),
                       degrees=angles, inspect_at_full_size=warnings)
        self.cases["assembly"] = {"inspect": "Check prior fixes, hidden joins and cross-view consistency. Identify any projecting part missing from the attachment checks."}
        self.cases["controls"] = {"inspect": "Offline desktop and narrow comparisons, Wipe, details and Spin endpoints"}

    def plan(self, content):
        return {"comparison_sha256": hashlib.sha256(content).hexdigest(),
                "checks": self.cases, "blockers": self.blockers}

    def prior_repairs(self):
        repairs = {}
        for path in sorted(self.root.glob("prior-*.json")):
            for name, note in fit.read(path)["checks"].items():
                if note.get("decision") in ("fix", "blocked"):
                    repairs.setdefault(name, []).append(note["observed"])
        return repairs

    def prepare(self, content):
        plan = self.plan(content)
        token = plan["comparison_sha256"]
        path = self.root / "notes.json"
        if path.is_file():
            prior = fit.read(path)
            if prior.get("comparison_sha256") != token or set(prior.get("checks", {})) != set(self.cases):
                archive = self.root / ("prior-" + fit.sha(path)[:16] + ".json")
                path.replace(archive)
                print(f"New evidence. Recheck earlier findings in {archive}")
        repairs = self.prior_repairs()
        if repairs:
            plan["recheck"] = repairs
        if not path.exists():
            fit.save(path, {"comparison_sha256": token, "checks": {
                k: {"decision": "", "observed": "", "resolution": ""} for k in self.cases}})
        fit.save(self.root / "plan.json", plan)
        for failure in self.blockers:
            print("REPAIR:", failure)
        sheets = sum('image' in case for case in self.cases.values())
        print(f"AI inspection required. Open all {sheets} sheets in {self.root} and complete {len(self.cases)} checks.")
        print("Read plan.json, record specific findings in notes.json, repair and rerender before --verify.")

    def verify(self, summary, content, project):
        capture = summary["capture"]
        fit.require(any("source" in v for v in summary["views"]), "No reference views to compare")
        fit.require(project and (project / "project.godot").is_file(), "Specify the capture project")
        check_resources(capture, project)
        check_bake(self.directory, capture, project)
        fit.require(fit.read(self.directory / "measurements.json") == summary, "Measurements changed")
        plan = self.plan(content)
        repairs = self.prior_repairs()
        if repairs:
            plan["recheck"] = repairs
        fit.require(fit.read(self.root / "plan.json") == plan, "Inspection plan is stale")
        key = plan["comparison_sha256"]
        fit.require(fit.sha(self.directory / "inspection.html") == key, "Inspection page changed")
        notes = fit.read(self.root / "notes.json")
        fit.require(notes.get("comparison_sha256") == key, "Notes refer to a different comparison")
        failures = self.blockers + findings(self.cases, notes["checks"])
        for name in repairs:
            if name not in self.cases or len(notes["checks"][name].get("resolution", "").strip()) < 20:
                failures.append(f"{name}: missing recheck of earlier defect. Record before and after evidence.")
        fit.require(not failures, "Handoff withheld. " + " | ".join(failures))
        print(f"Reviewed {len(self.cases)} checks for {key[:12]}.")


def findings(cases, checks):
    """Require coverage. Only the reviewing AI can judge what the pictures show."""
    fit.require(isinstance(checks, dict) and set(checks) == set(cases),
                "Inspection IDs changed. Every view, detail and Spin range must be reviewed.")
    issues, seen, pending = [], set(), []
    for key, case in cases.items():
        note = checks[key]
        decision = note.get("decision", "")
        description = " ".join(note.get("observed", "").lower().split())
        resolution = note.get("resolution", "").strip()
        if not decision:
            pending.append(key)
            continue
        if decision not in ("pass", "conflict", "inferred"):
            issues.append(f"{key}: {decision} remains open")
        if len(description) < 24 or description in seen:
            issues.append(f"{key}: record a unique visual observation")
        seen.add(description)
        if (case.get("require_pass") or key in ("controls", "assembly")
                or key.startswith("attachment/")) and decision != "pass":
            issues.append(f"{key}: checks incomplete")
        # An anomalous sample or intentional crop needs an explicit explanation.
        score = case.get("score", case.get("detail", {}).get("score"))
        flags = ((score and (score.get("regressed") or score.get("excluded") or not score["current"])) or
                 case.get("detail", case).get("surfaces") or
                 case.get("touches_border") or case.get("inspect_at_full_size")
                 or any(v in ("Conflict", "Unresolved Depth") for v in case.get("reference_fit", {}).values())
                 or case.get("detail", {}).get("measurement", {}).get("status") in
                 ("Review", "No Comparable Edge", "Unrated"))
        if (flags or decision in ("conflict", "inferred")) and len(resolution) < 20:
            issues.append(f"{key}: explain the evidence and how the uncertainty or warning was resolved")
    if pending:
        issues.append(f"{len(pending)} unreviewed checks, starting with {pending[0]}")
    return issues
