# CS 2010 — LAB: A Month of New York Complaining

This is the same-afternoon lab for the lecture **A Month of New York
Complaining**. Same file, new questions. The lecture demonstrated the
techniques; here you apply them to slices it did not touch.

The working loop from the end of the lecture is the whole method:

> **Ask** (your LLM, naming file, columns, goal) → **Run** → **Verify**
> with an independent count. Every headline number in your report gets
> computed twice, two different ways.

## What you need

- This file
- The data: **`nyc-311-2025-november.csv.gz`** (39 MB) — download it from
  the course page: <TODO(nat): paste URL>
- `data/311-sample.csv` — nine real rows from the 311 file, seven columns,
  with the lint left in (a blank Closed Date, a blank address, an
  Unspecified borough). Copy it into your working directory.
- A free Census API key (Task 3) — sign up at
  <https://api.census.gov/data/key_signup.html>, or use the class key.
  Treat it like any other API key: **never commit it to git.**
- About 90 minutes

Python is the reference path (`python3-pandas`, `python3-matplotlib`);
every task has an R equivalent (`r-cran-readr`, `r-cran-dplyr`,
`r-cran-ggplot2`). Use whichever you like — or both, once each.

---

## Setup

1. Make a working directory, put the two CSVs in it, `cd` into it, and
   start a git repo. Work in small committed steps.

2. Install the tools if your machine lacks them:

   ```
   sudo apt install python3-pandas python3-matplotlib
   ```

3. You do **not** need to unzip the data — `pd.read_csv` and
   `read_csv` both read `.gz` directly. (`gunzip` works too.)

4. Load the file and print its shape. If you hit a Unicode error,
   remember the lecture: this export is not quite UTF-8.

---

## Task 1 — First look (10 min)

Write a short script that answers, with numbers printed:

1. How many rows and columns?
2. How many distinct values does `Problem (formerly Complaint Type)` have?
3. What are the earliest and latest `Created Date` values? (They are text.
   Parse them before you compare.)
4. How many rows have no `Closed Date`, and what `Status` values do they
   carry?

**Verify every answer a second way** — e.g., the row count by both the
library and `zcat file.csv.gz | wc -l`; the open count by filtering on
`Closed Date` being empty. Write both answers next to each other in a
comment. If they disagree, find out why before moving on — that is the
whole skill.

---

## Task 2 — A borough's profile (15 min)

Pick one of the five boroughs — any of them. Dart throw, alphabetical,
most populous: your call. You are a reporter, not a resident; nobody in
this room lives in the dataset, and that is fine.

1. What are its **top 5** complaints, with counts and as a *share* of the
   borough's total?
2. Make a bar chart of its top 10 and save it as
   `fig-borough-<yours>.png`. Label the axes like a human will read them.
3. Pick a second borough. In 3–5 sentences: what is different, and what
   hypothesis explains it? ("Hypothesis", not "fact" — the data cannot
   prove the why.)

**Watch for:** the lecture's address trap. Counts measure *calls*, not
*people*. If one address dominates your top complaint, say so.

---

## Task 3 — Apples to apples: complaints per 1,000 residents (25 min)

Brooklyn filed the most complaints in November. Does that mean Brooklyn
complains the most? Only if the boroughs are the same size — and they are
not. Raw counts flatter big boroughs. Fix it.

### 3a — Pull the populations from the Census API

New York's five boroughs are five counties. Fetch their 2020 census
populations with one API call:

```
https://api.census.gov/data/2020/dec/pl?get=NAME,P1_001N&for=county:*&in=state:36&key=YOUR_KEY
```

(`P1_001N` is total population; `state:36` is New York; `county:*` asks
for every county.) Fetch it with `curl`, `requests`, or `httr` — your
call, and a translation request if you want it in the other language.

The five you want, by FIPS code:

| Borough | County | FIPS |
|---|---|---|
| Bronx | Bronx County | 36005 |
| Brooklyn | Kings County | 36047 |
| Manhattan | New York County | 36061 |
| Queens | Queens County | 36081 |
| Staten Island | Richmond County | 36085 |

**Sanity check before you go on:** your five numbers should add up to
roughly 8.8 million. If they do not, you fetched the wrong column or the
wrong counties. This check exists because APIs answer exactly the question
asked — including the wrong one.

### 3b — Join and normalize

1. Make a two-column table: `Borough`, `population`.
2. **Join** it to your November complaint counts on `Borough`. (This is a
   new verb, and the reason keys exist: two tables, one shared column.)
   Drop or set aside the 196 rows where `Borough` is `Unspecified` — they
   have no population to normalize against; note that you did it.
3. Compute **complaints per 1,000 residents** for each borough.
4. Make the same bar chart as Task 2, now per 1,000. Save as
   `fig-borough-per1000.png`.

### 3c — Write it up

In 3–5 sentences: did any borough's rank change between the raw-count
chart and the per-1,000 chart? Which one, and what explains it? (Think
about what kind of place each borough is before you speculate about its
people.)

**Verify:** recompute one borough's per-1,000 figure with a plain
calculator from the two raw numbers, and comment it next to the code.

---

## Task 4 — Night and day (15 min)

1. Parse `Created Date` and count complaints by **hour of day** for **two**
   problem types that you predict will have different rhythms.
2. Plot both on one chart (lines, not bars) and save it as
   `fig-hours.png`.
3. Under the chart, state your claim in two sentences, including the two
   peak hours as numbers. Then check: does your claim survive if you split
   by borough? (One borough is enough.)

**Verify:** your plotted peak hour must match `value_counts()`/`table()`
output for the same filtered data. The LLM will happily plot a pretty
chart from unparsed text dates — the failure is silent and the chart still
looks nice. Check the dtype.

---

## Task 5 — Response times (15 min)

1. Compute **median hours from created to closed, by agency**, for the six
   agencies with the most complaints. Handle the open cases *explicitly*:
   filter them out where a reader can see it, and state how many you
   dropped.
2. Which **single complaint** created in November took the longest to
   close? What type was it, and how many days?
3. For that agency, compare the mean and the median. In 2–3 sentences,
   explain what the gap between them tells you, using that longest case as
   evidence.

**Verify:** recompute one agency's median using a different route (e.g.,
`numpy` instead of a `groupby`, or a spreadsheet on a small exported
slice). Same number?

---

## Task 6 — Data detective (15 min)

Find **one anomaly** in the file and chase it. The lecture's example was an
address in zip 10466 with 14,362 complaints in 30 days. Yours should be a
different one — candidates to seed your search:

- an address, zip, or street with a suspiciously concentrated count
- what the 196 `Unspecified`-borough rows have in common
- complaints with coordinates that make no geographic sense
- a problem type that appears in only one borough, and why that might be

Write five sentences: what you found, the three queries that chased it,
and your verdict — real phenomenon, data artifact, or "cannot tell from
this file alone" (a legitimate, often correct answer).

---

## Bonus — Cluster the city (if time remains)

1. Drop rows with missing coordinates, sample ~50,000 rows, and run
   k-means with k = 5 on (Latitude, Longitude).
2. Plot the points colored by cluster; save as `fig-kmeans.png`.
3. Cross-tabulate **cluster × Borough**. The clusters were found from
   coordinates alone — how well do they recover the boroughs? One
   paragraph.

---

## Deliverable

A `report.md` in your git repo containing:

- your code (inline or as linked files)
- the figures from Tasks 2–5 (and the bonus if you did it)
- every headline number **verified by a second method** — leave the
  two-ways comments in
- a short "LLM use" note: what you asked, what it got wrong, how you
  caught it
- no API keys in the repo (read yours from an environment variable)

The rubric cares about the **verify** column of every table and the
quality of your Task 3 and Task 6 prose — not about finding anything
dramatic.
