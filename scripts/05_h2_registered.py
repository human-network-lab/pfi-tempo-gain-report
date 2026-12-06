"""05 — H2 as registered.

Registered (OSF ysd2n v2, Model 2): Momentary flow ~ Lissajous-SPARC, with MPE
and task difficulty as covariates, random intercept per participant. H2
predicts a positive SPARC coefficient (smoother movement, more flow).

SPARC is the per-cycle value from script 01 (runs with at least one valid
cycle). Sensitivity: only runs with >= 8 detected cycles (the study's
reliability rule); tempo (cycle_hz) and gain added as covariates, because both
change SPARC and MPE in a self-paced task.

Writes ``outputs/h2.tsv``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from pfi_tempo_gain.stats import OUT, coef_rows, load, mixed, within

SPECS = {
    "registered": "mfq ~ sparc + mpe + C(block, Sum)",
    "plus_tempo_gain": "mfq ~ sparc + mpe + cycle_hz + gain + C(block, Sum)",
}


def main() -> None:
    d = load()
    d = d[np.isfinite(d.sparc) & d.mfq.notna()]
    rows = []
    for subset, s in (("all", d), ("reliable", d[d.sparc_reliable])):
        for spec, formula in SPECS.items():
            f, method, warn = mixed(formula, s)
            rows += coef_rows(f, ["sparc"], spec=spec, subset=subset, optimiser=method,
                              warning=warn, n_runs=len(s), n_sub=s.sub_id.nunique())
            print(f"{subset:9s} {spec:16s} b={f.params['sparc']:+.4f} "
                  f"p={f.pvalues['sparc']:.3f} n={len(s)}/{s.sub_id.nunique()} {warn}")
    out = pd.DataFrame(rows)
    # how strongly tempo moves SPARC itself, within participants
    w = within(d, "cycle_hz", "sparc")
    out = pd.concat([out, pd.DataFrame([dict(term="r_within_tempo_sparc",
                                             estimate=w["r"], p=w["p"], n_runs=w["n"],
                                             ci_low=w["ci_low"], ci_high=w["ci_high"])])])
    out.to_csv(OUT / "h2.tsv", sep="\t", index=False, float_format="%.6g")
    print(f"within-person r(tempo, SPARC) = {w['r']:+.3f} p={w['p']:.2g}")


if __name__ == "__main__":
    main()
