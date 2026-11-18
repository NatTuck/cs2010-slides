"""Precision, recall and the accuracy trap: the numbers for Part II's
evaluation slide.

The question is binary: is this digit a 3? One class in ten, so "never a 3"
is 90% accurate and useless. The logistic regression's probability gives a
score; sliding the threshold trades precision against recall.
"""

import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
DATA = os.path.join(DECK, "data")
SEED = 0
TARGET = 3


def load():
    df = pd.read_csv(os.path.join(DATA, "digits.csv"))
    X = df[[f"p{i}" for i in range(64)]].to_numpy(dtype=float)
    y = df["label"].to_numpy()
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.3, random_state=SEED, stratify=y)
    return Xtr, Xte, ytr, yte


def binary():
    Xtr, Xte, ytr, yte = load()
    ytr_b = (ytr == TARGET).astype(int)
    yte_b = (yte == TARGET).astype(int)
    model = LogisticRegression(max_iter=5000).fit(Xtr, ytr_b)
    prob = model.predict_proba(Xte)[:, 1]

    def counts(threshold):
        pred = (prob >= threshold).astype(int)
        tp = int(((pred == 1) & (yte_b == 1)).sum())
        fp = int(((pred == 1) & (yte_b == 0)).sum())
        fn = int(((pred == 0) & (yte_b == 1)).sum())
        tn = int(((pred == 0) & (yte_b == 0)).sum())
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        return {"threshold": threshold, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                "precision": precision, "recall": recall}

    default = counts(0.5)
    curve = [counts(t) for t in np.linspace(0.02, 0.98, 49)]
    return {
        "model": model, "prob": prob, "y": yte_b,
        "positives": int(yte_b.sum()), "n": len(yte_b),
        "default": default, "curve": curve,
        "never": {"accuracy": float((yte_b == 0).mean())},
    }


if __name__ == "__main__":
    b = binary()
    d = b["default"]
    print(f"{b['positives']} threes in {b['n']} test digits; "
          f"'never a 3' is {b['never']['accuracy']:.1%} accurate")
    print(f"at 0.5: precision {d['precision']:.3f}, recall {d['recall']:.3f}, "
          f"tp {d['tp']} fp {d['fp']} fn {d['fn']} tn {d['tn']}")
    for t in (0.2, 0.5, 0.8):
        c = min(b["curve"], key=lambda r: abs(r["threshold"] - t))
        print(f"  threshold {c['threshold']:.2f}: "
              f"precision {c['precision']:.3f} recall {c['recall']:.3f}")
