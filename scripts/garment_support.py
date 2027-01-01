"""Audit the intended carrier in millimetres at fixed material samples."""
import math
import numpy as np

def sample(distances_mm):
    """One oriented distance per material point, same ordering every pose."""
    d=np.asarray(distances_mm,dtype=float)
    if d.ndim!=1 or not len(d) or not np.isfinite(d).all():
        raise ValueError("Expected finite signed distances for a nonempty zone")
    return dict(count=len(d),minimum=float(d.min()),median=float(np.median(d)),
                p95=float(np.percentile(d,95)),peak=float(d.max()),
                closest=int(d.argmin()),farthest=int(d.argmax()))

def policy(zones):
    if not isinstance(zones,dict) or not zones:
        raise ValueError("Inventory fitted zones by side, including edges, or explain free fabric")
    for zone,limits in zones.items():
        if not zone.strip():
            raise ValueError("Name each support zone")
        if zone=="free":
            if not isinstance(limits,str) or len(limits.strip())<12:
                raise ValueError("Explain where the free fabric starts and why")
            continue
        if not isinstance(limits,dict) or not isinstance(limits.get("carrier"),str) or not limits["carrier"].strip():
            raise ValueError("Name the underlying surface for "+zone)
        values=[limits.get(key) for key in ("p95_mm","peak_mm")]
        if any(type(v) not in (int,float) or not math.isfinite(v) for v in values) or not 0<values[0]<=values[1]:
            raise ValueError("Set positive P95 and peak limits in mm for "+zone)

def inspect(zones,clips,evidence):
    """Reject lifted fabric even if every clearance test passes."""
    policy(zones)
    if not isinstance(evidence,dict) or set(evidence)!=set(zones)-{"free"}:
        raise ValueError("Missing or unexpected support zones")
    for zone,records in evidence.items():
        limits=zones[zone]
        if records.get("carrier")!=limits["carrier"] or set(records.get("poses",{}))!=set(clips):
            raise ValueError(zone+": wrong support or missing clips")
        count=None
        for clip,n in clips.items():
            rows=records["poses"][clip]
            if not isinstance(rows,list) or len(rows)!=n:
                raise ValueError(f"{zone}/{clip}: expected {n} gap measurements")
            for frame,row in enumerate(rows):
                label=f"{zone}/{clip} sample {frame}"
                size=row.get("count")
                if type(size)!=int or size<1 or (count is not None and size!=count):
                    raise ValueError(label+": material sample count changed")
                count=size
                for key in ("closest","farthest"):
                    if type(row.get(key))!=int or not 0<=row[key]<size:
                        raise ValueError(label+": missing material index")
                d=[row.get(k) for k in ("minimum","median","p95","peak")]
                if any(type(x) not in (int,float) or not math.isfinite(x) for x in d) or d!=sorted(d) or d[0]<=0:
                    raise ValueError(label+": invalid distances or penetration")
                if d[2]>limits["p95_mm"] or d[3]>limits["peak_mm"]:
                    raise ValueError(f"{label}: floating above {limits['carrier']}, P95 {d[2]:.3f} mm, peak {d[3]:.3f} mm at point {row['farthest']}")
    return True
