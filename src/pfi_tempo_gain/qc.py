"""Run-level quality control, as fixed before the original analysis.

Registered (OSF ysd2n v2, Data inclusion and exclusion, criterion 1): a run is
excluded when controller tracking is lost for more than 10 consecutive frames.
Lost tracking shows as a frozen display point. The study's QC log of
21.05.2026 (polyrhythm-flow-interoception-may2026, ``docs/qc_log.md``) added
three rules, written before any outcome was analysed:

* sustained freeze: more than 5% of frames frozen,
* spike: a frame-to-frame jump larger than 0.5 display units (tracking
  re-acquisition),
* length: fewer than 6400 or more than 6500 samples (truncated recording),

and excluded a participant whose every run failed. This module applies the
four rules mechanically to every run.
"""

from __future__ import annotations

import numpy as np

FREEZE_DIST = 1e-4
FREEZE_CONSEC = 10
FREEZE_PCT = 5.0
SPIKE_DIST = 0.5
FRAMES_MIN, FRAMES_MAX = 6400, 6500


def longest_run(mask: np.ndarray) -> int:
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def qc_flags(x: np.ndarray, y: np.ndarray) -> dict:
    step = np.hypot(np.diff(x), np.diff(y))
    frozen = step < FREEZE_DIST
    n = len(x)
    out = dict(
        n_frames=n,
        max_freeze=longest_run(frozen),
        freeze_pct=100.0 * frozen.mean() if len(frozen) else 0.0,
        max_jump=float(step.max()) if len(step) else 0.0,
    )
    out["qc_dropout"] = out["max_freeze"] > FREEZE_CONSEC
    out["qc_freeze"] = out["freeze_pct"] > FREEZE_PCT
    out["qc_spike"] = out["max_jump"] > SPIKE_DIST
    out["qc_length"] = not (FRAMES_MIN <= n <= FRAMES_MAX)
    out["qc_pass"] = not (
        out["qc_dropout"] or out["qc_freeze"] or out["qc_spike"] or out["qc_length"]
    )
    return out
