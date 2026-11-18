"""Build the small data files the deck ships from the big sources.

This is a one-off convenience, not part of `make figs`: the CSVs it writes are
committed, so the deck builds offline without the 258 MB 311 export or the
MovieLens zip. Run it from the deck root:

    python3 figs/make_data.py

The 311 source path can be overridden with `DATA_311=...`; the MovieLens
directory with `DATA_ML=...`.
"""

import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
DATA = os.path.join(DECK, "data")

SOURCE_311 = os.environ.get(
    "DATA_311", "/home/nat/Documents/nyc-complaints/nyc-311-2025-november.csv")
SOURCE_ML = os.environ.get("DATA_ML", "/tmp/native-meerkat-root/ml/ml-latest-small")

# The movies the recommendation example uses: popular and recognisable.
MOVIES = {
    1: "Toy Story (1995)",
    260: "Star Wars: A New Hope (1977)",
    296: "Pulp Fiction (1994)",
    318: "The Shawshank Redemption (1994)",
    356: "Forrest Gump (1994)",
    480: "Jurassic Park (1993)",
    527: "Schindler's List (1993)",
    593: "The Silence of the Lambs (1991)",
    2571: "The Matrix (1999)",
    2959: "Fight Club (1999)",
}


def make_311():
    cols = ["Created Date", "Borough", "Incident Address", "Latitude", "Longitude"]
    df = pd.read_csv(SOURCE_311, usecols=cols, encoding="latin-1")
    created = pd.to_datetime(df["Created Date"], format="%m/%d/%Y %I:%M:%S %p",
                             errors="coerce")
    daily = created.dt.date.value_counts().sort_index()
    out = pd.DataFrame({
        "date": [d.isoformat() for d in daily.index],
        "complaints": daily.to_numpy(),
    })
    out["weekday"] = pd.to_datetime(out["date"]).dt.day_name()
    out.to_csv(os.path.join(DATA, "311-daily.csv"), index=False)
    print(f"311-daily.csv: {len(out)} days")

    geo = df.dropna(subset=["Latitude", "Longitude"]).copy()
    top = geo["Incident Address"].value_counts().index[0]
    sample = geo.sample(4000, random_state=0)
    # Make sure the famous address is in the sample, so the anomaly figure
    # has something real to point at.
    if top not in set(sample["Incident Address"]):
        sample = pd.concat([sample, geo[geo["Incident Address"] == top].head(1)])
    sample = sample.rename(columns={
        "Incident Address": "address",
        "Latitude": "lat",
        "Longitude": "lon",
        "Borough": "borough",
    })[["lat", "lon", "borough", "address"]]
    sample.to_csv(os.path.join(DATA, "311-geo.csv"), index=False)
    print(f"311-geo.csv: {len(sample)} points; top address {top!r}")

    addresses = df["Incident Address"].value_counts().head(20)
    pd.DataFrame({"address": addresses.index,
                  "complaints": addresses.to_numpy()}).to_csv(
        os.path.join(DATA, "311-addresses.csv"), index=False)
    print(f"311-addresses.csv: top {len(addresses)} addresses")


def make_ratings():
    ratings = pd.read_csv(os.path.join(SOURCE_ML, "ratings.csv"))
    ratings = ratings[ratings["movieId"].isin(MOVIES)]
    ratings["title"] = ratings["movieId"].map(MOVIES)
    counts = ratings.groupby("userId").size().sort_values(ascending=False)
    pool = counts[(counts >= 5) & (counts <= 9)].index
    users = pd.Series(pool).sample(24, random_state=0).to_numpy()
    sub = ratings[ratings["userId"].isin(users)].copy()
    sub = sub.rename(columns={"userId": "user", "movieId": "movie"})
    sub = sub[["user", "movie", "title", "rating"]]
    sub.to_csv(os.path.join(DATA, "ratings.csv"), index=False)
    matrix = sub.pivot(index="title", columns="user", values="rating")
    print(f"ratings.csv: {len(sub)} ratings, {len(users)} users, "
          f"{len(MOVIES)} movies, {matrix.notna().sum().sum()} cells, "
          f"{matrix.isna().sum().sum()} holes")


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    make_311()
    make_ratings()
