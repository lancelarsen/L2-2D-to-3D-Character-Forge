"""Build a viewer from released reviews. Only the Sites workflow can deploy it."""
import argparse
import base64
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile

import numpy as np
from PIL import Image

import fit
import inspection
import static_reviews
import skin_check
import garment_check
import viewer_github

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "viewer"
PREFERENCES = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "l2-2d-to-3d-character-forge" / "sites.json"
SCHEMA = "l2-model-viewer/1"
GAITS = frozenset({"Walk", "Run", "LimpLeft", "LimpRight"})
SHA256 = re.compile(r"[a-f0-9]{64}")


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


def scheduled(project, site, complete, deployed_commit=None):
    settings = binding(project)
    fit.require(settings and settings.get("after_verified_turn"), "No enabled publishing destination")
    manifest = fit.read(site / ".openai" / "hosting.json")
    fit.require(manifest["project_id"] == settings["project_id"], "Wrong Site for this project")
    # Direct viewer edits can deploy without a queued model. Read any pending
    # receipts after the push so a new review arriving during upload survives.
    if complete and "private_github" in settings:
        viewer_github.push_release(site, settings, deployed_commit)
    elif deployed_commit is not None:
        raise ValueError("Use --deployed-commit with --complete for a configured private GitHub backup")
    path = queue_path(project)
    pending = fit.read(path) if path.exists() else {}
    if not pending:
        if not complete:
            viewer_github.check_staging(site, settings)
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
    inventory = fit.read(directory / "rig.json").get("garments")
    garment_sha = garment_check.inspect(directory, capture, inventory)
    fit.require(data.get("garment_evidence") == garment_sha, "Garment review changed")
    if garment_sha:
        fit.require(all("garment/"+key in plan["checks"] for key in inventory),
                    "Missing garment review")
        fit.require(all("seams/"+key in plan["checks"] for key, layer in inventory.items()
                        if "joins" in layer.get("seams", {})), "Missing moving seam review")
    evidence = skin_check.inspect(directory, capture)
    fit.require(data.get("skin_evidence") == evidence, "Skin review changed")
    if evidence:
        required = {f"skin/{n:03}" for n in range(4, len(capture["skin"]["frames"])+1, 4)}
        required.add("skin/%03d" % len(capture["skin"]["frames"]))
        fit.require(required.issubset(plan["checks"]), "Missing skin review sheets")
    static_reviews.release(directory, data)
    fit.require(len(capture["spin"]["frames"]) == 180 and capture["spin"]["step"] == 2,
                "Incomplete final turn")
    return data


def unique_fields(pairs):
    fields = dict(pairs)
    fit.require(len(fields) == len(pairs), "Duplicate JSON field in motion data")
    return fields


def check_png(raw):
    """Keep color data, but reject text, EXIF, hidden payloads and extra frames."""
    fit.require(raw.startswith(b"\x89PNG\r\n\x1a\n"), "Expected an embedded PNG")
    offset = 8
    while offset + 12 <= len(raw):
        size, kind = struct.unpack_from(">I4s", raw, offset)
        fit.require(kind in (b"IHDR", b"PLTE", b"IDAT", b"IEND", b"tRNS", b"sRGB", b"gAMA", b"cHRM"),
                    "Strip metadata from the motion texture")
        offset += 12 + size
        if kind == b"IEND":
            fit.require(size == 0 and offset == len(raw), "Unexpected data after motion texture")
            with Image.open(io.BytesIO(raw), formats=["PNG"]) as image:
                image.verify()
            return
    raise ValueError("Truncated motion texture")


def fields(obj, allowed):
    fit.require(isinstance(obj, dict) and obj.keys() <= set(allowed.split()),
                "Remove metadata, extensions and external resources from motion data")
    return obj


def at(rows, index):
    fit.require(isinstance(rows, list) and type(index) is int and 0 <= index < len(rows),
                "Invalid GLB index")
    return rows[index]


def gait_names(entry):
    """Keep the original clip names at the configured default intensity."""
    if "limpLevels" not in entry:
        return GAITS
    levels = entry["limpLevels"]
    fit.require(isinstance(levels, dict) and levels.keys() == {"count", "default"} and
                type(levels["count"]) is int and 2 <= levels["count"] <= 9 and
                type(levels["default"]) is int and 1 <= levels["default"] <= levels["count"],
                "limpLevels needs an integer count from 2 to 9 and a default from 1 to count")
    return GAITS.union(f"{side}{level}" for side in ("LimpLeft", "LimpRight")
                       for level in range(1, levels["count"] + 1) if level != levels["default"])


def check_motion(raw, expected=GAITS):
    """Accept a narrow, self-contained subset of GLB 2.0 for public download."""
    fit.require(len(raw) >= 28 and struct.unpack_from("<4sII", raw) == (b"glTF", 2, len(raw)),
                "Expected a GLB 2.0 file")
    size, kind = struct.unpack_from("<I4s", raw, 12)
    start = size + 28
    fit.require(kind == b"JSON" and size % 4 == 0 and start <= len(raw), "Invalid GLB JSON chunk")
    size, kind = struct.unpack_from("<I4s", raw, start - 8)
    fit.require(kind == b"BIN\0" and size % 4 == 0 and start + size == len(raw),
                "Expected exactly one embedded GLB buffer")
    doc = json.loads(raw[20:start-8].decode("utf-8"), object_pairs_hook=unique_fields)
    binary = memoryview(raw)[start:]

    fields(doc, "asset scene scenes nodes meshes skins materials textures images samplers "
                "buffers bufferViews accessors animations")
    fit.require(doc["asset"] == {"version": "2.0"}, "Export motion without generator or asset metadata")
    buffer, = doc["buffers"]
    length = fields(buffer, "byteLength")["byteLength"]
    fit.require(type(length) is int and 0 <= size - length <= 3 and not any(binary[length:]),
                "Incorrect GLB buffer length")
    spans = []
    for view in doc["bufferViews"]:
        fields(view, "buffer byteOffset byteLength byteStride target")
        offset, n = view.get("byteOffset", 0), view["byteLength"]
        fit.require(view["buffer"] == 0 and type(offset) is int and type(n) is int and
                    0 <= offset < offset + n <= length, "Invalid GLB buffer view")
        spans.append((offset, offset+n))
    end = 0
    for a, b in sorted(spans):
        fit.require(0 <= a - end <= 3 and not any(binary[end:a]), "Unexpected data between GLB views")
        end = b
    fit.require(0 <= length - end <= 3 and not any(binary[end:length]), "Unexpected data after GLB views")
    for image in doc.get("images", []):
        fields(image, "bufferView mimeType")
        fit.require(image["mimeType"] == "image/png", "Use an embedded PNG for motion")
        a, b = at(spans, image["bufferView"])
        check_png(bytes(binary[a:b]))
    for texture in doc.get("textures", []):
        fields(texture, "sampler source")
        at(doc["images"], texture["source"])
        if "sampler" in texture:
            at(doc["samplers"], texture["sampler"])
    for sampler in doc.get("samplers", []):
        fields(sampler, "magFilter minFilter wrapS wrapT")
    for material in doc.get("materials", []):
        fields(material, "pbrMetallicRoughness normalTexture occlusionTexture emissiveTexture "
                         "emissiveFactor alphaMode alphaCutoff doubleSided")
        pbr = fields(material.get("pbrMetallicRoughness", {}), "baseColorFactor baseColorTexture "
                     "metallicFactor roughnessFactor metallicRoughnessTexture")
        for prop, value in {**pbr, **material}.items():
            if prop.endswith("Texture"):
                at(doc["textures"], fields(value, "index texCoord scale strength")["index"])

    accessors = doc["accessors"]
    for acc in accessors:
        fields(acc, "bufferView byteOffset componentType normalized count type min max")
        view = at(doc["bufferViews"], acc["bufferView"])
        width = {5120:1, 5121:1, 5122:2, 5123:2, 5125:4, 5126:4}[acc["componentType"]]
        width *= {"SCALAR":1, "VEC2":2, "VEC3":3, "VEC4":4, "MAT4":16}[acc["type"]]
        count, stride, offset = acc["count"], view.get("byteStride", width), acc.get("byteOffset", 0)
        fit.require(type(count) is int and count > 0 and stride >= width and offset >= 0 and
                    offset + (count-1)*stride + width <= view["byteLength"], "Invalid GLB accessor")
    nodes = doc["nodes"]
    for scene in doc["scenes"]:
        for root in fields(scene, "nodes")["nodes"]:
            at(nodes, root)
    at(doc["scenes"], doc.get("scene", 0))
    for obj in nodes + doc["meshes"]:
        if "name" in obj:
            fit.require(re.fullmatch(r"[A-Za-z0-9_]{1,64}", obj["name"]), "Use simple rig and mesh names")
    animated = set()
    bound = set()
    for node in nodes:
        fields(node, "name children mesh skin translation rotation scale matrix")
        for child in node.get("children", []):
            at(nodes, child)
        if "mesh" in node:
            at(doc["meshes"], node["mesh"])
        if "skin" in node:
            at(doc["skins"], node["skin"])
            bound.add(node["skin"])
            animated.add(node["mesh"])
    fit.require(animated, "Motion requires a skinned mesh")
    joints = set()
    for index, skin in enumerate(doc["skins"]):
        fields(skin, "joints skeleton inverseBindMatrices")
        fit.require(index in bound and skin["joints"], "Missing or unused motion skin")
        if "skeleton" in skin:
            at(nodes, skin["skeleton"])
        for joint in skin["joints"]:
            at(nodes, joint)
            joints.add(joint)
        if "inverseBindMatrices" in skin:
            binds = at(accessors, skin["inverseBindMatrices"])
            fit.require(binds["type"] == "MAT4" and binds["count"] == len(skin["joints"]),
                        "Invalid inverse bind matrices")
    for index, mesh in enumerate(doc["meshes"]):
        fields(mesh, "name primitives")
        fit.require(mesh["primitives"], "Missing motion geometry")
        for primitive in mesh["primitives"]:
            fields(primitive, "attributes indices material mode")
            if "material" in primitive:
                at(doc["materials"], primitive["material"])
            if "indices" in primitive:
                at(accessors, primitive["indices"])
            attrs = fields(primitive["attributes"], "POSITION NORMAL TANGENT TEXCOORD_0 TEXCOORD_1 "
                          "COLOR_0 JOINTS_0 WEIGHTS_0")
            count = at(accessors, attrs["POSITION"])["count"]
            fit.require(all(at(accessors, v)["count"] == count for v in attrs.values()),
                        "Inconsistent motion vertex counts")
            if index in animated:
                fit.require(all(at(accessors, attrs[tag])["type"] == "VEC4" for tag in ("JOINTS_0", "WEIGHTS_0")),
                            "Motion needs skin joints and weights")
    check_gaits(doc, binary, joints, expected)
    return doc


def check_gaits(doc, binary, joints, expected=GAITS):
    """Check the actual samples, including the wrap from the last key to the first."""
    def samples(index, shape):
        acc = at(doc["accessors"], index)
        fit.require(acc["componentType"] == 5126 and acc["type"] == shape, "Invalid gait accessor")
        view = doc["bufferViews"][acc["bufferView"]]
        columns = {"SCALAR":1, "VEC3":3, "VEC4":4}[shape]
        data = np.ndarray((acc["count"], columns), dtype="<f4", buffer=binary,
                          offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
                          strides=(view.get("byteStride", columns * 4), 4))
        fit.require(np.isfinite(data).all(), "Non-finite motion keyframes")
        return data

    clips = doc["animations"]
    fit.require(len(clips) == len(expected) and {clip["name"] for clip in clips} == expected,
                "Expected one GLB clip for each gait in " + ", ".join(sorted(expected)))
    for clip in clips:
        fields(clip, "name channels samplers")
        for sampler in clip["samplers"]:
            fields(sampler, "input output interpolation")
        rigged = False
        for channel in clip["channels"]:
            fields(channel, "target sampler")
            target = fields(channel["target"], "node path")
            at(doc["nodes"], target["node"])
            sampler = at(clip["samplers"], channel["sampler"])
            shape = {"rotation":"VEC4", "translation":"VEC3"}[target["path"]]
            times = samples(sampler["input"], "SCALAR")[:, 0]
            keys = samples(sampler["output"], shape)
            fit.require(sampler.get("interpolation", "LINEAR") == "LINEAR" and
                        2 <= len(times) == len(keys) and times[0] >= 0 and np.all(np.diff(times) > 0),
                        "Invalid motion keyframes")
            if shape == "VEC4":
                fit.require(np.allclose(np.linalg.norm(keys, axis=1), 1, atol=1e-4), "Invalid joint rotation")
                # Opposite unit quaternions describe the same pose.
                keys = np.where((keys @ keys[0] < 0)[:, None], -keys, keys)
            fit.require(np.allclose(keys[0], keys[-1], atol=1e-5), "Gait does not close at the loop seam")
            if target["node"] in joints and not np.allclose(keys, keys[0]):
                rigged = True
        fit.require(rigged, "Each gait must animate the skeleton")


def check_gear(gear, doc):
    """Identify optional surfaces in one skinned mesh. Never publish arbitrary model metadata."""
    fit.require(isinstance(gear, dict) and set(gear) == {"slots", "disarmed"} and
                isinstance(gear["slots"], list) and 1 <= len(gear["slots"]) <= 16,
                "Expected equipment slots and a Disarmed preset")
    nodes = [node for node in doc["nodes"] if "mesh" in node]
    fit.require(len(doc["meshes"]) == len(nodes) == 1 and "skin" in nodes[0],
                "Equipment requires one skinned mesh")
    count = len(doc["meshes"][0]["primitives"])
    slots, assigned = set(), set()

    def item(obj, child, seen):
        fit.require(isinstance(obj, dict) and set(obj) == {"id", "label", child} and
                    isinstance(obj["id"], str) and re.fullmatch(r"[a-z][a-z0-9-]{0,39}", obj["id"]) and
                    obj["id"] not in seen and isinstance(obj["label"], str) and
                    re.fullmatch(r"[\w][\w '+-]{0,39}", obj["label"]) and
                    isinstance(obj[child], list), "Invalid equipment ID, label or choices")
        seen.add(obj["id"])

    for slot in gear["slots"]:
        item(slot, "options", slots)
        fit.require(2 <= len(slot["options"]) <= 32, "Expected two or more equipment choices")
        choices, owned = set(), set()
        for option in slot["options"]:
            item(option, "parts", choices)
            parts = option["parts"]
            fit.require(all(type(p) is int and 0 <= p < count for p in parts) and
                        len(set(parts)) == len(parts), "Invalid equipment surface")
            owned.update(parts)
        fit.require("none" in choices and owned and not assigned.intersection(owned),
                    "Use a None option and independent equipment slots")
        assigned.update(owned)
    preset = gear["disarmed"]
    fit.require(isinstance(preset, list) and preset and all(isinstance(k, str) and k in slots for k in preset)
                and len(set(preset)) == len(preset), "Invalid Disarmed preset")
    return gear


def motion(project, sources, slug, write):
    """The owner approves the artwork, model ID and precise downloadable bytes together."""
    path = project / "viewer-motion.json"
    if not path.exists():
        return None
    approved = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
    fit.require(isinstance(approved, dict) and all(SHA256.fullmatch(h) for h in approved),
                "Expected motion keyed by artwork SHA-256")
    match = None
    for source in sources.keys() & approved.keys():
        entry = approved[source]
        required = {"model", "file", "sha256", "strides"}
        fit.require(isinstance(entry, dict) and required <= entry.keys() <= required | {"contacts", "limpLevels", "tracks", "gear"},
                    "Expected model, file, sha256, strides and optional contacts, limpLevels, tracks and gear in viewer-motion.json")
        fit.require(isinstance(entry["model"], str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", entry["model"]),
                    "Motion requires the default model ID")
        if entry["model"] != slug:
            continue
        fit.require(match is None, "Only one motion file may match a model")
        match = entry
    if match is None:
        return None
    expected = gait_names(match)
    strides = match["strides"]
    fit.require(isinstance(strides, dict) and strides.keys() == expected and
                all(type(v) in (int, float) and 0 < v < math.inf for v in strides.values()),
                "Specify a positive stride in meters per cycle for each gait")
    contacts = match.get("contacts", {})
    fit.require(isinstance(contacts, dict) and contacts.keys() <= expected, "Unknown contact clip")
    if "limpLevels" in match:
        fit.require(expected - {"Walk", "Run"} <= contacts.keys(),
                    "Provide contacts for both legs at every limp level, including the default")
    for marks in contacts.values():
        fit.require(isinstance(marks, list) and len(marks) >= 3 and len(marks) % 2 == 1 and
                    all(type(t) in (float, int) and 0 <= t <= 1 for t in marks) and
                    marks[0] == 0 and marks[-1] == 1 and all(x < y for x, y in zip(marks, marks[1:])),
                    "Heel contacts must alternate right and left from 0 to 1, ending on the right")
    filename = match["file"]
    fit.require(isinstance(filename, str) and re.fullmatch(r"(?:[A-Za-z0-9_-][\w.-]*/)*[\w-][\w.-]*\.glb", filename),
                "Use a project-relative GLB path")
    root = project.resolve()
    file = root / filename
    fit.require(file.resolve() == file and file.is_file() and not file.is_reserved(),
                "Use an ordinary GLB file inside the project")
    raw = file.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    fit.require(digest == match["sha256"], "Motion digest mismatch")
    try:
        doc = check_motion(raw, expected)
    except (KeyError, TypeError, IndexError, struct.error, OSError, SyntaxError) as error:
        raise ValueError("Invalid motion GLB") from error
    uri = "data:model/gltf-binary;base64," + base64.b64encode(raw).decode("ascii")
    result = dict(src=write(slug, "motion.glb", digest, raw, uri), strides=strides)
    if "gear" in match:
        result["gear"] = check_gear(match["gear"], doc)
    if contacts:
        result["contacts"] = contacts
    if "limpLevels" in match:
        result["limpLevels"] = match["limpLevels"]
    if "tracks" in match:
        for name, payload in approved_tracks(root, match["tracks"], digest, doc, expected).items():
            uri = "data:application/octet-stream;base64," + base64.b64encode(payload).decode("ascii")
            result[name] = write(slug, name + ".bin", hashlib.sha256(payload).hexdigest(), payload, uri)
    return result


def approved_tracks(root, settings, digest, doc, expected):
    """Only export an explicitly configured set bound to this exact skin."""
    formats = {"wind": (b"WND1", b"WNB1"), "drape": (b"WND1",), "jump": (b"JMP1",)}
    fit.require(isinstance(settings, dict) and settings.keys() <= formats.keys(), "Unknown motion track")
    fit.require("drape" not in settings or "wind" in settings, "Drape requires a wind track")
    tracks = {}
    joints = len(doc["skins"][0]["joints"])
    wind_stride = 0
    max_wind = None
    for name, magic in formats.items():
        if name not in settings:
            continue
        spec = settings[name]
        fit.require(isinstance(spec, dict) and set(spec) == {"file", "sha256"}, "Invalid track entry")
        filename = spec["file"]
        fit.require(isinstance(filename, str) and
                    re.fullmatch(r"(?:[A-Za-z0-9_-][\w.-]*/)*[\w-][\w.-]*\.bin", filename),
                    "Use project-relative track files")
        path = root / filename
        fit.require(path.resolve() == path and path.is_file() and not path.is_reserved(), "Missing track file")
        raw = path.read_bytes()
        fit.require(hashlib.sha256(raw).hexdigest() == spec["sha256"] and len(raw) >= 48 and
                    raw[:4] in magic and raw[4:36].hex() == digest, "Track digest or rig mismatch")
        if name == "jump":
            frames, count, scale = struct.unpack_from("<IIf", raw, 36)
            fit.require(frames == 109 and count == joints and 0 < scale < math.inf and
                        len(raw) == 48 + frames * joints * 28 + 108 * wind_stride * 2,
                        "Jump does not match skeleton and cloth")
            fit.require(np.isfinite(np.frombuffer(raw, "<f4", frames*joints*7, 48)).all(), "Invalid jump data")
        else:
            size = struct.unpack_from("<I", raw, 36)[0]
            fit.require(size % 4 == 0 and 40+size < len(raw), "Bad track header")
            meta = json.loads(raw[40:40+size], object_pairs_hook=unique_fields)
            clips = set(expected) | ({"Jump"} if name == "drape" and "jump" in settings else set())
            attrs = {"maxWind", "scale", "clips"}
            bone = raw[:4] == b"WNB1"
            attrs.update({"bones"} if bone else {"rows", "cols", "points", "meshes"})
            fit.require(isinstance(meta, dict) and set(meta) == attrs and isinstance(meta["clips"], dict)
                        and set(meta["clips"]) == clips and
                        all(type(n) is int and n > 1 for n in meta["clips"].values()) and
                        type(meta["maxWind"]) is int and meta["maxWind"] > 0 and
                        type(meta["scale"]) in (int, float) and 0 < meta["scale"] < math.inf, "Invalid cloth header")
            offset = size + 40
            if bone:
                ids = meta["bones"]
                fit.require(isinstance(ids, list) and ids and all(type(i) is int and 0 <= i < joints for i in ids)
                            and len(set(ids)) == len(ids), "Bad wind joint indices")
                points = len(ids)
            else:
                fit.require(all(type(meta[k]) is int and meta[k] >= 2 for k in ("rows","cols","points")),
                            "Bad cloth grid")
                vertices = [doc["accessors"][p["attributes"]["POSITION"]]["count"]
                            for mesh in doc["meshes"] for p in mesh["primitives"]]
                pairs = meta["meshes"]
                fit.require(isinstance(pairs, list) and len(pairs) == len(vertices) and
                            all(isinstance(p, list) and len(p) == 2 and p[0] == total
                                and type(p[1]) is int and 0 <= p[1] <= total for p, total in zip(pairs, vertices)),
                            "Cloth mesh changed")
                offset += 8 * meta["points"] + 12 * sum(p[1] for p in pairs)
                points = meta["rows"] * meta["cols"]
            stride = 3 * points * (1 + meta["maxWind"])
            if name == "wind":
                wind_stride = stride
                max_wind = meta["maxWind"]
            fit.require(meta["maxWind"] == max_wind and len(raw) == offset + 2 * stride * sum(meta["clips"].values()),
                        "Bad cloth sample size or wind range")
        tracks[name] = raw
    return tracks


def model(data, write, key=None, label=None, *, project=None):
    """Export current artwork, approved prompts, painted views and Spin."""
    c = data["capture"]
    name, _, group = data["title"].partition("|")
    original = re.sub(r"[^a-z0-9]+", "-", Path(c["asset"]).stem.lower()).strip("-")
    slug = key or original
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
        if original == slug:
            animation = motion(project, sources, slug, write)
            if animation:
                item["motion"] = animation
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
    scripts = ""
    if "motion" in item:
        bundle = (TEMPLATE / "motion.js").read_text(encoding="utf-8")
        bundle = re.sub(r"</(?=script)", r"<\\/", bundle, flags=re.I)
        scripts = '<script id="motionSource" type="text/plain">' + bundle + "</script>\n"
    scripts += "<script>window.gallery=" + catalog + ";\n" + js + "</script>"
    dest = directory / "viewer.html"
    pending = dest.with_suffix(".html.tmp")
    pending.write_text(doc.replace('<script src="viewer.js"></script>', scripts), encoding="utf-8")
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


def retain_tracks(target, previous, item, staged):
    """Carry the hosted motion tracks forward only for the exact same rig."""
    motion = item.get("motion")
    old = previous.get("motion", {})
    if not motion or old.get("src") != motion["src"]:
        return
    slug = item["id"]
    for name, magic in (("wind", b"WND1"), ("jump", b"JMP1"), ("drape", b"WND1")):
        if not old.get(name):
            continue
        path = target / "models" / slug / (name + ".bin")
        fit.require(path.resolve() == path and path.is_file(), f"Missing Site {name} track")
        raw = path.read_bytes()
        url = f"models/{slug}/{name}.bin?v={hashlib.sha256(raw).hexdigest()[:16]}"
        fit.require(old[name] == url and raw[:4] == magic and
                    raw[4:36].hex() == fit.sha(staged / "motion.glb"),
                    f"Site {name} track changed or does not match the approved rig")
        (staged / path.name).write_bytes(raw)
        motion[name] = url


def publish_files(site, entries, project, key=None, label=None):
    """Update only the selected IDs. Stage all assets before changing the gallery."""
    root = site.resolve()
    manifest = fit.read(root / ".openai" / "hosting.json")
    fit.require(manifest["static"]["directory"] == "dist" and manifest["project_id"], "Expected a static Site")
    settings = binding(project)
    if settings and settings.get("project_id") == manifest["project_id"]:
        viewer_github.check_staging(root, settings)
    target = root / "dist"
    fit.require(target.resolve() == target, "Use an ordinary dist directory")
    target.mkdir(exist_ok=True)
    index = target / "catalog.json"
    fit.require(index.is_file() or not any(target.iterdir()), "Refusing to replace an unrelated site")
    catalog = fit.read(index) if index.is_file() else {"schema": SCHEMA, "models": []}
    fit.require(catalog["schema"] == SCHEMA, "Unknown gallery schema")
    items = {m["id"]: m for m in catalog["models"]}
    had_motion = any("motion" in item for item in items.values())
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
            # Explicit settings supersede retained tracks even when a rig is unchanged.
            approved = project / "viewer-motion.json"
            if not (approved.is_file() and any(isinstance(v, dict) and v.get("model") == slug
                    and "tracks" in v for v in fit.read(approved).values())):
                retain_tracks(target, items.get(slug, {}), item, work / slug)
            pack_spin(work / slug, item)
            updated[slug] = item
            items[slug] = item
        catalog["models"] = list(items.values())
        fit.save(work / "catalog.json", catalog)
        files = ["viewer.js", "viewer.css", "index.html"]
        if any("motion" in item for item in items.values()):
            files.append("motion.js")
        # A hosted gallery can run a newer encounter player than the bundled
        # template. Keep its matching UI and player together on model-only updates
        # until the template also advertises support for these catalog entries.
        page = target / "index.html"
        marker = b"data-l2-encounters"
        if (any(item.get("encounter") for item in items.values())
                and page.is_file() and marker in page.read_bytes()
                and marker not in (TEMPLATE / "index.html").read_bytes()):
            files = [file for file in files if not (target / file).is_file()]
        for file in files:
            shutil.copyfile(TEMPLATE / file, work / file)
        out = target / "models"
        fit.require(out.resolve() == out, "Do not follow a model directory link")
        out.mkdir(exist_ok=True)
        for slug in sorted(updated):
            dest = out / slug
            fit.require(dest.resolve() == dest, "Do not follow a model link")
            if dest.exists():
                dest.rename(work / (".old-" + slug))
            (work / slug).rename(dest)
        for file in files:
            (work / file).replace(target / file)
        if had_motion and not any("motion" in item for item in items.values()):
            (target / "motion.js").unlink(missing_ok=True)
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
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--binding", action="store_true", help="Read the local project publishing preference")
    action.add_argument("--prepare-checkout", action="store_true",
                        help="Print a new detached worktree sharing the bound viewer's Git history")
    action.add_argument("--sync", action="store_true", help="Stage queued reviews for the bound Site")
    action.add_argument("--complete", action="store_true", help="Clear staged reviews only after a verified deployment")
    parser.add_argument("--deployed-commit", help="Verified Site source SHA for a private GitHub backup")
    args = parser.parse_args()
    if args.deployed_commit is not None and (not args.complete or args.binding):
        parser.error("--deployed-commit requires --complete")
    if args.binding:
        print(json.dumps(binding(args.project)))
        return
    if args.prepare_checkout:
        if args.site or args.reviews or args.id or args.name:
            parser.error("Use --prepare-checkout with --project only")
        try:
            print(viewer_github.prepare_checkout(binding(args.project)))
        except (KeyError, ValueError, TypeError, OSError, subprocess.SubprocessError) as error:
            parser.error(str(error))
        return
    if args.sync or args.complete:
        if not args.site or args.reviews or args.id or args.name:
            parser.error("Use --sync or --complete with --site and --project only")
        try:
            scheduled(args.project, args.site, args.complete, args.deployed_commit)
        except (KeyError, ValueError, TypeError, OSError, subprocess.SubprocessError) as error:
            parser.error(str(error))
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
