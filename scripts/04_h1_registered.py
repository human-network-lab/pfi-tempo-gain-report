"""04 — H1 as registered, and the same model on the components of MPE.

Registered (OSF ysd2n v2, Model 1): MPE ~ Run (1-3) x Task difficulty
(2:3, 3:4, 4:5), random intercept and random slope for Run per participant,
REML. H1 predicts that MPE decreases from Run 1 to Run 3 within each block.

Here difficulty is sum-coded, so the Run coefficient is the slope averaged over
the three blocks; the slope within each block comes from refits with that block
as the reference level (random intercept only, which converges in every case).
Registered Satterthwaite degrees of freedom are not available in
statsmodels; tests are Wald z (deviation table).

The same model is then fitted, unchanged, to the quantities MPE mixes:
movement size (gain), scale-free MPE, tempo (cycle_hz) and phase locking
(crp_r). Sensitivity: random intercept only; the two other QC samples.

Writes ``outputs/h1.tsv`` and ``outputs/h1_by_block.tsv``.
"""

from __future__ import annotations

import pandas as pd

from pfi_tempo_gain.stats import OUT, coef_rows, load, mixed

OUTCOMES = ["mpe", "gain", "mpe_scalefree", "cycle_hz", "crp_r"]
FORMULA = "{y} ~ run * C(block, Sum)"


def fit(d, y, re_formula="~run"):
    return mixed(FORMULA.format(y=y), d, re_formula=re_formula)


def main() -> None:
    rows, by_block = [], []
    for sample in ("analysed", "analysed_mechanical", "analysed_registered"):
        d = load(sample)
        for y in OUTCOMES:
            for spec, re in (("slope", "~run"), ("intercept", None)):
                if sample != "analysed" and (y != "mpe" or spec != "slope"):
                    continue
                f, method, warn = fit(d, y, re)
                rows += coef_rows(f, ["run"], outcome=y, sample=sample, spec=spec,
                                  optimiser=method, warning=warn, n_runs=len(d),
                                  n_sub=d.sub_id.nunique(), mean=d[y].mean())
                print(f"{sample:20s} {y:14s} {spec:9s} b_run={f.params['run']:+.4f} "
                      f"p={f.pvalues['run']:.4f} [{method}] {warn}")
        if sample != "analysed":
            continue
        for y in OUTCOMES:
            for block in (23, 34, 45):
                f, method, warn = mixed(
                    f"{y} ~ run * C(block, Treatment({block}))", d, re_formula=None)
                by_block += coef_rows(f, ["run"], outcome=y, block=block,
                                      optimiser=method, warning=warn)
    pd.DataFrame(rows).to_csv(OUT / "h1.tsv", sep="\t", index=False, float_format="%.6g")
    pd.DataFrame(by_block).to_csv(OUT / "h1_by_block.tsv", sep="\t", index=False,
                                  float_format="%.6g")
    print(pd.DataFrame(by_block)[["outcome", "block", "estimate", "p"]].round(4)
          .to_string(index=False))


if __name__ == "__main__":
    main()
