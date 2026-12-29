"""Scan aligned skin passes. Highlight candidates for review, never repaint them."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from fit import require, sha


def profile(study):
    """Carry the study's selection into the rig, including anatomy-only studies."""
    selection = study.get("skin", {})
    require(isinstance(selection, dict) and not set(selection) - {"pattern", "absent"},
            "skin must contain a material/node pattern or an absence reason")
    if "absent" in selection:
        require(len(selection) == 1 and isinstance(selection["absent"], str)
                and len(selection["absent"].strip()) >= 12, "Explain why no skin is visible")
    if "pattern" in selection:
        require(isinstance(selection["pattern"], str) and selection["pattern"].strip(),
                "Expected a nonempty skin pattern")
    return {**selection, "required": bool(study.get("anatomy") or "pattern" in selection)}


def transition_map(raw, valid, step):
    """Score bends in unlit color ramps on continuous strips of exposed skin."""
    # Sample both directions so a bright band and a dark seam get equal scrutiny.
    # A constant slope cancels. Each strip must stay inside the mask, including
    # the transverse smoothing footprint, even when a protected line is narrow.
    radius = max(1, step // 3)
    blurred = np.asarray(raw.convert("RGB").filter(ImageFilter.BoxBlur(radius)),
                         dtype=np.float32)
    safe = np.asarray(Image.fromarray(valid.astype("uint8")).filter(
        ImageFilter.MinFilter(2*radius+1)), dtype=bool)
    score = np.zeros(valid.shape, dtype=np.float32)
    for axis in (0, 1):
        rgb = blurred.swapaxes(0, axis)
        out = score.swapaxes(0, axis)
        invalid = np.pad((~safe.swapaxes(0, axis)).cumsum(axis=0), ((1, 0), (0, 0)))
        for reach in (step, 2*step):
            if len(out) <= 2*reach:
                continue
            strip = invalid[2*reach+1:] == invalid[:-2*reach-1]
            bend = rgb[reach:-reach] - .5*(rgb[:-2*reach] + rgb[2*reach:])
            segment = out[reach:-reach]
            np.maximum(segment, np.abs(bend).max(axis=2), out=segment, where=strip)
    return score


def signals(paint, raw, clay, mask):
    """Compare short and long spatial scales within each connected skin area."""
    yy, xx = np.nonzero(mask)
    require(len(xx) >= 64, "Too little skin for this angle. Check mask or framing.")
    step = max(3, round(min(mask.shape) / 68))
    bounds = np.s_[max(0, yy.min()-4*step):yy.max()+4*step+1,
                   max(0, xx.min()-4*step):xx.max()+4*step+1]
    valid = mask[bounds]
    # Erode boundary pixels and exclude masked regions from both blur kernels.
    def smooth(a, radius):
        return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32)
    binary = valid.astype("uint8") * 255
    inner = np.asarray(Image.fromarray(binary).filter(ImageFilter.MinFilter(5))) == 255
    require(inner.sum() >= 20, "Skin mask is too thin. Use a closer camera.")
    scales = [max(0.8, step/6), step, step*2.5]
    weights = [255 / np.maximum(1, smooth(binary, s)) for s in scales]
    def delta(a):
        covered = np.where(valid, a, 0).astype("uint8")
        short, mid, broad = [smooth(covered, s)*w for s, w in zip(scales, weights)]
        return np.maximum(mid-short, (broad-short)*.78)
    def luma(im):
        return delta(np.asarray(im.convert("L"))[bounds])
    color, light, shape = map(luma, [raw, paint, clay])
    # Color casts may have no luminance signature. Measure red and blue chroma too.
    _, cb, cr = raw.convert("YCbCr").split()
    chroma = np.zeros_like(color)
    for channel in (cb, cr):
        c = np.asarray(channel)[bounds]
        chroma = np.maximum(chroma, np.maximum(delta(c), delta(255-c)))
    # Suppress only nearby duplicates. A material peak and a true crease can coincide.
    def measure(values, threshold):
        local = np.where(inner, values, -np.inf)
        peaks = []
        for _ in range(4):
            y, x = np.unravel_index(local.argmax(), local.shape)
            if local[y, x] < threshold:
                break
            peaks.append([int(x+bounds[1].start), int(y+bounds[0].start),
                          round(float(local[y, x]), 2)])
            r = 3*step
            local[max(0, y-r):y+r+1, max(0, x-r):x+r+1] = -np.inf
        return {"p95": round(float(np.percentile(values[inner], 95)), 2),
                "pixels": int(np.count_nonzero(inner & (values >= threshold))), "peaks": peaks}
    crop = Image.fromarray(np.asarray(raw.convert("RGB"))[bounds])
    transition = transition_map(crop, valid, step)
    return dict(transition=measure(transition, 10), samples=int(inner.sum()), color=measure(color, 12), cast=measure(chroma, 10),
                clay=measure(shape, 14), light=measure(light-np.maximum(color, 0), 12))


def read_frame(root, frame):
    images = {}
    for mode in ("paint", "raw", "clay", "mask", "protect"):
        if mode == "protect" and mode not in frame:
            continue
        name, digest = frame[mode]
        require(re.fullmatch(r"[\w-]+\.png", name) and (root/name).resolve().parent == root.resolve(),
                "Skin capture must be a local PNG")
        require(sha(root/name) == digest, f"Stale skin capture {name}")
        with Image.open(root/name) as img:
            require(img.format == "PNG", "Expected lossless PNG")
            images[mode] = img.convert("RGBA")
    require(len({im.size for im in images.values()}) == 1, "Misaligned skin capture sizes")
    def coverage(name):
        return np.asarray(images[name].getchannel("A")) > 127
    body = coverage("paint")
    for key in ("raw", "clay"):
        require(np.count_nonzero(coverage(key) ^ body) <= body.sum()*.005,
                f"Unregistered skin silhouette in {key}")
    mask = np.asarray(images["mask"].convert("L")) > 240
    mask &= coverage("mask")
    require(np.count_nonzero(mask & ~body) <= mask.sum()*.005, "Skin mask outside silhouette")
    if "protect" in images:
        mask &= ~(coverage("protect") & (np.asarray(images["protect"].convert("L")) > 127))
    return images, signals(images["paint"], images["raw"], images["clay"], mask & body)


def scan(root, plan, digest, audit=None):
    require(digest and plan["asset_sha"] == digest, "Skin captures belong to a different asset")
    rows, images = [], []
    required = {(a, 0) for a in range(0, 360, 15)}
    required.update((a, p) for a in range(0, 360, 90) for p in (-35, 35))
    angles = [(f["yaw"], f["pitch"]) for f in plan["frames"]]
    require(len(angles) == len(set(angles)) and required.issubset(angles),
            "Include the complete skin turn at 15 degrees plus upper and lower views")
    for frame in plan["frames"]:
        ims, result = read_frame(root, frame)
        row = dict(yaw=frame["yaw"], pitch=frame["pitch"], **result)
        rows.append(row)
        if audit is None:
            continue
        from inspection import tile, grid
        for key in ("paint", "raw", "clay", "mask"):
            img = ims[key]
            ratio = min(1, 360/max(img.size))
            size = tuple(max(1, round(n*ratio)) for n in img.size)
            images.append((f"{row['yaw']} / {row['pitch']}   {key}", tile(img, size)))
        if len(images) == 16 or len(rows) == len(angles):
            require(len({im.size for _, im in images}) == 1, "Use consistent skin framing")
            audit.sheet(f"skin/{len(rows):03}", grid(images, 4), degrees=[list(pair) for pair in angles[len(rows)-len(images)//4:len(rows)]],
                        signals=rows[-(len(images)//4):], inspect_at_full_size=True, require_pass=True)
            images.clear()
    fingerprint = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
    return dict(asset_sha=digest, evidence_sha=fingerprint, frames=rows)


def inspect(directory, capture, audit=None):
    """Used by both review and gallery verification. Older non-character reviews still work."""
    plan = capture.get("skin")
    if not plan or "frames" not in plan:
        return None
    asset = (capture.get("draft") or {}).get("script_sha") or capture.get("asset_sha")
    report = scan(directory/"skin", plan, asset, audit)
    file = directory/"skin-results.json"
    if audit is not None and not audit.checking:
        file.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    else:
        require(json.loads(file.read_text(encoding="utf-8")) == report, "Stale skin report")
    return report["evidence_sha"]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path, help="Folder containing plan.json and aligned PNGs")
    cli.add_argument("--asset", type=Path, required=True)
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    try:
        plan = json.loads((args.directory/"plan.json").read_text(encoding="utf-8"))
        result = scan(args.directory, plan, sha(args.asset))
        dest = args.directory/"skin-results.json"
        if args.verify:
            require(json.loads(dest.read_text(encoding="utf-8")) == result, "Stale skin report")
        else:
            dest.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
        print(f"{len(result['frames'])} views measured. Review peaks and joins in {dest}")
    except (KeyError, TypeError, ValueError, OSError) as e:
        cli.error(str(e))


if __name__ == "__main__":
    main()
