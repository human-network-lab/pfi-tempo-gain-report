"""Write numbers.tex: every result the text quotes, as a LaTeX macro.

Usage: python3 make_numbers.py ..  (`make numbers`)

The sections write ``$r = \\BtwTempoMpeR$`` where they report a value; this
script defines each macro from the analysis outputs (../outputs), rounded as the
text reports it. Sentences that state a result in words are guarded by
``claim``: the script stops and quotes the sentence when the outputs no longer
support it. Standard library only. Machinery copied from
human-network-lab/vr-flow-validation (manuscript/make_numbers.py), which follows
the lab's psychedelics-rs-fc manuscript.
"""

from __future__ import annotations

import csv
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "numbers.tex"
macros: dict[str, str] = {}


def fmt(x: float, digits: int = 2) -> str:
    text = f"{x:.{digits}f}"
    if float(text) == 0:
        text = text.lstrip("-")
    return f"\\ensuremath{{{text}}}" if text.startswith("-") else text


def fmt_r(x: float, digits: int = 2) -> str:
    """Correlations and proportions: APA, no leading zero."""
    return fmt(x, digits).replace("0.", ".", 1)


def p_value(p: float) -> str:
    return "< .001" if p < 0.001 else f"= {p:.3f}".replace("0.", ".", 1)


def define(name: str, value: str) -> None:
    if name in macros:
        raise ValueError(f"macro defined twice: {name}")
    macros[name] = value


def claim(ok: bool, sentence: str) -> None:
    if not ok:
        sys.exit(f"make_numbers: the outputs no longer support: {sentence!r}")


def read(root: Path, name: str) -> list[dict[str, str]]:
    with open(root / "outputs" / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def one(rows, **match) -> dict[str, str]:
    found = [r for r in rows if all(r[k] == v for k, v in match.items())]
    if len(found) != 1:
        raise ValueError(f"expected one row for {match}, found {len(found)}")
    return found[0]


def f(r: dict, key: str) -> float:
    return float(r[key])


def coef(prefix: str, r: dict, digits: int = 4) -> None:
    define(prefix, fmt(f(r, "estimate"), digits))
    define(f"{prefix}Low", fmt(f(r, "ci_low"), digits))
    define(f"{prefix}High", fmt(f(r, "ci_high"), digits))
    define(f"{prefix}P", p_value(f(r, "p")))


def corr(prefix: str, rows, level: str, x: str, y: str) -> dict:
    r = [c for c in rows if c["level"] == level and {c["x"], c["y"]} == {x, y}][0]
    define(f"{prefix}R", fmt_r(f(r, "r")))
    define(f"{prefix}Low", fmt_r(f(r, "ci_low")))
    define(f"{prefix}High", fmt_r(f(r, "ci_high")))
    define(f"{prefix}P", p_value(f(r, "p")))
    return r


def sample(root: Path) -> None:
    runs = read(root, "runs.tsv")
    yes = [r for r in runs if r["analysed"] == "True"]
    subs = sorted({r["sub_id"] for r in runs})
    asubs = sorted({r["sub_id"] for r in yes})
    define("Nsessions", str(len(subs)))
    define("Nruns", str(len(runs)))
    define("Nsub", str(len(asubs)))
    define("Nanalysed", str(len(yes)))
    define("Nexcluded", str(len(runs) - len(yes)))
    for col, name in (("analysed_mechanical", "Mech"), ("analysed_registered", "Reg")):
        s = [r for r in runs if r[col] == "True"]
        define(f"N{name}Runs", str(len(s)))
        define(f"N{name}Sub", str(len({r["sub_id"] for r in s})))
    for ratio, name in (("2:3", "A"), ("3:4", "B"), ("4:5", "C")):
        vals = [float(r["ratio_produced"]) for r in yes if r["ratio"] == ratio]
        define(f"Produced{name}", fmt(statistics.median(vals), 3))
    fps = [float(r["fps"]) for r in yes]
    define("FpsMean", fmt(statistics.mean(fps), 1))
    per = {}
    for r in yes:
        per.setdefault(r["sub_id"], []).append(r)
    for key, name, d in (("gain", "Gain", 2), ("cycle_hz", "Tempo", 3)):
        means = [statistics.mean(float(x[key]) for x in v) for v in per.values()]
        define(f"{name}SubMin", fmt(min(means), d))
        define(f"{name}SubMax", fmt(max(means), d))
    tempo = [float(r["cycle_hz"]) for r in yes]
    define("TempoMean", fmt(statistics.mean(tempo), 3))
    define("MpeMean", fmt(statistics.mean(float(r["mpe"]) for r in yes), 3))
    define("CyclesMedian", fmt(statistics.median(float(r["sparc_n_cycles"]) for r in yes), 0))

    demo = [r for r in read(root, "sample.tsv") if r["sub_id"] in asubs]
    ages = [float(r["age"]) for r in demo if r["age"]]
    define("AgeMean", fmt(statistics.mean(ages), 1))
    define("AgeSd", fmt(statistics.stdev(ages), 1))
    define("AgeMin", fmt(min(ages), 0))
    define("AgeMax", fmt(max(ages), 0))

    dates = read(root, "session_dates.tsv")
    first = min(r["session_date"] for r in dates)
    last = max(r["session_date"] for r in dates)
    months = ["", "January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    for name, day in (("First", first), ("Last", last)):
        y, m, dd = day.split("-")
        define(f"Date{name}", f"{int(dd)} {months[int(m)]} {y}")
    claim(all(r["before_amendment"] == "True" and r["after_registration"] == "True"
              for r in dates),
          "every session was run after the registration and before the amendment")


def h1(root: Path) -> None:
    rows = read(root, "h1.tsv")
    slope = one(rows, outcome="mpe", sample="analysed", spec="slope")
    inter = one(rows, outcome="mpe", sample="analysed", spec="intercept")
    coef("HoneSlope", slope)
    coef("HoneInter", inter)
    claim(slope["warning"] != "", "the registered random-slope model did not converge cleanly")
    claim(f(slope, "estimate") > 0 and f(inter, "estimate") > 0,
          "MPE rose over runs, opposite to H1, in both specifications")
    claim(f(inter, "p") < 0.05 <= f(slope, "p"),
          "the rise is significant with a random intercept only, not in the registered model")
    for sample, name in (("analysed_mechanical", "Mech"), ("analysed_registered", "Reg")):
        r = one(rows, outcome="mpe", sample=sample, spec="slope")
        coef(f"Hone{name}", r)
        claim(f(r, "estimate") > 0, f"MPE rose over runs in the {sample} sample")
    for y, name in (("gain", "Gain"), ("mpe_scalefree", "Sf"), ("cycle_hz", "Tempo"),
                    ("crp_r", "Crp")):
        coef(f"Run{name}", one(rows, outcome=y, sample="analysed", spec="intercept"))
    claim(f(one(rows, outcome="mpe_scalefree", sample="analysed", spec="intercept"), "p")
          > 0.05, "scale-free MPE did not change over runs")
    claim(f(one(rows, outcome="crp_r", sample="analysed", spec="intercept"), "p") > 0.05,
          "phase locking did not change over runs")

    by = read(root, "h1_by_block.tsv")
    for block, name in (("23", "A"), ("34", "B"), ("45", "C")):
        coef(f"MpeBlock{name}", one(by, outcome="mpe", block=block))
        coef(f"GainBlock{name}", one(by, outcome="gain", block=block))
        coef(f"TempoBlock{name}", one(by, outcome="cycle_hz", block=block))
    claim(all(f(one(by, outcome="cycle_hz", block=b), "p") < 0.05 for b in ("23", "34", "45")),
          "tempo rose within every block")
    claim(all(f(one(by, outcome="mpe", block=b), "estimate") > 0 for b in ("23", "34", "45")),
          "MPE did not fall in any block")

    adj = read(root, "h1_adjusted.tsv")
    coef("AdjGain", one(adj, covariates="gain", spec="intercept"))
    coef("AdjGainTempo", one(adj, covariates="gain_tempo", spec="intercept"))
    coef("AdjGainSlope", one(adj, covariates="gain", spec="slope"))
    claim(f(one(adj, covariates="gain", spec="intercept"), "p") > 0.05
          and f(one(adj, covariates="gain", spec="slope"), "p") > 0.05,
          "with gain as a covariate the run slope of MPE is no longer different from zero")


def h2(root: Path) -> None:
    rows = read(root, "h2.tsv")
    reg = one(rows, term="sparc", spec="registered", subset="all")
    coef("HtwoReg", reg, 2)
    define("HtwoN", str(int(float(reg["n_runs"]))))
    define("HtwoSub", str(int(float(reg["n_sub"]))))
    coef("HtwoAdj", one(rows, term="sparc", spec="plus_tempo_gain", subset="all"), 2)
    rel = one(rows, term="sparc", spec="registered", subset="reliable")
    coef("HtwoRel", rel, 2)
    define("HtwoRelN", str(int(float(rel["n_runs"]))))
    define("HtwoRelSub", str(int(float(rel["n_sub"]))))
    coef("HtwoRelAdj", one(rows, term="sparc", spec="plus_tempo_gain", subset="reliable"), 2)
    claim(all(f(r, "p") > 0.05 for r in rows if r["term"] == "sparc"),
          "H2 not supported: no SPARC coefficient differs from zero")
    w = one(rows, term="r_within_tempo_sparc")
    define("TempoSparcR", fmt_r(f(w, "estimate")))
    define("TempoSparcP", p_value(f(w, "p")))


def confounds(root: Path) -> None:
    c = read(root, "correlations.tsv")
    corr("BtwGainMpe", c, "between", "gain", "mpe")
    corr("BtwTempoMpe", c, "between", "cycle_hz", "mpe")
    corr("BtwTempoSf", c, "between", "cycle_hz", "mpe_scalefree")
    corr("BtwGainSf", c, "between", "gain", "mpe_scalefree")
    corr("BtwTempoGain", c, "between", "cycle_hz", "gain")
    corr("BtwCrpMpe", c, "between", "crp_r", "mpe")
    corr("BtwTempoCrp", c, "between", "cycle_hz", "crp_r")
    corr("WinGainMpe", c, "within", "gain", "mpe")
    corr("WinTempoMpe", c, "within", "cycle_hz", "mpe")
    corr("WinTempoSf", c, "within", "cycle_hz", "mpe_scalefree")
    corr("WinGainSf", c, "within", "gain", "mpe_scalefree")
    corr("WinTempoGain", c, "within", "cycle_hz", "gain")
    corr("WinCrpMpe", c, "within", "crp_r", "mpe")
    corr("WinGainCrp", c, "within", "gain", "crp_r")
    define("WinDf", one(c, level="within", x="mpe", y="gain")["df"])

    r2 = read(root, "between_r2.tsv")
    for model, name in (("gain", "Gain"), ("tempo", "Tempo"), ("gain_tempo", "Both"),
                        ("sf_tempo", "SfTempo"), ("sf_gain", "SfGain")):
        define(f"RsqPct{name}", fmt(100 * f(one(r2, model=model), "r2"), 0))
    claim(f(one(r2, model="tempo"), "r2") > f(one(r2, model="gain"), "r2"),
          "between people, tempo accounts for more of MPE than gain does")

    wb = read(root, "within_between.tsv")
    for y, yn in (("mpe", "Mpe"), ("mpe_scalefree", "Sf")):
        for term, tn in (("gain_w", "GainW"), ("gain_b", "GainB"),
                         ("cycle_hz_w", "TempoW"), ("cycle_hz_b", "TempoB")):
            coef(f"Wb{yn}{tn}", one(wb, outcome=y, term=term), 4)
    claim(f(one(wb, outcome="mpe", term="gain_b"), "p") > 0.05
          and f(one(wb, outcome="mpe", term="cycle_hz_b"), "p") < 0.05,
          "between people, tempo and not gain carries MPE once both are in the model")
    claim(f(one(wb, outcome="mpe_scalefree", term="gain_w"), "p") > 0.05
          and f(one(wb, outcome="mpe_scalefree", term="cycle_hz_w"), "p") < 0.05,
          "rescaling removes the run-to-run gain effect but not the tempo effect")

    q = read(root, "quartile.tsv")
    low, rest = one(q, group="lowest_quarter"), one(q, group="rest")
    define("QLowN", str(int(float(low["mpe_count"]))))
    define("QRestN", str(int(float(rest["mpe_count"]))))
    for key, name, d in (("cycle_hz", "Tempo", 3), ("gain", "Gain", 2), ("crp_r", "Crp", 2),
                         ("mpe", "Mpe", 3)):
        define(f"QLow{name}", fmt(f(low, f"{key}_mean"), d))
        define(f"QRest{name}", fmt(f(rest, f"{key}_mean"), d))
    define("QTempoRatio", fmt(f(low, "tempo_ratio_rest_over_low"), 1))
    define("QTempoD", fmt(f(low, "tempo_d"), 2))


def simulation(root: Path) -> None:
    s = read(root, "simulation.tsv")

    def cell(g: float, t: float, key: str) -> float:
        v = [float(r[key]) for r in s if abs(float(r["gain_set"]) - g) < 1e-9
             and abs(float(r["tempo"]) - t) < 1e-9]
        return statistics.mean(v)

    define("SimMpeSlowOne", fmt(cell(1.0, 0.02, "mpe"), 3))
    define("SimMpeFastOne", fmt(cell(1.0, 0.30, "mpe"), 3))
    define("SimMpeSlowBig", fmt(cell(1.2, 0.02, "mpe"), 3))
    define("SimSfSlowBig", fmt(cell(1.2, 0.02, "mpe_scalefree"), 3))
    define("SimSfSlowOne", fmt(cell(1.0, 0.02, "mpe_scalefree"), 3))
    define("SimSfFastBig", fmt(cell(1.2, 0.30, "mpe_scalefree"), 3))
    define("SimSfFastOne", fmt(cell(1.0, 0.30, "mpe_scalefree"), 3))
    claim(cell(1.0, 0.30, "mpe") > 3 * cell(1.0, 0.02, "mpe"),
          "in the simulation, a tenfold faster tempo multiplies MPE several times")


def tempo_check(root: Path) -> None:
    rows = {r["key"]: r for r in read(root, "tempo_check.tsv")}

    def v(key: str) -> float:
        return float(rows[key]["value"])

    def rc(prefix: str, key: str) -> None:
        r = rows[key]
        define(f"{prefix}R", fmt_r(f(r, "value")))
        define(f"{prefix}Low", fmt_r(f(r, "ci_low")))
        define(f"{prefix}High", fmt_r(f(r, "ci_high")))
        define(f"{prefix}P", p_value(f(r, "p")))

    define("FloorRuns", fmt(v("n_at_floor"), 0))
    define("FloorSub", fmt(v("n_sub_at_floor"), 0))
    define("RatioOkPct", fmt(v("pct_ratio_ok"), 0))
    define("RatioOkRevPct", fmt(v("pct_ratio_ok_rev"), 0))
    define("RevAgreeR", fmt_r(v("btw_tempo_tempo_rev"), 3))
    rc("RevMpe", "btw_rev_mpe")
    rc("RevSf", "btw_rev_sf")
    define("RevQRatio", fmt(v("rev_ratio_rest_over_low"), 1))
    define("QLowFigures", fmt(v("low_figures_per_run"), 1))
    define("QRestFigures", fmt(v("rest_figures_per_run"), 1))
    define("QLowTempoMax", fmt(v("low_tempo_max"), 3))
    define("QRestTempoMin", fmt(v("rest_tempo_min"), 3))
    rc("RestTempoMpe", "rest_tempo_mpe")
    rc("RestTempoSf", "rest_tempo_sf")
    rc("RestTempoCrp", "rest_tempo_crp")
    claim(v("n_rev_missing") == 0, "tempo from reversals exists for every analysed run")
    claim(v("low_is_slowest") == 1,
          "the lowest-error quarter is the slowest group, with no overlap in tempo")
    claim(f(rows["btw_rev_mpe"], "p") < 0.05 and f(rows["btw_rev_sf"], "p") < 0.05,
          "the between-person tempo results hold with tempo from reversals")
    claim(f(rows["rest_tempo_mpe"], "p") < 0.05,
          "among the other participants tempo still correlates with MPE")
    claim(f(rows["rest_tempo_sf"], "p") > 0.05 and f(rows["rest_tempo_crp"], "p") > 0.05,
          "among the other participants the links of tempo with scale-free MPE and "
          "phase locking are not established")
    for a, b in (("rest_tempo_mpe", "rest_rev_mpe"), ("rest_tempo_sf", "rest_rev_sf"),
                 ("rest_tempo_crp", "rest_rev_crp")):
        claim((f(rows[a], "p") < 0.05) == (f(rows[b], "p") < 0.05),
              "the subgroup correlations read the same with tempo from reversals")


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "..").resolve()
    sample(root)
    h1(root)
    h2(root)
    confounds(root)
    tempo_check(root)
    simulation(root)
    lines = ["% Generated by make_numbers.py from ../outputs; do not edit by hand."]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()]
    OUT.write_text("\n".join(lines) + "\n")
    print(f"numbers.tex: {len(macros)} macros")


if __name__ == "__main__":
    main()
