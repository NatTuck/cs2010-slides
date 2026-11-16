"""Generate every figure for the data-analysis deck from the real CSV.

All numbers come from stats.load(), so the figures cannot disagree with the
check-figs output or with the claims on the slides. Run from the deck root:

    python3 figs/makefigs.py

Writes standalone SVGs into figs/. Text is converted to paths so the SVGs
need no fonts from the page; the big scatter in fig-kmeans rasterizes its
points into the SVG so a 300k-row cloud stays a small file.
"""

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/.mplconfig")

import sys

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.size"] = 14

import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stats as st

FIGDIR = os.path.dirname(os.path.abspath(__file__))

RUST = "#7c2d12"
AMBER = "#b45309"
TEAL = "#0f766e"
PURPLE = "#6d28d9"
GRAY = "#6b7280"
PALETTE = [RUST, AMBER, TEAL, PURPLE, "#1d4ed8", "#be185d"]


def save(fig, name):
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, format="svg", bbox_inches="tight", transparent=True)
    plt.close(fig)
    print(f"wrote {name} ({os.path.getsize(path) // 1024} KB)")


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=GRAY)
    ax.spines["left"].set_color(GRAY)
    ax.spines["bottom"].set_color(GRAY)


def fig_top10(s):
    top = s["top10"][::-1]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    bars = ax.barh(range(len(top)), top.values, color=RUST, height=0.68)
    for y, v in enumerate(top.values):
        ax.text(v + 700, y, f"{v:,}", va="center", fontsize=12, color=GRAY)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels(top.index, fontsize=13)
    ax.set_xlim(0, top.max() * 1.14)
    ax.set_xlabel("complaints, November 2025", fontsize=13, color=GRAY)
    style(ax)
    ax.xaxis.label.set_color(GRAY)
    save(fig, "fig-top10.svg")


def fig_borough(s):
    names = s["top3_names"]
    pretty = {"HEAT/HOT WATER": "Heat / hot water",
              "Illegal Parking": "Illegal parking",
              "Noise - Residential": "Noise (residential)"}
    boroughs = list(s["borough_top3"].keys())
    x = np.arange(len(boroughs))
    width = 0.26
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for i, name in enumerate(names):
        vals = [int(s["borough_top3"][b].get(name, 0)) for b in boroughs]
        bars = ax.bar(x + (i - 1) * width, vals, width,
                      label=pretty.get(name, name), color=PALETTE[i])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 250, f"{v/1000:.0f}k",
                    ha="center", fontsize=11, color=GRAY)
    ax.set_xticks(x)
    ax.set_xticklabels([b.title() for b in boroughs], fontsize=13)
    ax.set_ylabel("complaints", fontsize=13, color=GRAY)
    ax.set_ylim(0, max(int(s["borough_top3"][b].get(n, 0))
                       for b in boroughs for n in names) * 1.18)
    ax.legend(frameon=False, fontsize=12, loc="upper right")
    style(ax)
    save(fig, "fig-borough.svg")


def fig_hours(s):
    hours = range(24)
    noise = s["noise_by_hour"].reindex(hours, fill_value=0)
    heat = s["heat_by_hour"].reindex(hours, fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.plot(hours, noise.values, color=RUST, lw=3, marker="o", ms=4,
            label="Noise — residential")
    ax.plot(hours, heat.values, color=TEAL, lw=3, marker="o", ms=4,
            label="Heat / hot water")
    ax.axvspan(22, 24, color=RUST, alpha=0.07)
    ax.axvspan(8, 12, color=TEAL, alpha=0.07)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("hour of day the complaint was made", fontsize=13, color=GRAY)
    ax.set_ylabel("complaints", fontsize=13, color=GRAY)
    ax.legend(frameon=False, fontsize=13)
    ax.annotate("peak: 10–11 pm", xy=(22, noise.loc[22]), xytext=(13.4, noise.max() * 0.92),
                fontsize=12, color=RUST)
    ax.annotate("peak: 9–11 am", xy=(9, heat.loc[9]), xytext=(0.6, heat.max() * 1.02),
                fontsize=12, color=TEAL)
    style(ax)
    save(fig, "fig-hours.svg")


def fig_response(s):
    agencies = ["NYPD", "HPD", "DSNY", "DEP", "DOT", "DOHMH"]
    med = s["median_hours_by_agency"]
    vals = [med[a] for a in agencies][::-1]
    labels = agencies[::-1]
    colors = [AMBER if a != "NYPD" else TEAL for a in labels]
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(range(len(vals)), vals, color=colors, height=0.62)
    for y, v in enumerate(vals):
        ax.text(v + 1.2, y, f"{v:.1f} h", va="center", fontsize=12, color=GRAY)
    ax.set_yticks(range(len(vals)))
    ax.set_yticklabels(labels, fontsize=13)
    ax.set_xlim(0, max(vals) * 1.16)
    ax.set_xlabel("median hours to close, complaints made in November 2025",
                  fontsize=13, color=GRAY)
    style(ax)
    save(fig, "fig-response.svg")


def fig_addresses(s):
    top = s["top_addresses"][::-1]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    colors = [RUST if a == "655 EAST  230 STREET" else "#d8cfc4" for a in top.index]
    ax.barh(range(len(top)), top.values, color=colors, height=0.66)
    for y, v in enumerate(top.values):
        ax.text(v + 180, y, f"{v:,}", va="center", fontsize=12, color=GRAY)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels([a.title() for a in top.index], fontsize=12)
    ax.set_xlim(0, top.max() * 1.16)
    ax.set_xlabel("complaints at one address, November 2025", fontsize=13, color=GRAY)
    style(ax)
    save(fig, "fig-addresses.svg")


def fig_kmeans(s, n_sample=60000, k=5, seed=42):
    geo = s["geo"]
    sample = geo.sample(n=min(n_sample, len(geo)), random_state=seed)
    km = KMeans(n_clusters=k, n_init=10, random_state=seed)
    labels = km.fit_predict(sample)
    order = np.argsort(np.bincount(labels))[::-1]
    remap = {old: new for new, old in enumerate(order)}
    labels = np.array([remap[l] for l in labels])

    fig, ax = plt.subplots(figsize=(7.6, 7.6))
    for c in range(k):
        m = labels == c
        ax.scatter(sample["Longitude"][m], sample["Latitude"][m], s=1.2,
                   color=PALETTE[c % len(PALETTE)], alpha=0.45, rasterized=True,
                   linewidths=0)
    centers = km.cluster_centers_[order]
    ax.scatter(centers[:, 1], centers[:, 0], marker="x", s=160, lw=3,
               color="#111111")
    ax.set_xlabel("longitude", fontsize=13, color=GRAY)
    ax.set_ylabel("latitude", fontsize=13, color=GRAY)
    ax.set_aspect(1.0 / np.cos(np.deg2rad(40.7)))
    ax.tick_params(labelbottom=False, labelleft=False)
    for side in ax.spines.values():
        side.set_visible(False)
    save(fig, "fig-kmeans.svg")


def main():
    _, s = st.load()
    fig_top10(s)
    fig_borough(s)
    fig_hours(s)
    fig_response(s)
    fig_addresses(s)
    fig_kmeans(s)
    print("done")


if __name__ == "__main__":
    main()
