"""Compare repeated face, hand or foot corrections with one registered baseline and plan."""

import argparse
import json
from pathlib import Path

from face_check import measure, notes_file, report_file, verify
from fit import read, require


def assess(plan, baseline, passes):
    """Recompute every attempt. A plateau calls for diagnosis, never approval."""
    history = []
    best = None
    stale = 0
    verified = []
    seen = set()
    for folder in passes:
        result = measure(plan, baseline, folder)
        require(read(folder / report_file(result)) == result,
                f"{folder}: stale report or different baseline, artwork or plan")
        token = result["review_id"]
        require(token not in seen, f"{folder}: duplicate pass")
        seen.add(token)
        problems = result["flags"].copy()
        notes = folder / notes_file(result)
        if problems:
            state = "repair"
        elif not notes.exists():
            state = "inspect"
        else:
            try:
                verify(result, read(notes))
            except ValueError as exc:
                state = "review"
                problems.append(str(exc))
            else:
                state = "verified"
                verified.append(str(folder))
        if state in ("inspect", "verified"):
            stale = 0
        elif best is None or len(problems) < best:
            stale = 0
            best = len(problems)
        else:
            stale += 1
        history.append(dict(folder=str(folder), review_id=token, state=state,
                            minimum_iou=result["minimum_iou"],
                            issues=problems, diagnose=stale >= 2))
    require(history, "Supply at least one correction pass")
    last = history[-1]
    if last["state"] == "verified":
        action = ("run bare_head.py on the complete head history"
                  if read(plan).get("stage") == "bare_head" else "verify delivery")
    elif last["diagnose"]:
        action = "check registration and change approach"
    elif last["state"] in ("review", "inspect"):
        action = "inspect paint and clay"
    else:
        action = "correct local failures"
    return dict(action=action, verified=verified, passes=history)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("passes", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        summary = assess(args.plan, args.baseline, args.passes)
    except (ValueError, OSError, KeyError, TypeError, IndexError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(summary, indent=2))
    if summary["passes"][-1]["state"] != "verified":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
