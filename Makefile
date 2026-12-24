# Übersetzen des Buchs.
#   make            Buch übersetzen
#   make clean      Hilfsdateien löschen (das PDF bleibt)
#   make clean-abb  zwischengespeicherte Bilder löschen (werden beim nächsten make neu erzeugt)
#
# Ablauf: Ein erster LaTeX-Lauf ermittelt, welche TikZ-Bilder neu oder geändert sind, und schreibt
# dafür <job>.makefile. Diese Bilder werden parallel erzeugt, danach erledigt latexmk die nötigen
# Läufe samt Stichwortverzeichnis. Ändern sich Präambel oder Simulationsdaten (daten/), werden alle
# Bilder neu erzeugt.

BUCH  := vom-unsicheren-signal-zum-sicheren-handeln
JOBS  ?= $(shell nproc)
LATEX := pdflatex -interaction=nonstopmode -halt-on-error -draftmode
DATEN := $(wildcard daten/*)

.PHONY: all clean clean-abb

all: abb-de/.stand
	@$(LATEX) $(BUCH) >/dev/null || { grep -A8 '^!' $(BUCH).log; exit 1; }
	@$(MAKE) --no-print-directory -s -j$(JOBS) -f $(BUCH).makefile
	latexmk -pdf -silent $(BUCH)

abb-de/.stand: $(BUCH).tex $(DATEN)
	rm -rf abb-de && mkdir -p abb-de && touch $@

clean:
	latexmk -c $(BUCH)
	rm -f *.figlist *.makefile *.auxlock

clean-abb:
	rm -rf abb-de
