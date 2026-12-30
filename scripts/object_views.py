"""Check every required object or creature silhouette. A mean cannot clear a failed angle."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

from PIL import Image
from reference_masks import compare, evaluate


def check_views(kind, required, counts, *, minimum_iou_percent=None, protected=None):
    if kind not in ("object", "creature"):
        raise ValueError("Use object or creature")
    if (not isinstance(required, list) or len(required) < 4 or
            not all(isinstance(k, str) and k.strip() for k in required) or
            len(set(required)) != len(required) or set(required) != set(counts)):
        raise ValueError("Supply the complete frozen camera list once per angle (at least four)")
    minimum = None
    if minimum_iou_percent is not None:
        if type(minimum_iou_percent) not in (int, float) or not 95 < minimum_iou_percent <= 100:
            raise ValueError("Use a numeric minimum above 95 and at most 100, or omit it")
        minimum = Fraction(str(minimum_iou_percent))
    if protected is None:
        protected = {}
    if not isinstance(protected, dict) or set(protected) - set(required):
        raise ValueError("Protect only named required views")
    report = {}
    for key in required:
        hit, union = counts[key]
        if type(hit) is not int or type(union) is not int:
            raise ValueError("Supply pixel counts, not rounded scores")
        item = report[key] = evaluate(kind, hit, union)
        if minimum is not None:
            item["minimum_iou_percent"] = minimum_iou_percent
            item["minimum_met"] = 100 * hit >= minimum * union
            if not item["minimum_met"]:
                item["status"] = "repair"
        if key in protected:
            old_hit, old_union = protected[key]
            if type(old_hit) is not int or type(old_union) is not int or not 0 < old_union or not 0 <= old_hit <= old_union:
                raise ValueError("Invalid protected pixel counts")
            delta = hit * old_union - old_hit * union
            item.update(previous_intersection=old_hit, previous_union=old_union,
                        change_pp=100 * delta / (union * old_union), regressed=delta < 0)
            if delta < 0:
                item["status"] = "repair"
    failed = [key for key, item in report.items() if item["status"] != "within_limit"]
    return dict(views=report, failed=failed, silhouettes_pass=not failed)


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Repeated field or camera in plan")
    return obj


def audit(path):
    plan = json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique_fields)
    if not isinstance(plan, dict) or not isinstance(plan.get("views"), dict):
        raise ValueError("Supply a plan with a views object")
    if "minimum_iou_percent" in plan and plan["minimum_iou_percent"] is None:
        raise ValueError("Omit minimum_iou_percent to use the standard limit")
    counts = {}
    protected = {}
    for key, pair in plan["views"].items():
        with Image.open(path.parent / pair["reference"]) as ref, Image.open(path.parent / pair["render"]) as actual:
            measured = compare(plan["kind"], ref, actual)
            if "protected_render" in pair:
                with Image.open(path.parent / pair["protected_render"]) as prior:
                    before = compare(plan["kind"], ref, prior)
                protected[key] = before["intersection"], before["union"]
        counts[key] = measured["intersection"], measured["union"]
    return check_views(plan["kind"], plan["required"], counts,
                       minimum_iou_percent=plan.get("minimum_iou_percent"), protected=protected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.plan)
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    raise SystemExit(int(not result["silhouettes_pass"]))
