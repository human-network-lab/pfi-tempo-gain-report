"""08 — Figures of the report (reports/figures/fig*.pdf).

Every figure is drawn from the outputs of scripts 01-07 (example traces from
the raw files). Blocks keep one colour and one marker throughout: 2:3 blue
circles, 3:4 orange squares, 4:5 aqua triangles (palette validated for
colour-vision deficiency, all pairs; markers and direct labels carry identity
as well, because two of the colours are below 3:1 contrast on white).
"""

from __future__ import annotations

import os
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from pfi_tempo_gain import io
from pfi_tempo_gain.stats import OUT, load

ROOT = Path(__file__).resolve().parents[1]
FIG = Path(os.environ.get("PFI_FIG", ROOT / "reports" / "figures"))

# ---- style ---------------------------------------------------------------
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
BLOCK_COLOUR = {"2:3": "#257de0", "3:4": "#f47230", "4:5": "#00b894"}
BLOCK_MARKER = {"2:3": "o", "3:4": "s", "4:5": "^"}
RAW, SCALEFREE = "#257de0", "#f47230"
HIGHLIGHT = "#191919"
NEUTRAL = "#555555"  # points that are not blocks (participants, runs pooled)
FULL, HALF = 7.0, 3.4  # inches: two-column and one-column width
LABEL = {
    "mpe": "MPE (display units)",
    "mpe_scalefree": "Scale-free MPE",
    "gain": "Gain (trace size / target size)",
    "cycle_hz": "Tempo (figure cycles / s)",
    "crp_r": "Phase locking (n:m R)",
    "mfq": "Momentary flow (1–7)",
    "sparc": "Per-cycle SPARC",
}
SHORT = {"mpe": "MPE", "mpe_scalefree": "Scale-free MPE", "gain": "Gain",
         "cycle_hz": "Tempo", "crp_r": "Phase locking"}

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "text.color": TEXT, "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
    "axes.axisbelow": True, "lines.linewidth": 1.4, "pdf.fonttype": 42,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})


def panel(ax, letter: str) -> None:
    ax.text(-0.22, 1.06, letter, transform=ax.transAxes, fontweight="bold",
            fontsize=9, ha="left", va="bottom")


def save(fig, name: str) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.pdf")
    fig.savefig(FIG / f"{name}.png", dpi=300)
    plt.close(fig)
    print("wrote", name)


def mean_ci(values: np.ndarray) -> tuple[float, float]:
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    return v.mean(), stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))


# ---- figure 1: task, targets and two example traces ------------------------
def fig_task(d: pd.DataFrame) -> None:
    subs = d.groupby("sub_id")[["mpe", "cycle_hz", "gain"]].mean()
    slow = subs.cycle_hz.idxmin()
    fast = subs.cycle_hz.idxmax()
    files = io.session_files()
    runs = {s: [r for r in io.read_runs(s, files[s]) if r.ratio == "3:4" and r.run == 2][0]
            for s in (slow, fast)}
    targets = {}
    for r in io.read_runs(slow, files[slow]):
        targets.setdefault(r.ratio, r.target)

    fig = plt.figure(figsize=(FULL, 2.45))
    gs = fig.add_gridspec(1, 5, width_ratios=[1, 1, 1, 1.25, 1.25], wspace=0.35)
    for i, ratio in enumerate(("2:3", "3:4", "4:5")):
        ax = fig.add_subplot(gs[0, i])
        tg = np.vstack([targets[ratio], targets[ratio][:1]])
        ax.plot(tg[:, 0], tg[:, 1], color=BLOCK_COLOUR[ratio], lw=1.6)
        ax.set_title(f"Target {ratio}", color=TEXT)
        ax.set_aspect("equal")
        ax.set_xlim(-1.35, 1.35)
        ax.set_ylim(-1.35, 1.35)
        ax.set_xticks([-1, 0, 1])
        ax.set_yticks([-1, 0, 1])
        if i == 0:
            ax.set_xlabel("x (left hand, slower)")
            ax.set_ylabel("y (right hand, faster)")
            panel(ax, "a")
    for j, (who, label) in enumerate(((slow, "slowest"), (fast, "fastest"))):
        r = runs[who]
        row = d[(d.sub_id == who) & (d.ratio == "3:4") & (d.run == 2)].iloc[0]
        ax = fig.add_subplot(gs[0, 3 + j])
        tg = np.vstack([r.target, r.target[:1]])
        ax.plot(r.x, r.y, color=TEXT2, lw=0.25, alpha=0.55, rasterized=True)
        ax.plot(tg[:, 0], tg[:, 1], color=BLOCK_COLOUR["3:4"], lw=1.4)
        ax.set_aspect("equal")
        lim = 1.75
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_xticks([-1, 0, 1])
        ax.set_yticks([-1, 0, 1])
        ax.set_title(f"{label.capitalize()} participant\n3:4, run 2", color=TEXT)
        ax.set_xlabel(f"tempo {row.cycle_hz:.3f} Hz · gain {row.gain:.2f}\n"
                      f"MPE {row.mpe:.3f} · scale-free {row.mpe_scalefree:.3f}",
                      fontsize=6.5)
        if j == 0:
            panel(ax, "b")
    save(fig, "fig1_task")


# ---- figure 2: practice trajectories over the nine runs ---------------------
def fig_practice(d: pd.DataFrame) -> None:
    keys = ["mpe", "mpe_scalefree", "gain", "cycle_hz", "crp_r"]
    fig, axes = plt.subplots(1, 5, figsize=(FULL, 1.95), sharex=True)
    for k, (ax, y) in enumerate(zip(axes, keys)):
        for ratio, g in d.groupby("ratio"):
            pos = sorted(g.position.unique())
            mc = [mean_ci(g.loc[g.position == p, y]) for p in pos]
            m = np.array([a for a, _ in mc])
            c = np.array([b for _, b in mc])
            ax.fill_between(pos, m - c, m + c, color=BLOCK_COLOUR[ratio], alpha=0.15, lw=0)
            ax.plot(pos, m, color=BLOCK_COLOUR[ratio], marker=BLOCK_MARKER[ratio],
                    ms=3.5, lw=1.3)
            if k == 0:
                ax.annotate(ratio, (pos[1], (m + c)[1]), xytext=(0, 3),
                            textcoords="offset points", ha="center", va="bottom",
                            color=TEXT, fontsize=6.5)
        ax.set_title(SHORT[y], color=TEXT)
        ax.set_xticks(range(1, 10))
        ax.set_xlabel("Run in session")
        ax.set_xlim(0.6, 9.9)
        panel(ax, "abcde"[k])
    axes[0].set_ylabel("Mean (95% CI)")
    fig.subplots_adjust(wspace=0.45)
    save(fig, "fig2_practice")


# ---- figure 3: run slopes, registered model, five outcomes ------------------
def fig_slopes() -> None:
    by = pd.read_csv(OUT / "h1_by_block.tsv", sep="\t")
    h1 = pd.read_csv(OUT / "h1.tsv", sep="\t")
    adj = pd.read_csv(OUT / "h1_adjusted.tsv", sep="\t")
    keys = ["mpe", "gain", "mpe_scalefree", "cycle_hz", "crp_r"]
    fig, axes = plt.subplots(1, 6, figsize=(FULL, 1.9),
                             gridspec_kw=dict(width_ratios=[1, 1, 1, 1, 1, 1.25]))
    for k, (ax, y) in enumerate(zip(axes, keys)):
        rows = [("all", h1[(h1.outcome == y) & (h1["sample"] == "analysed")
                           & (h1.spec == "intercept")].iloc[0])]
        rows += [(f"{b // 10}:{b % 10}", by[(by.outcome == y) & (by.block == b)].iloc[0])
                 for b in (23, 34, 45)]
        for i, (lab, r) in enumerate(rows):
            colour = TEXT if lab == "all" else BLOCK_COLOUR[lab]
            marker = "D" if lab == "all" else BLOCK_MARKER[lab]
            ax.errorbar(r.estimate, -i, xerr=[[r.estimate - r.ci_low], [r.ci_high - r.estimate]],
                        fmt=marker, color=colour, ms=4, lw=1.1, capsize=0)
        ax.axvline(0, color=TEXT2, lw=0.7)
        ax.set_yticks([0, -1, -2, -3])
        ax.set_yticklabels(["all blocks", "2:3", "3:4", "4:5"] if k == 0 else [])
        ax.set_ylim(-3.6, 0.6)
        ax.grid(axis="y", visible=False)
        ax.set_title({**SHORT, "mpe_scalefree": "Scale-free"}[y], color=TEXT)
        ax.set_xlabel("Change per run")
        ax.xaxis.set_major_locator(mpl.ticker.MaxNLocator(nbins=2, symmetric=False))
        panel(ax, "abcde"[k])
    ax = axes[5]
    labels = {"none": "no covariate", "gain": "+ gain", "gain_tempo": "+ gain + tempo"}
    for i, cov in enumerate(("none", "gain", "gain_tempo")):
        r = adj[(adj.covariates == cov) & (adj.spec == "intercept")].iloc[0]
        ax.errorbar(r.estimate, -i, xerr=[[r.estimate - r.ci_low], [r.ci_high - r.estimate]],
                    fmt="D", color=TEXT, ms=4, lw=1.1)
    ax.axvline(0, color=TEXT2, lw=0.7)
    ax.set_yticks([0, -1, -2])
    ax.set_yticklabels([labels[c] for c in ("none", "gain", "gain_tempo")])
    ax.yaxis.tick_right()
    ax.set_ylim(-2.6, 0.6)
    ax.grid(axis="y", visible=False)
    ax.set_title("MPE, adjusted", color=TEXT)
    ax.set_xlabel("Change per run")
    ax.xaxis.set_major_locator(mpl.ticker.MaxNLocator(nbins=2))
    panel(ax, "f")
    fig.subplots_adjust(wspace=0.45)
    save(fig, "fig3_run_slopes")


# ---- figure 4: between participants ----------------------------------------
def fig_between(d: pd.DataFrame) -> None:
    m = d.groupby("sub_id")[["mpe", "mpe_scalefree", "gain", "cycle_hz", "crp_r"]].mean()
    low = m.mpe <= m.mpe.quantile(0.25)
    corr = pd.read_csv(OUT / "correlations.tsv", sep="\t")
    pairs = [("gain", "mpe"), ("cycle_hz", "mpe"), ("cycle_hz", "mpe_scalefree"),
             ("cycle_hz", "gain")]
    fig, axes = plt.subplots(1, 4, figsize=(FULL, 1.95))
    for k, (ax, (x, y)) in enumerate(zip(axes, pairs)):
        ax.scatter(m.loc[~low, x], m.loc[~low, y], s=16, color=RAW, alpha=0.85,
                   edgecolor="white", lw=0.5, label="other participants")
        ax.scatter(m.loc[low, x], m.loc[low, y], s=18, color=HIGHLIGHT, marker="D",
                   edgecolor="white", lw=0.5, label="lowest-MPE quarter")
        b, a = np.polyfit(m[x], m[y], 1)
        xs = np.linspace(m[x].min(), m[x].max(), 50)
        ax.plot(xs, a + b * xs, color=TEXT2, lw=0.9, ls="--")
        c = corr[(corr.level == "between") & (((corr.x == x) & (corr.y == y))
                                             | ((corr.x == y) & (corr.y == x)))].iloc[0]
        ax.text(0.04, 0.96, f"r = {c.r:.2f}", transform=ax.transAxes, va="top",
                fontsize=7, color=TEXT)
        ax.set_xlabel(LABEL[x])
        ax.set_ylabel(LABEL[y])
        panel(ax, "abcd"[k])
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.1), ncol=2,
               frameon=False, handletextpad=0.2)
    fig.subplots_adjust(wspace=0.5)
    save(fig, "fig4_between")


# ---- figure 5: within participants -----------------------------------------
def fig_within(d: pd.DataFrame) -> None:
    z = d.copy()
    for c in ("mpe", "mpe_scalefree", "gain", "cycle_hz"):
        z[c] = z[c] - z.groupby("sub_id")[c].transform("mean")
    corr = pd.read_csv(OUT / "correlations.tsv", sep="\t")
    wb = pd.read_csv(OUT / "within_between.tsv", sep="\t")
    pairs = [("gain", "mpe"), ("cycle_hz", "mpe"), ("cycle_hz", "mpe_scalefree")]
    fig, axes = plt.subplots(1, 4, figsize=(FULL, 1.95),
                             gridspec_kw=dict(width_ratios=[1, 1, 1, 1.3]))
    for k, (ax, (x, y)) in enumerate(zip(axes, pairs)):
        for ratio, g in z.groupby("ratio"):
            ax.scatter(g[x], g[y], s=8, color=BLOCK_COLOUR[ratio],
                       marker=BLOCK_MARKER[ratio], alpha=0.7, lw=0, label=ratio)
        c = corr[(corr.level == "within") & (((corr.x == x) & (corr.y == y))
                                            | ((corr.x == y) & (corr.y == x)))].iloc[0]
        ax.text(0.04, 0.96, f"$r_{{rm}}$ = {c.r:.2f}", transform=ax.transAxes,
                va="top", fontsize=7, color=TEXT)
        ax.set_xlabel(f"{SHORT[x]}, run minus own mean")
        ax.set_ylabel(f"{SHORT[y]}, run minus own mean")
        panel(ax, "abc"[k])
    axes[0].legend(loc="lower right", frameon=False, handletextpad=0.1, fontsize=6.3,
                   markerscale=1.4)
    ax = axes[3]
    names = {"gain_w": "gain, run to run", "gain_b": "gain, between people",
             "cycle_hz_w": "tempo, run to run", "cycle_hz_b": "tempo, between people"}
    order = ["gain_w", "cycle_hz_w", "gain_b", "cycle_hz_b"]
    for j, (y, colour, off) in enumerate((("mpe", RAW, 0.15), ("mpe_scalefree", SCALEFREE, -0.15))):
        for i, term in enumerate(order):
            r = wb[(wb.outcome == y) & (wb.term == term)].iloc[0]
            ax.errorbar(r.estimate, -i + off,
                        xerr=[[r.estimate - r.ci_low], [r.ci_high - r.estimate]],
                        fmt="o" if j == 0 else "s", color=colour, ms=3.5, lw=1.1,
                        label=SHORT[y] if i == 0 else None)
    ax.axvline(0, color=TEXT2, lw=0.7)
    ax.set_yticks([0, -1, -2, -3])
    ax.set_yticklabels([names[t] for t in order])
    ax.yaxis.tick_right()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Effect of 1 SD (display units)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False,
              fontsize=6.3, handletextpad=0.2, columnspacing=1.0)
    panel(ax, "d")
    fig.subplots_adjust(wspace=0.55)
    save(fig, "fig5_within")


# ---- figure 6: simulation ---------------------------------------------------
def fig_simulation(d: pd.DataFrame) -> None:
    s = pd.read_csv(OUT / "simulation.tsv", sep="\t")
    g = s.groupby(["gain_set", "tempo"])[["mpe", "mpe_scalefree"]].mean().reset_index()
    tempi = [0.02, 0.09, 0.20, 0.30]
    shades = ["#c6dbef", "#6baed6", "#2171b5", "#08306b"]  # one hue, light to dark
    fig, axes = plt.subplots(1, 3, figsize=(FULL, 2.0))
    ax = axes[0]
    for t, col in zip(tempi, shades):
        h = g[g.tempo == t]
        ax.plot(h.gain_set, h.mpe, color=col, marker="o", ms=3)
        ax.text(h.gain_set.iloc[-1] + 0.006, h.mpe.iloc[-1], f"{t:.2f} Hz", fontsize=6,
                va="center", color=TEXT)
    ax.set_xlabel("Gain set in the simulation")
    ax.set_ylabel("MPE")
    ax.set_title("Size mismatch adds error", color=TEXT)
    ax.set_xlim(0.83, 1.27)
    panel(ax, "a")
    ax = axes[1]
    for gs_, col in zip([1.0, 0.9, 1.1], [TEXT, "#6baed6", "#08306b"]):
        h = g[np.isclose(g.gain_set, gs_)]
        ax.plot(h.tempo, h.mpe, color=col, marker="o", ms=3, label=f"gain {gs_:.1f}")
    ax.set_xlabel("Tempo set (figure cycles / s)")
    ax.set_ylabel("MPE")
    ax.set_title("So does tempo", color=TEXT)
    ax.legend(frameon=False, fontsize=6.3, loc="lower right")
    panel(ax, "b")
    ax = axes[2]
    for gs_, col in zip([0.85, 1.0, 1.2], ["#6baed6", TEXT, "#08306b"]):
        h = g[np.isclose(g.gain_set, gs_)]
        ax.plot(h.tempo, h.mpe_scalefree, color=col, marker="s", ms=3, label=f"gain {gs_:.2f}")
    obs = d.groupby("sub_id")[["cycle_hz", "mpe_scalefree"]].mean()
    ax.scatter(obs.cycle_hz, obs.mpe_scalefree, s=10, color=NEUTRAL, alpha=0.8, lw=0,
               label="participants (means)")
    ax.set_xlabel("Tempo (figure cycles / s)")
    ax.set_ylabel("Scale-free MPE")
    ax.set_title("Rescaling removes size only", color=TEXT)
    ax.set_ylim(0, 0.27)
    ax.legend(frameon=False, fontsize=6, loc="upper left", ncol=2, columnspacing=0.8,
              handlelength=1.4)
    panel(ax, "c")
    fig.subplots_adjust(wspace=0.4)
    save(fig, "fig6_simulation")


# ---- figure 7: H2 -----------------------------------------------------------
def fig_h2(d: pd.DataFrame) -> None:
    h2 = pd.read_csv(OUT / "h2.tsv", sep="\t")
    s = d[np.isfinite(d.sparc) & d.mfq.notna()].copy()
    for c in ("sparc", "mfq", "cycle_hz"):
        s[f"{c}_w"] = s[c] - s.groupby("sub_id")[c].transform("mean")
    fig, axes = plt.subplots(1, 3, figsize=(FULL, 1.95),
                             gridspec_kw=dict(width_ratios=[1, 1, 1.2]))
    ax = axes[0]
    ax.scatter(s.sparc_w, s.mfq_w, s=8, color=NEUTRAL, alpha=0.6, lw=0)
    ax.set_xlabel("SPARC, run minus own mean")
    ax.set_ylabel("Flow, run minus own mean")
    ax.set_title("Smoothness and flow", color=TEXT)
    panel(ax, "a")
    ax = axes[1]
    ax.scatter(s.cycle_hz_w, s.sparc_w, s=8, color=NEUTRAL, alpha=0.6, lw=0)
    r = h2[h2.term == "r_within_tempo_sparc"].iloc[0]
    ax.text(0.04, 0.96, f"$r_{{rm}}$ = {r.estimate:.2f}", transform=ax.transAxes,
            va="top", fontsize=7)
    ax.set_xlabel("Tempo, run minus own mean")
    ax.set_ylabel("SPARC, run minus own mean")
    ax.set_title("SPARC follows tempo", color=TEXT)
    panel(ax, "b")
    ax = axes[2]
    rows = h2[h2.term == "sparc"].reset_index(drop=True)
    names = {("all", "registered"): "registered model",
             ("all", "plus_tempo_gain"): "+ tempo + gain",
             ("reliable", "registered"): "≥ 8 cycles",
             ("reliable", "plus_tempo_gain"): "≥ 8 cycles, + tempo + gain"}
    for i, r in rows.iterrows():
        ax.errorbar(r.estimate, -i, xerr=[[r.estimate - r.ci_low], [r.ci_high - r.estimate]],
                    fmt="D", color=TEXT, ms=4, lw=1.1)
    ax.axvline(0, color=TEXT2, lw=0.7)
    ax.set_yticks(-rows.index)
    ax.set_yticklabels([names[(r.subset, r.spec)] for r in rows.itertuples()])
    ax.yaxis.tick_right()
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Flow per unit SPARC (95% CI)")
    ax.set_title("H2 coefficient", color=TEXT)
    panel(ax, "c")
    fig.subplots_adjust(wspace=0.45)
    save(fig, "fig7_h2")


def main() -> None:
    d = load()
    fig_task(d)
    fig_practice(d)
    fig_slopes()
    fig_between(d)
    fig_within(d)
    fig_simulation(d)
    fig_h2(d)


if __name__ == "__main__":
    main()
