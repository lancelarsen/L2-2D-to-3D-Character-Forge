"""Audit the files for a broad 2D character request. Visual review is separate."""

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image

ROLES = (
    "hero",
    "construction",
    "hands",
    "feet",
    "portrait",
    "bare_head",
    "outfits",
    "equipment",
    "poses",
)


def identify(path):
    with Image.open(path) as image:
        # Ignore filenames, PNG metadata and invisible color when checking reuse.
        rgba = image.convert("RGBA")
        pixels = rgba.convert("RGBa")
        if not any(low != high for low, high in pixels.getextrema()):
            raise ValueError("blank or transparent sheet")
        key = hashlib.sha256(str(image.size).encode() + pixels.tobytes()).hexdigest()
    return {
        "size": list(image.size),
        "pixel_sha256": key,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def inspect(manifest):
    items = json.loads(manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(items, dict):
        raise TypeError("Expected a map of roles to sheet paths")
    files, exceptions, seen = {}, {}, {}
    problems = [f"Unknown role: {name}" for name in sorted(items.keys() - set(ROLES))]
    for role in ROLES:
        value = items.get(role)
        if isinstance(value, dict) and set(value) == {"not_applicable"}:
            why = value["not_applicable"]
            if role in ("hero", "construction") or not isinstance(why, str) or not why.strip():
                problems.append(f"{role}: invalid omission")
            else:
                exceptions[role] = why.strip()
            continue
        paths = value if isinstance(value, list) else [value]
        if not paths:
            problems.append(f"{role}: missing sheet")
        for name in paths:
            if not isinstance(name, str) or not name.strip():
                problems.append(f"{role}: missing sheet path")
                continue
            try:
                record = identify(manifest.parent / name)
            except (OSError, ValueError, Image.DecompressionBombError) as exc:
                problems.append(f"{role}: {name}: {exc}")
                continue
            fingerprint = record["pixel_sha256"]
            if fingerprint in seen:
                problems.append(f"{role}: {name} repeats {seen[fingerprint]}")
            else:
                seen[fingerprint] = f"{role} ({name})"
            files.setdefault(role, []).append(dict(path=name, **record))
    return {
        "files": files,
        "not_applicable": exceptions,
        "problems": problems,
        "action": "repair" if problems else "review views and exceptions",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.manifest)
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(bool(result["problems"]))


if __name__ == "__main__":
    raise SystemExit(main())
