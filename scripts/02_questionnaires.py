"""02 — Momentary flow per run and the sample description.

Momentary Flow Questionnaire (MFQ): three items after each run, scored as their
mean (key as in polyrhythm-flow-interoception,
``src/polyrhythm_flow_interoception/questionnaires.py::score_mfq``). Item-level
responses: ``questionnaires/Badanie FLOW.xlsx``, sheets ``MFQ(23)`` etc.

Sample description: sex from the workbook's ``Dane podstawowe`` sheet, age from
``questionnaires/demographics.csv``. Only those two columns are read; the
identifying columns of that file are never loaded into the outputs.

Writes ``outputs/mfq.tsv`` (sub_id, block, run, mfq) and
``outputs/sample.tsv`` (sub_id, age, sex).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from pfi_tempo_gain import stats
from pfi_tempo_gain.io import QUESTIONNAIRES

ROOT = Path(__file__).resolve().parents[1]
OUT = stats.OUT
XLSX = QUESTIONNAIRES / "Badanie FLOW.xlsx"
BLOCKS = (23, 34, 45)


def sub_id(raw) -> str:
    return f"SUB{int(str(raw).upper().replace('SUB', '')):03d}"


def main() -> None:
    rows = []
    for block in BLOCKS:
        sheet = pd.read_excel(XLSX, sheet_name=f"MFQ({block})")
        for run in (1, 2, 3):
            items = sheet[[f"MFQ{block}_{run}_{i}" for i in (1, 2, 3)]]
            rows.append(
                pd.DataFrame(
                    dict(sub_id=sheet.ID.map(sub_id), block=block, run=run,
                         mfq=items.mean(axis=1), n_items=items.notna().sum(axis=1))
                )
            )
    mfq = pd.concat(rows).dropna(subset=["mfq"]).sort_values(["sub_id", "block", "run"])
    mfq.to_csv(OUT / "mfq.tsv", sep="\t", index=False, float_format="%.6g")

    basic = pd.read_excel(XLSX, sheet_name="Dane podstawowe")
    sex = pd.DataFrame(dict(sub_id=basic.ID.map(sub_id), sex=basic["Płeć"]))
    age = pd.read_csv(QUESTIONNAIRES / "demographics.csv", usecols=["sub_id", "age"])
    sample = sex.merge(age, on="sub_id", how="outer").sort_values("sub_id")
    sample.to_csv(OUT / "sample.tsv", sep="\t", index=False)
    print(f"MFQ: {len(mfq)} run ratings from {mfq.sub_id.nunique()} participants")
    print(sample.sex.value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
