"""Static, Y-up spider GLB inspection. Run with trimesh, numpy and rtree."""

import argparse
import hashlib
import json
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np
import trimesh

LEGS = {s + str(i) for s in "LR" for i in range(1, 5)}


def inventory(plan):
    if set(plan["legs"]) != LEGS:
        raise ValueError("Expected eight chains, L1 through R4")
    names = []
    for role, count in (("eyes", plan["eye_count"]), ("palps", 2), ("fangs", 2)):
        if type(count) is not int or count < 0 or len(plan[role]) != count:
            raise ValueError("Wrong count for " + role)
        names.extend(plan[role])
    for key, leg in plan["legs"].items():
        if not leg["chain"] or not leg["claws"] or type(leg["planted"]) is not bool:
            raise ValueError("Incomplete walking leg " + key)
        if "grounded_claws" in leg:
            tips = leg["grounded_claws"]
            if (
                not isinstance(tips, list)
                or len(tips) != len(set(tips))
                or not set(tips).issubset(leg["claws"])
                or bool(tips) != leg["planted"]
            ):
                raise ValueError("Check the intended contact set for " + key)
        if "claw_axis" in leg:
            axis = np.asarray(leg["claw_axis"], dtype=float)
            if (
                len(leg["claws"]) != 2
                or axis.shape != (3,)
                or not np.isfinite(axis).all()
                or not np.max(abs(axis))
            ):
                raise ValueError(
                    "Supply two hooks and a nonzero world-space claw_axis for " + key
                )
        names.extend(leg["chain"] + leg["claws"])
    roots = {x["root"] for x in plan["legs"].values()}
    if len(set(names)) != len(names) or roots.intersection(names):
        raise ValueError("Repeated structure or palp counted as a walking part")
    if (
        not np.isfinite([plan["floor"], plan["tolerance"]]).all()
        or plan["tolerance"] <= 0
    ):
        raise ValueError("Check floor and tolerance")
    return roots.union(names)


def overlap(a, b):
    """Look for a positive volume witness in the common bounding box."""
    for first, second in ((a, b), (b, a)):
        v = first.vertices
        samples = v[np.all((v > second.bounds[0]) & (v < second.bounds[1]), axis=1)]
        if (
            len(samples)
            and second.contains(samples[:: max(1, len(samples) // 80)]).any()
        ):
            return True
    return False


def check(scene, plan):
    objects = {}
    for name in inventory(plan):
        transform, geom = scene.graph[name]
        objects[name] = scene.geometry[geom].copy().apply_transform(transform)
        if not objects[name].is_volume:
            raise ValueError("Expected closed outward solid for " + name)
    rows, issues = {}, []
    for key, leg in sorted(plan["legs"].items()):
        route = [leg["root"]] + leg["chain"]
        pairs = list(pairwise(route)) + [(route[-1], n) for n in leg["claws"]]
        gaps = [(a, b) for a, b in pairs if not overlap(objects[a], objects[b])]
        offsets = [float(objects[n].bounds[0, 1] - plan["floor"]) for n in leg["claws"]]
        contact = min(offsets)
        if (
            contact < -plan["tolerance"]
            or (contact <= plan["tolerance"]) != leg["planted"]
        ):
            issues.append(key + " ground")
        if gaps:
            issues.append(key + " seating")
        rows[key] = {"claw_offsets": offsets, "unresolved_pairs": gaps}
        if "grounded_claws" in leg:
            touching = [
                name
                for name, height in zip(leg["claws"], offsets)
                if abs(height) <= plan["tolerance"]
            ]
            rows[key]["grounded_claws"] = touching
            if set(touching) != set(leg["grounded_claws"]):
                issues.append(key + " claw contacts")
        if "claw_axis" in leg:
            # A positive interval gap separates the whole solids including
            # all triangle interiors. A failed axis alone cannot prove contact.
            axis = np.array(leg["claw_axis"], dtype=float)
            axis /= np.max(abs(axis))
            axis /= np.linalg.norm(axis)
            a, b = (objects[name].vertices @ axis for name in leg["claws"])
            gap = float(max(a.min() - b.max(), b.min() - a.max()))
            rows[key]["claw_axis_gap"] = gap
            if gap <= plan["tolerance"]:
                issues.append(key + " claw clearance unresolved")
        if (
            len(leg["claws"]) > 1
            and rows[key].get("claw_axis_gap", 0) <= plan["tolerance"]
        ):
            rows[key]["sampled_claw_overlaps"] = [
                [a, b]
                for a, b in combinations(leg["claws"], 2)
                if overlap(objects[a], objects[b])
            ]
    return {"legs": rows, "issues": issues}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    report = check(
        trimesh.load_scene(args.asset, process=False),
        json.loads(args.plan.read_text(encoding="utf-8-sig")),
    )
    report["sha256"] = hashlib.sha256(args.asset.read_bytes()).hexdigest()
    print(json.dumps(report, indent=2))
    raise SystemExit(int(bool(report["issues"])))
