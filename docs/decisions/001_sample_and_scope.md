# 001 — Sample, scope and what the report claims (2026-12-06)

**Scope (AL, 6 XII 2026).** Short report on how tempo and movement size
(gain) enter mean path error (MPE) in the PFI study, PFI data only. Outline:
problem → methods → gain → tempo → H1/H2 as registered, with deviations and
the amendment's timing → recommendations. Smoothness gets H2 and one
sentence. The student pilot is not part of it. PFI is its own study: never
describe it as a replication of the VR flow validation study. Preprint first
(PsyArXiv, linked to OSF ysd2n), then a methods journal.

**Numbers.** Everything is recomputed from the raw JSON logs (scripts 01–07).
Nothing is taken from `metrics_all.csv` or earlier derived tables. MPE
reproduces the study repo's values (r > .9999).

**Primary sample = the QC log of 21 May 2026, as written** (227 runs, 26
participants): its decisions predate analysis. Applying its rules
mechanically to the raw data gives 221 runs / 25 participants, because the
SUB025 decisions were made on approximate visual values; the registered
criterion alone gives 239 / 27. Both are reported as sensitivity analyses.

**Models.** Registered H1 model (random slope of Run) sits at the boundary
and does not converge cleanly; every model is also fitted with a random
intercept, and conclusions rest on what both agree on. Outcomes are scaled
by their SD for fitting (permitted by the registration's "standard data
processing steps"). Wald z, not Satterthwaite (statsmodels).

**Dropped claims** (from earlier drafts; not supported by the raw-data
re-analysis): "two independent confounds"; "amplitude correction worsens
tempo dependence"; "34% of SPARC variance is tempo"; any improvement in a
ratio-error measure.

**Amendment timing.** All sessions (18 III – 29 IV 2026) ran after the
registration (16 III) and before the amendment (14 V) that switched H1 from
AE-CRP to MPE. The amendment's justification says otherwise; the report does
not repeat it and treats H1 as registered after data collection. No data were
viewed before 14 V (AL, 6 XII 2026).

**Settled with AL (6 XII 2026).** Sex is not reported: the two records
disagree for 8 people and AL does not know the source of truth (sex must not be
inferred from names). Momentary flow was recorded on paper by the experimenter
(deviation from "inside VR"). Ethics and headset as in the VR flow validation
study: Research Ethics Committee, Faculty of Philosophy and Social Sciences
NCU, decision 31/2025; Meta Quest 3. Authors: AL, Magdalena Żelazna, Albert
Łukasik, Karolina Finc (order as in the VFS manuscript; roles to confirm).
SPARC cut-off is 20 Hz as implemented in the study code.

**Final review (9 XII 2026), post hoc checks.** (1) The spectral tempo
estimate has a floor at 0.05 Hz and bins of 1/90 Hz; the slowest participants
trace about three figures per run. Script 10 recomputes tempo from reversals
(no floor): the two agree (r = .996 between participants) and the
between-person results are unchanged. (2) The lowest-error quarter is a
separate slow group with no overlap in tempo; among the other 19, tempo still
goes with MPE (r = .62) but not clearly with scale-free MPE (.42) or phase
locking (−.14). The report states both. (3) Methods and the deviations table
now name the planned N = 30, the 31 codes / 28 complete logs (SUB009 aborted,
SUB029 partial snapshot only, SUB017 no log), and the registered measures not
analysed here. Both checks were added after the main results were known.
