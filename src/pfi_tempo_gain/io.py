"""Read the raw PFI sessions (VR application JSON) into per-run arrays.

Raw data: ``$PFI_DATA/kinematics/`` (default ``~/Data/polyrhythm-flow-interoception``).
One file per session, ``session_<date>_<time>_<id>.json``, with a ``timeline`` of
events. The events used here:

``Spline``      the 500-vertex closed target polyline; emitted after each ratio
                change, so the spline in force at a run's ``Test Start`` is its target
``Test Start``  ``testNumber``, ``Ratio`` ("2 : 3"), ``Duration`` (90 s)
``Input``       one display sample ``{x, y}`` (about 72 Hz); ``x`` is moved by the
                LEFT hand and carries the slower rhythm (first number of the
                ratio), ``y`` by the RIGHT hand (second number)
``Test End``    closes the run

The PFI build logs ``Calibration End`` with an empty ``data`` field, so the
calibration range of each participant is not recoverable.

Session-to-participant mapping (study records, see ``docs/data.md``):
``ffhyt`` is participant 21; participants 2 and 28 were split across files and are
read from ``kinematics/merged/``; ``testerr`` and the two fNIRS checks are not
participants; participant 9 ran an aborted 1:1 session; participants 17 and 29
have no complete session; ``snapshot_*`` files are autosaves, not sessions.
"""

from __future__ import annotations

import json
import os
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np

DATA = Path(os.environ.get("PFI_DATA", Path.home() / "Data/polyrhythm-flow-interoception"))
RAW = DATA / "kinematics"
QUESTIONNAIRES = DATA / "questionnaires"

NOT_PARTICIPANTS = {"testerr", "fnirstest", "fnirstest2"}
ALIASES = {"ffhyt": 21}
MERGED = {2: "sub002_merged.json", 28: "sub028_merged.json"}
ABORTED = {9}  # 1:1 test session without haptics/sound; not the protocol


@dataclass
class Run:
    sub_id: str
    test_number: int
    ratio: str  # "2:3"
    n: int  # slower (left-hand) count
    m: int  # faster (right-hand) count
    run: int  # 1..3 within the ratio block
    x: np.ndarray  # left hand, slower rhythm
    y: np.ndarray  # right hand, faster rhythm
    t: np.ndarray  # game time (s) of each sample
    target: np.ndarray  # (500, 2) closed polyline
    duration_s: float  # registered run length
    haptics: bool
    sound: bool

    @property
    def fps(self) -> float:
        """Mean sampling rate from the logged game time."""
        span = self.t[-1] - self.t[0]
        return (len(self.t) - 1) / span if span > 0 else float("nan")


def session_files(raw: Path = RAW) -> dict[str, Path]:
    """``SUB###`` -> raw session file, one per participant who ran the protocol."""
    found: dict[str, Path] = {}
    for path in sorted(raw.glob("session_*.json")):
        ident = path.stem.split("_", 3)[3]
        key = ident.lower()
        if key in NOT_PARTICIPANTS:
            continue
        if key in ALIASES:
            num = ALIASES[key]
        else:
            hit = re.fullmatch(r"sub0*(\d+)(?:_\d+)?", key)
            if not hit:
                raise ValueError(f"unrecognised session file: {path.name}")
            num = int(hit.group(1))
        if num in ABORTED:
            continue
        sub_id = f"SUB{num:03d}"
        if num in MERGED:
            found[sub_id] = raw / "merged" / MERGED[num]
        elif sub_id not in found or path.stat().st_size > found[sub_id].stat().st_size:
            # participant 1 has a second, near-empty file (a restart with no run)
            found[sub_id] = path
    return found


def read_runs(sub_id: str, path: Path) -> Iterator[Run]:
    """Yield the protocol runs of one session in the order they were run."""
    timeline = json.loads(Path(path).read_text())["timeline"]
    spline = None
    current: dict | None = None
    per_ratio: dict[str, int] = {}
    for event in timeline:
        log = event["log"]
        if log == "Spline":
            spline = np.array([[p["x"], p["y"]] for p in event["data"]["points"]], float)
        elif log == "Test Start":
            data = event["data"]
            ratio = data["Ratio"].replace(" ", "")
            current = dict(data=data, ratio=ratio, target=spline, xs=[], ys=[], ts=[])
        elif log == "Input" and current is not None:
            current["xs"].append(event["data"]["x"])
            current["ys"].append(event["data"]["y"])
            current["ts"].append(event["gameTime"])
        elif log == "Test End" and current is not None:
            ratio = current["ratio"]
            n, m = (int(v) for v in ratio.split(":"))
            per_ratio[ratio] = per_ratio.get(ratio, 0) + 1
            data = current["data"]
            yield Run(
                sub_id=sub_id,
                test_number=int(data["testNumber"]),
                ratio=ratio,
                n=n,
                m=m,
                run=per_ratio[ratio],
                x=np.asarray(current["xs"], float),
                y=np.asarray(current["ys"], float),
                t=np.asarray(current["ts"], float),
                target=current["target"],
                duration_s=float(data.get("Duration", 90)),
                haptics=bool(data.get("isHapticsOn", True)),
                sound=bool(data.get("isSoundOn", True)),
            )
            current = None


def all_runs(raw: Path = RAW) -> Iterator[Run]:
    for sub_id, path in session_files(raw).items():
        yield from read_runs(sub_id, path)
