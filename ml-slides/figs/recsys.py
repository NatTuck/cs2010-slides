"""A tiny recommender: the numbers for Part V.

The data is a 10-movie x 24-user slice of MovieLens, with 91 of the 240
cells missing. The method is user-user collaborative filtering: find the
users whose ratings look most like yours, and let them vote on the movie you
have not seen.

The example hides user 215's rating of Fight Club, predicts it from the
neighbours, and then compares the prediction with the answer.
"""

import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
DATA = os.path.join(DECK, "data")

TARGET_USER = 215
TARGET_MOVIE = 2959  # Fight Club (1999)


def load():
    ratings = pd.read_csv(os.path.join(DATA, "ratings.csv"))
    matrix = ratings.pivot(index="movie", columns="user", values="rating")
    titles = (ratings.drop_duplicates("movie")
              .set_index("movie")["title"])
    return ratings, matrix, titles


def similar_users(matrix, user, movie, min_shared=3):
    """Cosine similarity on the movies both users rated, minus the target."""
    out = []
    a = matrix[user]
    for other in matrix.columns:
        if other == user:
            continue
        b = matrix[other]
        shared = a.notna() & b.notna()
        shared.loc[movie] = False
        if shared.sum() < min_shared:
            continue
        av = a[shared] - a[shared].mean()
        bv = b[shared] - b[shared].mean()
        den = np.sqrt((av ** 2).sum() * (bv ** 2).sum())
        if den == 0:
            continue
        out.append((int(other), float((av * bv).sum() / den),
                    matrix.loc[movie, other]))
    return sorted(out, key=lambda row: -row[1])


K_NEIGHBOURS = 5


def predict(matrix, user, movie, k=K_NEIGHBOURS):
    """The weighted average over the k most similar users who rated the film.

    Only the top k are used, so the five rows printed on the slide are the
    five the arithmetic actually adds up -- the example has to reproduce.
    """
    neighbours = [(u, s, r) for u, s, r in similar_users(matrix, user, movie)
                  if not np.isnan(r) and s > 0]
    top = neighbours[:k]
    num = sum(s * r for _, s, r in top)
    den = sum(s for _, s, _ in top)
    return (num / den if den else float("nan")), neighbours


def predict_all(matrix, user):
    out = {}
    for movie in matrix.index:
        value, _ = predict(matrix, user, movie)
        out[int(movie)] = value
    return out


def example():
    _, matrix, titles = load()
    prediction, neighbours = predict(matrix, TARGET_USER, TARGET_MOVIE)
    actual = float(matrix.loc[TARGET_MOVIE, TARGET_USER])
    voted = [(u, s, float(r)) for u, s, r in neighbours
             if not np.isnan(r) and s > 0]
    return {
        "matrix": matrix, "titles": titles,
        "user": TARGET_USER, "movie": TARGET_MOVIE,
        "title": titles[TARGET_MOVIE],
        "actual": actual, "prediction": float(prediction),
        "neighbours": voted[:5],
        "predictions": predict_all(matrix, TARGET_USER),
    }


if __name__ == "__main__":
    _, matrix, titles = load()
    print("matrix", matrix.shape, "filled", int(matrix.notna().sum().sum()),
          "holes", int(matrix.isna().sum().sum()))
    e = example()
    print(f"{e['title']}: actual {e['actual']}, predicted "
          f"{e['prediction']:.2f}")
    for u, s, r in e["neighbours"]:
        print(f"  user {u}: similarity {s:.2f}, rating {r}")
    print("predictions:", {titles[m]: round(v, 2)
                           for m, v in sorted(e["predictions"].items(),
                                              key=lambda kv: -kv[1])})
