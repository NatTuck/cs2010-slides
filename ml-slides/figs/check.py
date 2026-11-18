"""Recompute every number the slides quote, and assert the load-bearing ones.

`make check-figs` runs this. If the data, the split or a library version
changes a score, the check fails and the deck has to be re-verified before
it is shown -- rather than quietly disagreeing with its own figures.
"""

import html
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evaluation as ev
import recsys as rc
import regression as rg
import stats as st
import structure as su
import text as tx

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
QMD = os.path.join(DECK, "index.qmd")

failures = []


def check(label, cond, detail=""):
    print(f"[{'ok ' if cond else 'FAIL'}] {label} {detail}")
    if not cond:
        failures.append(label)


def near(value, expected, places=4):
    return round(float(value), places) == round(expected, places)


# --- Part II: classification -------------------------------------------------

df, s = st.load()

check("row count", s["rows"] == 1797, f"rows={s['rows']}")
check("64 features", s["features"] == 64, f"features={s['features']}")
check("ten classes", len(s["classes"]) == 10, f"classes={s['classes']}")
check("split is 1,257 / 540",
      s["train_rows"] == 1257 and s["test_rows"] == 540,
      f"{s['train_rows']} / {s['test_rows']}")
check("most common digit is 3", s["majority_label"] == 3,
      f"digit {s['majority_label']} ({s['counts'][3]} of {s['rows']})")
check("majority class scores 10.2%", near(s["majority"]["test"], 0.1019),
      f"{s['majority']['test']:.4f}")

expected = {
    "knn1": 0.9833, "nb": 0.8611, "logreg": 0.9611, "tree": 0.8426,
    "forest": 0.9704, "svm": 0.9944, "mlp": 0.9759,
}
for key, score in expected.items():
    got = s["results"][key]["test"]
    check(f"{s['results'][key]['label']} = {score:.1%}", near(got, score),
          f"{got:.4f}")

check("1-NN memorizes the training set",
      near(s["results"]["knn1"]["train"], 1.0), "")
check("tree memorizes the training set",
      near(s["results"]["tree"]["train"], 1.0), "")

k3 = next(row for row in s["k_curve"] if row[0] == 3)
k30 = next(row for row in s["k_curve"] if row[0] == 30)
check("k = 3 is 98.5%", near(k3[2], 0.9852), f"{k3[2]:.4f}")
check("k = 30 falls to 96.1%", near(k30[2], 0.9611), f"{k30[2]:.4f}")

d3 = next(row for row in s["depth_curve"] if row[0] == 3)
dinf = next(row for row in s["depth_curve"] if row[0] is None)
check("depth-3 tree is 47.6%", near(d3[2], 0.4759), f"{d3[2]:.4f}")
check("unlimited tree overfits (100% / 84.3%)",
      near(dinf[1], 1.0) and near(dinf[2], 0.8426),
      f"{dinf[1]:.4f} / {dinf[2]:.4f}")

f100 = next(row for row in s["forest_curve"] if row[0] == 100)
check("100 trees = 97.0%", near(f100[1], 0.9704), f"{f100[1]:.4f}")

# The depth-3 tree on the "asks one pixel at a time" slide: eight leaves, and
# the deck claims it can never answer 1, 2, 7 or 8.
from sklearn.tree import DecisionTreeClassifier

t3 = DecisionTreeClassifier(max_depth=3, random_state=0).fit(s["Xtr"], s["ytr"])
tt = t3.tree_
leaves = [i for i in range(tt.node_count) if tt.children_left[i] == -1]
reachable = sorted({int(np.argmax(tt.value[i][0])) for i in leaves})
check("the depth-3 tree has 8 leaves", len(leaves) == 8, f"{len(leaves)}")
check("the depth-3 tree can never answer 1, 2, 7 or 8",
      [d for d in range(10) if d not in reachable] == [1, 2, 7, 8],
      f"answers {reachable}")

# The tree-path slide: the shallow tree's leaf is a tie, the deep one's is two 8s.
from sklearn.tree import DecisionTreeClassifier as _DTC

_i = s["example"]["index"]
_X = s["Xte"][_i:_i + 1]
_shallow = _DTC(max_depth=3, random_state=0).fit(s["Xtr"], s["ytr"])
_leaf = _shallow.apply(_X)[0]
_n = int(_shallow.tree_.n_node_samples[_leaf])
_mix = {c: int(round(v * _n)) for c, v in enumerate(_shallow.tree_.value[_leaf][0])}
check("the depth-3 tree's leaf holds 614 digits", _n == 614, f"{_n}")
check("that leaf has 115 threes and 115 eights",
      _mix[3] == 115 and _mix[8] == 115, f"3s={_mix[3]}, 8s={_mix[8]}")
_deep = _DTC(random_state=0).fit(s["Xtr"], s["ytr"])
_dl = _deep.apply(_X)[0]
check("the fully grown tree's leaf is two 8s",
      int(_deep.tree_.n_node_samples[_dl]) == 2 and
      int(_deep.predict(_X)[0]) == 8, "")

ex = s["example"]
check("the example is a 3", ex["true"] == 3, f"true={ex['true']}")
check("the ten neighbours vote 7-3",
      near(ex["vote"][3], 0.7) and near(ex["vote"][8], 0.3),
      f"vote 3={ex['vote'][3]:.1f}, 8={ex['vote'][8]:.1f}")

check("logistic regression makes 21 mistakes", len(s["errors"]) == 21,
      f"{len(s['errors'])} errors")

gap_all = s["results"]["svm"]["test"] - s["majority"]["test"]
gap_top = s["results"]["svm"]["test"] - s["results"]["knn1"]["test"]
check("89-point gap from baseline", round(gap_all * 100) == 89,
      f"{gap_all * 100:.1f} points")
check("1.1-point gap at the top", near(gap_top, 0.0111, 3),
      f"{gap_top * 100:.1f} points")

# --- Part I: regression and forecasting --------------------------------------

t = rg.tips()
check("tips slope is 0.105", near(t["slope"], 0.105, 3), f"{t['slope']:.4f}")
check("tips R2 is 0.46", near(t["r2"], 0.457, 3), f"{t['r2']:.4f}")
check("typical miss is $1.02", near(t["rmse"], 1.018, 3), f"{t['rmse']:.4f}")
check("mean baseline misses $1.38", near(t["mean_rmse"], 1.381, 3),
      f"{t['mean_rmse']:.4f}")

p = rg.poly()
check("degree 15 overfits (train < 0.1, test > 0.4)",
      p["fits"][15]["train_rmse"] < 0.1 and p["fits"][15]["test_rmse"] > 0.4,
      f"{p['fits'][15]['train_rmse']:.3f} / {p['fits'][15]['test_rmse']:.3f}")
check("degree 3 beats degree 15 on test",
      p["fits"][3]["test_rmse"] < p["fits"][15]["test_rmse"], "")

f = rg.forecast()
check("calendar MAE is 37", near(f["calendar_mae"], 37.2, 1),
      f"{f['calendar_mae']:.1f}")
check("seasonal naive MAE is 48", near(f["seasonal_mae"], 47.8, 1),
      f"{f['seasonal_mae']:.1f}")
check("trend MAE is 59", near(f["trend_mae"], 58.7, 1), f"{f['trend_mae']:.1f}")
check("calendar beats the trend", f["calendar_mae"] < f["trend_mae"], "")
check("seasonal naive beats the trend", f["seasonal_mae"] < f["trend_mae"], "")

# --- Part III: clustering and anomaly ---------------------------------------

km = su.kmeans()
check("five clusters", len(set(int(v) for v in km["labels"])) == 5,
      f"{len(set(int(v) for v in km['labels']))} clusters")
elbow = su.elbow()
check("elbow has k = 1..10", [row[0] for row in elbow] == list(range(1, 11)),
      f"{len(elbow)} points")
share5 = elbow[4][1] / elbow[0][1]
check("k = 5 leaves under 20% of the spread", share5 < 0.2,
      f"{share5:.2f}")

addresses = su.addresses()
check("top address is 14,362", int(addresses.iloc[0]["complaints"]) == 14362,
      f"{int(addresses.iloc[0]['complaints'])}")
check("second address is 728", int(addresses.iloc[1]["complaints"]) == 728,
      f"{int(addresses.iloc[1]['complaints'])}")

# --- Part IV: PCA ------------------------------------------------------------

pca = su.pca_digits()
check("two PCs carry 28.5%", near(pca["explained"].sum(), 0.285, 3),
      f"{pca['explained'].sum():.4f}")
rec = su.pca_reconstruction()
check("ten PCs carry 74%", near(rec["variance"][10], 0.738, 2),
      f"{rec['variance'][10]:.3f}")
check("forty PCs carry 99%", rec["variance"][40] > 0.98,
      f"{rec['variance'][40]:.3f}")

# --- Part V: recommendation --------------------------------------------------

ratings, matrix, titles = rc.load()
check("ratings matrix is 10 x 24", matrix.shape == (10, 24),
      f"{matrix.shape}")
check("149 ratings and 91 holes",
      int(matrix.notna().sum().sum()) == 149 and
      int(matrix.isna().sum().sum()) == 91,
      f"{int(matrix.notna().sum().sum())} / "
      f"{int(matrix.isna().sum().sum())}")

e = rc.example()
check("Fight Club prediction is 4.68", near(e["prediction"], 4.677, 2),
      f"{e['prediction']:.2f}")
check("Fight Club actual is 4.5", e["actual"] == 4.5, f"{e['actual']}")

# the five rows printed on the slide must reproduce the printed prediction
n = e["neighbours"]
reproduced = (sum(s * r for _, s, r in n) / sum(s for _, s, _ in n))
check("the slide's five rows reproduce the prediction",
      near(reproduced, e["prediction"], 6), f"{reproduced:.4f}")
check("top neighbour is user 581", e["neighbours"][0][0] == 581,
      f"user {e['neighbours'][0][0]}")
check("Toy Story is an unrated recommendation",
      bool(np.isnan(matrix.loc[1, e["user"]])), "")

# --- Part II: evaluation -----------------------------------------------------

b = ev.binary()
check("55 threes in the test set", b["positives"] == 55,
      f"{b['positives']}")
check("'never a 3' is 89.8% accurate", near(b["never"]["accuracy"], 0.898, 3),
      f"{b['never']['accuracy']:.4f}")
check("precision is 82%", near(b["default"]["precision"], 0.82, 2),
      f"{b['default']['precision']:.3f}")
check("recall is 91%", near(b["default"]["recall"], 0.909, 2),
      f"{b['default']['recall']:.3f}")

# --- Part VI: the language model --------------------------------------------

train_text, test_text = tx.load_split()
model = tx.train(train_text)
vocab = len(set(train_text))
acc = tx.accuracy(model, test_text)
check("65 characters in the vocabulary", vocab == 65, f"vocab={vocab}")
check("about a million training characters",
      900_000 < len(train_text) < 1_100_000, f"{len(train_text):,} chars")
check("next-character accuracy is 46.6%", near(acc, 0.4658), f"{acc:.4f}")

sample = tx.sample(model)
with open(QMD, encoding="utf-8") as fh:
    qmd = fh.read()
block = re.search(r"<!-- sample:start -->(.*?)<!-- sample:end -->", qmd, re.S)
check("the slide has the sample block", block is not None, "")
if block:
    found = re.search(r"<pre>(.*?)</pre>", block.group(1), re.S)
    check("the slide has a <pre> panel", found is not None, "")
    if found:
        shown = html.unescape(found.group(1)).strip("\n")
        check("the slide's sample is the model's sample",
              shown == sample.strip("\n"),
              "" if shown == sample.strip("\n") else "text has drifted")

# --- figures ----------------------------------------------------------------

for path in sorted(set(re.findall(r"figs/(fig-[\w-]+\.svg)", qmd))):
    full = os.path.join(DECK, "figs", path)
    check(f"figure exists: {path}", os.path.exists(full), "")

print()
print("headline numbers quoted on slides:")
print(f"  tips: slope {t['slope']:.3f}, R2 {t['r2']:.2f}, "
      f"RMSE ${t['rmse']:.2f} vs ${t['mean_rmse']:.2f}")
print(f"  poly: degree 15 train {p['fits'][15]['train_rmse']:.2f}, "
      f"test {p['fits'][15]['test_rmse']:.2f}")
print(f"  forecast: trend {f['trend_mae']:.0f}, seasonal {f['seasonal_mae']:.0f}, "
      f"calendar {f['calendar_mae']:.0f}")
print(f"  addresses: {int(addresses.iloc[0]['complaints']):,} vs "
      f"{int(addresses.iloc[1]['complaints']):,}")
print(f"  PCA: two PCs {pca['explained'].sum():.1%}, "
      f"ten PCs {rec['variance'][10]:.0%}")
print(f"  ratings: {int(matrix.notna().sum().sum())} filled, "
      f"{int(matrix.isna().sum().sum())} holes")
print(f"  recommendation: {e['prediction']:.2f} vs {e['actual']}")
print(f"  evaluation: precision {b['default']['precision']:.0%}, "
      f"recall {b['default']['recall']:.0%}, never-a-3 "
      f"{b['never']['accuracy']:.1%}")
print(f"  next-character accuracy {acc:.1%} over {vocab} characters")

if failures:
    print(f"\n{len(failures)} check(s) FAILED")
    sys.exit(1)
print("\nall checks passed")
