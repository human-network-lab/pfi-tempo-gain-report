"""00 — Synthetic raw data in the format of the study's raw files.

The raw VR logs are not public: a movement trace can identify a person, and the
participants consented to anonymous use only. This script writes a synthetic
data folder with the same layout and file formats, so that every analysis
script runs without the real data (``make synthetic``):

``kinematics/session_<date>_<time>_subNNN.json``  one VR session per participant:
    ``Spline`` (500-vertex target), ``Test Start`` / ``Input`` (~72 Hz) /
    ``Test End`` for 3 runs x 3 ratios (2:3, 3:4, 4:5), 90 s each
``questionnaires/Badanie FLOW.xlsx``  sheets ``MFQ(23)``, ``MFQ(34)``, ``MFQ(45)``
    (three momentary-flow items per run, 1-7) and ``Dane podstawowe`` (ID, sex)
``questionnaires/demographics.csv``  ``sub_id``, ``age``

Nothing here is taken from a participant. The synthetic tracer is a simple model
with the mechanism the report describes built in: each participant has an own
tempo and movement size (gain), both grow over runs, and faster tracing carries
more phase drift and noise. The numbers that come out are illustrations of the
pipeline, not the study's results.

Usage: ``python scripts/00_synthetic_data.py [DEST]`` (default ``data/synthetic``).
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261209
FPS = 72.0
DURATION_S = 90
RATIOS = ((2, 3), (3, 4), (4, 5))  # fixed block order, as in the study
N_VERTICES = 500
# Participant numbers: skips the numbers the reader treats specially (2 and 28
# merged files, 9 aborted, 17 and 29 missing), so the synthetic folder goes
# through the same code path as an ordinary session.
SUBJECTS = (1, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14)


def target(n: int, m: int) -> np.ndarray:
    """Closed n:m Lissajous polyline in the unit square: x slower (left hand)."""
    th = 2 * np.pi * np.arange(N_VERTICES) / N_VERTICES
    return np.column_stack([np.sin(n * th + np.pi / 2), np.sin(m * th)])


def trace(rng: np.random.Generator, n: int, m: int, cycle_hz: float, gain: float):
    """One 90-s synthetic run: the figure phase advances at ``cycle_hz`` with a
    slow random walk; each hand adds its own phase drift; noise grows with tempo."""
    k = int(DURATION_S * FPS)
    dt = rng.normal(1 / FPS, 0.0008, k).clip(0.5 / FPS, 2 / FPS)
    t = np.concatenate([[0.0], np.cumsum(dt[:-1])])
    rate = cycle_hz * np.exp(np.cumsum(rng.normal(0, 0.001, k)))  # tempo wanders a little
    theta = 2 * np.pi * np.cumsum(rate * dt) + rng.uniform(0, 2 * np.pi)
    drift_sd = 0.002 + 0.03 * cycle_hz  # faster -> looser phase locking
    dx = np.cumsum(rng.normal(0, drift_sd, k))
    dy = np.cumsum(rng.normal(0, drift_sd, k))
    dx -= np.linspace(0, dx[-1], k)  # keep the drift bounded over the run
    dy -= np.linspace(0, dy[-1], k)
    gx = gain * rng.normal(1, 0.03)
    gy = gain * rng.normal(1, 0.03)
    noise = 0.004 + 0.06 * cycle_hz
    x = gx * np.sin(n * theta + np.pi / 2 + dx) + rng.normal(0, noise, k)
    y = gy * np.sin(m * theta + dy) + rng.normal(0, noise, k)
    return t, np.clip(x, -1.4, 1.4), np.clip(y, -1.4, 1.4)


def stamp(start: datetime, seconds: float) -> str:
    s = start + timedelta(seconds=seconds)
    return s.strftime("%Y-%m-%d_%H-%M-%S-") + f"{s.microsecond // 1000:03d}"


def session(rng: np.random.Generator, name: str, start: datetime,
            tempo0: float, gain0: float) -> dict:
    events: list[dict] = []
    clock = 20.0

    def emit(log: str, data: dict, at: float) -> None:
        events.append(dict(gameTime=at, log=log, time=stamp(start, at), data=data))

    emit("Calibration Start", {}, clock)
    clock += 10
    emit("Calibration End", {}, clock)  # empty, as in the study's build
    test_number = 0
    for n, m in RATIOS:
        clock += 30
        emit(f"Lissajous Ratio: {n} : {m}", {}, clock)
        pts = [dict(x=float(a), y=float(b)) for a, b in target(n, m)]
        emit("Spline", dict(points=pts), clock)
        for _ in range(3):
            test_number += 1
            clock += 40
            cycle_hz = tempo0 * 1.07 ** (test_number - 1)
            gain = gain0 + 0.015 * (test_number - 1) + rng.normal(0, 0.03)
            t, x, y = trace(rng, n, m, cycle_hz, gain)
            emit("Test Start", dict(testNumber=test_number, Duration=DURATION_S,
                                    Ratio=f"{n} : {m}", isMirrored=False,
                                    isHapticsOn=True, isSoundOn=True), clock)
            for ti, xi, yi in zip(t, x, y):
                emit("Input", dict(x=round(float(xi), 6), y=round(float(yi), 6)),
                     clock + float(ti))
            clock += DURATION_S
            emit("Test End", {}, clock)
    emit("SessionEnd", {}, clock + 5)
    return dict(name=name, ratio="2 : 3", duration=DURATION_S, bpm=0,
                startTime=stamp(start, 0), timeline=events)


def main(dest: Path) -> None:
    rng = np.random.default_rng(SEED)
    (dest / "kinematics").mkdir(parents=True, exist_ok=True)
    (dest / "questionnaires").mkdir(parents=True, exist_ok=True)
    first_day = datetime(2026, 3, 18, 10, 0, 0)
    mfq_rows: dict[int, list[dict]] = {23: [], 34: [], 45: []}
    basic, demo = [], []
    for i, num in enumerate(SUBJECTS):
        sid = f"SUB{num:03d}"
        start = first_day + timedelta(days=3 * i, hours=int(rng.integers(0, 7)))
        tempo0 = float(np.exp(rng.normal(np.log(0.12), 0.55)).clip(0.03, 0.35))
        gain0 = float(rng.normal(1.0, 0.06))
        name = f"sub{num:03d}"
        path = dest / "kinematics" / f"session_{stamp(start, 0)}_{name}.json"
        path.write_text(json.dumps(session(rng, name, start, tempo0, gain0)))
        level = rng.normal(0, 0.8)  # the participant's usual flow level
        for n, m in RATIOS:
            block = 10 * n + m
            row = dict(ID=sid)
            for run in (1, 2, 3):
                for item in (1, 2, 3):
                    v = np.clip(np.rint(rng.normal(4.8 + level, 1.0)), 1, 7)
                    row[f"MFQ{block}_{run}_{item}"] = int(v)
            mfq_rows[block].append(row)
        basic.append(dict(ID=sid, **{"Data badania": start.date().isoformat(),
                                     "Płeć": float(rng.integers(1, 3))}))
        demo.append(dict(sub_id=sid, age=int(rng.integers(19, 29))))  # within the age bands of 09
        print(f"{path.name}: tempo {tempo0:.3f} Hz, gain {gain0:.3f}", flush=True)
    with pd.ExcelWriter(dest / "questionnaires" / "Badanie FLOW.xlsx") as xl:
        pd.DataFrame(basic).to_excel(xl, sheet_name="Dane podstawowe", index=False)
        for block, rows in mfq_rows.items():
            pd.DataFrame(rows).to_excel(xl, sheet_name=f"MFQ({block})", index=False)
    pd.DataFrame(demo).to_csv(dest / "questionnaires" / "demographics.csv", index=False)
    print(f"synthetic data for {len(SUBJECTS)} participants in {dest}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "synthetic")
