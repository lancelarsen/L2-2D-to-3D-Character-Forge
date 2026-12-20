"""Compare a recorded set of anatomy measurements with a separate reference plan."""

import argparse
import hashlib
import json
import math
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value):
    require(type(value) in (int, float) and math.isfinite(value), "Expected a finite number")
    return value


def reading(kind, value):
    if kind == "relief" and isinstance(value, list):
        require(len(value) == 3, "Relief needs three evenly spaced depth samples")
        left, center, right = map(number, value)
        return number(center - (left + right) / 2)
    if kind != "ratio":
        return number(value)
    require(isinstance(value, list) and len(value) == 2, "A ratio needs two distances")
    a, b = map(number, value)
    require(a > 0 and b > 0, "Distances must be positive")
    return number(a / b)


def inventory(items, label):
    require(isinstance(items, dict) and items, f"Missing {label}")
    require(all(isinstance(k, str) and k.strip() for k in items), f"Invalid name in {label}")
    return items


def digest(path):
    require(path.is_file() and path.stat().st_size > 0, f"Missing or empty file {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(plan, report, asset, folder):
    """Test each declared landmark independently. Averages never override failures."""
    inventory(plan, "plan")
    inventory(report, "measurements")
    asset_id = digest(asset)
    require(report.get("sha256") == asset_id, "Measurements belong to another asset")
    stage = plan["stage"]
    require(stage in ("construction", "pre-rig", "post-rig", "delivery"), "Unknown review stage")
    movements = plan["motions"]
    require(
        isinstance(movements, list)
        and all(isinstance(m, str) and m.strip() for m in movements)
        and len(set(movements)) == len(movements),
        "Invalid motion list",
    )
    require(stage != "post-rig" or movements, "List the poses or motions checked after rigging")
    rules = inventory(plan["checks"], "planned checks")
    values = inventory(report["values"], "recorded values")
    require(rules.keys() == values.keys(), "Measured and planned landmarks differ")
    results = {}
    kinds = set()
    for label, rule in rules.items():
        inventory(rule, label)
        kind = rule["kind"]
        require(
            kind in ("ratio", "relief", "appearance", "position"),
            f"Unknown measurement for {label}",
        )
        kinds.add(kind)
        for field in ("unit", "source"):
            require(
                isinstance(rule[field], str) and rule[field].strip(), f"Missing {field} for {label}"
            )
        limit = number(rule["tolerance"])
        require(limit >= 0, "Negative tolerance")
        expected = reading(kind, rule["target"])
        measured = reading(kind, values[label])
        delta = number(abs(measured - expected))
        results[label] = {
            "expected": expected,
            "actual": measured,
            "error": delta,
            "tolerance": limit,
            "unit": rule["unit"],
            "passed": delta <= limit or math.isclose(delta, limit, rel_tol=1e-12),
        }
    require({"ratio", "relief"} <= kinds, "Include both proportions and surface relief")
    reviews = inventory(report["reviews"], "visual reviews")
    required = {"clay", "paint"} | {"motion/" + name for name in movements}
    require(reviews.keys() == required, "Supply clay, paint and each planned motion review")
    evidence = {}
    for name, row in reviews.items():
        inventory(row, name)
        require(
            type(row["passed"]) is bool and isinstance(row["note"], str) and row["note"].strip(),
            f"Missing visual result for {name}",
        )
        require(isinstance(row["file"], str), f"Missing evidence path for {name}")
        evidence[name] = dict(row, sha256=digest(folder / row["file"]))
    failures = [k for k, v in results.items() if not v["passed"]]
    failures.extend("review/" + k for k, v in evidence.items() if not v["passed"])
    return {
        "sha256": asset_id,
        "stage": stage,
        "checks": results,
        "reviews": evidence,
        "failed": failures,
        "passed": not failures,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--asset", type=Path, required=True)
    opts = parser.parse_args()
    try:
        out = check(
            json.loads(opts.plan.read_bytes()),
            json.loads(opts.measurements.read_bytes()),
            opts.asset,
            opts.measurements.parent,
        )
        out["plan_sha256"] = digest(opts.plan)
    except (ValueError, KeyError, TypeError, OverflowError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(out, indent=2, allow_nan=False))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
