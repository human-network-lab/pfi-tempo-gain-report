# PFI short report: tempo and movement size in path error

Short report from the Polyrhythm–Flow–Interoception (PFI) study (OSF
[ysd2n](https://osf.io/ysd2n)): in a self-paced bimanual Lissajous task in VR,
mean path error (MPE) mixes accuracy with how large (gain) and how fast
(tempo) people trace. H1 and H2 are re-run exactly as registered, with a
deviations table and the amendment's timing disclosed.

**Report:** [`manuscript/main.pdf`](manuscript/main.pdf). Placeholders in
⟦double brackets⟧ are open points for the authors.

## Reproduce

```bash
uv sync --extra dev            # Python 3.12 environment from uv.lock
make all                       # scripts 01-08, numbers.tex, strict check, PDF
```

Raw data are not in the repository; see [`docs/data.md`](docs/data.md).

Without the raw logs, run the whole analysis on synthetic data in the same
file format (the numbers are illustrations, not the study's results):

```bash
make synthetic                 # scripts/00 -> data/synthetic/, then 01-10 -> outputs_synthetic/
```
`make test` runs the unit tests; `make -C manuscript check-numbers` checks
that no number in the text is typed by hand.

## Layout

| Path | What |
|---|---|
| `scripts/00_synthetic_data.py` | synthetic raw sessions and questionnaires in the study's file formats (`make synthetic`) |
| `scripts/01_runs_table.py` | per-run QC, MPE, gain, scale-free MPE, tempo, SPARC, phase locking from the raw logs |
| `scripts/02_questionnaires.py` | momentary flow per run; age (and sex) |
| `scripts/03_session_dates.py` | session dates against registration and amendment |
| `scripts/04_h1_registered.py` | H1 model as registered, on MPE and its components |
| `scripts/05_h2_registered.py` | H2 model as registered, plus variants |
| `scripts/06_confounds.py` | between/within decomposition (exploratory) |
| `scripts/07_simulation.py` | synthetic tracers: how gain and tempo enter MPE |
| `scripts/08_figures.py` | figures 1–7 |
| `manuscript/` | REVTeX preprint (`main.tex`) and the Behavior Research Methods version in APA 7 layout (`main_brm.tex`, `make -C manuscript brm`); `make_numbers.py` writes every quoted number |
| `preregistration/` | OSF ysd2n, original and amended, verbatim |
| `docs/decisions/` | analytic decisions |

Layout and the numbers pipeline follow the lab's vr-flow-validation
manuscript. `sparc.py` and `coordination.py` are copied unchanged from the
study repository (human-network-lab/polyrhythm-flow-interoception, 63c87a2).

Funding: carried out within the NCN PRELUDIUM-24 project UMO-2025/57/N/HS6/02345;
participant payments from the Institute of Advanced Studies, NCU, through the
Neurotechnology Scientific Students Club.
Licence: MIT (code). Raw data are not public (consent covers anonymous use only).
