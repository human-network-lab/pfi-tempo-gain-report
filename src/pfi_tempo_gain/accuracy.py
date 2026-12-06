"""Path error (MPE), movement gain and scale-free path error.

Definitions as recovered in human-network-lab/polyrhythm-flow-interoception
(``src/polyrhythm_flow_interoception/accuracy.py``), where they reproduce the
study's original MPE column to r = 1.0000 over 227 runs:

* the target is the closed 500-vertex polyline the VR application drew (``Spline``),
* the per-frame error is the distance from the displayed point to the nearest
  point on a SEGMENT of that polyline (nearest vertex is not enough),
* MPE is the mean of that distance over the run, in display units (target
  half-width 1).

Because the target has a fixed size, a trace of the right shape drawn larger or
smaller than the target scores error in proportion to the size mismatch.
``gain`` measures that size, and ``scale_free_path_error`` removes it.

This module computes the same quantities, vectorised over frames.
"""

from __future__ import annotations

import numpy as np


def path_error(obs: np.ndarray, target: np.ndarray, chunk: int = 2048) -> np.ndarray:
    """Distance of each observed point (n, 2) to the closed polyline ``target`` (k, 2)."""
    a = np.asarray(target, float)
    b = np.roll(a, -1, axis=0)
    ab = b - a
    denom = (ab**2).sum(1)
    denom = np.where(denom == 0, 1.0, denom)
    obs = np.asarray(obs, float)
    out = np.empty(len(obs))
    for start in range(0, len(obs), chunk):
        p = obs[start : start + chunk, None, :]  # (c, 1, 2)
        t = np.clip(((p - a) * ab).sum(-1) / denom, 0.0, 1.0)  # (c, k)
        proj = a + t[..., None] * ab  # (c, k, 2)
        out[start : start + chunk] = np.sqrt(((p - proj) ** 2).sum(-1)).min(1)
    return out


def rms_radius(points: np.ndarray, centre: np.ndarray) -> float:
    d = np.asarray(points, float) - np.asarray(centre, float)
    return float(np.sqrt((d**2).sum(1).mean()))


def gain(obs: np.ndarray, target: np.ndarray) -> float:
    """RMS radius of the trace over that of the target, both about the target centre.

    1 = the trace has the size of the target; > 1 drawn larger, < 1 smaller.
    """
    centre = np.asarray(target, float).mean(0)
    return rms_radius(obs, centre) / rms_radius(target, centre)


def scale_free_path_error(obs: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Path error after rescaling the trace about the target centre to gain 1."""
    obs = np.asarray(obs, float)
    target = np.asarray(target, float)
    centre = target.mean(0)
    scale = rms_radius(target, centre) / rms_radius(obs, centre)
    return path_error(centre + (obs - centre) * scale, target)


def accuracy_metrics(x: np.ndarray, y: np.ndarray, target: np.ndarray) -> dict:
    obs = np.column_stack([x, y])
    err = path_error(obs, target)
    err_sf = scale_free_path_error(obs, target)
    return dict(
        mpe=float(err.mean()),
        pe_sd=float(err.std(ddof=1)),
        gain=gain(obs, target),
        mpe_scalefree=float(err_sf.mean()),
    )
