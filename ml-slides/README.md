# Machine Learning — "The Shape of a Guess"

One lecture surveying the prediction methods a student is likely to meet, built
around one question: **what shape is the answer?** A number, a category, a
group, a simpler picture, a preference, or the next thing. Each shape gets a
method, a motivation, and a worked example on real data.

The deck's thesis is in its last line: *to tell things apart well, a model ends
up learning how they are made.* Classification and generation are one
probability model read in two directions.

Monday's lecture found groups with k-means. This one fills in the rest of the
map, and ends where the fancy models live.

Every method gets the same four beats, labelled on the slide: **the problem**,
**the method** (with a diagram of the computation, not just its output), **why
this method** (the argument that forces it, before any score), and **an
example** followed all the way through with real numbers. The deck is written to be read cold — the slides carry the
argument, and the speaker notes are extra, not required.

## The six shapes

| you want to predict | the shape of the answer | the method | the example data |
|---|---|---|---|
| how much? | a number | regression | 244 restaurant bills |
| which one? | a category | classification | 1,797 handwritten digits |
| what groups? | a group | clustering | 4,000 311 calls, lat/lon |
| what structure? | a simpler picture | PCA | the same digits, 64 columns |
| what will you like? | a preference | recommendation | 24 users × 10 films |
| what comes next? | the next thing | generation | 1 MB of Shakespeare |

## Layout

- `index.qmd` — the deck (Quarto revealjs, 64 slides).
- `custom.scss` — the violet theme, plus `.terminal`, `.formula`, `.claim`.
- `assets/fonts/` — the bundled fonts, so the deck needs no network.
- `data/` — every table the deck quotes, small enough to commit:
  - `digits.csv` — 1,797 handwritten digits, 8 × 8 pixels flattened to 64
    columns plus `label` (the UCI optical digits set that ships with
    scikit-learn, `load_digits`, kept as a CSV so the deck, the figures and an
    R session all read the same file).
  - `tips.csv` — 244 restaurant bills (seaborn's `tips`).
  - `airline.csv` — 144 months of airline passengers (Box–Jenkins).
  - `311-geo.csv` — 4,000 November 2025 service requests with lat/lon,
    borough and address; `311-daily.csv` and `311-addresses.csv` are the
    daily counts and the top 20 addresses.
  - `ratings.csv` — a 24-user × 10-film slice of MovieLens.
  - `shakespeare.txt` — the public-domain Tiny Shakespeare corpus (1.1 MB).
- `figs/stats.py` — loads the digits, fixes the split, fits the seven
  classifiers, and returns every number Part II quotes.
- `figs/regression.py` — tips, polynomial fits, the airline forecast.
- `figs/structure.py` — the 311 clusters, the elbow, the anomaly, PCA.
- `figs/recsys.py` — the ratings matrix, user–user similarity, the prediction.
- `figs/evaluation.py` — the binary "is it a 3?" confusion matrix.
- `figs/mechanism.py` — the numbers behind the "how does it compute" figures:
  the three candidate lines and their totals, one table followed through,
  four states of the k-means loop, the projection, and one sample.
- `figs/text.py` — the order-6 character model: counts, sampling, accuracy.
- `figs/makefigs.py` — generates all 31 SVGs from those modules.
- `figs/make_data.py` — rebuilds `data/` from the upstream sources.
- `figs/check.py` — `make check-figs`: recomputes and asserts every
  load-bearing number (the split, every accuracy, the two gaps, the regression
  scores, the forecast MAEs, the PCA variance, the recommendation, precision
  and recall, and that the Shakespeare sample printed on the slide is the
  sample the model actually produces). If a library version or the data
  changes a score, the check fails and the deck must be re-verified.
- `LAB.md` — the same-afternoon lab handout.
- `REGISTER.patch` — the two edits that add the deck to the site, applied from
  the repo root with `git apply ml-slides/REGISTER.patch`.

## The numbers on the slides

**Classification** (1,257 training digits, 540 test, seed 0, stratified):

| method | test accuracy |
|---|---:|
| always guess 3 | 10.2% |
| decision tree (unlimited) | 84.3% |
| naive Bayes | 86.1% |
| logistic regression | 96.1% |
| random forest (100 trees) | 97.0% |
| neural network (64, 64) | 97.6% |
| 1-nearest neighbour | 98.3% |
| support vector machine (RBF) | 99.4% |

Two load-bearing gaps: **89 points** from the baseline to any model, **1.1
points** from the dumbest model to the best.

**The other shapes:**

| part | number |
|---|---|
| regression | slope 0.105, R² 0.46, typical miss $1.02 vs $1.38 for the mean |
| polynomial | degree 15: train 0.07, test 0.46 |
| forecast | trend MAE 59, seasonal naive 48, trend + calendar 37 |
| clustering | 5 clusters; k = 5 leaves 17% of the spread |
| anomaly | 14,362 complaints at one address, 728 at the next |
| PCA | 2 components 28.5% of the spread; 10 rebuild a digit at 74% |
| recommendation | 149 ratings, 91 holes; prediction 4.68, actual 4.5 |
| evaluation | 55 threes; "never a 3" is 89.8%; precision 82%, recall 91% |
| text | 65 characters; next-character accuracy 46.6% |

## Rebuilding

```
make figs        # regenerate every SVG (fast: a few seconds)
make check-figs  # assert the slide numbers still match the data
make render
```

The figures are generated, not drawn by hand: change the split or the data and
the pictures change with it. Text in the SVGs is converted to paths, so the
deck works fully offline like the others.

## The language model

`figs/text.py` trains on the first 90% of the corpus and measures on the last
10%. It counts which character follows each six-character context, backs off to
the unigram when the context is unseen, and samples at temperature 0.5. It gets
the next character right **46.6%** of the time over 65 possible characters. The
sample on the slide is deterministic (seed 11) and is checked against the deck,
so the text cannot drift from the model that produced it.

The model is deliberately tiny. It is there to make one point: a language model
is a classifier whose labels are the next token, and generation is what that
classifier does when you sample from it instead of taking the argmax. The
"Scale is the only difference" slide puts the same table next to a modern LLM:
same operation, different orders of magnitude.
