"""Check matched surface samples in an unposed local frame."""
import argparse
import json
from pathlib import Path

import numpy as np


def measure(points, labels, tolerance):
    xyz = np.asarray(points, dtype=float)
    mask = np.asarray(labels)
    if (xyz.ndim != 3 or xyz.shape[2] != 3 or xyz.shape[1] < 3 or not xyz.size
            or not np.isfinite(xyz).all() or not np.isfinite(tolerance) or tolerance < 0):
        raise ValueError("Expected finite rows of paired XYZ samples and a nonnegative tolerance")
    if mask.ndim != 2 or mask.shape[1] < 2 or not mask.size or mask.dtype.kind not in "biu":
        raise ValueError("Expected a dense integer material or ornament mask")
    if not np.any(xyz[:, 0, 0] < 0) or not np.any(xyz[:, -1, 0] > 0):
        raise ValueError("Sample both sides in increasing local X order")
    error = np.linalg.norm(xyz - xyz[:, ::-1] * [-1, 1, 1], axis=2)
    delta = mask[:, :mask.shape[1]//2] != mask[:, ::-1][:, :mask.shape[1]//2]
    count = int(delta.sum())
    peak = float(error.max())
    return dict(max_offset=peak, worst_sample=list(map(int, np.unravel_index(error.argmax(), error.shape))),
                mismatched_pairs=count, first_mismatch=np.argwhere(delta)[:1].tolist(),
                pairs=int(delta.size), passed=peak <= tolerance and count == 0)


def check(path, hashes=None):
    with np.load(path, allow_pickle=False) as data:
        sha = str(data["sha256"])
        if hashes is not None and sha not in hashes:
            raise ValueError("Symmetry samples do not match the captured model")
        parts = {}
        for name in data["parts"].tolist():
            if not name or name in parts:
                raise ValueError("Each component needs a unique name")
            parts[name] = measure(data[name+"_xyz"], data[name+"_labels"], float(data[name+"_tol"]))
        if not parts:
            raise ValueError("No components supplied")
        contacts = {}
        for name in data.get("contacts", []):
            if not isinstance(name, str) or not name or name in contacts:
                raise ValueError("Expected unique contact names")
            count = data[name+"_failures"]
            if count.ndim or count.dtype.kind not in "iu" or count < 0:
                raise ValueError("Expected a nonnegative integer contact failure count")
            contacts[str(name)] = int(count)
        return dict(sha256=sha, parts=parts, contacts=contacts,
                    passed=all(p["passed"] for p in parts.values()) and not any(contacts.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    result = check(parser.parse_args().samples)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
