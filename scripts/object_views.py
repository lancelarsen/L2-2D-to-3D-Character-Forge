"""Check every required object or creature silhouette. A mean cannot clear a failed angle."""
import argparse
import json
from pathlib import Path

from PIL import Image
from reference_masks import compare, evaluate


def check_views(kind, required, counts):
    if kind not in ("object", "creature"):
        raise ValueError("Use object or creature")
    if (not isinstance(required, list) or len(required) < 4 or
            not all(isinstance(k, str) and k.strip() for k in required) or
            len(set(required)) != len(required) or set(required) != set(counts)):
        raise ValueError("Supply the complete frozen camera list once per angle (at least four)")
    report = {}
    for key in required:
        hit, union = counts[key]
        if type(hit) is not int or type(union) is not int:
            raise ValueError("Supply pixel counts, not rounded scores")
        report[key] = evaluate(kind, hit, union)
    failed = [key for key, item in report.items() if item["status"] != "within_limit"]
    return dict(views=report, failed=failed, silhouettes_pass=not failed)


def audit(path):
    plan = json.loads(path.read_text(encoding="utf8"))
    counts = {}
    for key, pair in plan["views"].items():
        with Image.open(path.parent / pair["reference"]) as ref, Image.open(path.parent / pair["render"]) as actual:
            measured = compare(plan["kind"], ref, actual)
        counts[key] = measured["intersection"], measured["union"]
    return check_views(plan["kind"], plan["required"], counts)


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
