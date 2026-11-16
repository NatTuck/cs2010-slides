"""Recompute every number the slides quote, and assert the load-bearing ones.

`make check-figs` runs this. If the data file changes (a new month, a
re-export), the asserts fail and the deck has to be re-checked against the
new numbers before it is shown.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stats as st

failures = []


def check(label, cond, detail=""):
    status = "ok " if cond else "FAIL"
    print(f"[{status}] {label} {detail}")
    if not cond:
        failures.append(label)


df, s = st.load()

check("row count", s["rows"] == 304905, f"rows={s['rows']}")
check("one month of data",
      s["date_min"].month == 11 and s["date_max"].month == 11
      and s["date_min"].year == 2025,
      f"{s['date_min']} .. {s['date_max']}")
check("top problem is HEAT/HOT WATER",
      s["top10"].index[0] == "HEAT/HOT WATER"
      and s["top10"].iloc[0] == 47946,
      f"{s['top10'].index[0]} = {s['top10'].iloc[0]}")
check("174 problem types", s["n_problem_types"] == 174,
      f"{s['n_problem_types']}")
check("noise peaks at night", s["noise_peak_hour"] >= 21,
      f"peak={s['noise_peak_hour']}:00")
check("heat peaks in the workday",
      8 <= s["heat_peak_hour"] <= 12, f"peak={s['heat_peak_hour']}:00")
check("open cases have no close time", 0 < s["open_frac"] < 0.03,
      f"{s['open_rows']} rows ({s['open_frac']:.2%})")
check("median close time is hours, not days", s["median_hours_all"] < 48,
      f"{s['median_hours_all']:.1f}h")
check("655 East 230 St is the outlier address", s["addr_655"] == 14362,
      f"{s['addr_655']} complaints")
check("zip 10466 spike exists", s["zip10466_rows"] > 15000,
      f"{s['zip10466_rows']} rows")
check("geo data mostly present", s["geo_rows"] > 300000,
      f"{s['geo_rows']}")

print()
print("headline numbers quoted on slides:")
print(f"  rows                       {s['rows']:,}")
print(f"  problem types              {s['n_problem_types']}")
print(f"  top 3                      {s['top3_names']}")
print(f"  unspecified borough rows   {s['unspecified_borough']}")
print(f"  open rows                  {s['open_rows']:,} ({s['open_frac']:.2%})")
print(f"  median hours to close      {s['median_hours_all']:.1f}")
for a in ["NYPD", "HPD", "DSNY", "DEP", "DOT", "DOHMH"]:
    print(f"  median hours, {a:5s}      {s['median_hours_by_agency'][a]:.1f}")
print(f"  slowest agency             {s['slowest_agency']} "
      f"({s['slowest_agency_hours']:.0f}h median)")
print(f"  655 EAST  230 STREET       {s['addr_655']:,} complaints "
      f"in zip 10466 ({s['zip10466_rows']:,} rows)")

if failures:
    print(f"\n{len(failures)} check(s) FAILED")
    sys.exit(1)
print("\nall checks passed")
