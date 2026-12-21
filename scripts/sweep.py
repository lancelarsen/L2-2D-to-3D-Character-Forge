"""Build evidence sheets and detect visual regressions in matching captures."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def read(folder):
    frames = json.loads((folder / "frames.json").read_text())["frames"]
    for f in frames:
        p = folder / f["file"]
        if hashlib.sha256(p.read_bytes()).hexdigest() != f["sha"]:
            raise ValueError(f"Changed capture {p}")
    return frames


def surface(p):
    with Image.open(p) as image:
        bg = Image.new("RGB", image.size, "#292830")
        bg.paste(image, mask=image.getchannel("A"))
        return bg


def edges(a):
    return (np.abs(np.diff(a, axis=0, append=a[-1:, :])) +
            np.abs(np.diff(a, axis=1, append=a[:, -1:])))


def compare(before, after):
    a, b = [np.asarray(im.convert("L"), float) for im in (before, after)]
    def tiles(x):
        h, w = np.array(x.shape)//40
        return x[:40*h, :40*w].reshape(h, 40, w, 40).mean((1, 3))
    old, new = tiles(edges(a)), tiles(edges(b))
    lost = (old > 6) & (new < old*.65)
    dark = tiles(a-b) > 22
    return {"rmse": float(np.mean((a-b)**2)**.5),
            "detail_loss": np.argwhere(lost).tolist(), "darker": np.argwhere(dark).tolist()}


def report(folder, previous=None):
    frames = read(folder)
    if previous:
        old = read(previous)
        if [{k:v for k,v in f.items() if k!="sha"} for f in frames] != [
                {k:v for k,v in f.items() if k!="sha"} for f in old]:
            raise ValueError("Camera, equipment or motion mismatch")
    results = {}
    for group in dict.fromkeys(f["group"] for f in frames):
        items = [f for f in frames if f["group"] == group]
        fit = group.startswith(("sleeves-", "pants-"))
        size = 320 if fit or group in ("detail", "hands", "handClay", "waist", "boots", "drape",
                                       "hemWalk", "hemRun", "kneesWalk", "kneesRun") else 192
        sheet = Image.new("RGB", (4*size, ((len(items)+3)//4)*(size+20)), "#16151a")
        draw = ImageDraw.Draw(sheet)
        for i, f in enumerate(items):
            im = surface(folder / f["file"])
            if previous:
                results[f["file"]] = compare(surface(previous / f["file"]), im)
            x, y = (i%4)*size, (i//4)*(size+20)
            sheet.paste(im.resize((size,size)), (x,y))
            label = f'{Path(f["file"]).stem} {f["yaw"]}/{f["pitch"]} {f["phase"]:.3f}'
            if fit:
                label += " " + f["name"]
            draw.text((x+4,y+size+2), label + (" bare" if f["gear"] else ""), fill="white")
        sheet.save(folder / (group+".jpg"), quality=92)
    (folder/"changes.json").write_text(json.dumps(results, indent=2))
    print(len(frames), "frames,", len(results), "comparisons,",
          sum(bool(v["detail_loss"] or v["darker"]) for v in results.values()), "flagged for review")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--previous", type=Path)
    evidence = parser.add_mutually_exclusive_group(required=True)
    evidence.add_argument("--symmetry", type=Path, help="Matched samples from this export")
    evidence.add_argument("--symmetry-gap", help="Explain missing evidence or a fully asymmetric design")
    landmarks = parser.add_mutually_exclusive_group(required=True)
    landmarks.add_argument("--landmarks", type=Path, help="Evaluated joint surface samples")
    landmarks.add_argument("--landmark-gap", help="Explain missing samples (blocks approval)")
    landmarks.add_argument("--no-hinges", help="Explain why this design has no relevant hinges")
    args = parser.parse_args()
    if not args.landmarks and not (args.landmark_gap or args.no_hinges or "").strip():
        parser.error("Explain missing or inapplicable hinge evidence")
    report(args.folder, args.previous)
    from symmetry import check
    manifest = json.loads((args.folder / "frames.json").read_text())
    hashes = [sha for key, sha in manifest["files"].items() if key.lower().endswith(".glb")]
    try:
        result = (check(args.symmetry, hashes, final=True) if args.symmetry else
                  {"passed": False, "gap": args.symmetry_gap})
    except (OSError, KeyError, ValueError) as error:
        result = {"passed": False, "gap": str(error)}
    (args.folder / "symmetry.json").write_text(json.dumps(result, indent=2))
    from joint_landmarks import check as check_landmarks
    if args.landmarks:
        try:
            data = json.loads(args.landmarks.read_text(encoding="utf-8-sig"))
            joints = check_landmarks(data, manifest["files"])
        except (ValueError, OSError, OverflowError, FloatingPointError) as error:
            joints = {"passed": False, "gap": str(error)}
    elif args.no_hinges:
        joints = {"applicable": False, "reason": args.no_hinges}
    else:
        joints = {"passed": False, "gap": args.landmark_gap}
    (args.folder / "landmarks.json").write_text(json.dumps(joints, indent=2))
    if not result["passed"] or joints.get("passed") is False:
        raise SystemExit("Inspection incomplete. Review symmetry.json and landmarks.json.")
