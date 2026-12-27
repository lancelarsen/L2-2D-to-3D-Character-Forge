"""Fit named points from registered image views and write a Godot 4 camera rig."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def ident(name):
    require(isinstance(name, str) and re.fullmatch(r"[A-Za-z][A-Za-z_0-9-]*", name),
            f"Use a simple ID starting with a letter: {name!r}")
    return name


def vector(x, size):
    a = np.asarray(x, dtype=float)
    require(a.shape == (size,) and np.isfinite(a).all(), f"Expected {size} finite coordinates: {x}")
    return a


def unit(a):
    length = np.linalg.norm(a)
    require(length > 1e-9, "Camera direction and up must be nonzero and nonparallel")
    return a / length


def box(rect, size):
    x, y, w, h = rect
    require(all(type(v) is int for v in rect) and min(x, y) >= 0 and min(w, h) >= 1
            and x+w <= size[0] and y+h <= size[1], f"Invalid x,y,width,height {rect} for {size}")
    return [x, y, w, h]


def camera(v, base):
    name = ident(v["id"])
    meta = {"id": name}
    if "source" in v:
        src = (base / v["source"]).resolve(strict=True)
        with Image.open(src) as img:
            require(img.getexif().get(274, 1) == 1, f"{src}: resolve EXIF rotation before marking points")
            crop = box(v.get("box", [0, 0, *img.size]), img.size)
        w, h = crop[2:]
        meta.update(source=str(src), source_sha=sha(src), box=crop)
    else:
        w, h = v["size"]
    require(type(w) is int and type(h) is int and min(w, h) >= 2, "Invalid image dimensions")
    for study in v.get("studies", []):
        path = (base / study["source"]).resolve(strict=True)
        with Image.open(path) as img:
            require(img.getexif().get(274, 1) == 1, f"{path}: resolve EXIF rotation first")
            region = box(study.get("source_box", [0, 0, *img.size]), img.size)
        target = box(study.get("view_box", [0, 0, w, h]), [w, h])
        meta.setdefault("studies", []).append(dict(name=study["name"], inspect=study["inspect"],
            source=str(path), source_sha=sha(path), source_box=region, view_box=target))
    z = unit(vector(v["direction"], 3))
    x = unit(np.cross(vector(v.get("up", [0, 1, 0]), 3), z))
    y = np.cross(z, x)
    pivot = vector(v.get("pivot", [0, 0, 0]), 3)
    require(("height" in v) != ("fov" in v), f"{name}: set either height or fov")
    if "height" in v:
        height = float(v["height"])
        distance = float(v.get("distance", height * 3))
        require(height > 0, "Height must be positive")
        meta["height"] = height
        focal = h / height
        depth = np.array([0., 0., 0., 1.])
    else:
        fov = float(v["fov"])
        require(0 < fov < 179, "Expected vertical fov in degrees")
        distance = float(v["distance"])
        meta["fov"] = fov
        focal = h / (2 * math.tan(math.radians(fov / 2)))
        depth = np.r_[-z, distance + z @ pivot]
    require(distance > 0, "Distance must be positive")
    # Pixel-boundary convention, (0,0) at the upper left, Y increases down.
    px = focal * np.r_[x, -x @ pivot] + w/2 * depth
    py = focal * np.r_[-y, y @ pivot] + h/2 * depth
    near, far = float(v.get("near", distance/1000)), float(v.get("far", distance*4))
    require(0 < near < distance < far, f"{name}: invalid clipping planes")
    meta.update(size=[w, h], basis=[x.tolist(), y.tolist(), z.tolist()],
                eye=(pivot + distance*z).tolist(), near=near, far=far,
                projection=np.stack([px, py, depth]).tolist())
    return meta


def project(cam, position):
    q = np.asarray(cam["projection"]) @ np.r_[position, 1.]
    require(q[2] > 0, f"Point behind camera {cam['id']}")
    return q[:2] / q[2]


def spin_settings(study, cameras):
    """Keep the model's up axis independent of the front camera's pitch."""
    options = study.get("spin", {})
    first = next((key for key in cameras if key.lower() == "front"), next(iter(cameras)))
    start = options.get("start", first)
    require(start in cameras, "spin.start must name a study view")
    defaults = study.get("defaults", {})
    view = next(v for v in study["views"] if v["id"] == start)
    axis = unit(vector(view.get("up", defaults.get("up", [0, 1, 0])), 3))
    pivot = options.get("pivot", defaults.get("pivot"))
    return {"start": start, "axis": axis.tolist(),
            "pivot": vector(pivot, 3).tolist() if pivot is not None else None}


def solve(name, point, cameras):
    ident(name)
    obs = point["pixels"]
    require(obs, f"{name}: missing observations")
    rows, weights, observations = [], [], {}
    for view, uv in obs.items():
        cam = cameras[view]
        xy = vector(uv, 2)
        require(np.all((xy >= 0) & (xy <= cam["size"])), f"{name}: {view} point outside crop")
        observations[view] = xy
        P = np.asarray(cam["projection"])
        rows.append(P[:2] - xy[:, None] * P[2])
        weight = float(point.get("weights", {}).get(view, 1))
        require(weight > 0, "Use positive weights and omit occluded observations")
        weights.append(weight)
    tol = point.get("tolerance_px")
    require(tol is None or tol >= 0, f"{name}: invalid tolerance")
    result = {"pixels": obs, "tolerance_px": tol}
    # Normalize by camera depth so the fit minimizes errors in source pixels.
    scale = np.sqrt(weights)
    for _ in range(5):
        A = np.vstack(np.asarray(rows) * scale[:, None, None])
        xyz, _, rank, singular = np.linalg.lstsq(A[:, :3], -A[:, 3], rcond=None)
        # Nearly opposite drawings with a slight tilt still give unreliable depth.
        if rank < 3 or singular[-1] / singular[0] < 0.04:
            result.update(status="Unresolved Depth", xyz=None)
            break
        depths = np.array([np.asarray(cameras[k]["projection"])[2] @ np.r_[xyz, 1] for k in obs])
        require(np.min(depths) > 0, f"{name}: fitted point behind camera, check correspondences")
        scale = np.sqrt(weights) / depths
    else:
        errors = {k: (project(cameras[k], xyz)-xy).tolist() for k, xy in observations.items()}
        worst = max(float(np.linalg.norm(e)) for e in errors.values())
        status = "Unrated" if tol is None else ("Conflict" if worst > tol else "Within Tolerance")
        result.update(xyz=xyz.tolist(), error_xy_px=errors, max_px=worst, status=status)
    if "model_xyz" in point:
        actual = vector(point["model_xyz"], 3)
        result["model_xyz"] = actual.tolist()
        result["model_error_xy_px"] = {k: (project(cameras[k], actual)-xy).tolist()
                                       for k, xy in observations.items()}
    return result


def godot_scene(cameras, points):
    def numbers(values):
        return ", ".join(f"{v:.12g}" for v in values)
    lines = ['[gd_scene format=3]', '', '[node name="Study" type="Node3D"]',
             '', '[node name="Cameras" type="Node3D" parent="."]']
    for name, cam in cameras.items():
        basis = np.asarray(cam["basis"]).flatten().tolist()
        lines.extend(["", f'[node name="{name}" type="Camera3D" parent="Cameras"]',
                      f'transform = Transform3D({numbers(basis + cam["eye"])})',
                      f'near = {cam["near"]}', f'far = {cam["far"]}'])
        if "height" in cam:
            lines.extend(["projection = 1", f'size = {cam["height"]}'])
        else:
            lines.append(f'fov = {cam["fov"]}')
    lines.extend(["", '[node name="Landmarks" type="Node3D" parent="."]'])
    for name, p in points.items():
        if p["xyz"] is not None and p["status"] != "Conflict":
            lines.extend(["", f'[node name="{name}" type="Marker3D" parent="Landmarks"]',
                          f'position = Vector3({numbers(p["xyz"])})'])
    return "\n".join(lines) + "\n"


def surface_checks(view, size, scale, tags):
    checks = view.get("surface_checks", {})
    require(isinstance(checks, dict), "surface_checks must map names to checks")
    for name, spec in checks.items():
        require(name.strip() and isinstance(spec, dict), "Name each surface check")
        keys = {"by", "grid", "target", "after", "box", "edge", "max_px", "within_px", "min_hits", "detail"}
        require(set(spec) <= keys, f"{name}: unknown fields {sorted(set(spec) - keys)}")
        by, grid = spec.get("by", "node"), spec.get("grid", "view")
        require(by in ("node", "surface", "part", "wizard_face", "wizard_boot")
                and (by != "part" or tags), f"{name}: invalid surface classifier or missing uv_x_tags")
        require(grid in ("view", "render"), f"{name}: use the view or render grid")
        factor = scale if grid == "render" else 1
        x, y, w, h = box(spec["box"], [s*factor for s in size])
        require(isinstance(spec["target"], str) and spec["target"].strip(), f"{name}: name a target")
        if "detail" in spec:
            matches = [d for d in view.get("details", []) if d["name"] == spec["detail"]]
            require(len(matches) == 1, f"{name}: unknown detail")
            u, v, a, b = [z*factor for z in matches[0]["box"]]
            require(u <= x and v <= y and x+w <= u+a and y+h <= v+b, f"{name}: outside detail")
        total = w*h
        if "after" in spec:
            edge = spec.get("edge", "top")
            require(edge in ("top", "bottom", "left", "right"), f"{name}: invalid scan direction")
            total, length = (w, h) if edge in ("top", "bottom") else (h, w)
            require(isinstance(spec["after"], str) and spec["after"].strip()
                    and spec["after"] != spec["target"], f"{name}: name two different layers")
            require(type(spec["within_px"]) is int and type(spec["max_px"]) is int and
                    0 <= spec["within_px"] <= spec["max_px"] < length-1, f"{name}: invalid gap limits")
        else:
            require(not {"edge", "within_px", "max_px"}.intersection(spec), f"{name}: specify after for gaps")
        hits = spec.get("min_hits", total)
        require(type(hits) is int and 0 < hits <= total, f"{name}: invalid min_hits")
    return checks


def run(path, out):
    from skin_check import profile
    import garment_check
    study = read(path)
    views = study["views"]
    require(len(views) > 0, "Supply at least one view")
    cams = {}
    for view in views:
        cam = camera({**study.get("defaults", {}), **view}, path.parent)
        require(cam["id"].lower() not in {k.lower() for k in cams}, "Duplicate camera ID")
        cams[cam["id"]] = cam
    points = {key: solve(key, point, cams) for key, point in study.get("points", {}).items()}
    scale = study.get("render_scale", 1)
    require(type(scale) is int and scale > 0, "render_scale must be a positive integer")
    for key in ("asset", "material"):
        if key in study:
            require(study[key].startswith("res://"), f"{key}: use a Godot resource path")
    tags = study.get("uv_x_tags", {})
    if tags:
        require(isinstance(tags["stride"], (int, float)) and tags["stride"] > 0, "Invalid UV stride")
        labels = tags["labels"]
        require(labels and all(str(int(k)) == k for k in labels), "Use integer tag IDs")
        require(len(set(labels.values())) == len(labels), "Use unique part names")
    for view in views:
        cam = cams[view["id"]]
        checks = surface_checks(view, cam["size"], scale, tags)
        if checks:
            cam["surface_checks"] = checks
    out.mkdir(exist_ok=True, parents=True)
    save(out / "rig.json", {"study_sha": sha(path), "asset": study.get("asset", ""),
                           "material": study.get("material", ""), "render_scale": scale,
                           "cameras": cams, "points": points, "uv_x_tags": tags,
                           "spin": spin_settings(study, cams), "skin": profile(study),
                           "garments": garment_check.profile(study)})
    (out / "study.tscn").write_text(godot_scene(cams, points), encoding="utf-8")
    print(f"Saved {len(cams)} cameras and {len(points)} landmark results in {out}")
    for name, p in points.items():
        pos = np.round(p["xyz"], 7).tolist() if p["xyz"] is not None else "unknown"
        print(name, p["status"], pos, "max px", round(p.get("max_px", 0), 3) if p["xyz"] else "n/a")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("study", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    try:
        run(args.study.resolve(), args.out.resolve())
    except (KeyError, TypeError, ValueError, OSError, np.linalg.LinAlgError) as e:
        cli.error(str(e))
