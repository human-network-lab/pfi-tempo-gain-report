# Behavior Research Methods — submission checklist

Guidelines read 9 XII 2026 (link.springer.com/journal/13428/submission-guidelines).
Submission: ScholarOne, <https://mc.manuscriptcentral.com/brmic>.
Decisions (AL, 9 XII 2026): submit without waiting for the PsyArXiv DOI; raw
logs stay private and the code is illustrated with synthetic raw data;
funder = Institute of Advanced Studies, NCU (via the Neurotechtor
Scientific Students Club), PRELUDIUM-24 named only as the project the pilot
was carried out within.

## Files

| File | Build | Status |
|---|---|---|
| Manuscript, APA 7 layout | `make -C manuscript brm` → `manuscript/main_brm.pdf` | built, uploaded 10 XII 2026 |
| Source (if asked) | `main_brm.tex`, `sections/`, `numbers.tex`, `references.bib`, `apa-doi.bst`, `reports/figures/*.pdf` | in the repository |
| Cover letter | `manuscript/brm_cover_letter.md` → `.pdf` (pandoc + tectonic) | uploaded 10 XII 2026 |
| Figures | embedded (allowed at submission); separate files only at acceptance | — |

## Journal requirements

- [x] Article type: original research article (BRM has no short-report type).
- [x] APA 7 layout: double spacing, 1" margins, running head, page numbers top right (`apa7` class, `man`).
- [x] Title page with names, affiliations, corresponding author's address and email.
- [x] Telephone: kept in the ScholarOne profile, not printed on the title page (AL to add if the office asks).
- [x] Abstract ≤ 250 words (shared with the preprint: `sections/abstract.tex`).
- [x] Declarations with all eight headings (`sections/declarations_brm.tex`).
- [ ] Ethics: the PDF says only that the study was approved (31/2025) and run as approved; add the Declaration of Helsinki once AL has checked the approval.
- [x] Open Practices Statement immediately before the references.
- [x] Dataset cited in the reference list with its DOI (Zenodo 10.5281/zenodo.25022958).
- [x] Data availability with conditions of access for the raw logs; code illustrated with synthetic data (`make synthetic`).
- [x] Variability, effect sizes and power: CIs throughout; planned N = 30 and the reason for 26 in Methods.
- [x] All registered measures named, including the ones not reported.
- [x] Funding step: Uniwersytet Mikołaja Kopernika w Toruniu, no grant number; NCN not entered.
- [ ] Conflict-of-interest affirmation (none) in the form.

## ScholarOne draft (10 XII 2026)

Steps 1–5 filled and saved: Original Manuscript; action editors Guido Maiello,
Christopher Madan; editor Erin Buchanan; recommended reviewers Peter Lamb
(Otago), John J. Buchanan (Texas A&M), Etienne Burdet (Imperial), e-mails
from their university pages; topic Measurement and Reliability; 3 tables,
7 figures. Left for AL: the "I affirm that" box (step 5), the proof in
step 6, Submit.

## Before pressing Submit

- [x] Push the repository (`main`) so that `make synthetic` and `main_brm.tex` are public at the URL in the manuscript.
- [ ] Optional: archive a GitHub release on Zenodo for a persistent code DOI (BRM asks for a "trusted repository"; GitHub alone may be questioned).
- [ ] Remaining author ORCIDs (only AL and AŁ are on the title page).
- [x] After the PsyArXiv DOI arrives: tell the editorial office and add it to the Zenodo record as a related work (doi:10.31234/wcfmf; Zenodo related work and e-mail `docs/brm_email_preprint_doi.md`, 11 XII 2026).

## Points a reviewer may raise (not changed now)

- The VR application itself is not shared; the task is described in Methods.
- The amendment of 14 May 2026 post-dates data collection; disclosed in Methods and in the deviations table.
