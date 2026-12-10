ANALYSIS ?= ..
# tectonic is installed on AL's Mac; latexmk works too (LATEX="latexmk -pdf").
LATEX ?= tectonic

all: main.pdf

main.pdf: main.tex preprint.sty apa-doi.bst references.bib numbers.tex $(wildcard sections/*.tex) $(wildcard ../reports/figures/*.pdf)
	$(LATEX) main.tex

brm: main_brm.pdf  ## Behavior Research Methods version (APA 7 layout, Declarations)

main_brm.pdf: main_brm.tex sections/declarations_brm.tex references.bib numbers.tex $(wildcard sections/*.tex) $(wildcard ../reports/figures/*.pdf)
	$(LATEX) main_brm.tex

numbers:  ## regenerate numbers.tex, the results quoted in the text, from the analysis outputs
	python3 make_numbers.py $(ANALYSIS)

check-numbers:  ## no hand-typed result, and no unused value, in Results, Discussion and Methods
	python3 check_numbers.py --strict

clean:
	rm -f main.pdf main_brm.pdf *.aux *.bbl *.blg *.log *.out

.PHONY: all brm numbers check-numbers clean
