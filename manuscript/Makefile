ANALYSIS ?= ..
# tectonic is installed on AL's Mac; latexmk works too (LATEX="latexmk -pdf").
LATEX ?= tectonic

all: main.pdf

main.pdf: main.tex preprint.sty apa-doi.bst references.bib numbers.tex $(wildcard sections/*.tex) $(wildcard ../reports/figures/*.pdf)
	$(LATEX) main.tex

brm: main_brm.pdf  ## Behavior Research Methods version (APA 7 layout, Declarations)

main_brm.pdf: main_brm.tex sections/declarations_brm.tex references.bib numbers.tex $(wildcard sections/*.tex) $(wildcard ../reports/figures/*.pdf)
	$(LATEX) main_brm.tex

psyres: main_psyres.pdf psyres_figures  ## Psychological Research version (APA 7 layout, Statements and Declarations)

main_psyres.pdf: main_psyres.tex sections/declarations_psyres.tex sections/significance_psyres.tex sections/ai_use_psyres.tex references.bib numbers.tex $(wildcard sections/*.tex) $(wildcard ../reports/figures/*.pdf)
	$(LATEX) main_psyres.tex

# Separate figure files for the submission system, named Fig1.eps ... Fig7.eps
# as the journal asks (vector EPS, fonts embedded). Regenerated, not committed.
FIGS := fig1_task fig2_practice fig3_run_slopes fig4_between fig5_within fig6_simulation fig7_h2
psyres_figures:
	mkdir -p psyres_figures
	n=1; for f in $(FIGS); do pdftops -eps ../reports/figures/$$f.pdf psyres_figures/Fig$$n.eps; n=$$((n+1)); done

numbers:  ## regenerate numbers.tex, the results quoted in the text, from the analysis outputs
	python3 make_numbers.py $(ANALYSIS)

check-numbers:  ## no hand-typed result, and no unused value, in Results, Discussion and Methods
	python3 check_numbers.py --strict

clean:
	rm -f main.pdf main_brm.pdf *.aux *.bbl *.blg *.log *.out

.PHONY: all brm psyres psyres_figures numbers check-numbers clean
