"""09 — Derived per-run data for open release (CC0), participant codes only.

Decision (AL, 9 XII 2026): derived data are released under CC0 with a request
to cite; raw tracking logs stay on request, because consent covers anonymous
use only and movement can identify a person.

Writes ``data/derived/``:

- ``runs.tsv``: one row per analysed-candidate run (``outputs/runs.tsv``, every
  column) with the momentary-flow score of that run (``mfq``) joined on
  participant, block and run.
- ``participants.tsv``: participant code, age band, and whether the session
  came after the registration and before its amendment. Exact age, sex and
  session dates are left out: sex was not recorded consistently, and exact
  age or date adds re-identification risk without serving any analysis.

Run after ``make analysis``. The README and licence in ``data/derived/`` are
written by hand, not by this script.
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

from pfi_tempo_gain import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = stats.OUT
# PFI_DERIVED: ``make synthetic`` writes its package outside data/derived/
DEST = Path(os.environ.get("PFI_DERIVED", ROOT / "data" / "derived"))


def age_band(age: float) -> str:
    if pd.isna(age):
        return "NA"
    if age <= 20:
        return "18-20"
    if age <= 22:
        return "21-22"
    return "23-28"


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)

    runs = pd.read_csv(OUT / "runs.tsv", sep="\t")
    mfq = pd.read_csv(OUT / "mfq.tsv", sep="\t")[["sub_id", "block", "run", "mfq"]]
    runs = runs.merge(mfq, on=["sub_id", "block", "run"], how="left",
                      validate="one_to_one")
    runs.to_csv(DEST / "runs.tsv", sep="\t", index=False)

    sample = pd.read_csv(OUT / "sample.tsv", sep="\t")
    dates = pd.read_csv(OUT / "session_dates.tsv", sep="\t")
    assert sample.age.dropna().between(18, 28).all(), "age outside the bands"
    part = (sample.assign(age_band=sample.age.map(age_band))[["sub_id", "age_band"]]
            .merge(dates[["sub_id", "after_registration", "before_amendment"]],
                   on="sub_id", how="outer")
            .sort_values("sub_id"))
    part.to_csv(DEST / "participants.tsv", sep="\t", index=False)

    print(f"runs.tsv: {len(runs)} runs, {runs.sub_id.nunique()} participants, "
          f"{runs.mfq.notna().sum()} with mfq")
    print(f"participants.tsv: {len(part)} codes")
    print(part.age_band.value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
