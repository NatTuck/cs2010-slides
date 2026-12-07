# Generative Media — "How Big a Computer Does This Need?"

One lecture with two threads. First, what a generative pipeline is made of:
which boxes have to be loaded to turn a prompt into pixels, frames or samples,
and which of those boxes are the ones that decide the size of the machine.
Then what that costs in hardware: four tiers, from a $50 single-board computer
to an 8-GPU rack, and the arithmetic that decides which one you need.

The deck's thesis is one sentence:

> A model is a pile of numbers. Its weights are a lower bound on the memory you
> need; what you actually need is the weights **plus the working set** — and
> every tier boundary is a decision about which of the two to shrink.

It opens with the rule (`bytes ≈ parameters × bytes per weight`), shows why the
weights are a floor rather than the total, and then opens one model per tier
into its parts — a phonemiser and one VITS graph, two CLIP encoders and a UNet,
an umT5 and a 3D VAE — before walking four rungs. Each rung gets the same
treatment, labelled on the slide: **the hardware**, **the model** that defines
it, **the number**, and the **trick** that makes it fit — or the **wall** it
hits.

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

## Inside the pipeline

Part I is the new half of the lecture. Its claim is that **a model name names
one box**, and the box is rarely the biggest one:

| pipeline | encoder | backbone | decoder | total at BF16 |
|---|---|---|---|---|
| Piper TTS | espeak-ng, rules | VITS, 0.06 GB | in the same file | 0.06 GB |
| SDXL | 2 CLIPs, 1.6 GB | UNet, 5.1 GB | VAE, 0.17 GB | 6.94 GB |
| FLUX.1 dev | CLIP + T5, 9.8 GB | DiT, 23.8 GB | VAE, 0.17 GB | 33.7 GB |
| Wan 2.1 1.3B | umT5, 11.4 GB | DiT, 2.8 GB | 3D VAE, 0.25 GB | 14.5 GB |
| Wan 2.1 14B | umT5, 11.4 GB | DiT, 28.6 GB | 3D VAE, 0.25 GB | 40.2 GB |
| MiniMax H3 | Qwen3-VL, 66.7 GB | 2 × 66.3 GB | 2 VAEs, 11.0 GB | 144 GB |

That table also settles a question the deck's published numbers raise: only
SDXL's quoted 8 GB is the whole graph at BF16. FLUX's 24 GB is the transformer
alone (the FP8 transformer is the quoted 12 GB), Wan 1.3B's 8.19 GB is the
graph with the transformer and encoder at FP8 (7.35), Wan 14B's 20 GiB is the
same trick (20.2), and H3's 108 GB is the graph with the 66.7 GB encoder at FP8
(110.7). So a published memory requirement is a claim about precision as well
as size — which is exactly the dial Part III turns.

## Layout

- `index.qmd` — the deck (Quarto revealjs, 41 content slides plus 7 part
  headers).
- `custom.scss` — the teal theme, plus `.bignum`, `.formula`, `.claim`, `.beat`.
- `assets/fonts/` — the bundled fonts, so the deck needs no network.
- `figs/scaling.py` — **every number the deck quotes**, in one table: the
  precisions, the models with their footprints and the card each needs, the two
  tricks, the power figures, and the `PIPELINES` table (each component of each
  pipeline, its role, its size at BF16, and the published requirement it is
  quoted against). The derived values (weights at BF16, the gaps, the
  percentages, the kW sums, the FP8 totals) are computed here, not typed.
- `figs/makefigs.py` — generates all 17 SVGs from that table: the precision
  ladder, the weights-versus-requirement bars, the FLUX card pair, the tier
  ladder (one variant per rung, for the part headers), the video wall, the power
  ladder, the one-axis chart of every model in the lecture, and the five
  pipeline diagrams (the skeleton, the encoder share, Piper, SDXL, Wan).
- `figs/check.py` — `make check-figs`: recomputes and asserts every number that
  is arithmetic on top of the quoted footprints, checks that every model's card
  falls in the tier it is filed under, checks that the pipeline components add
  up (SDXL's four fp16 files are 6.937 GB, 36 channels are 16 + 16 + 4, 81
  frames are 21 latents), and checks which published requirement is the whole
  graph at BF16 and which one needs a quantized box. It cannot re-derive a
  published model card, but it can catch a slide that disagrees with the
  table.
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

The footprints, parameter counts and power figures originally came from
`../gen-lab/model-scaling.md` and `../gen-lab/8gb-models.md`; **those notes no
longer exist in this tree**, so they are kept here only as the provenance of
the numbers that were already in the deck.

The pipeline table in Part I was measured directly instead, from the Hugging
Face repository file listings — `stabilityai/stable-diffusion-xl-base-1.0`,
`black-forest-labs/FLUX.1-dev`, `Wan-AI/Wan2.1-T2V-1.3B-Diffusers`,
`Wan-AI/Wan2.1-T2V-14B-Diffusers`, `MiniMaxAI/MiniMax-H3` and
`rhasspy/piper-voices`. The sizes are the BF16 size of the published files;
where a repo ships fp32 (both Wan repos do) the table halves the file, and
`src_gb` in `scaling.py` records the file's own size. The architecture claims
(the 36 input channels, the 3D VAE's 4× temporal compression, the 2048-dim
conditioning, SDXL's zeroed empty prompt) come from the published configs in
those repos, not from memory.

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
