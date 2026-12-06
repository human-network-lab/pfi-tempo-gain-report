"""Copied unchanged from human-network-lab/polyrhythm-flow-interoception (src/polyrhythm_flow_interoception/coordination.py, commit 63c87a2).


coordination.py — Continuous Relative Phase (CRP) between the two limbs.

Reconstructed 2026-08-14. The original implementation was lost (this file and
`scripts/03_compute_crp.py` were zero-byte stubs) and the surviving `ae_crp`
column in `metrics_all.csv` was found to be an *unwrapped*, drift-accumulating
quantity: 23 of 227 runs exceeded the hard bound of pi, and the column
correlates only r = 0.17 with a correctly wrapped CRP. See
`reports/ae_crp_audit.md` for the full diagnosis.

The measures here are wrapped by construction and bounded. `check_crp_bounds()`
enforces that, and is called by `crp_metrics()` on every run — the absence of
such a check is why the earlier fault reached the manuscript.

Axis-to-hand mapping (see io.py):
    x_L = LEFT  hand, slower oscillator, n oscillations per period
    y_R = RIGHT hand, faster oscillator, m oscillations per period
"""

from __future__ import annotations

import numpy as np
from scipy.signal import detrend, hilbert

# Hard bounds for a wrapped phase on [-pi, pi]
AE_CRP_MAX = np.pi
CRP_SD_MAX = np.pi


def analytic_phase(signal: np.ndarray) -> np.ndarray:
    """
    Unwrapped instantaneous phase of a position trace, via the Hilbert
    transform of the mean-centred signal.

    Mean-centring matters: a DC offset biases the analytic signal and drags
    the phase estimate toward a constant, which is the standard failure mode
    of Hilbert phase on position data.
    """
    return np.unwrap(np.angle(hilbert(detrend(np.asarray(signal, dtype=float), type="constant"))))


def continuous_relative_phase(
    x_L: np.ndarray,
    y_R: np.ndarray,
    ratio_n: int,
    ratio_m: int,
) -> np.ndarray:
    """
    Frequency-scaled continuous relative phase, wrapped to [-pi, pi].

    In an n:m polyrhythm the limbs oscillate at different rates, so the raw
    phase difference advances even under perfect coordination. Scaling each
    phase by the *other* limb's integer removes that:

        phi = m * theta_x  -  n * theta_y

    which is stationary when the n:m relationship is held. The result is
    wrapped, so phi carries no memory of how many cycles have elapsed and
    cannot accumulate across the run.
    """
    theta_x = analytic_phase(x_L)
    theta_y = analytic_phase(y_R)
    return np.angle(np.exp(1j * (ratio_m * theta_x - ratio_n * theta_y)))


def phase_drift(
    x_L: np.ndarray,
    y_R: np.ndarray,
    ratio_n: int,
    ratio_m: int,
) -> float:
    """
    Total accumulated (unwrapped) phase drift across the run, in radians.

    This is deliberately a *separate* measure from CRP, not a component of it.
    It indexes loss of the n:m ratio — the participant's phase relationship
    walking away over the run — which is a different construct from phase
    consistency and is unbounded and run-length dependent. Reporting it
    conflated with AE-CRP is precisely the fault documented in
    `reports/ae_crp_audit.md`.
    """
    phi = ratio_m * analytic_phase(x_L) - ratio_n * analytic_phase(y_R)
    return float(phi[-1] - phi[0])


def circular_mean(phi: np.ndarray) -> float:
    """Circular mean of a wrapped phase series, in radians on [-pi, pi]."""
    return float(np.angle(np.mean(np.exp(1j * np.asarray(phi)))))


def phase_deviation(phi: np.ndarray) -> np.ndarray:
    """
    Angular deviation of each sample from the run's own circular mean,
    wrapped to [-pi, pi].

    This is the offset-free counterpart to |phi|. See the note on the
    reference-phase problem in `crp_metrics()`.
    """
    return np.angle(np.exp(1j * (np.asarray(phi) - circular_mean(phi))))


def check_crp_bounds(ae_crp: float, crp_sd: float, crp_r: float) -> None:
    """Raise ValueError if any CRP measure leaves its mathematical range."""
    if not 0.0 <= ae_crp <= AE_CRP_MAX + 1e-9:
        raise ValueError(
            f"ae_crp = {ae_crp!r} outside [0, pi]. A wrapped CRP cannot exceed pi; "
            "this indicates an unwrapped phase difference (see reports/ae_crp_audit.md)."
        )
    if not 0.0 <= crp_sd <= CRP_SD_MAX + 1e-9:
        raise ValueError(f"crp_sd = {crp_sd!r} outside [0, pi].")
    if not 0.0 <= crp_r <= 1.0 + 1e-9:
        raise ValueError(f"crp_r = {crp_r!r} outside [0, 1].")


def crp_metrics(
    x_L: np.ndarray,
    y_R: np.ndarray,
    ratio_n: int,
    ratio_m: int,
) -> dict:
    """
    Per-run CRP measures.

    IMPORTANT — the reference-phase problem. Frequency scaling introduces an
    arbitrary constant into phi: scaling the limbs' initial phases by m and n
    leaves an offset of (n - m) * pi / 2 for sine-started signals, and shifting
    one limb's starting phase by pi/2 moves it again. Two perfectly locked
    synthetic 2:3 runs can therefore give mean |phi| = pi/2 or 0 depending only
    on where the run happened to start. Unlike 1:1 coordination, n:m has no
    canonical zero, so **mean |phi| is not on its own a measure of coordination
    quality and is not comparable across blocks.**

    `ae_crp` is retained under its published name for continuity, but
    `crp_r` (or `crp_dev`) is the measure that answers "how consistent was the
    phase relationship" and should be preferred in analysis.

    Returns:
        ae_crp       mean |phi|, in radians on [0, pi]. Offset-contaminated;
                     see above. Retained for continuity only.
        crp_dev      mean |angular deviation from the run's own circular mean|,
                     on [0, pi]. The offset-free counterpart to ae_crp: 0 = the
                     phase relation was held perfectly steady, whatever its
                     value.
        crp_sd       linear SD of phi, on [0, pi]. Retained under its published
                     name for continuity; prefer crp_r or crp_circ_sd, since a
                     linear SD of a circular variable is inflated by wrapping
                     when phi sits near +/-pi.
        crp_circ_sd  circular SD, sqrt(-2 ln R). Unbounded above but wrap-safe.
        crp_r        mean resultant length on [0, 1]. 1 = perfectly locked,
                     0 = no consistent phase relationship. This is the
                     conventional phase-locking index and the recommended
                     primary stability measure.
        crp_drift    accumulated unwrapped drift (radians), reported separately.
    """
    phi = continuous_relative_phase(x_L, y_R, ratio_n, ratio_m)

    r = float(np.abs(np.mean(np.exp(1j * phi))))
    ae_crp = float(np.abs(phi).mean())
    crp_sd = float(phi.std(ddof=1))

    check_crp_bounds(ae_crp, crp_sd, r)

    return dict(
        ae_crp=ae_crp,
        crp_dev=float(np.abs(phase_deviation(phi)).mean()),
        crp_sd=crp_sd,
        crp_circ_sd=float(np.sqrt(-2.0 * np.log(max(r, 1e-12)))),
        crp_r=r,
        crp_drift=phase_drift(x_L, y_R, ratio_n, ratio_m),
    )
