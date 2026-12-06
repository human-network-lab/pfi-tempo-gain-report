---
source: https://osf.io/ysd2n
doi: 10.17605/OSF.IO/YSD2N
schema: OSF Preregistration
version: "v2 amended (current)"
date: 2026-05-14
retrieved: 2026-09-24 (OSF API v2, verbatim responses)
---

# Motor Learning and Flow in VR — OSF registration (v2 amended (current))

> Approved amendment, current public version. Justification (verbatim): "Pre-analysis methodological review identified three validity problems with AE-CRP as primary outcome for polyrhythmic tasks. Amendment filed before subject 2 and before any data analysis". Updated keys: 344-2, 344-14, 344-62, 344-66, 344-71, 344-79.

## Overview

**Research questions or hypotheses** `344-2`

H1 – Motor Learning

Coordination accuracy, measured as Mean Path Error (MPE), will decrease from Run 1 to Run 3 within each polyrhythmic block.

H2 – Flow and Movement Smoothness

Momentary flow ratings will be positively associated with movement smoothness, measured as Lissajous-SPARC.

Exploratory

Individual differences in interoceptive awareness (MAIA-2) and dispositional flow (DFS-2) will be examined as predictors of coordination performance and flow experience. Path Error SD (PE-SD) is expected to decrease across runs as coordination stabilises.

**Foreknowledge of data or evidence** `344-4`

Data does not yet exist. No part of the data that will be used for this analysis plan exists, and no part will be generated until after this plan is registered.

**Explanation of foreknowledge and managing unintended influences** `344-14`

31 participants data has been collected prior to this amendment. These data have not been inspected or analyzed.

## Research Design

**Study type** `344-17`

Non-randomized study: Does not include random assignment of subjects to treatments or conditions. This usually includes correlational studies, observational studies, surveys, natural experiments, real-world evidence studies, regression discontinuity designs, and descriptive studies.

**Intention for causal interpretation** `344-27`

No causal relationship inferred: This study is not intended to inform a causal relationship.

**Blinding of experimental treatments** `344-32`

No blinding is involved.

**Additional blinding during research or analysis** `344-38`

*(empty)*

**Study design** `344-40`

Study Type
Within-subject experimental study with repeated measures.

Design Overview
Participants perform bimanual polyrhythmic coordination tasks in a VR environment that provides multimodal feedback:
visual guidance (unfolded Lissajous trajectory), auditory cues, haptic feedback at specific trajectory points.
The task is organized into three polyrhythmic difficulty blocks:
2:3, 3:4, 4:5
Each block consists of three runs lasting 90 seconds.

Fixed Difficulty Progression
The blocks are presented in a fixed progression of increasing difficulty (2:3 → 3:4 → 4:5).
This structure follows a motor scaffolding approach grounded in coordination dynamics (e.g., Haken–Kelso–Bunz model). Highly complex ratios such as 4:5 are often unstable for individuals without prior training in rhythmic coordination. Randomizing task difficulty could therefore produce floor effects and unstable coordination patterns that would obscure learning dynamics.
The progressive increase in task complexity is intended to ensure minimal task feasibility and allow observation of cumulative motor learning under increasing coordination demands.

**344-42** `344-42`

*(empty)*

**Randomization** `344-44`

*(empty)*

## Sampling

**Data collection procedures** `344-47`

Participants will be recruited from the academic community.
Inclusion Criteria
Participants must meet the following criteria:
healthy adults (18 years or older)
no formal musical training
no history of neurological or motor disorders
no intensive athletic training defined as more than 6 hours per week of structured sports training during the past six months.
Recreational physical activity below this threshold will not constitute an exclusion criterion.
Participants will provide informed consent prior to participation. 
Before entering the VR environment, participants complete two questionnaires:
MAIA-2 (Multidimensional Assessment of Interoceptive Awareness)
DFS-2 (Dispositional Flow Scale).

Participants then perform the VR coordination task. 
A short familiarization phase with the VR system precedes the experimental runs. During this phase, participants will be given two critical motor instructions based on standard coordination dynamics paradigms. First, they will be instructed to keep their elbows close to their body to constrain unnecessary biomechanical degrees of freedom and reduce kinematic noise. Second, they will be explicitly instructed to prioritize movement speed and continuity over strict spatial accuracy to prevent intermittent, jerky sub-movements and ensure smooth trajectories required for valid Continuous Relative Phase (CRP) and SPARC calculations.
During each run:
the VR system records the spatial position of both hand controllers at approximately 72 Hz
raw positional data are stored for later kinematic analysis.
After each run, participants complete a brief Momentary Flow questionnaire (3 items) presented inside the VR environment.
After completing all runs within a given polyrhythmic block, participants complete a Flow Short Scale (FSS‑2) questionnaire assessing their overall experience during that block.

**Data collection procedures - File upload** `344-49`

Edinburgh Handedness Inventory polish version.docx; PFSS-2_kwestionariusz.pdf; Momentary Flow Questionnaire (1).pdf; Flow Short Scale (FSS‑2) - polska wersja.docx; BriefMAIA-2_PL-kwestionariusz.pdf

**Sample size** `344-51`

The planned sample size is N = 30 participants.
This sample size is justified by two considerations.
First, previous studies investigating bimanual coordination and relative phase dynamics using integrated Lissajous feedback have demonstrated reliable changes in coordination performance with sample sizes around N ≈ 20 participants (e.g., Kovacs, Buchanan, & Shea, 2009).
Second, the present study employs a repeated-measures design, in which each participant contributes multiple observations across trials and difficulty levels. Each participant performs nine runs in total (three runs in each of three polyrhythmic blocks). This structure allows mixed-effects models to estimate learning trajectories across runs while accounting for between-participant variability.
A sample of 30 participants therefore represents a practical balance between feasibility and statistical efficiency for detecting within-participant learning effects while also providing stable estimates of variability across participants.
Individual-difference analyses involving MAIA-2 and DFS-2 are considered exploratory.

**Sample size rationale** `344-53`

*(empty)*

**Starting and stopping rules** `344-55`

Starting Rule
Data collection will begin only after the VR system and data-logging pipeline have been successfully tested in internal technical trials.
Data from these tests will not be included in the final dataset.

Stopping Rule
Data collection will stop once 30 complete participant datasets have been obtained.
If a dataset becomes unusable due to technical failure or if a participant withdraws before completing the experiment, additional participants will be recruited until the target sample size is reached.

## Variables

**Manipulated variables** `344-58`

None. The investigation utilizes a within-subject scaffolding design where the task difficulty (polyrhythmic ratios: 2:3, 3:4, 4:5) strictly progresses in a fixed, non-randomized order to facilitate cumulative motor learning.

**344-60** `344-60`

*(empty)*

**Measured variables** `344-62`

Raw Positional Data: The spatial position of both hand controllers recorded at approximately 72 Hz during each run in the VR environment. These raw positional data are stored for later kinematic analysis.

Primary Kinematic Measures: Derived from the red dot trajectory — the 2D position combining both hand controllers in the VR display. (1) Mean Path Error (MPE): mean Euclidean distance of the red dot from the target Lissajous curve, per run. (2) Lissajous-SPARC: Spectral Arc Length of the red dot speed profile, computed per polyrhythmic cycle and averaged within each run. (3) Path Error SD (PE-SD): standard deviation of frame-by-frame path error within each run.

Secondary Kinematic Measure: AE-CRP (Absolute Error of Continuous Relative Phase), computed via amplitude-centered Hilbert transform (Lamb & Stöckl, 2014).

Momentary Flow: A short self-report scale (1–3 items) administered directly inside the VR environment after each run.

State Flow: A short flow questionnaire administered after each polyrhythmic difficulty block.

Interoceptive Awareness: Responses from the MAIA-2 (Multidimensional Assessment of Interoceptive Awareness) questionnaire, completed before entering the VR environment.

Dispositional Flow: Responses from the DFS-2 (Dispositional Flow Scale) questionnaire, completed before entering the VR environment.

**Measured variables - File upload** `344-64`

*(empty)*

**Indices** `344-66`

The raw measured variables will be processed into the following derived indices for statistical modeling:

Mean Path Error (MPE): Primary kinematic index of coordination accuracy. At each frame, the Euclidean distance from the red dot position to the nearest point on the analytically defined target Lissajous curve is computed; MPE is the mean of these distances within a run. Target curves are defined parametrically for each ratio: 2:3 as (sin(2t), sin(3t)), 3:4 as (sin(3t), sin(4t)), and 4:5 as (sin(4t), sin(5t)).

Path Error SD (PE-SD): Standard deviation of the frame-by-frame path error within a run. Indexes attractor stability and coordination consistency.

Lissajous-SPARC: Primary smoothness index. Spectral Arc Length applied to the speed profile of the red dot, computed per polyrhythmic cycle and averaged across cycles within each run.

AE-CRP: Secondary kinematic index of coordination accuracy, computed via amplitude-centered Hilbert transform (Lamb & Stöckl, 2014). Retained as a theory-linking measure for continuity with the coordination dynamics literature.

Questionnaire Indices: For all multi-item scales (State Flow, MAIA-2, and DFS-2), standard scoring procedures will be followed to compute the final indices. If only a small number of items are missing within a given scale, person-mean imputation may be used to calculate the aggregate score.

**Indices - File upload** `344-68`

*(empty)*

## Analysis Plan

**Statistical models** `344-71`

Because observations are nested within participants, the hypotheses will be tested using linear mixed-effects models (LMM).

Model 1 – Motor Learning: This model tests whether coordination accuracy improves across repeated runs. The dependent variable is MPE. Fixed effects include Run (1–3), Task difficulty (2:3, 3:4, 4:5), and their interaction. The model will include a random intercept and a random slope for Run per participant. A secondary model with identical structure uses AE-CRP as the dependent variable; trials excluded by the instantaneous frequency QC criterion are omitted from this secondary model. Both models are fitted using restricted maximum likelihood (REML) with Satterthwaite degrees of freedom approximation.

Model 2 – Flow and Movement Smoothness: The dependent variable is Momentary Flow, with Lissajous-SPARC as the main predictor. MPE and Task difficulty are included as covariates. The model will include random intercepts for participants to account for repeated observations.

Exploratory Analyses: Additional exploratory models will examine the associations between MAIA-2 scores, DFS-2 scores, coordination performance, and flow ratings. PE-SD will be examined as an index of attractor stability across runs. These analyses will be interpreted cautiously.

**Statistical models - File upload** `344-73`

*(empty)*

**Transformations** `344-75`

No specific data transformations are planned a priori. However, standard data processing steps (such as grand-mean centering of continuous predictors) may be applied if necessary to facilitate the interpretation and convergence of the linear mixed-effects models. If the data severely violate the assumptions of the models (e.g., non-normality of residuals), standard transformations (e.g., log transformation) may be used to meet these assumptions.

**Inference criteria** `344-77`

We will use the standard alpha level of p < .05 to determine statistical significance for the fixed effects in our models. If significant categorical main effects or interactions are found, appropriate post-hoc comparisons will be conducted, and standard corrections for multiple comparisons will be applied as necessary.

**Data inclusion and exclusion** `344-79`

Quantitative exclusion criteria: (1) a trial is excluded if controller tracking is lost for more than 10 consecutive frames (≈139 ms at 72 Hz); (2) a cycle is excluded from Lissajous-SPARC if red dot speed falls below 0.01 m/s for more than 20 consecutive frames outside a ±10-frame cycle boundary window; (3) a trial is excluded from AE-CRP computation if the instantaneous frequency of either hand drops below 0.1 Hz or reverses sign for more than 20 consecutive frames.

**Missing data** `344-81`

Linear mixed-effects models allow analysis of datasets with missing repeated observations.

Missing runs will not automatically lead to participant exclusion.

For questionnaire scales, standard scoring procedures will be followed.

If only a small number of items are missing within a scale, person-mean imputation may be used

**Other planned analysis** `344-83`

*(empty)*

## Other

**Context and additional information** `344-86`

*(empty)*
