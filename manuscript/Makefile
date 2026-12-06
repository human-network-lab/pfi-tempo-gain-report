ANALYSIS ?= ..
# tectonic is installed on AL's Mac; latexmk works too (LATEX="latexmk -pdf").
LATEX ?= tectonic

all: main.pdf

main.pdf: main.tex preprint.sty apa-doi.bst references.bib numbers.tex $(wildcard sections/*.tex) $(wildcard ../reports/figures/*.pdf)
	$(LATEX) main.tex

numbers:  ## regenerate numbers.tex, the results quoted in the text, from the analysis outputs
	python3 make_numbers.py $(ANALYSIS)

check-numbers:  ## no hand-typed result, and no unused value, in Results, Discussion and Methods
	python3 check_numbers.py --strict

clean:
	rm -f main.pdf *.aux *.bbl *.blg *.log *.out

.PHONY: all numbers check-numbers clean
