"""03 — When each session was run, against the registration and its amendment.

The registration (OSF ysd2n) was submitted on 16.03.2026 and amended on
14.05.2026; the amendment changed the H1 outcome from AE-CRP to MPE. This script
reads the session date from each participant's raw file name and writes
``outputs/session_dates.tsv``, so the report can state from the data, not from
memory, how collection relates to both dates.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from pfi_tempo_gain import io
from pfi_tempo_gain.stats import OUT

ROOT = Path(__file__).resolve().parents[1]
REGISTERED = date(2026, 3, 16)
AMENDED = date(2026, 5, 14)


def main() -> None:
    rows = []
    for sub_id, path in io.session_files().items():
        if not path.name.startswith("session_"):
            # a merged file: take the date of the first source session
            num = int(sub_id[3:])
            path = sorted(p for p in io.RAW.glob("session_*.json")
                          if f"sub{num:03d}" in p.stem.lower())[0]
        day = date.fromisoformat(path.name.split("_")[1])
        rows.append(dict(sub_id=sub_id, session_date=day.isoformat(),
                         after_registration=day > REGISTERED,
                         before_amendment=day < AMENDED))
    t = pd.DataFrame(rows).sort_values("session_date")
    t.to_csv(OUT / "session_dates.tsv", sep="\t", index=False)
    print(t.session_date.min(), "to", t.session_date.max(),
          "| all after registration:", bool(t.after_registration.all()),
          "| all before amendment:", bool(t.before_amendment.all()))


if __name__ == "__main__":
    main()
