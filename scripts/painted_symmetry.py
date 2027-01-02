"""Measure painted feature alignment about a fixed projected mesh plane."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from fit import read, require, sha


def measure(image, spec):
    """Search on a half-pixel grid. A positive offset is toward image right."""
    axis = spec["axis_px"]
    radius = spec["search_px"]
    bands = spec["bands"]
    require(type(axis) in (int, float) and math.isfinite(axis) and float(2*axis).is_integer(), "Use a pixel edge or center for axis_px")
    h, w = image.shape[:2]
    require(type(radius) is int and 0 < radius < w/2, "Invalid search radius")
    require(isinstance(bands, dict) and bands, "Name at least one feature")
    result = {}
    for name, band in bands.items():
        require(isinstance(name, str) and name.strip() and len(band) == 6,
                "Use [top, bottom, inner, outer, max_offset_px, max_rgb_error]")
        top, bottom, inner, outer, limit, residual = band
        require(all(type(i) is int for i in band[:4]) and 0 <= top < bottom <= h
                and 0 <= inner < outer and outer+radius <= min(axis, w-axis),
                f"{name}: clipped or invalid feature band")
        require(all(type(i) in (int, float) and math.isfinite(i) for i in band[4:])
                and 0 <= limit < radius and 0 <= residual < 255,
                f"{name}: invalid alignment or color limit")
        start, stop = int(axis)-outer-radius, math.ceil(axis)+outer+radius
        patch = image[top:bottom, start:stop]
        require(np.all(patch[:, :, 3] >= 128), f"{name}: mask includes background")
        rgb = patch[:, :, :3].astype(np.float32)
        samples = np.arange(inner, outer)
        errors = []
        for step in range(-2*radius, 2*radius+1):
            center = axis-start+step/2
            left = rgb[:, int(center)-1-samples]
            right = rgb[:, math.ceil(center)+samples]
            errors.append(float(np.abs(left-right).mean()))
        best = int(np.argmin(errors))
        shift = (best-2*radius)/2
        reasons = []
        if max(errors)-min(errors) < 0.5 or sum(e <= errors[best]+1e-5 for e in errors) > 1:
            reasons.append("ambiguous or missing feature")
        if abs(shift) > limit:
            reasons.append("off center")
        if errors[2*radius] > residual:
            reasons.append("unequal paint")
        result[name] = dict(offset_px=shift, center_error=errors[2*radius],
                            best_error=errors[best], reasons=reasons)
    return result


def compare(spec, before, after, size=None):
    result = {"flags": []}
    for label, path in (("baseline", before), ("candidate", after)):
        with Image.open(path) as im:
            require(im.format == "PNG" and im.mode in ("RGB", "RGBA") and not im.is_animated,
                    "Use single-frame RGB or RGBA PNG captures")
            if size is None:
                size = im.size
            require(im.size == size, "Register the unlit captures at the same size")
            rows = measure(np.asarray(im.convert("RGBA")), spec)
        result[label] = {"sha256": sha(path), "features": rows}
    for key, row in result["candidate"]["features"].items():
        for reason in row["reasons"]:
            result["flags"].append(f"{key}: {reason}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("spec", "before", "after"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    try:
        result = compare(read(args.spec), args.before, args.after)
    except (ValueError, OSError, KeyError, TypeError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(bool(result["flags"]))


if __name__ == "__main__":
    raise SystemExit(main())
