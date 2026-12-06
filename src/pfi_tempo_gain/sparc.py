"""Copied unchanged from human-network-lab/polyrhythm-flow-interoception (src/polyrhythm_flow_interoception/kinematics.py, commit 63c87a2).


kinematics.py — Core kinematic measure functions.

Axis-to-hand mapping (confirmed empirically from sub001 data):
  x (Lissajous horizontal) → LEFT  hand — slower oscillator (n oscillations per period)
  y (Lissajous vertical)   → RIGHT hand — faster oscillator (m oscillations per period)

Primary measures (PFI-003 Decision D, PFI-004):
  - sparc()                    : spectral arc length of a speed segment
  - lissajous_sparc_per_run()  : per-cycle SPARC averaged over a full run
  - detect_cycle_boundaries()  : A_det segmentation from slower-hand turning points
  - has_mid_cycle_arrest()     : QC — flag mid-cycle movement cessation

References
----------
Balasubramanian et al. (2015) JNER 12:112  (SPARC + rhythmic segmentation)
"""

from __future__ import annotations

import numpy as np
from scipy.signal import butter, filtfilt, find_peaks


# ---------------------------------------------------------------------------
# SPARC
# ---------------------------------------------------------------------------

def sparc(
    speed_profile: np.ndarray,
    fs: float,
    fc_max: float = 20.0,
    amp_thr: float = 0.05,
) -> float:
    """
    Spectral Arc Length (SPARC) of a speed profile.

    Parameters
    ----------
    speed_profile : 1-D array of non-negative speed values.
    fs            : sampling rate (Hz).
    fc_max        : upper bound on adaptive spectral cutoff (Hz).
    amp_thr       : normalized amplitude threshold for adaptive cutoff selection.

    Returns
    -------
    float ≤ 0. Closer to 0 = smoother; more negative = jerkier.

    Formula (Balasubramanian et al. 2015, eq. 6):
        λ = -∫₀^ωc √[(1/ωc)² + (dŜ/dω)²] dω
    where Ŝ(ω) = |V(jω)| / |V(j0)| is the normalized magnitude spectrum.
    """
    N = len(speed_profile)
    if N < 2:
        return 0.0

    nfft = 4 * int(2 ** np.ceil(np.log2(N)))
    freq = np.fft.rfftfreq(nfft, d=1.0 / fs)
    Mfreq = np.abs(np.fft.rfft(speed_profile, n=nfft)) / N

    mask = freq <= fc_max
    freq = freq[mask]
    Mfreq = Mfreq[mask]

    dc = Mfreq[0]
    if dc < 1e-10:
        return 0.0
    Mfreq_n = Mfreq / dc

    # Adaptive cutoff: highest frequency still above amp_thr
    above = np.where(Mfreq_n >= amp_thr)[0]
    fc = freq[above[-1]] if len(above) > 0 else freq[0]
    if fc < 1e-10:
        return 0.0

    mask2 = freq <= fc
    f = freq[mask2]
    S = Mfreq_n[mask2]
    if len(f) < 2:
        return 0.0

    df = f[1] - f[0]
    dS = np.diff(S)
    arc = -np.sum(np.sqrt((dS / df) ** 2 + (1.0 / fc) ** 2)) * df
    return float(arc)


# ---------------------------------------------------------------------------
# Cycle boundary detection (A_det method)
# ---------------------------------------------------------------------------

def _lowpass(signal: np.ndarray, fps: float, cutoff_hz: float, order: int = 4) -> np.ndarray:
    b, a = butter(order, cutoff_hz / (fps / 2.0), btype="low")
    return filtfilt(b, a, signal)


def detect_cycle_boundaries(
    x_L: np.ndarray,
    fps: float,
    n: int,
    m: int,
    y_R: np.ndarray | None = None,
    lp_cutoff_hz: float = 6.0,
    lp_order: int = 4,
    prominence_fraction: float = 0.30,
    validation_tolerance: float = 0.20,
) -> list[tuple[int, int]]:
    """
    Detect polyrhythmic period boundaries from the slower hand's position signal.

    For ratio n:m: x_L (left hand, x-axis) = sin(n·t) is the slower oscillator;
    y_R (right hand, y-axis) = sin(m·t) is the faster oscillator.
    One period spans n complete left-hand oscillations = 2n turning points.

    Parameters
    ----------
    x_L               : left-hand x-position (slower oscillator).
    fps               : sampling rate.
    n                 : slower-hand (left) oscillations per polyrhythmic period.
    m                 : faster-hand (right) oscillations per polyrhythmic period.
    y_R               : right-hand y-position for period validation (optional).
    prominence_fraction : min peak prominence as fraction of per-signal amplitude range.
    validation_tolerance : allowed fractional deviation in faster-hand cycle count.

    Returns
    -------
    List of (start_frame, end_frame) tuples for each validated period.
    start_frame and end_frame are turning-point frames (velocity ≈ 0).
    """
    # filtfilt requires signal length > 3 × filter order (default padlen)
    if len(x_L) <= 3 * lp_order * 3:
        return []

    filtered = _lowpass(x_L, fps, lp_cutoff_hz, lp_order)
    amp_range = float(np.ptp(filtered))
    if amp_range < 1e-6:
        return []

    prominence = prominence_fraction * amp_range
    peaks, _ = find_peaks(filtered, prominence=prominence)
    troughs, _ = find_peaks(-filtered, prominence=prominence)
    turning_points = np.sort(np.concatenate([peaks, troughs]))

    tps_per_period = 2 * n  # 2n turning points span n complete oscillations
    if len(turning_points) < tps_per_period + 1:
        return []

    # Pre-filter y_R for validation
    y_filtered = None
    if y_R is not None:
        y_amp = float(np.ptp(y_R))
        if y_amp > 1e-6:
            y_filtered = _lowpass(y_R, fps, lp_cutoff_hz, lp_order)
            y_prom = prominence_fraction * y_amp

    periods: list[tuple[int, int]] = []
    i = 0
    while i + tps_per_period < len(turning_points):
        start = int(turning_points[i])
        end = int(turning_points[i + tps_per_period])

        if y_filtered is not None:
            seg = y_filtered[start:end]
            y_peaks, _ = find_peaks(seg, prominence=y_prom)
            y_troughs, _ = find_peaks(-seg, prominence=y_prom)
            actual_cycles = (len(y_peaks) + len(y_troughs)) / 2.0
            if abs(actual_cycles - m) / m > validation_tolerance:
                i += 1
                continue

        periods.append((start, end))
        i += tps_per_period

    return periods


def _fallback_boundaries(
    x_L: np.ndarray,
    fps: float,
    n: int,
    lp_cutoff_hz: float = 6.0,
    lp_order: int = 4,
    prominence_fraction: float = 0.30,
) -> list[tuple[int, int]]:
    """
    A1 fallback: estimate period T from median inter-peak interval of x_L,
    then cut the run into fixed-size windows.
    """
    filtered = _lowpass(x_L, fps, lp_cutoff_hz, lp_order)
    amp_range = float(np.ptp(filtered))
    if amp_range < 1e-6:
        return []

    peaks, _ = find_peaks(filtered, prominence=prominence_fraction * amp_range)
    if len(peaks) < 2:
        return []

    median_ipi = float(np.median(np.diff(peaks)))  # frames per oscillation
    T_samples = int(n * median_ipi)                 # n oscillations per period
    if T_samples < 2:
        return []

    n_periods = len(x_L) // T_samples
    return [(k * T_samples, (k + 1) * T_samples) for k in range(n_periods)]


# ---------------------------------------------------------------------------
# Arrest QC
# ---------------------------------------------------------------------------

def has_mid_cycle_arrest(
    segment: np.ndarray,
    arrest_threshold_frames: int = 20,
    boundary_tolerance_frames: int = 10,
    near_zero_fraction: float = 0.05,
) -> bool:
    """
    Return True if the speed segment contains a mid-cycle arrest.

    Near-zero velocity at the turning-point boundaries (first and last
    `boundary_tolerance_frames` frames) is expected and exempt from flagging.
    Only near-zero velocity in the interior is considered an arrest.

    Parameters
    ----------
    segment                   : speed values for one polyrhythmic period.
    arrest_threshold_frames   : consecutive near-zero frames required to flag arrest.
    boundary_tolerance_frames : frames at each end exempt from arrest check.
    near_zero_fraction        : threshold = near_zero_fraction × max(segment).
    """
    if len(segment) == 0:
        return False

    threshold = near_zero_fraction * float(np.max(segment))
    near_zero = segment < threshold

    interior_start = boundary_tolerance_frames
    interior_end = len(segment) - boundary_tolerance_frames
    if interior_end <= interior_start:
        return False

    interior = near_zero[interior_start:interior_end]
    run = 0
    for nz in interior:
        run = run + 1 if nz else 0
        if run > arrest_threshold_frames:
            return True
    return False


# ---------------------------------------------------------------------------
# Lissajous-SPARC per run
# ---------------------------------------------------------------------------

def lissajous_sparc_per_run(
    x_L: np.ndarray,
    y_R: np.ndarray,
    fps: float,
    n: int,
    m: int,
    cfg: dict | None = None,
) -> float:
    """
    Per-cycle Lissajous-SPARC averaged over all valid cycles in one run.

    The red-dot speed profile sqrt(vx² + vy²) is segmented into polyrhythmic
    periods using A_det (turning-point detection on the slower left hand x_L).
    SPARC is applied to each period; periods with mid-cycle arrest are excluded.
    Falls back to A1 (fixed-period) if A_det produces no valid segments.

    Parameters
    ----------
    x_L : left-hand x-position  (slower oscillator, n oscillations per period).
    y_R : right-hand y-position (faster oscillator, m oscillations per period).
    fps : sampling rate (Hz).
    n   : left-hand (slower) oscillations per polyrhythmic period (e.g. 2 for 2:3).
    m   : right-hand (faster) oscillations per polyrhythmic period (e.g. 3 for 2:3).
    cfg : dict of config parameters (see config/config.yaml → sparc section).

    Returns
    -------
    float: mean SPARC across non-arrested periods, or nan if no valid periods.
    """
    if cfg is None:
        cfg = {}

    lp_cutoff = cfg.get("lp_filter_cutoff_hz", 6.0)
    lp_order = cfg.get("lp_filter_order", 4)
    prominence = cfg.get("peak_prominence_fraction", 0.30)
    val_tol = cfg.get("period_validation_tolerance", 0.20)
    arrest_thresh = cfg.get("arrest_threshold_frames", 20)
    boundary_tol = cfg.get("arrest_boundary_tolerance_frames", 10)
    fc_max = cfg.get("sparc_fc_max_hz", 20.0)
    amp_thr = cfg.get("sparc_Vthr", 0.05)

    # Red-dot speed
    vx = np.gradient(x_L, 1.0 / fps)
    vy = np.gradient(y_R, 1.0 / fps)
    v_red = np.sqrt(vx ** 2 + vy ** 2)

    # A_det segmentation (primary)
    boundaries = detect_cycle_boundaries(
        x_L, fps, n, m, y_R, lp_cutoff, lp_order, prominence, val_tol
    )

    # A1 fallback
    if len(boundaries) == 0:
        boundaries = _fallback_boundaries(x_L, fps, n, lp_cutoff, lp_order, prominence)

    sparc_values = []
    for start, end in boundaries:
        seg = v_red[start:end]
        if len(seg) < 2:
            continue
        if not has_mid_cycle_arrest(seg, arrest_thresh, boundary_tol):
            sparc_values.append(sparc(seg, fps, fc_max, amp_thr))

    return float(np.mean(sparc_values)) if sparc_values else float("nan")
