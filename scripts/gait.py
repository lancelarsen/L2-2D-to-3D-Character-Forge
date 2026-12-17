"""Measure one uniformly sampled stride, with the repeated endpoint omitted."""
import argparse
import json

import numpy as np


def measure(seconds, pelvis, shoulders, gaze, crown):
    traces = np.asarray([pelvis, shoulders, gaze, crown], dtype=float)
    if (traces.ndim != 2 or traces.shape[1] < 32 or not np.isfinite(traces).all()
            or not np.isfinite(seconds) or seconds <= 0):
        raise ValueError("Supply at least 32 matching finite samples and a positive duration")
    span = np.ptp(traces, axis=1)
    if span[0] == 0:
        raise ValueError("No lateral pelvis travel to normalize against")
    result = {}
    for name, trace, width in zip(("pelvis", "shoulders", "gaze", "crown"), traces, span):
        result[name] = dict(span=float(width), relative_to_pelvis=float(width / span[0]))
    # Keep the sign at the loop seam. A delayed gaze has a positive lag.
    a, b = traces[1:3] - traces[1:3].mean(axis=1, keepdims=True)
    scale = np.linalg.norm(a)*np.linalg.norm(b)
    result.update(lag_ms=None, correlation=None)
    if scale > 0:
        n = len(a)
        corr = np.fft.irfft(np.fft.rfft(b)*np.fft.rfft(a).conj(), n=n) / scale
        delay = (int(corr.argmax()) + n//2) % n - n//2
        result.update(lag_ms=1000*seconds*delay/n, correlation=float(corr.max()))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stride", help="NPZ with seconds, pelvis, shoulders, gaze and crown")
    with np.load(parser.parse_args().stride, allow_pickle=False) as data:
        print(json.dumps(measure(float(data["seconds"]), data["pelvis"], data["shoulders"],
                                 data["gaze"], data["crown"]), indent=2, allow_nan=False))
