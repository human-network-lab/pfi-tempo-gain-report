"""Shared data loading and statistics."""

from __future__ import annotations

import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
# PFI_OUT: where the analysis tables go (``make synthetic`` sets outputs_synthetic/)
OUT = Path(os.environ.get("PFI_OUT", ROOT / "outputs"))
KEYS = ["sub_id", "block", "run"]


def load(sample: str = "analysed") -> pd.DataFrame:
    """Analysed runs with momentary flow; ``sample`` names the inclusion column."""
    runs = pd.read_csv(OUT / "runs.tsv", sep="\t")
    mfq = pd.read_csv(OUT / "mfq.tsv", sep="\t")
    d = runs[runs[sample]].merge(mfq[KEYS + ["mfq"]], on=KEYS, how="left")
    d["position"] = d.test_number  # 1..9, order in the session
    d["block_label"] = d.ratio
    return d.reset_index(drop=True)


def between(d: pd.DataFrame, x: str, y: str) -> dict:
    """Pearson r between participant means."""
    m = d.groupby("sub_id")[[x, y]].mean().dropna()
    r, p = stats.pearsonr(m[x], m[y])
    lo, hi = fisher_ci(r, len(m))
    return dict(level="between", x=x, y=y, r=r, ci_low=lo, ci_high=hi, p=p,
                n=len(m), df=len(m) - 2)


def within(d: pd.DataFrame, x: str, y: str, by: str = "sub_id") -> dict:
    """Repeated-measures correlation (Bakdash & Marusich 2017): r of the
    person-mean-centred values, df = observations - participants - 1."""
    s = d[[by, x, y]].dropna().copy()
    for c in (x, y):
        s[c] = s[c] - s.groupby(by)[c].transform("mean")
    r = float(np.corrcoef(s[x], s[y])[0, 1])
    df = len(s) - s[by].nunique() - 1
    t = r * np.sqrt(df / (1 - r**2))
    p = 2 * stats.t.sf(abs(t), df)
    lo, hi = fisher_ci(r, df + 2)
    return dict(level="within", x=x, y=y, r=r, ci_low=lo, ci_high=hi, p=p,
                n=len(s), df=df)


def fisher_ci(r: float, n: int, level: float = 0.95) -> tuple[float, float]:
    z = np.arctanh(r)
    h = stats.norm.ppf(0.5 + level / 2) / np.sqrt(n - 3)
    return float(np.tanh(z - h)), float(np.tanh(z + h))


class Scaled:
    """Fixed effects of a fit on y / s, returned on the scale of y."""

    def __init__(self, fit, s: float):
        self.fit, self.s = fit, s
        self.params = fit.fe_params * s
        self.bse = fit.bse_fe * s
        self.tvalues = fit.tvalues[fit.fe_params.index]
        self.pvalues = fit.pvalues[fit.fe_params.index]
        self.converged = fit.converged
        self.cov_re = fit.cov_re * s**2
        self.scale = fit.scale * s**2

    def conf_int(self):
        return self.fit.conf_int().loc[self.params.index] * self.s


def mixed(formula: str, d: pd.DataFrame, re_formula: str | None = None,
          reml: bool = True):
    """Linear mixed model with participant random effects.

    The outcome is divided by its SD before fitting (the raw outcomes are of
    order 0.01-0.1, which stalls the optimisers) and the fixed effects are
    returned on the original scale. Optimisers are tried in turn; returns
    (fit, optimiser, warning), warning empty when the fit converged cleanly.
    """
    y = formula.split("~")[0].strip()
    s = float(d[y].std())
    data = d.assign(**{y: d[y] / s})
    model = smf.mixedlm(formula, data, groups=data["sub_id"], re_formula=re_formula)
    keep = None
    for method in ("lbfgs", "bfgs", "powell", "nm"):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                fit = model.fit(reml=reml, method=method)
            except (np.linalg.LinAlgError, ValueError):
                continue
        bad = sorted({str(w.message).split(".")[0][:70] for w in caught
                      if any(k in str(w.message).lower()
                             for k in ("converge", "singular", "boundary", "hessian"))})
        if fit.converged and not bad:
            return Scaled(fit, s), method, ""
        if keep is None:
            keep = (Scaled(fit, s), method, "; ".join(bad) or "not converged")
    if keep is None:
        raise RuntimeError(f"no optimiser fitted {formula}")
    return keep


def coef_rows(fit, terms, **extra) -> list[dict]:
    ci = fit.conf_int()
    rows = []
    for term in terms:
        rows.append(dict(term=term, estimate=fit.params[term], se=fit.bse[term],
                         z=fit.tvalues[term], p=fit.pvalues[term],
                         ci_low=ci.loc[term, 0], ci_high=ci.loc[term, 1], **extra))
    return rows
