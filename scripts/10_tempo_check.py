"""10 — Checks on the tempo measure and on the between-person result.

Added 9 XII 2026 after the final review of the report (exploratory, not
registered; decided after the results of 06 were known).

1. Tempo from reversals. The spectral estimate (``tempo.dominant_freq``) has a
   floor at 0.05 Hz and bins of 1/90 Hz, and the slowest participants trace
   one to three figures in a run. ``tempo.reversal_freq`` has neither. The
   script recomputes tempo from reversals for every analysed run and repeats
   the between-person results with it.
2. How closely each run produced the required frequency ratio (share of runs
   within 5% of it), by both estimates.
3. The between-person correlations without the lowest-error quarter, which is
   also the slowest group: do they hold among the other participants?

Writes outputs/tempo_check_runs.tsv and outputs/tempo_check.tsv.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from pfi_tempo_gain import io, tempo
from pfi_tempo_gain.stats import OUT, fisher_ci, load

RATIO_TOLERANCE = 0.05  # relative deviation from the required ratio


def corr_row(label: str, m: pd.DataFrame, x: str, y: str) -> dict:
    s = m[[x, y]].dropna()
    r, p = stats.pearsonr(s[x], s[y])
    lo, hi = fisher_ci(r, len(s))
    return dict(key=label, value=r, ci_low=lo, ci_high=hi, p=p, n=len(s))


def main() -> None:
    rows = []
    for r in io.all_runs():
        row = dict(sub_id=r.sub_id, test_number=r.test_number)
        row.update(tempo.reversal_metrics(r.x, r.y, r.fps, r.n, r.m))
        rows.append(row)
    d = load().merge(pd.DataFrame(rows), on=["sub_id", "test_number"], how="left")
    d["required"] = d.ratio.map(lambda s: int(s.split(":")[1]) / int(s.split(":")[0]))
    for suffix in ("", "_rev"):
        d[f"ratio_ok{suffix}"] = (
            (d[f"ratio_produced{suffix}"] / d.required - 1).abs() <= RATIO_TOLERANCE
        )
    first_bin = 1 / d.duration_s  # spacing of the spectrum
    d["at_floor"] = (d.f_x < tempo.F_MIN + first_bin) | (d.f_y < tempo.F_MIN + first_bin)
    d.to_csv(OUT / "tempo_check_runs.tsv", sep="\t", index=False, float_format="%.6g")

    out = [
        dict(key="n_runs", value=len(d)),
        dict(key="n_rev_missing", value=int(d.cycle_hz_rev.isna().sum())),
        dict(key="n_at_floor", value=int(d.at_floor.sum())),
        dict(key="n_sub_at_floor", value=d[d.at_floor].sub_id.nunique()),
        dict(key="pct_ratio_ok", value=100 * d.ratio_ok.mean()),
        dict(key="pct_ratio_ok_rev", value=100 * d.ratio_ok_rev[d.cycle_hz_rev.notna()].mean()),
        dict(key="figures_min", value=(d.cycle_hz_rev * d.duration_s).min()),
    ]
    s = d[["cycle_hz", "cycle_hz_rev"]].dropna()
    r, p = stats.pearsonr(np.log(s.cycle_hz), np.log(s.cycle_hz_rev))
    out.append(dict(key="r_runs_log_tempo", value=r, p=p, n=len(s)))

    cols = ["mpe", "mpe_scalefree", "gain", "cycle_hz", "cycle_hz_rev", "crp_r"]
    m = d.groupby("sub_id")[cols].mean()
    m["figures_per_run"] = (d.cycle_hz_rev * d.duration_s).groupby(d.sub_id).mean()
    m["low"] = m.mpe <= m.mpe.quantile(0.25)
    out.append(corr_row("btw_tempo_tempo_rev", m, "cycle_hz", "cycle_hz_rev"))
    out.append(corr_row("btw_rev_mpe", m, "cycle_hz_rev", "mpe"))
    out.append(corr_row("btw_rev_sf", m, "cycle_hz_rev", "mpe_scalefree"))
    out.append(corr_row("btw_rev_crp", m, "cycle_hz_rev", "crp_r"))
    low, rest = m[m.low], m[~m.low]
    out += [
        dict(key="rev_sub_min", value=m.cycle_hz_rev.min()),
        dict(key="rev_sub_max", value=m.cycle_hz_rev.max()),
        dict(key="rev_low_mean", value=low.cycle_hz_rev.mean(), n=len(low)),
        dict(key="rev_rest_mean", value=rest.cycle_hz_rev.mean(), n=len(rest)),
        dict(key="rev_ratio_rest_over_low",
             value=rest.cycle_hz_rev.mean() / low.cycle_hz_rev.mean()),
        dict(key="low_figures_per_run", value=low.figures_per_run.mean()),
        dict(key="rest_figures_per_run", value=rest.figures_per_run.mean()),
        dict(key="low_tempo_max", value=low.cycle_hz.max()),
        dict(key="rest_tempo_min", value=rest.cycle_hz.min()),
        dict(key="low_is_slowest", value=int(low.cycle_hz.max() < rest.cycle_hz.min())),
    ]
    # the same correlations among the other participants only
    for t, name in (("cycle_hz", "tempo"), ("cycle_hz_rev", "rev")):
        out.append(corr_row(f"rest_{name}_mpe", rest, t, "mpe"))
        out.append(corr_row(f"rest_{name}_sf", rest, t, "mpe_scalefree"))
        out.append(corr_row(f"rest_{name}_crp", rest, t, "crp_r"))
    out.append(corr_row("rest_gain_mpe", rest, "gain", "mpe"))
    out = pd.DataFrame(out)
    out.to_csv(OUT / "tempo_check.tsv", sep="\t", index=False, float_format="%.6g")
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
