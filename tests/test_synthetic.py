"""The synthetic session (scripts/00) is read by the same code as a real one and
returns the tempo and movement size it was generated with."""

import importlib.util
import json
from datetime import datetime
from pathlib import Path

import numpy as np

from pfi_tempo_gain import accuracy, io, tempo

SPEC = importlib.util.spec_from_file_location(
    "synthetic", Path(__file__).resolve().parents[1] / "scripts" / "00_synthetic_data.py"
)
syn = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(syn)


def test_synthetic_session_round_trip(tmp_path):
    rng = np.random.default_rng(1)
    sess = syn.session(rng, "sub001", datetime(2026, 3, 18, 10), tempo0=0.15, gain0=1.05)
    path = tmp_path / "kinematics" / "session_2026-03-18_10-00-00-000_sub001.json"
    path.parent.mkdir()
    path.write_text(json.dumps(sess))

    assert io.session_files(path.parent) == {"SUB001": path}
    runs = list(io.read_runs("SUB001", path))
    assert [r.ratio for r in runs] == ["2:3"] * 3 + ["3:4"] * 3 + ["4:5"] * 3
    assert [r.run for r in runs] == [1, 2, 3] * 3
    first = runs[0]
    assert abs(first.fps - syn.FPS) < 1
    t = tempo.tempo_metrics(first.x, first.y, first.fps, first.n, first.m)
    assert np.isclose(t["cycle_hz"], 0.15, rtol=0.1)
    assert np.isclose(t["ratio_produced"], 1.5, rtol=0.02)
    a = accuracy.accuracy_metrics(first.x, first.y, first.target)
    assert 0.9 < a["gain"] < 1.2
