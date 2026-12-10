"""07 — Simulation: how size and tempo enter MPE by construction.

Synthetic traces of the real 2:3, 3:4 and 4:5 targets (the app splines of one
participant), sampled at 72 Hz for 90 s, with three parameters:

* gain g: the trace is the target scaled by g about its centre,
* tempo f: figure repetitions per second,
* timing noise: each hand's phase is perturbed by a smooth random timing error
  (Ornstein-Uhlenbeck, SD ``SIGMA_T`` seconds, time constant ``TAU`` s). Every
  simulated tracer is equally precise IN TIME; a given timing error moves the
  point further along the path when the figure is traced faster.

MPE, gain and scale-free MPE are computed with the same functions as for the
participants. Ten replicates per cell (different noise seeds). Writes
``outputs/simulation.tsv``. The simulation illustrates a mechanism; it is not a
model of the participants and makes no claim about their timing precision.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from pfi_tempo_gain import accuracy, io
from pfi_tempo_gain.stats import OUT

ROOT = Path(__file__).resolve().parents[1]
FPS, DURATION = 72.0, 90.0
SIGMA_T, TAU = 0.08, 0.5  # s: timing noise SD and its time constant
GAINS = np.round(np.arange(0.85, 1.201, 0.05), 3)
TEMPI = np.array([0.02, 0.04, 0.06, 0.09, 0.12, 0.16, 0.20, 0.25, 0.30])
REPS = 10
SOURCE = "SUB003"  # whose app splines serve as targets


def targets() -> dict[str, np.ndarray]:
    out = {}
    for r in io.read_runs(SOURCE, io.session_files()[SOURCE]):
        out.setdefault(r.ratio, r.target)
    return out


def ou(n: int, rng: np.random.Generator) -> np.ndarray:
    a = np.exp(-1.0 / (FPS * TAU))
    e = rng.normal(0, SIGMA_T * np.sqrt(1 - a**2), n)
    x = np.empty(n)
    x[0] = rng.normal(0, SIGMA_T)
    for i in range(1, n):
        x[i] = a * x[i - 1] + e[i]
    return x


def trace(target: np.ndarray, n: int, m: int, f: float, g: float,
          rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Sample the target's parametrisation at noisy times, then scale by g.

    The spline's vertices are evenly spaced in the figure's phase, so vertex k
    of K sits at phase 2*pi*k/K; each hand reads its own coordinate at its own
    (noisy) time.
    """
    t = np.arange(int(FPS * DURATION)) / FPS
    k = len(target)
    centre = target.mean(0)

    def coord(axis: int, times: np.ndarray) -> np.ndarray:
        phase = (f * times) % 1.0 * k
        i0 = np.floor(phase).astype(int) % k
        w = phase - np.floor(phase)
        v = target[i0, axis] * (1 - w) + target[(i0 + 1) % k, axis] * w
        return centre[axis] + g * (v - centre[axis])

    return coord(0, t + ou(len(t), rng)), coord(1, t + ou(len(t), rng))


def main() -> None:
    rng = np.random.default_rng(20261206)
    rows = []
    for ratio, target in targets().items():
        n, m = (int(v) for v in ratio.split(":"))
        for g in GAINS:
            for f in TEMPI:
                for rep in range(REPS):
                    x, y = trace(target, n, m, f, g, rng)
                    acc = accuracy.accuracy_metrics(x, y, target)
                    rows.append(dict(ratio=ratio, gain_set=g, tempo=f, rep=rep, **acc))
        print(ratio, "done", flush=True)
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "simulation.tsv", sep="\t", index=False,
             float_format="%.6g")
    s = t.groupby(["gain_set", "tempo"])[["mpe", "mpe_scalefree"]].mean().unstack()
    print(s.round(3))


if __name__ == "__main__":
    main()
