"""Tracing tempo from the raw display trace.

The task is self-paced: nothing in the VR application sets a tempo (the
``SessionStart`` header with "BPM: 40" is a leftover of an earlier build and is
wrong in all its fields). Tempo is therefore measured from the movement:

``f_x``, ``f_y``  dominant oscillation frequency of each hand's coordinate, from
                  the power spectrum of the mean-centred trace (Hann window,
                  DC and < 0.05 Hz excluded, parabolic refinement of the peak bin)
``cycle_hz``      rate at which the whole figure repeats, mean of f_x / n and
                  f_y / m for ratio n:m

Ported from human-network-lab/polyrhythm-flow-interoception
(``scripts/103_pfi_regenerate_tempo.py``), where the produced ratio f_y / f_x
recovered the nominal ratio of every block to three decimals.
"""

from __future__ import annotations

import numpy as np
from scipy.signal import butter, filtfilt, find_peaks

F_MIN = 0.05  # Hz
REVERSAL_LOWPASS_HZ = 1.0
REVERSAL_PROMINENCE = 0.25  # share of the run's range


def dominant_freq(v: np.ndarray, fps: float, f_min: float = F_MIN) -> float:
    v = np.asarray(v, float)
    v = v - v.mean()
    if len(v) < 32 or not np.isfinite(v).all() or v.std() == 0:
        return float("nan")
    p = np.abs(np.fft.rfft(v * np.hanning(len(v)))) ** 2
    f = np.fft.rfftfreq(len(v), d=1.0 / fps)
    band = f >= f_min
    if not band.any():
        return float("nan")
    idx = np.flatnonzero(band)[np.argmax(p[band])]
    df = f[1] - f[0]
    if 0 < idx < len(p) - 1:
        a, b, c = p[idx - 1], p[idx], p[idx + 1]
        denom = a - 2 * b + c
        if denom != 0:
            shift = 0.5 * (a - c) / denom
            if abs(shift) <= 0.5:  # a real local peak lies within half a bin
                return float(f[idx] + shift * df)
    return float(f[idx])


def tempo_metrics(x: np.ndarray, y: np.ndarray, fps: float, n: int, m: int) -> dict:
    fx = dominant_freq(x, fps)
    fy = dominant_freq(y, fps)
    return dict(
        f_x=fx,
        f_y=fy,
        cycle_hz=float(np.nanmean([fx / n, fy / m])),
        ratio_produced=fy / fx if fx else float("nan"),
    )


def reversal_freq(v: np.ndarray, fps: float) -> float:
    """Oscillation frequency from the reversals of one coordinate.

    A check on ``dominant_freq`` that has no frequency floor and no spectral
    bins (added 9 XII 2026: the slowest runs sit at the first bin above
    ``F_MIN``). Reversals are the extrema of the 1 Hz low-passed trace with a
    prominence of at least 25% of the run's range, as in the lab's
    vr-flow-validation code. Frequency = half-cycles between the first and the
    last reversal, divided by two and by the time between them. NaN with fewer
    than three reversals.
    """
    v = np.asarray(v, float)
    if len(v) < 32 or not np.isfinite(v).all() or v.std() == 0:
        return float("nan")
    b, a = butter(2, REVERSAL_LOWPASS_HZ / (fps / 2))
    smooth = filtfilt(b, a, v)
    prominence = REVERSAL_PROMINENCE * (smooth.max() - smooth.min())
    upper, _ = find_peaks(smooth, prominence=prominence)
    lower, _ = find_peaks(-smooth, prominence=prominence)
    index = np.sort(np.r_[upper, lower])
    if len(index) < 3:
        return float("nan")
    return float((len(index) - 1) / 2 / ((index[-1] - index[0]) / fps))


def reversal_metrics(x: np.ndarray, y: np.ndarray, fps: float, n: int, m: int) -> dict:
    fx = reversal_freq(x, fps)
    fy = reversal_freq(y, fps)
    return dict(
        f_x_rev=fx,
        f_y_rev=fy,
        cycle_hz_rev=float(np.mean([fx / n, fy / m])),
        ratio_produced_rev=fy / fx if fx else float("nan"),
    )
