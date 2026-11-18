"""Every number the deck quotes, computed once from the bundled digits.

`makefigs.py` draws the figures from the dict this module returns, and
`check.py` asserts the load-bearing entries. The split is fixed (seed 0,
stratified, 30% test), so the slides, the figures and the checks cannot
disagree -- and if a library version changes a score, `make check-figs`
fails loudly instead of letting the deck drift.

The data is `data/digits.csv`: the UCI optical digits that ship with
scikit-learn, flattened to 1,797 rows of 64 pixel columns plus `label`.
Keeping it as a CSV (rather than calling `load_digits()`) means the deck,
the figures and an R session all read the same file.
"""

import os

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import BernoulliNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
DATA = os.path.join(DECK, "data", "digits.csv")

SEED = 0
TEST_SIZE = 0.3
FEATURES = [f"p{i}" for i in range(64)]

# The test row used for the neighbour picture and the probability picture:
# a 3 whose ten nearest neighbours vote 7-3 for 3 over 8.
EXAMPLE = 313

# The seven classifiers, in the order the deck meets them.
SPECS = [
    ("knn1", "1-nearest neighbour", lambda: KNeighborsClassifier(1)),
    ("nb", "naive Bayes", lambda: BernoulliNB(binarize=0.0)),
    ("logreg", "logistic regression", lambda: LogisticRegression(max_iter=5000)),
    ("tree", "decision tree", lambda: DecisionTreeClassifier(random_state=SEED)),
    ("forest", "random forest",
     lambda: RandomForestClassifier(n_estimators=100, random_state=SEED)),
    ("svm", "support vector machine",
     lambda: SVC(kernel="rbf", C=10, gamma=0.001)),
    ("mlp", "neural network",
     lambda: MLPClassifier(hidden_layer_sizes=(64, 64), max_iter=2000,
                           random_state=SEED)),
]


def load_data():
    df = pd.read_csv(DATA)
    X = df[FEATURES].to_numpy(dtype=float)
    y = df["label"].to_numpy()
    return df, X, y


def split(X, y):
    return train_test_split(X, y, test_size=TEST_SIZE,
                            random_state=SEED, stratify=y)


def fit(spec, Xtr, ytr, Xte, yte):
    key, label, make = spec
    clf = make()
    clf.fit(Xtr, ytr)
    return key, {
        "label": label,
        "clf": clf,
        "train": float(accuracy_score(ytr, clf.predict(Xtr))),
        "test": float(accuracy_score(yte, clf.predict(Xte))),
    }


def load():
    """Return (dataframe, dict-of-everything-the-slides-need)."""
    df, X, y = load_data()
    Xtr, Xte, ytr, yte = split(X, y)

    s = {
        "X": X, "y": y,
        "Xtr": Xtr, "Xte": Xte, "ytr": ytr, "yte": yte,
        "rows": len(df),
        "features": len(FEATURES),
        "classes": sorted(set(int(v) for v in y)),
        "train_rows": len(Xtr),
        "test_rows": len(Xte),
        "counts": {int(k): int(v) for k, v in zip(*np.unique(y, return_counts=True))},
    }
    s["majority_label"] = int(max(s["counts"], key=s["counts"].get))

    # The baseline, then the seven.
    base = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
    s["majority"] = {
        "label": f"always guess {s['majority_label']}",
        "clf": base,
        "train": float(accuracy_score(ytr, base.predict(Xtr))),
        "test": float(accuracy_score(yte, base.predict(Xte))),
    }
    s["results"] = {}
    for spec in SPECS:
        key, res = fit(spec, Xtr, ytr, Xte, yte)
        s["results"][key] = res

    # Accuracy as k grows: the sweet spot and the underfitting tail.
    s["k_curve"] = []
    for k in range(1, 31):
        clf = KNeighborsClassifier(k).fit(Xtr, ytr)
        s["k_curve"].append((k,
                             float(accuracy_score(ytr, clf.predict(Xtr))),
                             float(accuracy_score(yte, clf.predict(Xte)))))

    # Accuracy as the tree grows: the train/test gap is the picture.
    s["depth_curve"] = []
    for d in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, None]:
        clf = DecisionTreeClassifier(max_depth=d, random_state=SEED).fit(Xtr, ytr)
        s["depth_curve"].append((d,
                                 float(accuracy_score(ytr, clf.predict(Xtr))),
                                 float(accuracy_score(yte, clf.predict(Xte)))))

    # The crowd gets better, then stops.
    s["forest_curve"] = []
    for n in [1, 2, 3, 5, 10, 20, 50, 100, 200]:
        clf = RandomForestClassifier(n_estimators=n, random_state=SEED).fit(Xtr, ytr)
        s["forest_curve"].append((n, float(accuracy_score(yte, clf.predict(Xte)))))

    # The example: its neighbours, their labels, and the vote as a distribution.
    knn10 = KNeighborsClassifier(10).fit(Xtr, ytr)
    dist, ind = knn10.kneighbors(Xte[EXAMPLE:EXAMPLE + 1])
    s["example"] = {
        "index": EXAMPLE,
        "true": int(yte[EXAMPLE]),
        "image": Xte[EXAMPLE],
        "neighbour_images": Xtr[ind[0]],
        "neighbour_labels": ytr[ind[0]].astype(int),
        "neighbour_dists": dist[0],
        "vote": np.bincount(ytr[ind[0]], minlength=10) / 10.0,
    }

    # Logistic regression: the weights look like digits, and the mistakes
    # are the digits that look alike.
    logreg = s["results"]["logreg"]["clf"]
    s["weights"] = logreg.coef_.copy()
    pred = logreg.predict(Xte)
    wrong = np.where(pred != yte)[0]
    s["errors"] = [(int(i), int(yte[i]), int(pred[i])) for i in wrong]
    s["confusion"] = confusion_matrix(yte, pred)

    # Naive Bayes: the average digit, and what it dreams.
    nb = s["results"]["nb"]["clf"]
    s["nb_templates"] = np.exp(nb.feature_log_prob_)
    rng = np.random.default_rng(100)
    s["nb_samples"] = (rng.random((3, 10, 64)) < s["nb_templates"]).astype(int)

    return df, s


if __name__ == "__main__":
    _, s = load()
    print(f"rows {s['rows']}  features {s['features']}  classes {len(s['classes'])}")
    print(f"train {s['train_rows']}  test {s['test_rows']}")
    print(f"majority ({s['majority']['label']}): {s['majority']['test']:.4f}")
    for key, r in s["results"].items():
        print(f"{r['label']:24s} train {r['train']:.4f}  test {r['test']:.4f}")
    ex = s["example"]
    print("example", ex["index"], "true", ex["true"],
          "vote", {int(k): int(v) for k, v in enumerate(ex["vote"]) if v})
    print("logreg errors", len(s["errors"]))
    print("k=3", [c for c in s["k_curve"] if c[0] == 3])
    print("depth 3 / inf",
          [c for c in s["depth_curve"] if c[0] in (3, None)])
    print("forest 100", [c for c in s["forest_curve"] if c[0] == 100])
