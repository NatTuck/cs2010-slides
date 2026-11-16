"""Shared numbers for the data-analysis deck.

Every figure and every claim on a slide derives from load() here, so
`make check-figs` can recompute the exact numbers the slides quote and fail
loudly if the data and the deck disagree.

The data path comes from the DATA_CSV environment variable, falling back to
the canonical location on the instructor machine.
"""

import os

import pandas as pd

DEFAULT_CSV = "/home/nat/Documents/nyc-complaints/nyc-311-2025-november.csv"

PROBLEM = "Problem (formerly Complaint Type)"
DETAIL = "Problem Detail (formerly Descriptor)"

NOISE = "Noise - Residential"
HEAT = "HEAT/HOT WATER"

BIG_FIVE = ["BROOKLYN", "BRONX", "QUEENS", "MANHATTAN", "STATEN ISLAND"]


def data_path():
    return os.environ.get("DATA_CSV", DEFAULT_CSV)


def load():
    """Read the November 2025 extract and return (frame, stats dict)."""
    # encoding="latin-1": this export carries a few non-UTF-8 bytes — a
    # real-world reminder that files do not have to be polite.
    df = pd.read_csv(data_path(), low_memory=False, encoding="latin-1")

    created = pd.to_datetime(df["Created Date"], format="%m/%d/%Y %I:%M:%S %p")
    closed = pd.to_datetime(df["Closed Date"], format="%m/%d/%Y %I:%M:%S %p")
    elapsed = (closed - created).dt.total_seconds() / 3600.0

    s = {}
    s["rows"] = len(df)
    s["cols"] = df.shape[1]
    s["date_min"] = created.min()
    s["date_max"] = created.max()

    counts = df[PROBLEM].value_counts()
    s["top10"] = counts.head(10)
    s["n_problem_types"] = df[PROBLEM].nunique()

    s["borough_counts"] = df["Borough"].value_counts()
    s["unspecified_borough"] = int((df["Borough"] == "Unspecified").sum())

    # Hour-of-day profiles: the night complaint vs. the workday complaint.
    hour = created.dt.hour
    s["noise_by_hour"] = hour[df[PROBLEM] == NOISE].value_counts().sort_index()
    s["heat_by_hour"] = hour[df[PROBLEM] == HEAT].value_counts().sort_index()
    s["noise_peak_hour"] = int(s["noise_by_hour"].idxmax())
    s["heat_peak_hour"] = int(s["heat_by_hour"].idxmax())

    # Response time. Open cases have no Closed Date and must be excluded.
    closed_mask = closed.notna()
    s["open_rows"] = int((~closed_mask).sum())
    s["open_frac"] = float((~closed_mask).mean())
    s["median_hours_all"] = float(elapsed[closed_mask].median())
    med = elapsed[closed_mask].groupby(df.loc[closed_mask, "Agency"]).median()
    s["median_hours_by_agency"] = med
    s["slowest_agency"] = med.idxmax()
    s["slowest_agency_hours"] = float(med.max())

    # Per-borough top-3, for the "does it differ by borough?" figure.
    s["top3_names"] = list(counts.head(3).index)
    s["borough_top3"] = {
        b: df.loc[df["Borough"] == b, PROBLEM].value_counts()
        for b in BIG_FIVE
    }

    # The 10466 mystery: one address, a month's worth of noise calls.
    addr = df["Incident Address"].value_counts()
    s["top_addresses"] = addr.head(6)
    s["addr_655"] = int(addr.get("655 EAST  230 STREET", 0))
    zip_num = pd.to_numeric(df["Incident Zip"], errors="coerce")
    zip_mask = zip_num == 10466
    s["zip10466_rows"] = int(zip_mask.sum())
    s["zip10466_top_problem"] = df.loc[zip_mask, PROBLEM].value_counts().head(3)

    # Geo data for clustering (missing coordinates are dropped).
    geo = df[["Latitude", "Longitude"]].dropna()
    s["geo_rows"] = len(geo)
    s["geo"] = geo

    return df, s


if __name__ == "__main__":
    df, s = load()
    print(f"rows={s['rows']} cols={s['cols']}")
    print(f"range={s['date_min']} .. {s['date_max']}")
    print(f"problems={s['n_problem_types']}")
    print("top10:", dict(s["top10"]))
    print(f"noise peak hour={s['noise_peak_hour']}")
    print(f"heat  peak hour={s['heat_peak_hour']}")
    print(f"open={s['open_rows']} ({s['open_frac']:.3%})")
    print(f"median hours (all closed)={s['median_hours_all']:.1f}")
    print("median hours, selected agencies:")
    for a in ["NYPD", "HPD", "DSNY", "DOT", "DEP", "DOHMH"]:
        print(f"  {a:6s} {s['median_hours_by_agency'][a]:8.1f}h")
    print(f"slowest agency: {s['slowest_agency']} ({s['slowest_agency_hours']:.0f}h)")
    print("top addresses:", dict(s["top_addresses"]))
    print(f"zip 10466 rows={s['zip10466_rows']} addr 655={s['addr_655']}")
    print(f"geo rows={s['geo_rows']}")
