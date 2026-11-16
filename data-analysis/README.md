# Data Analysis — "A Month of New York Complaining"

One lecture plus a same-afternoon lab. Data: NYC 311 complaints, November
2025 (`/home/nat/Documents/nyc-complaints/nyc-311-2025-november.csv`,
304,905 rows × 44 columns).

## Layout

- `index.qmd` — the deck (Quarto revealjs). Python and R examples are shown
  side by side on purpose: the course's LLM-first framing is that dialects
  are translations, not new subjects.
- `figs/stats.py` — every headline number, computed once from the CSV.
- `figs/makefigs.py` — generates all six SVGs from those numbers.
- `figs/check.py` — `make check-figs`: recomputes and asserts the
  load-bearing numbers (row count, top problem, peak hours, open-case
  fraction, the 655 E. 230 St outlier). If the data file changes, the check
  fails and the deck must be re-verified before showing.
- `data/311-sample.csv` — nine real rows from the 311 file (seven columns),
  used to teach the six verbs; the lint is left in on purpose (a blank
  Closed Date, a blank address, an Unspecified borough) so the traps arrive
  as old friends at city scale. Regenerate with `python3 figs/make_sample.py`.
- `LAB.md` — the same-afternoon lab handout: six concrete tasks on the
  November file, including pulling borough populations from the Census API
  to normalize cross-borough comparisons per 1,000 residents. The handout
  has a TODO for the download URL of the gzipped CSV.
- `REGISTER.patch` — the two edits to register this deck in the site
  (`index.qmd` + `_quarto.yml`); apply from the repo root with
  `git apply data-analysis/REGISTER.patch`.

## Rebuilding

```
make figs        # regenerate SVGs (needs the CSV; override DATA=...)
make check-figs  # assert the slide numbers still match the data
make render
```

Figures write text as paths and rasterize the big scatter into the SVG, so
the deck works fully offline like the others.
