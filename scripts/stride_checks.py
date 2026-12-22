"""Check an exported motion and outfit, including cloth fit and standing jump measurements."""

import argparse
import hashlib
import json
import math
from pathlib import Path
from zipfile import BadZipFile
from zlib import error as ZlibError

import numpy as np

from deformation import cloth


def unique_fields(items):
    fields = {}
    for key, value in items:
        if key in fields:
            raise ValueError(f"Duplicate field {key}")
        fields[key] = value
    return fields


def numbers(data, ndim):
    a = np.asarray(data)
    if a.ndim != ndim or not a.size or a.dtype.kind not in "fiu" or not np.isfinite(a).all():
        raise ValueError(f"Expected a finite, nonempty {ndim}D numeric array")
    return a.astype(float)


def sample_times(keys):
    """Pass the sorted union of relevant channel times, including both loop endpoints."""
    keys = numbers(keys, 1)
    if len(keys) < 2 or keys[0] != 0 or np.any(np.diff(keys) <= 0):
        raise ValueError("Key times must start at zero and increase to the loop duration")
    times = np.sort(np.r_[keys, keys[:-1] + np.diff(keys) / 2])
    if np.any(np.diff(times) <= 0):
        raise ValueError("Key times are too close to sample a midpoint")
    return times


def separating_gap(a, b, axis):
    """Lower bound in input units for two triangle sets. NaN means further testing is needed."""
    a, b, axis = numbers(a, 2), numbers(b, 2), numbers(axis, 1)
    length = np.linalg.norm(axis)
    if a.shape[1] != 3 or b.shape[1] != 3 or axis.size != 3 or not 0 < length < math.inf:
        raise ValueError("Supply XYZ vertices and a nonzero separating direction")
    x, y = a @ (axis / length), b @ (axis / length)
    gap = max(x.min() - y.max(), y.min() - x.max())
    return float(gap) if gap > 0 else math.nan


def check_times(times, keys):
    times = numbers(times, 1)
    wanted = sample_times(keys)
    # Accept denser captures. A single sample cannot serve as both key and midpoint.
    tol = min(1e-7 * wanted[-1], np.diff(wanted).min() / 4)
    idx = np.searchsorted(times, wanted - tol)
    if (np.any(np.diff(times) <= 0) or abs(times[0]) > tol or
            abs(times[-1] - wanted[-1]) > tol or idx[-1] >= len(times) or
            np.any(np.abs(times[idx] - wanted) > tol)):
        raise ValueError("Include every key, midpoint and loop endpoint in time order")
    return times


def limit(value, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0 or (positive and not value):
        raise ValueError("Choose finite nonnegative tolerances and positive motion floors")
    return value


def support_stats(distances, limits, key, failed, times=None, start=0):
    """Check each pose independently. Keep the worst pose for each spatial statistic."""
    if (not isinstance(limits, list) or len(limits) != 3 or
            [limit(x) for x in limits] != sorted(limits)):
        raise ValueError(f"Use ordered median, p95 and peak limits in mm for {key}")
    if np.any(distances < 0):
        raise ValueError(f"Use unsigned distances to the intended support for {key}")
    rows = np.atleast_2d(distances)[start:]
    stats = np.percentile(rows, [50, 95, 100], axis=1)
    results = {}
    for metric, values, maximum in zip(("median", "p95", "peak"), stats, limits):
        i = int(values.argmax())
        entry = results[metric] = {"value_mm": float(values[i]), "threshold_mm": maximum}
        if times is not None:
            entry.update(frame=start + i, time_s=float(times[start + i]))
        if metric == "peak":
            entry["point"] = int(rows[i].argmax())
        if values[i] > maximum:
            failed.append(f"{key}.{metric}")
    return results


def measure_cloth(pairs, clearance, times, read, failed, settled_s=None):
    """Pair full-surface clearance with local support at rest and on the same motion clock."""
    if not isinstance(pairs, dict) or not pairs or not pairs.keys() <= clearance.keys():
        raise ValueError("Declare each cloth pair in clearance_mm")
    report = {}
    for pair, spec in pairs.items():
        if "." in pair or not isinstance(spec, dict):
            raise ValueError("Use a cloth pair name without periods and a fit plan")
        rest_key = "rest_gap_" + pair
        rest = read(rest_key, 0, rest=True).item()
        minimum = clearance[pair]
        if rest < minimum:
            failed.append(rest_key)
        row = report[pair] = {"rest_mm": rest, "minimum_mm": minimum, "moving_check": "gap_" + pair}
        if set(spec) == {"free"}:
            if not isinstance(spec["free"], str) or not spec["free"].strip():
                raise ValueError(f"Explain why {pair} hangs free")
            row["free"] = spec["free"]
            continue
        if (set(spec) not in ({"zones"}, {"zones", "settled_s"}) or
                not isinstance(spec["zones"], dict) or not spec["zones"]):
            raise ValueError(f"List the supported zones for {pair} or explain why it hangs free")
        settled = None
        if "settled_s" in spec or settled_s is not None:
            seconds = limit(spec.get("settled_s", settled_s))
            settled = int(np.argmin(abs(times - seconds)))
            tol = min(1e-7 * times[-1], np.diff(times).min() / 4)
            if not 0 < settled < len(times) - 1 or abs(times[settled] - seconds) > tol:
                raise ValueError(f"Capture the settled time and subsequent frames for {pair}")
            row["settled_s"] = float(times[settled])
        row["zones"] = {}
        for zone, plan in spec["zones"].items():
            if (not zone.strip() or "." in zone or not isinstance(plan, dict) or
                    set(plan) != {"points", "rest_mm", "moving_mm"} or
                    type(plan["points"]) is not int or plan["points"] < 3):
                raise ValueError(f"Check the point count and limits for {pair}.{zone}")
            key = f"support_{pair}.{zone}"
            still, moving = read("rest_" + key, 1, rest=True), read(key, 2)
            if len(still) != plan["points"] or moving.shape[1] != len(still):
                raise ValueError(f"Missing material points for {key}")
            result = row["zones"][zone] = {"points": len(still)}
            result["rest"] = support_stats(still, plan["rest_mm"], "rest_" + key, failed)
            result["moving"] = support_stats(moving, plan["moving_mm"], key, failed, times)
            if settled is not None:
                result["settled"] = support_stats(moving, plan["rest_mm"], "settled_" + key,
                                                  failed, times, settled)
    return report


def measure_jump(spec, times, read, tracks, failed):
    """Check a two-foot standing jump with a ballistic vertical track and a return to rest."""
    events = ("takeoff_s", "apex_s", "touchdown_s", "settled_s")
    if not isinstance(spec, dict) or set(spec) != {
        *events, "gravity_mm_s2", "arc_error_mm", "floor_error_mm", "min_dip_mm",
        "transfer_mm_s", "settle_mm", "seam_mm_s", "feet"
    }:
        raise ValueError("Check standing jump fields")
    eps = min(1e-7 * times[-1], np.diff(times).min() / 4)

    def index(seconds):
        i = int(np.argmin(abs(times - limit(seconds))))
        if abs(times[i] - seconds) > eps:
            raise ValueError(f"Missing jump event or plant boundary at {seconds} s")
        return i

    off, peak, land, settled = (index(spec[k]) for k in events)
    if not (1 < off < peak < land < settled - 1 and settled < len(times) - 1):
        raise ValueError("Sample the load, launch, apex, landing, compression and settled tail in order")
    checks = {}

    def check(name, value, frame, unit, rule, bound):
        value = float(value)
        if not math.isfinite(value):
            raise ValueError(f"Invalid jump measurement {name}")
        passed = {"<": value < bound, "<=": value <= bound, ">": value > bound,
                  ">=": value >= bound}[rule]
        checks[name] = dict(value=value, unit=unit, rule=rule, threshold=bound,
                            frame=int(frame), time_s=float(times[frame]), passed=passed)
        if not passed:
            failed.append("jump." + name)

    height = read("height_mm", 1)
    gravity = limit(spec["gravity_mm_s2"], positive=True)
    dip = limit(spec["min_dip_mm"], positive=True)
    duration = times[land] - times[off]
    dt = times[off:land+1] - times[off]
    launch_speed = (height[land] - height[off]) / duration + gravity * duration / 2
    arc = height[off] + dt * (launch_speed - gravity * dt / 2)
    # Equal samples on either side of a missed apex can both look like the highest point.
    top = np.clip(launch_speed / gravity, 0, duration)
    crest = height[off] + top * (launch_speed - gravity * top / 2)
    residual = abs(height[off:land+1] - arc)
    arc_limit = limit(spec["arc_error_mm"])
    check("arc", residual.max(), off + residual.argmax(), "mm", "<=", arc_limit)
    check("rise", height[peak] - max(height[off], height[land]), peak, "mm", ">", 0)
    check("apex_miss", abs(crest - height[peak]), peak, "mm", "<=", arc_limit)
    check("higher_sample", height.max() - height[peak], height.argmax(), "mm", "<=", arc_limit)
    load = int(height[:off].argmin())
    impact = land + int(height[land:settled].argmin())
    check("crouch", min(height[0], height[off]) - height[load], load, "mm", ">=", dip)
    check("landing_dip", min(height[land], height[0]) - height[impact], impact, "mm", ">=", dip)
    speed = np.diff(height) / np.diff(times)
    for label, i, sign in (("takeoff", off, 1), ("touchdown", land, -1)):
        check(label + "_direction", min(sign * speed[i-1:i+1]), i, "mm/s", ">", 0)
        check(label + "_speed_change", abs(speed[i] - speed[i-1]), i,
              "mm/s", "<=", limit(spec["transfer_mm_s"]))

    feet = spec["feet"]
    if not isinstance(feet, dict) or set(feet) != {"L", "R"}:
        raise ValueError("Supply both jump feet")
    floor = limit(spec["floor_error_mm"])
    planted = np.r_[0:off+1, land:len(times)]
    for side, foot in feet.items():
        if not isinstance(foot, dict) or set(foot) != {"length_mm", "plants_s"}:
            raise ValueError(f"Check jump foot {side}")
        length = limit(foot["length_mm"], positive=True)
        gap = read("sole_" + side, 1)
        worst = planted[gap[planted].argmax()]
        low = off + 1 + gap[off+1:land].argmin()
        check("penetration_" + side, max(0, -gap.min()), gap.argmin(), "mm", "<=", floor)
        check("lift_" + side, max(0, gap[worst]), worst, "mm", "<=", floor)
        check("flight_" + side, gap[low], low, "mm", ">", 0)
        covered = np.zeros(len(times) - 1, dtype=bool)
        if not isinstance(foot["plants_s"], dict):
            raise ValueError("Name each ground contact interval")
        for patch, window in foot["plants_s"].items():
            if not patch.strip() or not isinstance(window, list) or len(window) != 2:
                raise ValueError("Supply a name, start and end per plant")
            a, b = map(index, window)
            if a >= b or (a < land and b > off):
                raise ValueError("A plant must span time entirely within ground support")
            covered[a:b] = True
            key = f"{side}_{patch}"
            xz = read("plant_" + key, 2)
            if xz.shape[1] != 2:
                raise ValueError("Track two ground-plane coordinates for each planted patch")
            slide = np.linalg.norm(xz[a:b+1] - xz[a], axis=1)
            check("slide_" + key, 100 * slide.max() / length, a + slide.argmax(), "%", "<", 2)
        if not (covered[:off].all() and covered[land:].all()):
            raise ValueError(f"Missing planted interval for foot {side}")

    # An identical closing key can conceal a reset. Inspect the preceding tail and both velocities.
    for name, points in [("height", height[:, None, None]), *tracks.items()]:
        distance = np.linalg.norm(points[settled:] - points[0], axis=-1).max(axis=1)
        first = (points[1] - points[0]) / (times[1] - times[0])
        last = (points[-1] - points[-2]) / (times[-1] - times[-2])
        change = np.linalg.norm(first - last, axis=-1).max()
        check("return_" + name, distance.max(), settled + distance.argmax(),
              "mm", "<=", limit(spec["settle_mm"]))
        check("seam_speed_" + name, change, len(times)-1, "mm/s", "<=", limit(spec["seam_mm_s"]))
    return dict(air_s=float(duration), expected_apex_s=float(times[off] + top),
                rise_mm=float(height[peak] - height[off]),
                compression_mm=float(height[land] - height[impact]), checks=checks)


def audit(asset, plan, samples):
    """Audit declared clearances, cloth support, moving layers and standing jump evidence."""
    names = list(samples.keys())
    if len(names) != len(set(names)):
        raise ValueError("Duplicate sample arrays")
    keys = plan["keys_s"]
    gaps, layers = plan["clearance_mm"], plan["layers"]
    if set(plan) - {"jump", "cloth"} != {"clip", "setup", "keys_s", "clearance_mm", "layers"}:
        raise ValueError("Check plan fields")
    if not isinstance(gaps, dict) or not gaps or not isinstance(layers, dict):
        raise ValueError("List the required pairs and any moving layers")
    if any(not str(k).strip() for k in [*gaps, *layers]):
        raise ValueError("Use named pairs and layers")
    if asset.stat().st_size == 0:
        raise ValueError("Empty asset")
    digest = hashlib.sha256()
    with asset.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    sha = digest.hexdigest()
    tags = {"asset_sha256": sha, "clip": plan["clip"], "setup": plan["setup"]}
    for tag, value in tags.items():
        captured = np.asarray(samples[tag])
        if (not isinstance(value, str) or not value.strip() or
                captured.ndim != 0 or captured.item() != value):
            raise ValueError(f"Mismatched {tag}")
    times = check_times(samples["seconds"], keys)
    expected = set(tags) | {"seconds"}
    failed, measurements = [], {}

    def read(key, ndim, *, rest=False):
        expected.add(key)
        a = numbers(samples[key], ndim)
        if (not rest and len(a) != len(times)) or (ndim >= 3 and a.shape[-1] != 3):
            raise ValueError(f"Check sample count or XYZ coordinates for {key}")
        return a

    def record(key, value, i, threshold, minimum=False):
        value, i = float(value), int(i)
        if not math.isfinite(value):
            raise ValueError(f"Invalid metric for {key}")
        passed = value >= threshold if minimum else value <= threshold
        measurements[key] = dict(value_mm=value, threshold_mm=threshold, frame=i,
                                 time_s=float(times[i]), phase=float(times[i] / times[-1]))
        if not passed:
            failed.append(key)

    for name, minimum in gaps.items():
        key = "gap_" + name
        values = read(key, 1)
        record(key, values.min(), values.argmin(), limit(minimum), minimum=True)

    jump_tracks = {}
    for name, spec in layers.items():
        fields = {"pin_mm", "travel_mm", "seam_mm"}
        if not isinstance(spec, dict) or set(spec) not in (fields, fields | {"bend_deg", "hem_deg"}):
            raise ValueError(f"Check the motion thresholds for {name}")
        pins = read("pins_" + name, 3)
        tips = read("tips_" + name, 3)
        drift = np.linalg.norm(pins, axis=-1).max(1)
        travel = np.linalg.norm(tips - tips[0], axis=-1).max(1)
        record("pin_" + name, drift.max(), drift.argmax(), limit(spec["pin_mm"]))
        record("travel_" + name, travel.max(), travel.argmax(),
               limit(spec["travel_mm"], positive=True), minimum=True)
        loop_points = [pins, tips]
        if "bend_deg" in spec:
            key = "panel_" + name
            panel = read(key, 4)
            loop_points.append(panel.reshape(len(times), -1, 3))
            metrics = cloth(panel, limit(spec["bend_deg"], True), limit(spec["hem_deg"], True))
            measurements[key] = metrics
            if not metrics["passed"]:
                failed.append(key)
        if "jump" in plan:
            if name == "height":
                raise ValueError("Reserve height for the vertical jump track")
            # Include the interior stations so a still hem cannot hide a snapping fold.
            jump_tracks[name] = np.concatenate(loop_points[1:], axis=1) if "bend_deg" in spec else tips
        last = len(times) - 1
        seam = max(np.linalg.norm(p[-1] - p[0], axis=-1).max() for p in loop_points)
        record("seam_" + name, seam, last, limit(spec["seam_mm"]))
    if "jump" in plan:
        measurements["jump"] = measure_jump(plan["jump"], times, read, jump_tracks, failed)
    if "cloth" in plan:
        measurements["cloth"] = measure_cloth(plan["cloth"], gaps, times, read, failed,
                                              plan.get("jump", {}).get("settled_s"))
    if set(samples.keys()) != expected:
        raise ValueError("Sample inventory differs from the plan")
    return {**tags, "frames": len(times), "duration_s": float(times[-1]), "keys": len(keys),
            "measurements": measurements, "failed": failed, "sampled_checks_passed": not failed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-cloth", action="store_true",
                        help="Require a cloth plan with rest and motion measurements")
    for name in ("asset", "plan", "samples"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
        if args.require_cloth and "cloth" not in plan:
            raise ValueError("Missing cloth plan for rest and motion")
        with args.samples.open("rb") as stream, np.load(stream, allow_pickle=False) as data:
            result = audit(args.asset, plan, data)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, ValueError, TypeError, AttributeError, OSError, OverflowError,
            EOFError, BadZipFile, ZlibError, np.linalg.LinAlgError) as error:
        parser.error(str(error))
    return int(bool(result["failed"]))


if __name__ == "__main__":
    raise SystemExit(main())
