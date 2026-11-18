# CS 2010 — LAB: The Shape of a Guess

Same-afternoon lab for the lecture **The Shape of a Guess**. The lecture walked
the map; here you build one method per shape of answer, on your own data, and
check every number twice.

The working loop is the one from Monday:

> **Ask** (your LLM, naming the file, the columns and the goal) → **Run** →
> **Verify** with an independent count. Every number in your report gets
> computed twice, two different ways.

## What you need

- This file
- `data/digits.csv` — 1,797 handwritten digits, 64 pixel columns plus `label`
- `data/tips.csv` — 244 restaurant bills (`total_bill`, `tip`, `day`, …)
- `data/airline.csv` — 144 months of passengers
- `data/311-geo.csv` — 4,000 service requests with `lat`, `lon`, `borough`,
  `address`
- `data/ratings.csv` — 149 ratings, 24 users × 10 films
- `data/shakespeare.txt` — the 1.1 MB Tiny Shakespeare corpus
- `python3` with `pandas`, `scikit-learn`, `matplotlib` (and `numpy`)
- About 90 minutes

Python is the reference path; every task has an R equivalent (`lm`,
`class`/`e1071`, `rpart`, `randomForest`, `kmeans`, `prcomp`). Use whichever
you like.

**Do Tasks 1–3 (the core). Then choose three of Tasks 4–7.** The core is the
discipline; the rest is the tour.

---

## Setup

1. Make a working directory, copy the `data/` files into it, and start a git
   repo. Work in small committed steps.
2. Load the digits and print the shape. You should see `(1797, 65)`.
3. Make the split **once**, at the top of your script:

   ```python
   X = digits[[f"p{i}" for i in range(64)]].to_numpy(float)
   y = digits["label"].to_numpy()
   X_train, X_test, y_train, y_test = train_test_split(
       X, y, test_size=0.3, random_state=0, stratify=y)
   ```

   Verify the shapes: `(1257, 64)` and `(540, 64)`. If they differ, your split
   is not the deck's split, and none of your numbers will match.

---

## Task 1 — A number: regression (15 min)

The question is **how much will this table tip?** The feature is the bill.

1. Load `tips.csv`. Scatter `total_bill` (x) against `tip` (y).
2. Fit `LinearRegression()` on the bill alone. Report the slope and the
   intercept. You should get about `0.105` and `0.92`.
3. Report **R²** and the **RMSE** on the whole table.
4. Now the baseline: predict the mean tip for every table and compute its
   RMSE. The two numbers are about `$1.02` and `$1.38`.
5. In 3–5 sentences: what does the slope mean in dollars? Why is R² = 0.46 not
   a failure? Which number would you quote to a restaurant owner, and why?

**Verify:** compute the RMSE a second way — by hand,
`np.sqrt(((y - yhat) ** 2).mean())` — and check it matches the library's
number to three decimals. Then refit on a random 80% and score on the other
20%: the test RMSE should be close to the whole-table one. If it is much
worse, you have overfit a straight line, which should be impossible — so
suspect the split.

---

## Task 2 — A category: the baseline and the boundary (20 min)

The question is **which digit is this?**

1. Fit `DummyClassifier(strategy="most_frequent")`. What accuracy do you get,
   and which digit does it always answer? (`10.2%`, the digit 3.)
2. Fit `KNeighborsClassifier(1)` and `KNeighborsClassifier(3)`. Report test
   and training accuracy for both.
3. Fit `DecisionTreeClassifier` at depths 1, 2, 3, 5, 8, 10, 15 and `None`.
   Plot training and test accuracy against depth. Save as `fig-depth.png`.
4. In 3–5 sentences: why is the 1-NN training accuracy exactly 100%? Define
   overfitting using this plot as the evidence. At what depth would you stop?

**Verify:** count the test rows and the number of 3s by hand
(`sum(y_test == 3)`). Does `55 / 540` match the baseline's score? Then print
`clf.tree_.n_leaves` at the deepest setting and compare it to the number of
training rows. Explain the relationship in one sentence.

---

## Task 3 — Beyond accuracy (15 min)

Ask a narrower question: **is this digit a 3?** Fit logistic regression, then
build a binary classifier from `predict_proba`.

1. Report accuracy, precision and recall at threshold 0.5. You should get
   about `89.8%` (for "never a 3"), `82%` and `91%`.
2. Print the 2×2 confusion matrix (`confusion_matrix`). Label the four cells
   TP, FP, FN, TN.
3. Sweep the threshold from 0.05 to 0.95 and plot precision against recall.
   Save as `fig-pr.png`. Mark the default threshold.
4. In 5 sentences: which error is worse for a medical screening, and which for
   a spam filter? How does the threshold move each one? Why is "99% accurate"
   a warning sign on imbalanced data?

**Verify:** the four cells must sum to 540. `tp + fn` must equal the number of
threes in the test set, and `tp + fp` must equal the number your model called
a 3. State all three identities, then check them.

---

## Task 4 — A group: clustering with no labels (20 min)

The question is **what groups are in these 311 calls?** There are no answers
to check against.

1. Load `311-geo.csv`. Scatter `lon` against `lat` (set the aspect ratio so the
   city is not stretched — `1 / cos(radians(40.7))`).
2. Fit `KMeans(n_clusters=5, n_init=10, random_state=0)`. Colour the points by
   cluster and mark the centers. Save as `fig-kmeans.png`.
3. Fit again for `k` = 1…10 and plot the share of spread left (inertia divided
   by the k = 1 inertia). Where does the curve bend?
4. Compare the clusters with the `borough` column: cross-tabulate cluster ×
   borough. Are the clusters the boroughs?
5. In 4–6 sentences: why can two runs give different clusters? What does
   "score" mean when there are no labels? Was `k = 5` the right answer, or
   just a defensible one?

**Verify:** sum the cluster sizes and check they equal 4,000. Then run the same
`k` with two different `random_state` values and compare the inertias — they
should be close but not identical. Report both.

---

## Task 5 — A simpler picture: PCA (20 min)

The question is **how much of a 64-number digit is redundant?**

1. Fit `PCA()` on the training pixels (never on the test set).
2. Plot the cumulative share of variance against the number of components. How
   many components carry 74%? 99%? (About 10 and 40.)
3. Project the digits onto the first two components and scatter them, coloured
   by the true label. Save as `fig-pca.png`. Which digits form islands, and
   which overlap?
4. Reconstruct one digit from 1, 2, 5, 10, 20 and 40 components
   (`inverse_transform`). Show the seven images side by side.
5. In 4–6 sentences: is the 2-D picture a summary or the data? What does PCA
   *not* know about the digits?

**Verify:** the sum of `explained_variance_ratio_` over all 64 components must
be 1.0 (to rounding). Check it. Then reconstruct with all 64 components and
confirm the image is identical to the original — that is the proof your
projection and inverse are consistent.

---

## Task 6 — A preference: the ratings matrix (20 min)

The question is **what would this user rate a film they have not seen?**

1. Load `ratings.csv` and pivot it to a users × films matrix. Print the shape
   and the number of missing cells. You should see `(10, 24)` and `91` holes.
2. Pick a user and a film they *did* rate; hide that rating.
3. Compute cosine similarity between that user and every other user, using
   only the films they both rated — **and excluding the hidden film**. Take the
   five most similar users.
4. Predict the hidden rating as a similarity-weighted average of those users'
   ratings. Compare with the truth. (The deck's example: user 215, *Fight
   Club*, predicted 4.68, actual 4.5.)
5. In 4–6 sentences: why must you centre each user's ratings before comparing
   them? What goes wrong for a user who has rated only one film?

**Verify:** predict the same cell a second way — with `scipy.spatial.
distance.cosine` on the two centred vectors — and check the similarity matches
to two decimals. Then **remove the exclusion** in step 3 and predict again. The
prediction gets suspiciously good. That is leakage; explain in one sentence
why.

---

## Task 7 — The next thing: a text model (25 min)

The question is **what character comes next?**

1. Train the character model on the first 90% of `shakespeare.txt`. Copy
   `figs/text.py` from the deck, or write the twenty lines yourself: count
   which character follows each six-character context, back off to the unigram
   when the context is unseen.
2. Report the vocabulary size (65) and the next-character accuracy on the last
   10% (about 46.6%).
3. Sample 200 characters at temperatures **0.2**, **0.5** and **1.0**, with the
   same seed. Print all three.
4. Print the top-10 distribution after the context `"lord, "`.
5. **Change the corpus.** Retrain on a text you choose — a page of your own
   writing, this deck's `index.qmd`, or the 311 complaint addresses. Sample 200
   characters. What did the model learn about your corpus in six characters?
6. In 4–6 sentences: what changes as the temperature rises? Why is "readable"
   not the same as "correct"? What would more context buy you?

**Verify:** recompute the accuracy a second way — count the correct predictions
by hand over 1,000 positions and divide. It must match the function's number to
three decimals. Then rerun the sample with the same seed and diff the two
strings: they must be identical, or your sampler is not deterministic.

---

## Bonus — A shape of your own (if time remains)

Pick any labelled table you can load. Ask first: **what shape is the answer?**
Number, category, group, picture, preference, sequence. Then run the three
calls — `fit`, `predict`, `score` — with the simplest method for that shape and
with one fancy method. Get the baseline first. Write one paragraph: did the
fancy method earn its complexity here? Use the lecture's two gaps (baseline →
any model, dumbest → best) as your frame.

---

## Deliverable

A `report.md` in your git repo containing:

- your code (inline or linked)
- the figures from Tasks 2, 3 and your three chosen tasks
- every headline number **verified by a second method** — leave the two-ways
  comments in
- one table with a row per shape: the question, the method, the score, the
  baseline, and whether the model beat it
- a short "LLM use" note: what you asked, what it got wrong, how you caught it
- no API keys, no giant data files, no `_files/` build output

The rubric cares about the **verify** column of every table and the quality of
your Task 3 and Task 7 prose — not about beating 99.4%.
