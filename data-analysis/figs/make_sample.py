"""Build data/311-sample.csv: 8 real rows, 7 columns, chosen to carry the
lecture's lessons (night noise, an open case with no Closed Date, an
Unspecified borough, the 655 E 230 St address)."""
import sys
sys.path.insert(0, "/home/nat/Shared/Teaching/2026-09/cs2010/cs2010-slides/data-analysis/figs")
import pandas as pd
import stats as st

df, _ = st.load()
COLS = ["Created Date", "Closed Date", "Agency",
        st.PROBLEM, "Incident Address", "Borough", "Status"]
P = st.PROBLEM


def pick(mask):
    sub = df.loc[mask, COLS + ["Unique Key"]]
    if len(sub) == 0:
        raise SystemExit(f"no rows for mask: {mask}")
    return sub.iloc[0]


rows = [
    # the famous address, late at night, noise
    pick((df["Incident Address"] == "655 EAST  230 STREET")
         & (df[P] == "Noise - Residential")
         & (df["Status"] == "Closed")),
    # a second noise row, different borough, small hours of the morning
    pick((df[P] == "Noise - Residential") & (df["Borough"] == "MANHATTAN")
         & (df["Status"] == "Closed")),
    # a case still IN PROGRESS (blank Closed Date) — the city's slow queue
    # is helicopter noise and trees; take a tree, parks dept, queens
    pick((df[P] == "Overgrown Tree/Branches") & (df["Agency"] == "DPR")
         & (df["Borough"] == "QUEENS") & (df["Status"] == "In Progress")),
    # heat complaint, housing agency
    pick((df[P] == "HEAT/HOT WATER") & (df["Agency"] == "HPD")
         & (df["Status"] == "Closed")),
    # parking, police
    pick((df[P] == "Illegal Parking") & (df["Agency"] == "NYPD")
         & (df["Borough"] == "BROOKLYN") & (df["Status"] == "Closed")),
    # street condition, transportation
    pick((df[P] == "Street Condition") & (df["Agency"] == "DOT")
         & (df["Status"] == "Closed")),
    # the weird borough
    pick(df["Borough"] == "Unspecified"),
    # blocked driveway, queens
    pick((df[P] == "Blocked Driveway") & (df["Borough"] == "QUEENS")
         & (df["Status"] == "Closed")),
    # staten island, sanitation-adjacent
    pick((df[P] == "Abandoned Vehicle") & (df["Borough"] == "STATEN ISLAND")
         & (df["Status"] == "Closed")),
]

sample = pd.DataFrame(rows)[COLS].sort_values("Created Date").reset_index(drop=True)
out = "/home/nat/Shared/Teaching/2026-09/cs2010/cs2010-slides/data-analysis/data/311-sample.csv"
sample.to_csv(out, index=False)
print(sample.to_string())
print("\nwrote", out)
print("open rows in sample:", (sample["Status"] == "Open").sum())
print("noise rows:", sample[P].eq("Noise - Residential").sum())
print("boroughs:", sorted(sample["Borough"].unique()))
