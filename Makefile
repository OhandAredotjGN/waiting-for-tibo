PYTHON ?= python3
.PHONY: all check analysis proofs figures documents images
all: check images

check: analysis proofs
	$(PYTHON) -m unittest discover -s analysis

analysis:
	$(PYTHON) analysis/policy.py
	$(PYTHON) analysis/backtest.py

proofs:
	mkdir -p build
	lean proofs/Stopping.lean > build/stopping.txt
	cat build/stopping.txt
	! grep -q sorryAx build/stopping.txt
	lean proofs/Tibo.lean > build/axioms.txt
	cat build/axioms.txt
	! grep -q sorryAx build/axioms.txt

figures:
	$(PYTHON) analysis/figures.py

documents: figures
	cp paper/Tibo.tex slides/Slides.tex build/
	cd build && tectonic Tibo.tex && tectonic Slides.tex

images: documents
	pdftoppm -scale-to 2400 -png build/Slides.pdf build/Slide
