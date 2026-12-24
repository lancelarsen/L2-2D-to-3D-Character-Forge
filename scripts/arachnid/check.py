"""Static, Y-up spider GLB inspection. Run with trimesh, numpy and rtree."""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import trimesh

LEGS = {s + str(i) for s in "LR" for i in range(1,5)}

def inventory(plan):
    if set(plan["legs"]) != LEGS:
        raise ValueError("Expected eight chains, L1 through R4")
    names = []
    for role, count in (("eyes",plan["eye_count"]), ("palps",2), ("fangs",2)):
        if type(count) is not int or count < 0 or len(plan[role]) != count:
            raise ValueError("Wrong count for " + role)
        names.extend(plan[role])
    for key, leg in plan["legs"].items():
        if not leg["chain"] or not leg["claws"] or type(leg["planted"]) is not bool:
            raise ValueError("Incomplete walking leg " + key)
        names.extend(leg["chain"] + leg["claws"])
    roots = {x["root"] for x in plan["legs"].values()}
    if len(set(names)) != len(names) or roots.intersection(names):
        raise ValueError("Repeated structure or palp counted as a walking part")
    if not np.isfinite([plan["floor"],plan["tolerance"]]).all() or plan["tolerance"] <= 0:
        raise ValueError("Check floor and tolerance")
    return roots.union(names)

def overlap(a,b):
    """Look for a positive volume witness in the common bounding box."""
    for first, second in ((a,b),(b,a)):
        v = first.vertices
        samples = v[np.all((v > second.bounds[0]) & (v < second.bounds[1]), axis=1)]
        if len(samples) and second.contains(samples[::max(1,len(samples)//80)]).any():
            return True
    return False

def check(scene,plan):
    objects = {}
    for name in inventory(plan):
        transform, geom = scene.graph[name]
        objects[name] = scene.geometry[geom].copy().apply_transform(transform)
        if not objects[name].is_volume:
            raise ValueError("Expected closed outward solid for " + name)
    rows, issues = {}, []
    for key,leg in sorted(plan["legs"].items()):
        route = [leg["root"]] + leg["chain"]
        pairs = list(zip(route,route[1:])) + [(route[-1],n) for n in leg["claws"]]
        gaps = [(a,b) for a,b in pairs if not overlap(objects[a],objects[b])]
        offsets = [float(objects[n].bounds[0,1]-plan["floor"]) for n in leg["claws"]]
        contact = min(offsets)
        if (contact < -plan["tolerance"] or
            (contact <= plan["tolerance"]) != leg["planted"]):
            issues.append(key + " ground")
        if gaps:
            issues.append(key + " seating")
        rows[key] = dict(claw_offsets=offsets, unresolved_pairs=gaps)
    return dict(legs=rows, issues=issues)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset",type=Path)
    parser.add_argument("plan",type=Path)
    args = parser.parse_args()
    report = check(trimesh.load_scene(args.asset,process=False),
                   json.loads(args.plan.read_text(encoding="utf-8-sig")))
    report["sha256"] = hashlib.sha256(args.asset.read_bytes()).hexdigest()
    print(json.dumps(report,indent=2))
    raise SystemExit(int(bool(report["issues"])))
