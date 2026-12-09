# PFI derived per-run data

Derived data from the preregistered PFI study (OSF registration
[ysd2n](https://osf.io/ysd2n)): 26 analysed adults standing in virtual reality
traced Lissajous figures at 2:3, 3:4 and 4:5, three self-paced 90-s runs per
ratio. Every value here is computed from the raw VR logs by the code in
<https://github.com/human-network-lab/pfi-tempo-gain-report>
(`make analysis`, then `scripts/09_derived_data.py`).

Participant codes only. Raw tracking logs are not public: participants
consented to anonymous use only, and movement can identify a person. They are
available from the corresponding author on reasonable request.

## Licence and how to cite

Released under **CC0 1.0** (public domain dedication, see `LICENSE`). You may
use these data without asking. **If you use them, please cite** the report and
this dataset:

- Lewartowski, A., Żelazna, M., Łukasik, A., Petiurenko, A., & Finc, K.
  (2026). *How tempo and movement size enter path error: a short report on a
  preregistered bimanual polyrhythm study in virtual reality.* (The current
  reference is linked from the Zenodo record of this dataset.)
- Lewartowski, A., Żelazna, M., Łukasik, A., Petiurenko, A., & Finc, K.
  (2026). *PFI derived per-run data* [Data set]. Zenodo.
  <https://doi.org/10.5281/zenodo.25022958>

## Files

### `runs.tsv`: one row per run (28 participants × 9 runs = 252)

| column | meaning |
|---|---|
| `sub_id` | participant code |
| `test_number` | run in session order, 1–9 |
| `ratio`, `block` | target ratio n:m (`2:3`…) and the same as a number (23, 34, 45) |
| `run` | run within the ratio, 1–3 |
| `fps`, `duration_s`, `n_frames` | logging rate (Hz), run length (s), frames |
| `max_freeze`, `freeze_pct`, `max_jump` | longest frozen stretch (frames), % frozen frames, largest single-frame jump (display units) |
| `qc_dropout`, `qc_freeze`, `qc_spike`, `qc_length`, `qc_pass` | quality-control flags (rules in the report, Methods) |
| `mpe` | mean path error: mean distance from the ball to the displayed figure (display units; the figure spans about −1 to 1) |
| `pe_sd` | SD of that distance over the run |
| `gain` | RMS size of the trace ÷ RMS size of the figure (>1 = traced larger) |
| `mpe_scalefree` | MPE after rescaling the trace to gain 1 |
| `f_x`, `f_y` | dominant frequency of the left-hand (x, slower) and right-hand (y, faster) coordinate (Hz) |
| `cycle_hz` | tempo: figure cycles per second |
| `ratio_produced` | `f_y / f_x` |
| `sparc`, `sparc_n_cycles`, `sparc_reliable` | smoothness (SPARC of ball speed, per cycle, closer to 0 = smoother), cycles used, ≥ 8 cycles |
| `crp_r` | n:m phase locking, mean resultant length of the continuous relative phase (1 = constant) |
| `target_rms` | RMS radius of the displayed figure |
| `analysed`, `sub_pass` | run / participant in the primary sample (QC log of 21 May 2026) |
| `analysed_mechanical`, `analysed_registered` | membership in the two sensitivity samples |
| `mfq` | momentary flow after the run, mean of 3 items, 1–7 |

### `participants.tsv`: one row per participant code (31)

| column | meaning |
|---|---|
| `sub_id` | participant code |
| `age_band` | 18–20, 21–22 or 23–28 years |
| `after_registration`, `before_amendment` | session after the registration (16 Mar 2026) / before its amendment (14 May 2026) |

Exact age, sex and session dates are not included: sex was not recorded
consistently, and the exact values add re-identification risk without serving
any analysis.

## Funding

Carried out within the National Science Centre, Poland, PRELUDIUM-24 project
(UMO-2025/57/N/HS6/02345). Participant payments were funded by the Institute of
Advanced Studies, Nicolaus Copernicus University in Toruń, through the
Neurotechnology Scientific Students Club.
