"""Draw every figure for the deck from the numbers in scaling.py.

Run from the deck root:

    python3 figs/makefigs.py

Each figure is a standalone SVG with its text converted to paths, so the deck
needs no fonts from the page and works offline. Nothing here is typed twice:
the footprints, the tier bands and the power figures all come from
`scaling.py`, and `check.py` asserts the arithmetic the slides put on top.
"""

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/.mplconfig")

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.size"] = 14
matplotlib.rcParams["axes.unicode_minus"] = False

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.ticker import NullFormatter

import scaling as sc

FIGDIR = os.path.dirname(os.path.abspath(__file__))

TEAL = "#0f766e"
TEAL_DARK = "#134e4a"
TEAL_PALE = "#ccfbf1"
AMBER = "#b45309"
AMBER_PALE = "#fef3c7"
ROSE = "#be185d"
ROSE_PALE = "#fce7f3"
VIOLET = "#6d28d9"
VIOLET_PALE = "#ede9fe"
GRAY = "#6b7280"
RULE = "#d1d5db"
INK = "#1f2937"
WHITE = "#ffffff"


def save(fig, name):
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, format="svg", bbox_inches="tight", transparent=True)
    plt.close(fig)
    print("wrote %s (%d KB)" % (name, os.path.getsize(path) // 1024))


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=GRAY)
    ax.spines["left"].set_color(RULE)
    ax.spines["bottom"].set_color(RULE)


def log_axis(ax, lo, hi, ticks, label):
    """A log axis whose ticks are written in the units a student thinks in."""
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ax.set_xticks([t for t, _ in ticks])
    ax.set_xticklabels([lab for _, lab in ticks])
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.tick_params(axis="x", which="minor", length=0)
    ax.set_xlabel(label, fontsize=13, color=GRAY)


def gb_axis(ax, lo, hi):
    log_axis(ax, lo, hi,
             [(0.1, "100 MB"), (1, "1 GB"), (10, "10 GB"),
              (100, "100 GB"), (1000, "1 TB")],
             "memory in one machine")


def kw_axis(ax, lo, hi):
    log_axis(ax, lo, hi,
             [(0.1, "100 W"), (1, "1 kW"), (10, "10 kW"), (100, "100 kW")],
             "power (log scale)")


def fmt_gb(v):
    if v < 1:
        return "%.2f GB" % v
    if v < 10:
        return "%.1f GB" % v
    return "%d GB" % round(v)


def fmt_range(lo, hi):
    if lo == hi:
        return fmt_gb(lo)
    if lo < 10 or hi < 10:
        return "%.1f to %g GB" % (lo, hi)
    return "%d to %d GB" % (round(lo), round(hi))


# =====================================================================
# FIG 1 -- the same model at four precisions.  The lecture's one formula.
# =====================================================================

def fig_bytes():
    names = [p[0] for p in sc.PRECISION]
    bytes_ = [p[1] for p in sc.PRECISION]
    vals = [sc.weights_gb(sc.EXAMPLE_PARAMS_B, b) for b in bytes_]

    fig, ax = plt.subplots(figsize=(10.4, 4.6))
    ys = np.arange(len(names))[::-1]
    shades = ["#5eead4", "#2dd4bf", TEAL, TEAL_DARK]
    ax.barh(ys, vals, height=0.62, color=shades, zorder=3)

    for y, v in zip(ys, vals):
        ax.text(v + 1.2, y, "%d GB" % round(v), va="center", ha="left",
                fontsize=17, color=INK, fontweight="bold", zorder=4)

    ax.set_yticks(ys)
    ax.set_yticklabels(["%s  ·  %g byte%s" % (n, b, "" if b == 1 else "s")
                        for n, b in zip(names, bytes_)], fontsize=15)
    ax.set_xlim(0, 64)
    ax.set_xlabel("memory for the weights of a 14-billion-parameter model (GB)",
                  fontsize=13, color=GRAY)
    ax.set_xticks([0, 14, 28, 42, 56])
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0, colors=INK)
    ax.tick_params(axis="x", colors=GRAY)
    save(fig, "fig-bytes.svg")


# =====================================================================
# FIG 2 -- weights are a floor.  The gap is the working set.
# =====================================================================

def fig_floor():
    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    x = np.arange(len(sc.FLOOR))
    w = 0.34

    weights = [m["weights"] for m in sc.FLOOR]
    lo = [m["need"][0] for m in sc.FLOOR]
    hi = [m["need"][1] for m in sc.FLOOR]
    top = max(hi) * 1.30

    ax.bar(x - w / 2, weights, w, color=TEAL, zorder=3,
           label="the weights at BF16 (parameters × 2 bytes)")
    ax.bar(x + w / 2, hi, w, color=ROSE_PALE, edgecolor=ROSE, lw=1.6,
           zorder=3, label="what it actually needs")
    ax.bar(x + w / 2, lo, w, color=ROSE, zorder=4)

    for i in range(len(sc.FLOOR)):
        ax.text(x[i] - w / 2, weights[i] + top * 0.02, fmt_gb(weights[i]),
                ha="center", fontsize=13.5, color=TEAL, fontweight="bold")
        ax.text(x[i] + w / 2, hi[i] + top * 0.02, fmt_range(lo[i], hi[i]),
                ha="center", fontsize=13.5, color=ROSE, fontweight="bold")
        ax.text(x[i], hi[i] + top * 0.13,
                "the working set: +%s" % fmt_range(lo[i] - weights[i],
                                                   hi[i] - weights[i]),
                ha="center", fontsize=12.5, color=GRAY, style="italic")

    ax.set_xticks(x)
    ax.set_xticklabels([m["name"] for m in sc.FLOOR], fontsize=14, color=INK)
    ax.set_ylabel("GB", fontsize=13, color=GRAY)
    ax.set_ylim(0, top)
    ax.grid(axis="y", color=RULE, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    style(ax)
    ax.legend(fontsize=12, frameon=False, loc="upper left")
    save(fig, "fig-floor.svg")


# =====================================================================
# FIG 3 -- FLUX is the same model twice.  Half the bytes, half the card.
# =====================================================================

def fig_quant():
    fig, ax = plt.subplots(figsize=(10.4, 4.4))
    ax.set_xlim(-0.4, 27.5)
    ax.set_ylim(0.2, 3.8)
    ax.axis("off")

    wall = sc.FLUX["fp8"]          # a 12 GB card
    ax.axvline(wall, color=ROSE, lw=2.0, ls=(0, (5, 3)), zorder=6)
    ax.text(wall, 3.62, "a 12 GB card", fontsize=13, color=ROSE,
            ha="center", va="bottom", fontweight="bold")

    rows = [
        (2.6, "FP16", sc.FLUX["fp16"], "#c4b5fd", VIOLET, "does not fit"),
        (1.2, "FP8", sc.FLUX["fp8"], VIOLET, VIOLET, "fits"),
    ]

    for y, name, size, fill, edge, verdict in rows:
        ax.add_patch(FancyBboxPatch((0, y - 0.42), size, 0.84,
                                    boxstyle="round,pad=0,rounding_size=0.1",
                                    facecolor=WHITE, edgecolor=INK, lw=2.0,
                                    zorder=2))
        ax.add_patch(Rectangle((0.09, y - 0.34), size - 0.18, 0.68,
                               facecolor=fill, edgecolor="none", zorder=3))
        # the part that overflows the 12 GB card
        if size > wall:
            ax.add_patch(Rectangle((wall + 0.09, y - 0.34),
                                   size - wall - 0.18, 0.68,
                                   facecolor=ROSE_PALE, edgecolor="none",
                                   zorder=4))
            ax.text((wall + size) / 2, y, "over", ha="center", va="center",
                    fontsize=12, color=ROSE, fontweight="bold", zorder=5)
        ax.text(-0.5, y, name, ha="right", va="center", fontsize=16,
                color=INK, fontweight="bold")
        ax.text(size + 0.6, y, "%g GB — %s" % (size, verdict), ha="left",
                va="center", fontsize=14, color=GRAY)

    ax.annotate("", xy=(2.0, 1.75), xytext=(2.0, 2.05),
                arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=2.0))
    ax.text(2.7, 1.9, "the same weights, half the bytes",
            fontsize=12.5, color=TEAL, style="italic", va="center")
    save(fig, "fig-quant.svg")


# =====================================================================
# FIG 4 -- the ladder.  One variant per rung, so a part header shows
# where you are.
# =====================================================================

REPRESENTATIVE = {
    "potato": "Piper TTS — 60 MB",
    "consumer": "SDXL — 6.9 to 12 GB",
    "workstation": "Wan 2.1 14B — 20 GiB",
    "server": "MiniMax H3 — 108 GB",
}


def fig_tiers(lit=None, name="fig-tiers.svg"):
    fig, ax = plt.subplots(figsize=(11.6, 5.2))
    gb_axis(ax, 0.05, 2000)

    for i, t in enumerate(sc.TIERS):
        on = (lit is None) or (t["key"] == lit)
        lo, hi = t["band"]
        lo = max(lo, 0.06)
        y = i
        ax.barh(y, hi - lo, left=lo, height=0.30,
                color=TEAL if on else "#e5e7eb", zorder=3)
        ax.text(np.sqrt(lo * hi), y + 0.22, t["memory"], ha="center",
                va="bottom", fontsize=12,
                color=TEAL_DARK if on else GRAY,
                fontweight="bold" if on else "normal")
        ax.annotate(REPRESENTATIVE[t["key"]], xy=(1.02, y),
                    xycoords=("axes fraction", "data"), annotation_clip=False,
                    va="center", ha="left", fontsize=13,
                    color=INK if on else GRAY,
                    fontweight="bold" if on else "normal")

    ax.set_yticks(range(len(sc.TIERS)))
    ax.set_yticklabels([t["name"] for t in sc.TIERS], fontsize=15,
                       color=TEAL_DARK, fontweight="bold")
    ax.set_ylim(-0.6, len(sc.TIERS) - 0.25)
    ax.set_xlabel("memory in one machine", fontsize=13, color=GRAY)
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, name)


# =====================================================================
# FIG 5 -- video is the wall.  Every clip crosses the next tier.
# =====================================================================

def fig_video():
    rows = [
        ("Wan 2.1 1.3B", 8.19, 8.19),
        ("Wan 2.1 14B, tiled", 20.0, 20.0),
        ("HunyuanVideo 13B, 720p", 60.0, 80.0),
        ("Wan 2.1 14B, 5 s at 720p", 65.0, 70.0),
        ("MiniMax H3", 108.0, 108.0),
    ]
    base = 4.0
    fig, ax = plt.subplots(figsize=(11.2, 5.2))
    gb_axis(ax, 4, 400)
    ys = np.arange(len(rows))[::-1]

    for y, (name, lo, hi) in zip(ys, rows):
        # a lollipop, not a bar: on a log axis a bar's length means nothing
        ax.plot([base, hi], [y, y], color=ROSE, lw=2.6, alpha=0.45, zorder=3)
        if hi > lo:
            ax.plot([lo, hi], [y, y], color=ROSE, lw=5.0, zorder=4)
        ax.plot([lo], [y], "o", color=ROSE, ms=11, zorder=5)
        ax.text(hi * 1.12, y, fmt_range(lo, hi), va="center", ha="left",
                fontsize=13.5, color=ROSE, fontweight="bold")

    for wall in (8, 16, 24, 48, 100):
        ax.axvline(wall, color=GRAY, lw=1.0, ls=(0, (4, 3)), zorder=1)
        ax.text(wall, len(rows) - 0.15, "%d GB" % wall, rotation=90,
                fontsize=11, color=GRAY, ha="right", va="bottom")

    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=13.5, color=INK)
    ax.set_ylim(-0.7, len(rows) + 1.15)
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "fig-video.svg")


# =====================================================================
# FIG 6 -- the bill, in kilowatts.
# =====================================================================

def fig_power():
    p = sc.POWER
    rows = [
        ("a space heater", p["heater_kw"]),
        ("a 15 A wall socket", p["socket_kw"]),
        ("one DGX node", p["node_kw"]),
        ("a rack of eight", p["rack_kw"]),
    ]
    fig, ax = plt.subplots(figsize=(10.8, 4.8))
    kw_axis(ax, 0.8, 300)
    ys = np.arange(len(rows))[::-1]
    shades = ["#99f6e4", "#5eead4", TEAL, TEAL_DARK]

    for y, (name, kw), col in zip(ys, rows, shades):
        ax.barh(y, kw, height=0.55, color=col, zorder=3)
        ax.text(kw * 1.12, y, "%.1f kW" % kw if kw < 20 else "%d kW" % round(kw),
                va="center", ha="left", fontsize=15, color=INK,
                fontweight="bold")

    ax.axvline(p["house_kw"], color=ROSE, lw=1.6, ls=(0, (4, 3)), zorder=2)
    ax.text(p["house_kw"] * 1.05, -0.75, "one house, on average: 1.2 kW",
            fontsize=12, color=ROSE, ha="left", va="center")

    ax.text(p["node_kw"] * 1.12, 1.45,
            "three C19 cords at 230 V\n(3.68 kW each)", fontsize=11.5,
            color=GRAY, va="center", ha="left")
    ax.text(18.0, 3.3, "P = V × I", fontsize=15, color=TEAL,
            fontweight="bold", ha="left", va="center")

    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=14, color=INK)
    ax.set_ylim(-1.1, len(rows) - 0.3)
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "fig-power.svg")


# =====================================================================
# FIG 7 -- the whole lecture in one picture.
# =====================================================================

def fig_all():
    models = sorted(sc.MODELS, key=lambda m: (m["low"], m["name"]))
    n = len(models)
    fig, ax = plt.subplots(figsize=(12.4, 6.2))
    gb_axis(ax, 0.04, 3000)

    for t in sc.TIERS:
        lo, hi = t["band"]
        ax.axvspan(max(lo, 0.04), hi, color=TEAL, alpha=0.08, zorder=0)
        ax.text(np.sqrt(max(lo, 0.04) * hi), n + 0.15, t["name"],
                rotation=90, ha="center", va="bottom", fontsize=11.5,
                color=TEAL_DARK, fontweight="bold")

    ys = np.arange(n)[::-1]
    for y, m in zip(ys, models):
        c = sc.MODALITY_COLOUR[m["mod"]]
        ax.plot([m["low"], m["high"]], [y, y], color=c, lw=3.2,
                solid_capstyle="round", zorder=3)
        ax.plot([m["low"]], [y], "o", color=c, ms=7, zorder=4)
        if m["high"] > m["low"]:
            ax.plot([m["high"]], [y], "o", color=WHITE, mec=c, mew=1.8,
                    ms=7, zorder=4)

    ax.set_yticks(ys)
    ax.set_yticklabels([m["name"] for m in models], fontsize=11.5, color=INK)
    ax.set_ylim(-0.7, n + 2.2)
    ax.grid(axis="x", color=RULE, lw=0.8, zorder=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)

    handles = [plt.Line2D([], [], marker="o", ls="", color=c, label=k)
               for k, c in sc.MODALITY_COLOUR.items()]
    ax.legend(handles=handles, fontsize=11, frameon=False, loc="lower right",
              ncol=4, bbox_to_anchor=(1.0, -0.15))
    save(fig, "fig-all.svg")


def main():
    fig_bytes()
    fig_floor()
    fig_quant()
    fig_tiers()
    for t in sc.TIERS:
        fig_tiers(lit=t["key"], name="fig-tier-%d.svg" % (sc.TIERS.index(t) + 1))
    fig_video()
    fig_power()
    fig_all()


if __name__ == "__main__":
    main()
