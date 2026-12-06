"""06 — How movement size (gain) and tempo enter MPE.

Exploratory (not registered). Three views of the same runs:

1. Correlations between participants (participant means, n = 26) and within
   participants (repeated-measures correlation), for MPE, scale-free MPE, gain,
   tempo and phase locking.
2. Variance in participant-mean MPE explained by gain, by tempo, and by both
   (ordinary least squares on participant means).
3. Run-level mixed models that split gain and tempo into a participant-mean
   part and a run-to-run deviation (within-between, Bell & Jones 2015), for raw
   and scale-free MPE, with block as a fixed effect; predictors standardised.
4. The registered H1 model on MPE with gain, then gain and tempo, added as
   covariates: how much of the rise in MPE over runs the two account for.
5. The lowest-error quarter of participants against the rest.

Writes outputs/correlations.tsv, between_r2.tsv, within_between.tsv,
h1_adjusted.tsv, quartile.tsv.
"""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from pfi_tempo_gain.stats import OUT, between, coef_rows, load, mixed, within

VARS = ["mpe", "mpe_scalefree", "gain", "cycle_hz", "crp_r"]


def main() -> None:
    d = load()

    rows = []
    for x, y in itertools.combinations(VARS, 2):
        rows += [between(d, x, y), within(d, x, y)]
    corr = pd.DataFrame(rows)
    corr.to_csv(OUT / "correlations.tsv", sep="\t", index=False, float_format="%.6g")
    print(corr[["level", "x", "y", "r", "p", "n"]].round(3).to_string(index=False))

    m = d.groupby("sub_id")[VARS].mean()
    r2 = []
    for label, f in [("gain", "mpe ~ gain"), ("tempo", "mpe ~ cycle_hz"),
                     ("gain_tempo", "mpe ~ gain + cycle_hz"),
                     ("sf_gain", "mpe_scalefree ~ gain"),
                     ("sf_tempo", "mpe_scalefree ~ cycle_hz")]:
        fit = smf.ols(f, m).fit()
        r2.append(dict(model=label, r2=fit.rsquared, adj_r2=fit.rsquared_adj,
                       p=fit.f_pvalue, n=int(fit.nobs)))
    r2 = pd.DataFrame(r2)
    r2.to_csv(OUT / "between_r2.tsv", sep="\t", index=False, float_format="%.6g")
    print(r2.round(3).to_string(index=False))

    z = d.copy()
    for c in ("gain", "cycle_hz"):
        z[f"{c}_b"] = z.groupby("sub_id")[c].transform("mean")
        z[f"{c}_w"] = z[c] - z[f"{c}_b"]
    for c in ("gain_b", "gain_w", "cycle_hz_b", "cycle_hz_w"):
        z[c] = z[c] / z[c].std()
    wb = []
    terms = ["gain_w", "gain_b", "cycle_hz_w", "cycle_hz_b"]
    for y in ("mpe", "mpe_scalefree"):
        f, method, warn = mixed(f"{y} ~ {' + '.join(terms)} + C(block, Sum)", z)
        wb += coef_rows(f, terms, outcome=y, optimiser=method, warning=warn)
    wb = pd.DataFrame(wb)
    wb.to_csv(OUT / "within_between.tsv", sep="\t", index=False, float_format="%.6g")
    print(wb[["outcome", "term", "estimate", "ci_low", "ci_high", "p"]].round(4)
          .to_string(index=False))

    adj = []
    for label, cov in [("none", ""), ("gain", " + gain"), ("gain_tempo", " + gain + cycle_hz")]:
        for spec, re in (("slope", "~run"), ("intercept", None)):
            f, method, warn = mixed(f"mpe ~ run * C(block, Sum){cov}", d, re_formula=re)
            adj += coef_rows(f, ["run"], covariates=label, spec=spec,
                             optimiser=method, warning=warn)
    adj = pd.DataFrame(adj)
    adj.to_csv(OUT / "h1_adjusted.tsv", sep="\t", index=False, float_format="%.6g")
    print(adj[["covariates", "spec", "estimate", "p", "warning"]].round(4)
          .to_string(index=False))

    m = m.reset_index()
    cut = m.mpe.quantile(0.25)
    m["group"] = np.where(m.mpe <= cut, "lowest_quarter", "rest")
    q = m.groupby("group")[VARS].agg(["mean", "std", "count"])
    q.columns = [f"{a}_{b}" for a, b in q.columns]
    q = q.reset_index()
    low, rest = m[m.group == "lowest_quarter"], m[m.group == "rest"]
    pooled = np.sqrt(((len(low) - 1) * low.cycle_hz.var() + (len(rest) - 1)
                      * rest.cycle_hz.var()) / (len(m) - 2))
    q["tempo_ratio_rest_over_low"] = rest.cycle_hz.mean() / low.cycle_hz.mean()
    q["tempo_d"] = (low.cycle_hz.mean() - rest.cycle_hz.mean()) / pooled
    q.to_csv(OUT / "quartile.tsv", sep="\t", index=False, float_format="%.6g")
    print(q.round(4).T.to_string())


if __name__ == "__main__":
    main()
