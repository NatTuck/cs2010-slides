"""Clustering, anomaly detection and PCA: the numbers for Parts III and IV.

- `data/311-geo.csv` is a 4,000-point sample of November 311 calls with
  coordinates. k-means on (lat, lon) recovers the city's geography without
  ever seeing a borough name.
- `data/311-addresses.csv` is the top of the address-count distribution; one
  building is 20x the next, which is the anomaly.
- `data/digits.csv` is the same 1,797 digits the classification section uses;
  here it is unlabelled data to compress, not labels to predict.
"""

import os

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
DATA = os.path.join(DECK, "data")
SEED = 0


def geo():
    df = pd.read_csv(os.path.join(DATA, "311-geo.csv"))
    return df.dropna(subset=["lat", "lon"])


def kmeans(k=5, n=3000):
    df = geo()
    sample = df.sample(n=min(n, len(df)), random_state=SEED)
    model = KMeans(n_clusters=k, n_init=10, random_state=SEED)
    labels = model.fit_predict(sample[["lat", "lon"]].to_numpy())
    return {
        "df": df, "sample": sample, "labels": labels,
        "centers": model.cluster_centers_,
        "inertia": float(model.inertia_),
        "top_address": "655 EAST  230 STREET",
    }


def elbow(kmax=10):
    df = geo()
    sample = df.sample(n=min(3000, len(df)), random_state=SEED)
    X = sample[["lat", "lon"]].to_numpy()
    out = []
    for k in range(1, kmax + 1):
        model = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(X)
        out.append((k, float(model.inertia_)))
    return out


def addresses():
    return pd.read_csv(os.path.join(DATA, "311-addresses.csv"))


def digits():
    df = pd.read_csv(os.path.join(DATA, "digits.csv"))
    X = df[[f"p{i}" for i in range(64)]].to_numpy(dtype=float)
    y = df["label"].to_numpy()
    return df, X, y


def pca_digits():
    df, X, y = digits()
    p = PCA(n_components=2).fit(X)
    coords = p.transform(X)
    return {
        "X": X, "y": y, "coords": coords,
        "explained": p.explained_variance_ratio_,
        "components": p.components_,
    }


def pca_reconstruction(idx=None, ks=(1, 2, 5, 10, 20, 40)):
    df, X, y = digits()
    if idx is None:
        idx = int(np.where(y == 3)[0][4])
    out = {"idx": idx, "true": int(y[idx]), "X": X, "images": {}, "variance": {}}
    for k in ks:
        p = PCA(n_components=k).fit(X)
        recon = p.inverse_transform(p.transform(X[idx:idx + 1]))
        out["images"][k] = np.clip(recon[0], 0, 16)
        out["variance"][k] = float(p.explained_variance_ratio_.sum())
    return out


def pca_axes():
    """A correlated 2-D cloud, for drawing the principal axes."""
    rng = np.random.default_rng(2)
    cov = np.array([[1.0, 0.75], [0.75, 0.55]])
    X = rng.multivariate_normal([0, 0], cov, size=220)
    values, vectors = np.linalg.eigh(cov)
    order = np.argsort(values)[::-1]
    values, vectors = values[order], vectors[:, order]
    return {"X": X, "values": values, "vectors": vectors}


if __name__ == "__main__":
    km = kmeans()
    print("kmeans inertia", round(km["inertia"]))
    print("elbow", [(k, round(v)) for k, v in elbow()])
    a = addresses()
    print(a.head(4).to_string(index=False))
    p = pca_digits()
    print("pca explained", np.round(p["explained"], 3),
          "total", round(float(p["explained"].sum()), 3))
    r = pca_reconstruction()
    print("reconstruction", {k: round(v, 3) for k, v in r["variance"].items()})
