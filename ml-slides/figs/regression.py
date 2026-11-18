"""Regression, overfitting, and forecasting: the numbers for Part I.

Two datasets, each doing one job:

- `data/tips.csv` (244 restaurant bills) is the regression example. It is
  small, clean, and has an obvious question: how much does the tip grow with
  the bill?
- `data/311-daily.csv` (30 days of complaints) is the forecasting example.
  It has a weekly rhythm, which is exactly what a calendar feature is for.
"""

import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
DATA = os.path.join(DECK, "data")


def tips():
    df = pd.read_csv(os.path.join(DATA, "tips.csv"))
    X = df[["total_bill"]].to_numpy(dtype=float)
    y = df["tip"].to_numpy(dtype=float)
    model = LinearRegression().fit(X, y)
    pred = model.predict(X)
    mean = np.full_like(y, y.mean())
    return {
        "df": df, "X": X[:, 0], "y": y,
        "model": model,
        "slope": float(model.coef_[0]),
        "intercept": float(model.intercept_),
        "pred": pred,
        "r2": float(r2_score(y, pred)),
        "rmse": float(mean_squared_error(y, pred) ** 0.5),
        "mean_rmse": float(mean_squared_error(y, mean) ** 0.5),
        "mean": float(y.mean()),
    }


def poly():
    """A made-up curve, so the three fits are easy to see."""
    rng = np.random.default_rng(3)
    x = np.sort(rng.uniform(0, 1, 36))
    y = np.sin(2 * np.pi * x) + rng.normal(0, 0.16, len(x))
    xtr, xte, ytr, yte = train_test_split(
        x, y, test_size=0.3, random_state=0)
    grid = np.linspace(0, 1, 400)
    out = {"train_x": xtr, "train_y": ytr, "test_x": xte, "test_y": yte,
           "grid": grid, "fits": {}}
    for deg in (1, 3, 15):
        model = make_pipeline(PolynomialFeatures(deg), LinearRegression())
        model.fit(xtr[:, None], ytr)
        out["fits"][deg] = {
            "pred": model.predict(grid[:, None]),
            "train_rmse": float(mean_squared_error(
                ytr, model.predict(xtr[:, None])) ** 0.5),
            "test_rmse": float(mean_squared_error(
                yte, model.predict(xte[:, None])) ** 0.5),
        }
    return out


def airline():
    df = pd.read_csv(os.path.join(DATA, "airline.csv"))
    df.columns = ["month", "passengers"]
    df["month"] = pd.to_datetime(df["month"] + "-01")
    return df


def forecast():
    """A trend, a seasonal naive, and a trend plus the calendar."""
    df = airline()
    y = df["passengers"].to_numpy(dtype=float)
    months = df["month"].dt.month.to_numpy()
    hold = 12
    train, test = y[:-hold], y[-hold:]

    # same month last year
    seasonal = y[:-hold][-hold:]

    # a straight line through time
    t = np.arange(len(train))
    trend_model = LinearRegression().fit(t[:, None], train)
    trend = trend_model.predict(np.arange(len(train), len(y))[:, None])

    # the trend plus eleven month dummies
    def design(start, n):
        tt = np.arange(start, start + n)
        mm = months[start:start + n]
        return np.column_stack([tt] + [(mm == m).astype(int)
                                       for m in range(2, 13)])

    calendar_model = LinearRegression().fit(design(0, len(train)), train)
    calendar = calendar_model.predict(design(len(train), hold))

    return {
        "df": df, "y": y, "train": train, "test": test,
        "seasonal": seasonal, "trend": trend, "calendar": calendar,
        "seasonal_mae": float(mean_absolute_error(test, seasonal)),
        "trend_mae": float(mean_absolute_error(test, trend)),
        "calendar_mae": float(mean_absolute_error(test, calendar)),
        "monthly": df.groupby(df["month"].dt.month)["passengers"].mean(),
        "hold": hold,
    }


if __name__ == "__main__":
    t = tips()
    print(f"tips: slope {t['slope']:.3f}, intercept {t['intercept']:.3f}, "
          f"R2 {t['r2']:.3f}, RMSE {t['rmse']:.3f}, "
          f"mean RMSE {t['mean_rmse']:.3f}")
    p = poly()
    for d, f in p["fits"].items():
        print(f"poly {d}: train {f['train_rmse']:.3f} test {f['test_rmse']:.3f}")
    f = forecast()
    print(f"forecast: trend MAE {f['trend_mae']:.1f}, "
          f"seasonal MAE {f['seasonal_mae']:.1f}, "
          f"calendar MAE {f['calendar_mae']:.1f}")
