# One command regenerates every table, figure and number of the report from
# the raw logs: `make all`. Raw data: $PFI_DATA (default
# ~/Data/polyrhythm-flow-interoception), not in this repository.
PYTHON ?= .venv/bin/python
S := scripts

all: analysis figures report

analysis:  ## 01-07, 09-10: runs table, questionnaires, dates, H1, H2, decomposition, simulation, derived data (~10 min)
	$(PYTHON) $(S)/01_runs_table.py
	$(PYTHON) $(S)/02_questionnaires.py
	$(PYTHON) $(S)/03_session_dates.py
	$(PYTHON) $(S)/04_h1_registered.py
	$(PYTHON) $(S)/05_h2_registered.py
	$(PYTHON) $(S)/06_confounds.py
	$(PYTHON) $(S)/07_simulation.py
	$(PYTHON) $(S)/09_derived_data.py
	$(PYTHON) $(S)/10_tempo_check.py

figures:  ## 08: reports/figures/fig1-7
	$(PYTHON) $(S)/08_figures.py

report:  ## numbers.tex, strict numbers check, manuscript/main.pdf
	$(MAKE) -C manuscript numbers check-numbers
	$(MAKE) -C manuscript main.pdf

# Synthetic raw data (scripts/00) through the whole analysis and the figures,
# for readers without the raw logs. Writes data/synthetic/ and
# outputs_synthetic/ only; outputs/, reports/figures/ and data/derived/ of the
# report are not touched. Numbers are illustrations, not the study's results.
SYN_ENV := PFI_DATA=data/synthetic PFI_OUT=outputs_synthetic PFI_FIG=outputs_synthetic/figures PFI_DERIVED=outputs_synthetic/derived

synthetic:  ## 00 + analysis + figures on synthetic data (~5 min)
	$(PYTHON) $(S)/00_synthetic_data.py data/synthetic
	mkdir -p outputs_synthetic
	$(MAKE) analysis figures PYTHON="$(SYN_ENV) $(abspath $(PYTHON))"

test:
	$(PYTHON) -m pytest -q tests

.PHONY: all analysis figures report synthetic test
