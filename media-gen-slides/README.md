# Generative Media — "How Big a Computer Does This Need?"

One lecture on what generative AI costs in hardware: four tiers, from a $50
single-board computer to an 8-GPU rack, and the arithmetic that decides which
one you need.

The deck's thesis is one sentence:

> A model is a pile of numbers. Its weights are a lower bound on the memory you
> need; what you actually need is the weights **plus the working set** — and
> every tier boundary is a decision about which of the two to shrink.

It opens with the rule (`bytes ≈ parameters × bytes per weight`), shows why the
weights are a floor rather than the total, and then walks four rungs. Each rung
gets the same treatment, labelled on the slide: **the hardware**, **the model**
that defines it, **the number**, and the **trick** that makes it fit — or the
**wall** it hits.

## The four tiers

| tier | memory | the model | what it proves |
|---|---|---|---|
| potato | under 1 GB | Piper TTS | speech is a solved problem on a CPU |
| consumer card | 8–16 GB | SDXL | image and music are interactive on one card |
| workstation | 24–48 GB | Wan 2.1 14B | video becomes possible, tightly constrained |
| server | 100 GB+ | MiniMax H3 | the bottleneck moves to power and cooling |

The last part is the turn the source notes ask for: at server scale the model
is no longer the hard part. A DGX H100 draws 10.2 kW, eight of them 82 kW, and
a rack is about 68 houses' worth of power. The deck does the `P = V × I`
arithmetic — a 15 A socket is 1.8 kW but only 1.44 kW continuous; a C19 cord at
230 V is 3.68 kW, so a 10.2 kW node needs three of them — and ends on inrush
rather than nominal voltage.

## Layout

- `index.qmd` — the deck (Quarto revealjs, 33 content slides plus 6 part
  headers).
- `custom.scss` — the teal theme, plus `.bignum`, `.formula`, `.claim`, `.beat`.
- `assets/fonts/` — the bundled fonts, so the deck needs no network.
- `figs/scaling.py` — **every number the deck quotes**, in one table: the
  precisions, the models with their footprints and the card each needs, the two
  tricks, and the power figures. The derived values (weights at BF16, the gaps,
  the percentages, the kW sums) are computed here, not typed.
- `figs/makefigs.py` — generates all 11 SVGs from that table: the precision
  ladder, the weights-versus-requirement bars, the FLUX card pair, the tier
  ladder (one variant per rung, for the part headers), the video wall, the power
  ladder, and the one-axis chart of every model in the lecture.
- `figs/check.py` — `make check-figs`: recomputes and asserts every number that
  is arithmetic on top of the quoted footprints, and checks that every model's
  card falls in the tier it is filed under. It cannot re-derive a published
  model card, but it can catch a slide that disagrees with the table.
- `REGISTER.patch` — the two edits that add the deck to the site (`index.qmd`
  + `_quarto.yml`); already applied here, and kept for the record.

## Rebuilding

```
make figs        # regenerate every SVG (a second or two)
make check-figs  # assert the slide numbers still match the table
make render
```

Figures write their text as paths, so the deck works fully offline like the
others.

## Where the numbers come from

`../gen-lab/model-scaling.md` is the source of truth for footprints, parameter
counts and the power figures; `../gen-lab/8gb-models.md` fills the gaps it
leaves (the SDXL checkpoint size, the attention-slicing saving, MusicGen
small/medium, the Wan 1.3B requirement, and the 33B parameter count for
MiniMax H3).

Three numbers in the source notes were corrected here, and the corrections are
the ones the deck argues for:

- **"4–8 nodes surpass 60 kW"** — four nodes is 41 kW. The deck says eight
  nodes is 82 kW.
- **PhobosStream's "93.9% reduction"** — 1 − 1.25/19.5 is 93.6%. The deck
  derives the percentage from the stated peak rather than printing both.
- **MiniMax H3's "108 GB of model weights"** — 33B parameters is 66 GB at BF16,
  so 108 GB is the whole deployment, not the weights. The 42 GB difference is
  used as the "weights are a floor" example, which is a better lesson than the
  original claim.

## Not in the deck

The 209 V versus 220 V question that prompted the power digression belongs to a
specific garage full of a Gaudi 2 box, two Tripp Lite 5800K PDUs and a UPS. The
deck keeps the general lesson — a PDU is specified over a 200–240 V band, and
the real question at the rack is the branch circuit and the inrush — and leaves
the particular installation out of it.
