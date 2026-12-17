# Psychological Research — submission checklist

Behavior Research Methods desk-rejected the manuscript on 16 XII 2026
(BR-Org-26-1716, Buchanan): out of scope, because the journal takes papers on
methods and instrumentation. It was not a judgement on quality. On 17 XII 2026
AL chose *Psychological Research* (Springer, hybrid; on UMK stipend annex 2,
CiteScore percentile 91, 7 000 zł; covered by the UMK–Springer open-access deal).

Guidelines read 17 XII 2026: link.springer.com/journal/426/submission-guidelines.
Submission: Springer Nature submission system, <https://submission.nature.com/new-submission/426/3>.
Branch: `submission/psych-research`.

## Files

| File | Build | Status |
|---|---|---|
| Manuscript, APA 7 layout | `make -C manuscript psyres` → `manuscript/main_psyres.pdf` | built 17 XII 2026 |
| Editable source (required at every submission) | `main_psyres.tex`, `sections/`, `numbers.tex`, `references.bib`, `apa-doi.bst`, `reports/figures/*.pdf` — zip them | to do at upload |
| Figures as separate files | same target → `manuscript/psyres_figures/Fig1.eps` … `Fig7.eps` (vector, from `reports/figures`; not committed) | built 17 XII 2026 |
| Cover letter | `manuscript/psyres_cover_letter.md` → `.pdf` (pandoc + tectonic) | draft for AL |
| Conflict of Interest Disclosure Form | download from the journal page, one per author or as the form asks | AL |

## Journal requirements

- [x] Article type: Research Article (no word limit stated; no short-report type).
- [x] Abstract 150–250 words, no undefined abbreviations (shared with the preprint).
- [x] Title page: names, affiliations, corresponding author's e-mail, ORCIDs where known.
- [x] Funding and acknowledgements on the title page, funders written in full (author note). Funder = IAS NCU via the Neurotechtor club; PRELUDIUM-24 only as the project the pilot was carried out within.
- [x] Public Significance Statement, 2–3 sentences, 60–80 words, own page (`sections/significance_psyres.tex`, 71 words). **AL to approve the wording.**
- [x] Use of the AI assistant stated in the Method section (`sections/ai_use_psyres.tex`).
- [x] "Statements and Declarations": competing interests (with the journal's sentence on control of primary data), data and code availability, author contributions.
- [x] Ethics section before the references with the approval number (31/2025) and the Declaration of Helsinki (clause confirmed by AL 17 XII 2026).
- [x] Informed consent statement in the same section.
- [x] Sample size justified in Methods (planned N = 30, analysed 26); the journal asks how N was decided, not for post hoc power.
- [x] References: name–year citations, APA 7 list with DOIs as links.
- [x] Headings: at most three levels.
- [ ] Author contributions and competing interests also entered in the submission form (only the form version is published).
- [ ] Remaining author ORCIDs (only AL and AŁ are on the title page).
- [ ] Preprint policy: the PsyArXiv preprint is named in the author note and the cover letter; the policy section of the guidelines was not read in full on 17 XII 2026. Springer generally allows preprints; confirm on the guidelines page before submitting.
- [ ] Suggested reviewers (optional): institutional e-mails needed. The BRM list (Peter Lamb, Otago; John J. Buchanan, Texas A&M; Etienne Burdet, Imperial) can be reused.

## Points a reviewer may raise (unchanged from BRM)

- The VR application itself is not shared; the task is described in Methods.
- The amendment of 14 May 2026 post-dates data collection; disclosed in Methods and in the deviations table.

## Submitted 17 XII 2026

Submitted by AL in the Springer Nature system (Snapp), submission ID
`b6ba2c31-3db9-46ea-9368-c9bd473907a4`, v1.0, status "technical check".
The journal e-mails the Springer account address (adam.lewartowski@gmail.com),
not the UMK address on the title page. In Review (Research Square): No.
Manuscript uploaded as `manuscript/psyres_upload/source_latex.zip` (commit
c6de8f9; Table 2 fix included).

Open: the PsyArXiv preprint and the BRM PDF were built before the Table 2 fix
and lose its last two rows; replace the preprint PDF with a fixed build.
