"""01 — One row per run, computed from the raw VR sessions only.

Reads every protocol run (28 participants x 9 runs) and writes
``outputs/runs.tsv`` with, per run:

* quality control (``pfi_tempo_gain.qc``): frozen frames, spikes, length,
* accuracy (``pfi_tempo_gain.accuracy``): MPE, PE-SD, gain, scale-free MPE,
* tempo (``pfi_tempo_gain.tempo``): f_x, f_y, cycle_hz, produced ratio,
* smoothness as registered: per-cycle Lissajous-SPARC of the display-point speed
  and the number of cycles it was computed on (``pfi_tempo_gain.sparc``),
* phase locking: n:m mean resultant length of the continuous relative phase
  (``pfi_tempo_gain.coordination``).

No value is taken from the study's earlier metrics table. Runtime about 2 min.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from pfi_tempo_gain import accuracy, coordination, io, qc, sparc, tempo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
SPARC_MIN_CYCLES = 8  # study rule (05_aggregate, 21.05.2026): fewer -> SPARC unreliable

# Run exclusions decided in the study's QC log of 21.05.2026, before any outcome
# was analysed (docs/decisions/001_sample.md). Keys: participant -> test numbers.
QC_LOG_EXCLUDE = {
    "SUB019": set(range(1, 10)),  # 24-44% of frames frozen in every run
    "SUB023": set(range(1, 10)),  # dropouts up to 34 frames, spikes, in every run
    "SUB006": {3, 5},  # isolated spikes
    "SUB025": {3, 7, 8},  # dropouts > 10 frames
    "SUB008": {1, 2},  # truncated recordings (about 2160 of 6480 samples)
}


def run_row(r: io.Run) -> dict:
    fps = r.fps
    row = dict(
        sub_id=r.sub_id,
        test_number=r.test_number,
        ratio=r.ratio,
        block=int(r.ratio.replace(":", "")),
        run=r.run,
        fps=fps,
        duration_s=(len(r.x) - 1) / fps,
    )
    row.update(qc.qc_flags(r.x, r.y))
    row.update(accuracy.accuracy_metrics(r.x, r.y, r.target))
    row.update(tempo.tempo_metrics(r.x, r.y, fps, r.n, r.m))
    periods = sparc.detect_cycle_boundaries(r.x, fps, r.n, r.m, r.y)
    row["sparc"] = sparc.lissajous_sparc_per_run(r.x, r.y, fps, r.n, r.m)
    row["sparc_n_cycles"] = len(periods)
    row["sparc_reliable"] = len(periods) >= SPARC_MIN_CYCLES
    row["crp_r"] = coordination.crp_metrics(r.x, r.y, r.n, r.m)["crp_r"]
    row["target_rms"] = accuracy.rms_radius(r.target, r.target.mean(0))
    return row


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = []
    for r in io.all_runs():
        rows.append(run_row(r))
        print(f"{r.sub_id} {r.ratio} run {r.run}: MPE {rows[-1]['mpe']:.4f}", flush=True)
    t = pd.DataFrame(rows).sort_values(["sub_id", "test_number"])
    # primary sample: the QC log's decisions as written
    t["analysed"] = [
        tn not in QC_LOG_EXCLUDE.get(s, set()) for s, tn in zip(t.sub_id, t.test_number)
    ]
    # sensitivity: the four rules applied mechanically to every run, and a
    # participant with no passing run dropped
    t["sub_pass"] = t.groupby("sub_id")["qc_pass"].transform("any")
    t["analysed_mechanical"] = t.qc_pass & t.sub_pass
    # sensitivity: only the registered criterion (> 10 consecutive frozen frames)
    # plus the truncated recordings
    t["analysed_registered"] = ~t.qc_dropout & ~t.qc_length
    t.to_csv(OUT / "runs.tsv", sep="\t", index=False, float_format="%.6g")
    a = t[t.analysed]
    print(f"\n{len(t)} runs from {t.sub_id.nunique()} participants")
    for col in ("analysed", "analysed_mechanical", "analysed_registered"):
        s = t[t[col]]
        print(f"  {col}: {len(s)} runs, {s.sub_id.nunique()} participants")
    print(t.loc[~t.qc_pass, ["sub_id", "ratio", "run", "max_freeze", "freeze_pct",
                              "max_jump", "n_frames"]].to_string(index=False))
    print("produced ratio by block:")
    print(a.groupby("ratio").ratio_produced.agg(["mean", "std", "median"]).round(3))
    assert np.isfinite(a.mpe).all()


if __name__ == "__main__":
    main()
