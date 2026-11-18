"""The numbers behind the "how does it compute" figures.

Every topic needs one slide that shows the *mechanism* rather than the
result: how a line is chosen, how k-means moves, what a projection is, and
what sampling does. These functions compute those, so `check.py` can assert
the numbers the slides quote.
"""

import random

import numpy as np

import regression as rg
import structure as su
import text as tx

SEED = 0


def least_squares(n=15):
    """Three candidate lines through a sample of the tips, and their totals.

    The best line is fitted on the *plotted* points, so "least squares" is
    literally the smallest total among the three panels.
    """
    r = rg.tips()
    # a spread across the whole bill range, not a random clump
    order = np.argsort(r["X"])
    idx = order[np.linspace(0, len(order) - 1, n).astype(int)]
    x, y = r["X"][idx], r["y"][idx]

    def total(a, b):
        return float(((y - (a + b * x)) ** 2).sum())

    # the line that minimises the total, for these points
    b, a = np.polyfit(x, y, 1)
    lines = {
        "too steep": (0.0, 0.22),
        "too shallow": (2.4, 0.02),
        "least squares": (float(a), float(b)),
    }
    out = {}
    for name, (ai, bi) in lines.items():
        out[name] = {"intercept": ai, "slope": bi, "total": total(ai, bi)}
    return {"x": x, "y": y, "lines": out}


def one_table(target=32.0):
    """One real table, followed through: bill -> prediction -> tip -> miss."""
    r = rg.tips()
    i = int(np.argmin(np.abs(r["X"] - target)))
    pred = r["intercept"] + r["slope"] * r["X"][i]
    return {
        "x": r["X"], "y": r["y"],
        "intercept": r["intercept"], "slope": r["slope"],
        "bill": float(r["X"][i]), "tip": float(r["y"][i]),
        "pred": float(pred), "miss": float(r["y"][i] - pred),
        "mean": float(r["mean"]),
    }


def kmeans_steps(k=5, n=3000):
    """Four states of the loop, on the same 311 sample the map uses."""
    km = su.kmeans(k=k, n=n)
    P = km["sample"][["lat", "lon"]].to_numpy()
    rng = np.random.default_rng(SEED)
    centres = P[rng.choice(len(P), k, replace=False)].copy()

    def assign(C):
        return ((P[:, None, :] - C[None, :, :]) ** 2).sum(axis=2).argmin(axis=1)

    def move(C, labels):
        C = C.copy()
        for j in range(k):
            m = labels == j
            if m.any():
                C[j] = P[m].mean(axis=0)
        return C

    start = centres.copy()
    labels0 = assign(start)
    moved1 = move(start, labels0)
    labels1 = assign(moved1)
    moved2 = move(moved1, labels1)
    inertia = float(((P - moved2[labels1]) ** 2).sum())
    return {
        "points": P, "start": start, "labels0": labels0,
        "moved1": moved1, "labels1": labels1, "moved2": moved2,
        "inertia": inertia,
    }


def projection(n=6):
    """Six digits in PC space, and the one number each becomes on PC 1."""
    p = su.pca_digits()
    rng = np.random.default_rng(1)
    idx = rng.choice(len(p["coords"]), n, replace=False)
    return {
        "coords": p["coords"], "y": p["y"], "idx": idx,
        "explained": p["explained"],
    }


def sampling(context="lord, ", top=6):
    """One row of the character table: the argmax and one sample from it."""
    train_text, _ = tx.load_split()
    model = tx.train(train_text)
    dist = tx.distribution(model, context)
    total = sum(dist.values())
    ranked = dist.most_common(top)
    chars = list(dist)
    weights = [dist[c] ** (1.0 / tx.TEMPERATURE) for c in chars]
    pick = random.Random(0).choices(chars, weights=weights)[0]
    return {
        "context": context,
        "top": [(c, n / total) for c, n in ranked],
        "counts": [n for _, n in ranked],
        "total": total,
        "argmax": ranked[0][0],
        "pick": pick,
    }


if __name__ == "__main__":
    ls = least_squares()
    for name, line in ls["lines"].items():
        print(f"  {name:14s} slope {line['slope']:6.3f}  total {line['total']:8.1f}")
    o = one_table()
    print(f"  one table: bill {o['bill']:.2f} pred {o['pred']:.2f} "
          f"tip {o['tip']:.2f} miss {o['miss']:+.2f}")
    km = kmeans_steps()
    print(f"  kmeans inertia after two moves {km['inertia']:.1f}")
    pr = projection()
    print("  projection idx", pr["idx"].tolist())
    sm = sampling()
    print(f"  context {sm['context']!r}: argmax {sm['argmax']!r} "
          f"pick {sm['pick']!r} of {sm['total']:,}")
