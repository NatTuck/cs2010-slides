preview:
	quarto preview index.qmd

render:
	quarto render index.qmd

# Figures and checks need the November extract. Override with
# `make figs DATA=/path/to/nyc-311-2025-november.csv`
DATA ?= /home/nat/Documents/nyc-complaints/nyc-311-2025-november.csv

figs:
	DATA_CSV=$(DATA) python3 figs/makefigs.py

check-figs:
	DATA_CSV=$(DATA) python3 figs/check.py

.PHONY: preview render figs check-figs
