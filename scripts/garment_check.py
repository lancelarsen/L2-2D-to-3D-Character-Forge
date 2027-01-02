"""Automatic fitted garment checks for exported rigs. Distances use adapter units."""
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import garment_support
import garment_seams


def measure(surface, body, garment, triangles, *, dense=True):
    """Signed clearance against the deformed carrier, including thin trim."""
    from garment_surface import points, topology
    p = points(garment)
    t = topology(triangles, len(p))
    samples = [p]
    if dense:
        samples.extend([(p[t[:,i]]+p[t[:,(i+1)%3]])*.5 for i in range(3)])
        samples.append(p[t].mean(1))
    q = np.concatenate(samples)
    d = surface.contact(body,q)[0]
    index = int(d.argmin())
    group, face = divmod(index-len(p),len(t))
    return dict(count=len(q), buried=int((d<=0).sum()), minimum=float(d[index]),
                maximum=float(d.max()), position=q[index].tolist(),
                probe="vertex" if index<len(p) else ["ab","bc","ca","center"][group],
                index=index if index<len(p) else face, dense=dense)


def summarize(rows):
    if not rows:
        raise ValueError("Expected at least one pose")
    index = min(range(len(rows)), key=lambda i: rows[i]["minimum"])
    return dict(frames=len(rows), dense_frames=sum(r["dense"] for r in rows),
                samples=sum(r["count"] for r in rows), buried=sum(r["buried"] for r in rows),
                maximum=max(r["maximum"] for r in rows), worst_frame=index, worst=rows[index])


def profile(study):
    layers = study.get("garments")
    if layers is None:
        if study.get("anatomy") or study.get("skin", {}).get("pattern"):
            raise ValueError("Inventory garments or explain their absence in garments.absent")
        return None
    if not isinstance(layers, dict) or not layers:
        raise ValueError("Expected a nonempty garment inventory")
    if "absent" in layers:
        if (len(layers) != 1 or not isinstance(layers["absent"], str)
                or len(layers["absent"].strip()) < 12):
            raise ValueError("Explain why the character has no garment surfaces")
        return layers
    for name, definition in layers.items():
        if not isinstance(definition,dict):
            raise ValueError("Expected garment clip counts and fit zones")
        clips=definition.copy()
        garment_support.policy(clips.pop("fit",None))
        seams=clips.pop("seams",None)
        if (not name.strip() or not isinstance(clips, dict) or clips.get("rest") != 1
                or any(not key.strip() or type(n) is not int or n < 1 for key,n in clips.items())):
            raise ValueError("Declare rest and the full sample count for each clip per garment")
        garment_seams.policy(seams,clips)
    return layers


def inspect(directory, capture, inventory, audit=None):
    """Recheck matching adapter evidence at review and publication. Fail closed."""
    if not inventory or "absent" in inventory:
        return None
    file = Path(directory) / "garment-results.json"
    payload = file.read_bytes()
    data = json.loads(payload)
    asset = (capture.get("draft") or {}).get("script_sha") or capture.get("asset_sha")
    if not asset or data.get("asset_sha") != asset or set(data["layers"]) != set(inventory):
        raise ValueError("Stale asset or incomplete garment evidence")
    for layer,definition in inventory.items():
        clips=definition.copy()
        # Old signed rigs can still be reopened. All new fits and reviews
        # go through profile(), which requires support and seam inventories.
        seams=clips.pop("seams",None)
        if "fit" in clips:
            zones=clips.pop("fit")
            evidence=data.get("support_zones",{}).get(layer)
            garment_support.inspect(zones,clips,evidence)
            if audit is not None:
                audit.cases["support/"+layer]=dict(require_pass=True,evidence=evidence,
                    inspect="Inspect the largest stand-off from both profiles and below. Check the pinned-to-free transition.")
        if "seams" in definition:
            evidence=data.get("seams",{}).get(layer)
            garment_seams.inspect(seams,clips,evidence)
            if evidence and audit is not None:
                audit.cases["seams/"+layer]=dict(require_pass=True,evidence=evidence,
                    inspect="Replay both sides at the largest opening and the loop. Inspect from below, "
                            "with effects hidden and restored. Check the free edges still move.")
        report = data["layers"][layer]
        if set(clips) != set(report):
            raise ValueError(f"{layer}: missing or unexpected poses")
        for name,count in clips.items():
            row = report[name]
            worst = row["worst"]
            if (row["frames"] != count or not 1 <= row["dense_frames"] <= count
                    or row["samples"] < count or not 0 <= row["worst_frame"] < count
                    or row["buried"] != 0 or worst["buried"] != 0
                    or not math.isfinite(row["maximum"])
                    or not 0 < worst["minimum"] <= row["maximum"]):
                raise ValueError(f"{layer}/{name}: clipping or incomplete pose coverage")
        if audit is not None:
            audit.cases["garment/"+layer] = dict(
                require_pass=True, evidence=report,
                inspect="Check both sides, seams, undersides, openings and trim at rest and worst "
                        "phases. Check for floating layers. Record the clip, frame and views.")
    return hashlib.sha256(payload).hexdigest()
