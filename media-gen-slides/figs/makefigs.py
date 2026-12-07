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
    if os.environ.get("FIG_PNG"):
        fig.savefig(os.path.join(os.environ["FIG_PNG"],
                                 os.path.basename(path)[:-4] + ".png"),
                    format="png", dpi=110, bbox_inches="tight",
                    facecolor="white")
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



# =====================================================================
# Drawing helpers for the pipeline diagrams.  These figures are graphs,
# not charts: boxes, arrows, and one number per arrow.
# =====================================================================

DASHED = (0, (4, 3))


def box(ax, x, y, w, h, text, face=WHITE, edge=INK, color=INK, fs=12,
        bold=False, lw=1.6, ls="solid"):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor=face, edgecolor=edge, lw=lw,
                                linestyle=ls, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=color,
            fontweight="bold" if bold else "normal", zorder=4,
            linespacing=1.35)


def arrow(ax, x0, y0, x1, y1, color=GRAY, lw=1.6, ls="solid", rad=0.0):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                linestyle=ls, shrinkA=0, shrinkB=0,
                                connectionstyle="arc3,rad=%g" % rad),
                zorder=2)


# =====================================================================
# FIG 8 -- the skeleton every pipeline shares.
# =====================================================================

def fig_pipeline():
    fig, ax = plt.subplots(figsize=(12.8, 5.0))
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    y, h = 3.05, 1.10
    box(ax, 0.15, y, 1.30, h, "prompt", AMBER_PALE, AMBER, AMBER, 13, True)
    box(ax, 1.95, y, 1.45, h, "tokenizer", WHITE, GRAY, GRAY, 12.5, False,
        1.4, DASHED)
    box(ax, 3.90, y, 1.70, h, "text encoder", AMBER_PALE, AMBER, AMBER,
        13, True)
    box(ax, 6.10, y, 1.80, h, "backbone", TEAL_PALE, TEAL, TEAL_DARK, 13, True)
    box(ax, 8.40, y, 1.55, h, "decoder", VIOLET_PALE, VIOLET, VIOLET, 13, True)
    box(ax, 10.45, y, 2.10, h, "pixels / frames /\naudio samples",
        WHITE, INK, INK, 12)

    for x0, x1 in ((1.45, 1.95), (3.40, 3.90), (5.60, 6.10), (7.90, 8.40),
                   (9.95, 10.45)):
        arrow(ax, x0, y + h / 2, x1, y + h / 2)

    box(ax, 6.10, 4.50, 1.80, 0.58, "noise", TEAL_PALE, TEAL, TEAL_DARK, 12)
    arrow(ax, 7.00, 4.50, 7.00, y + h, TEAL, 1.4, DASHED)

    arrow(ax, 7.85, y - 0.06, 6.15, y - 0.06, ROSE, 1.8, "solid", -0.45)
    ax.text(7.00, y - 0.86,
            "the sampler: N steps, one pass each\n(two with guidance)",
            ha="center", va="top", fontsize=11.5, color=ROSE,
            fontweight="bold", linespacing=1.35)

    ax.add_patch(FancyBboxPatch((0.15, 0.35), 12.40, 0.95,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                facecolor="#f9fafb", edgecolor=RULE, lw=1.4,
                                linestyle=DASHED, zorder=2))
    ax.text(0.40, 1.00, "not models, still required:", fontsize=11.5,
            color=GRAY, fontweight="bold", va="center")
    ax.text(0.40, 0.64,
            "tokenizer    ·    scheduler    ·    phonemiser    ·    "
            "image processor    ·    safety checker",
            fontsize=12, color=INK, va="center")
    save(fig, "fig-pipeline.svg")


# =====================================================================
# FIG 9 -- what is inside the name.  Encoder, backbone, decoder, as a
# share of the pipeline, so a 63 MB model and a 144 GB one share an axis.
# =====================================================================

def fig_encoders():
    keys = ["piper", "sdxl", "flux", "wan13b", "wan14b", "h3"]
    rows = [sc.PIPELINE_BY_KEY[k] for k in keys]
    colours = dict(encoder=AMBER, backbone=TEAL, decoder=VIOLET)

    fig, ax = plt.subplots(figsize=(12.4, 5.4))
    ys = np.arange(len(rows))[::-1]

    for y, p in zip(ys, rows):
        left = 0.0
        for role in sc.PIPELINE_ROLES:
            share = p["share_" + role] * 100.0
            if share <= 0:
                continue
            ax.barh(y, share, left=left, height=0.58, color=colours[role],
                    zorder=3, edgecolor=WHITE, lw=1.2)
            if share >= 9:
                ax.text(left + share / 2, y, "%d%%" % round(share),
                        ha="center", va="center", fontsize=13,
                        color=WHITE, fontweight="bold", zorder=4)
            left += share
        ax.text(102, y, fmt_gb(p["total_gb"]), va="center", ha="left",
                fontsize=13, color=INK, fontweight="bold")

    ax.set_yticks(ys)
    ax.set_yticklabels([p["name"] for p in rows], fontsize=13, color=INK)
    ax.set_xlim(0, 118)
    ax.set_xticks([])
    ax.set_ylim(-0.75, len(rows) - 0.2)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.text(0, -0.62, "share of the pipeline at BF16", fontsize=12,
            color=GRAY, va="center")

    handles = [plt.Rectangle((0, 0), 1, 1, color=colours[r], label=r)
               for r in sc.PIPELINE_ROLES]
    ax.legend(handles=handles, fontsize=11.5, frameon=False, ncol=3,
              loc="lower center", bbox_to_anchor=(0.5, -0.22))
    save(fig, "fig-encoders.svg")


# =====================================================================
# FIG 10 -- Piper: a phonemiser and one graph, one pass.
# =====================================================================

def fig_piper():
    fig, ax = plt.subplots(figsize=(12.8, 4.4))
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    box(ax, 0.10, 2.35, 1.45, 1.00, "text", AMBER_PALE, AMBER, AMBER, 13, True)
    arrow(ax, 1.55, 2.85, 2.00, 2.85)
    box(ax, 2.00, 2.35, 1.75, 1.00, "espeak-ng", WHITE, GRAY, GRAY, 12.5,
        False, 1.4, DASHED)
    ax.text(2.87, 2.18, "a rule table, not weights", ha="center", va="top",
            fontsize=11, color=GRAY, style="italic")
    arrow(ax, 3.75, 2.85, 4.20, 2.85)
    ax.text(3.97, 3.02, "phoneme IDs", ha="center", va="bottom", fontsize=11,
            color=GRAY)

    ax.add_patch(FancyBboxPatch((4.20, 1.50), 5.55, 2.55,
                                boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor="#f0fdfa", edgecolor=TEAL, lw=1.8,
                                zorder=2))
    ax.text(6.97, 3.86, "VITS — one ONNX graph, 63 MB", ha="center",
            va="bottom", fontsize=12.5, color=TEAL_DARK, fontweight="bold")

    inner = ["text\nencoder", "duration\npredictor", "flow", "HiFi-GAN"]
    x = 4.40
    for i, name in enumerate(inner):
        box(ax, x, 2.20, 1.10, 1.00, name, WHITE, TEAL, TEAL_DARK, 11.5)
        if i:
            arrow(ax, x - 0.30, 2.70, x, 2.70, TEAL, 1.4)
        x += 1.40

    arrow(ax, 9.75, 2.85, 10.20, 2.85)
    box(ax, 10.20, 2.35, 2.75, 1.00, "22,050 samples\nevery second",
        AMBER_PALE, AMBER, AMBER, 12)
    ax.text(6.60, 0.85, "one forward pass · no loop · no scheduler · no GPU",
            ha="center", va="center", fontsize=14, color=TEAL_DARK,
            fontweight="bold")
    save(fig, "fig-piper.svg")


# =====================================================================
# FIG 11 -- SDXL: two readers, a concat, and a loop that runs twice.
# =====================================================================

def fig_sdxl():
    fig, ax = plt.subplots(figsize=(12.8, 4.3))
    ax.set_xlim(0, 13.7)
    ax.set_ylim(1.95, 5.6)
    ax.axis("off")

    box(ax, 0.10, 4.45, 1.25, 0.80, "prompt", AMBER_PALE, AMBER, AMBER,
        12.5, True)
    box(ax, 1.75, 4.45, 1.35, 0.80, "tokenizer", WHITE, GRAY, GRAY, 11.5,
        False, 1.4, DASHED)
    box(ax, 3.55, 4.75, 2.30, 0.65, "CLIP ViT-L  ·  768", WHITE, AMBER,
        AMBER, 11.5)
    box(ax, 3.55, 3.88, 2.30, 0.75, "OpenCLIP bigG\n1280", WHITE, AMBER,
        AMBER, 11.0)
    box(ax, 6.25, 4.10, 1.45, 0.95, "concat\n2048", AMBER_PALE, AMBER,
        AMBER, 12)
    box(ax, 8.10, 3.70, 2.10, 1.70, "UNet\n2.6B\n30 steps x 2", TEAL_PALE,
        TEAL, TEAL_DARK, 12.5)
    box(ax, 10.55, 4.10, 1.60, 0.95, "VAE\n/8", VIOLET_PALE, VIOLET,
        VIOLET, 12)
    box(ax, 12.35, 4.10, 1.25, 0.95, "1024 x\n1024", WHITE, INK, INK, 11.5)

    arrow(ax, 1.35, 4.85, 1.75, 4.85)
    arrow(ax, 3.10, 4.85, 3.55, 5.07)
    arrow(ax, 3.10, 4.85, 3.55, 4.27)
    arrow(ax, 5.85, 5.07, 6.25, 4.75)
    arrow(ax, 5.85, 4.27, 6.25, 4.42)
    arrow(ax, 7.70, 4.57, 8.10, 4.57)
    arrow(ax, 10.20, 4.57, 10.55, 4.57)
    arrow(ax, 12.15, 4.57, 12.35, 4.57)

    box(ax, 8.10, 2.35, 2.10, 0.80, "noise 4 x 128 x 128", WHITE, TEAL,
        TEAL_DARK, 11)
    arrow(ax, 9.15, 3.15, 9.15, 3.70, TEAL, 1.4, DASHED)

    box(ax, 5.30, 2.30, 2.45, 0.85, "empty prompt\n-> zeros", WHITE, GRAY,
        GRAY, 10.5, False, 1.4, DASHED)
    arrow(ax, 7.75, 2.75, 8.10, 3.20, GRAY, 1.4, DASHED)
    ax.text(7.95, 2.15, "the second pass, every step", ha="center",
            va="top", fontsize=11, color=GRAY, style="italic")

    ax.text(3.05, 5.35, "77 tokens each", ha="left", va="bottom",
            fontsize=11, color=GRAY)
    save(fig, "fig-sdxl.svg")


# =====================================================================
# FIG 12 -- Wan: text, an image, and the 36 channels they make.
# =====================================================================

def fig_wan():
    fig, ax = plt.subplots(figsize=(12.8, 4.4))
    ax.set_xlim(0, 13.8)
    ax.set_ylim(2.15, 6.6)
    ax.axis("off")

    rows = [
        (5.55, "prompt", AMBER_PALE, AMBER, AMBER, "tokenizer", "umT5\n512 x 4096"),
        (4.45, "image", AMBER_PALE, AMBER, AMBER, "CLIP\nprocessor", "CLIP ViT-H\n257 x 1280"),
    ]
    for y, name, face, edge, col, tok, enc in rows:
        box(ax, 0.10, y, 1.20, 0.85, name, face, edge, col, 12, True)
        box(ax, 1.55, y, 1.35, 0.85, tok, WHITE, GRAY, GRAY, 10.5,
            False, 1.4, DASHED)
        box(ax, 3.15, y, 1.90, 0.85, enc, WHITE, AMBER, AMBER, 11)
        arrow(ax, 1.30, y + 0.42, 1.55, y + 0.42)
        arrow(ax, 2.90, y + 0.42, 3.15, y + 0.42)

    # the image, a second time, through the video VAE
    box(ax, 1.55, 3.35, 1.90, 0.85, "3D VAE encode\n16 x 1 x 60 x 104",
        WHITE, VIOLET, VIOLET, 10.5)
    arrow(ax, 0.70, 4.45, 0.70, 3.78)
    arrow(ax, 0.70, 3.78, 1.55, 3.78)

    box(ax, 5.70, 3.35, 1.70, 3.05, "36 channels\n\n16 noise\n16 frame\n4 mask",
        AMBER_PALE, AMBER, AMBER, 12)
    for y in (5.97, 4.87):
        arrow(ax, 5.05, y, 5.70, y)
    arrow(ax, 3.45, 3.77, 5.70, 3.77)

    box(ax, 8.10, 3.90, 2.30, 1.90, "DiT\n40 layers\npatch (1,2,2)\n40 steps x 2",
        TEAL_PALE, TEAL, TEAL_DARK, 12)
    arrow(ax, 7.40, 4.85, 8.10, 4.85)

    box(ax, 8.10, 2.50, 2.30, 0.85, "noise 16 x 21 x 60 x 104", WHITE, TEAL,
        TEAL_DARK, 10.5)
    arrow(ax, 9.25, 3.35, 9.25, 3.90, TEAL, 1.4, DASHED)

    box(ax, 10.95, 4.00, 2.30, 1.50, "3D VAE decode\ntemporal tiling",
        VIOLET_PALE, VIOLET, VIOLET, 11.5)
    arrow(ax, 10.40, 4.75, 10.95, 4.75)

    box(ax, 10.95, 2.40, 2.30, 0.90, "81 frames at 16 fps", AMBER_PALE, AMBER,
        AMBER, 11.5)
    arrow(ax, 12.10, 4.00, 12.10, 3.30)
    save(fig, "fig-wan.svg")



# =====================================================================
# FIG 13 -- what one denoising step actually does.  A synthetic image
# under a shrinking blanket of noise; the noise curve below is the
# schedule the scheduler walks.
# =====================================================================

def fig_denoise():
    rng = np.random.default_rng(2010)
    n = 44
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1.0)
    base = np.stack([0.15 + 0.75 * xx,
                     0.25 + 0.45 * (1 - yy),
                     0.55 + 0.35 * np.sin(3.0 * xx)], axis=-1)
    base = np.clip(base, 0, 1)
    blob = ((xx - 0.62) ** 2 + (yy - 0.38) ** 2) < 0.045
    base[blob] = np.array([0.98, 0.86, 0.35])

    noise = np.clip(0.5 + rng.normal(0.0, 0.22, base.shape), 0, 1)
    steps = [0, 10, 20, 30]
    alphas = [1.0, 0.62, 0.28, 0.0]

    fig = plt.figure(figsize=(12.0, 4.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.9, 1.0],
                          hspace=0.55, wspace=0.10)

    for i, (st, a) in enumerate(zip(steps, alphas)):
        ax = fig.add_subplot(gs[0, i])
        ax.imshow(np.clip(a * noise + (1 - a) * base, 0, 1))
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_color(RULE)
            side.set_linewidth(1.2)
        ax.set_xlabel("step 0: noise" if st == 0 else
                      ("step %d: image" % st if a == 0.0 else "step %d" % st),
                      fontsize=12, color=INK, labelpad=6)

    ax2 = fig.add_subplot(gs[1, :])
    t = np.arange(0, 31)
    sigma = (1.0 - t / 30.0) ** 1.5
    ax2.plot(t, sigma, color=TEAL, lw=2.4, zorder=3)
    for st, a in zip(steps, alphas):
        ax2.plot([st], [(1.0 - st / 30.0) ** 1.5], "o", color=ROSE, ms=8,
                 zorder=4)
    ax2.set_xlim(-1, 31)
    ax2.set_ylim(-0.04, 1.08)
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["none", "all"], fontsize=11, color=GRAY)
    ax2.set_ylabel("noise left", fontsize=12, color=GRAY)
    ax2.set_xlabel("denoising step", fontsize=12, color=GRAY)
    ax2.text(19.0, 0.80, "the scheduler's step size shrinks as the loop runs",
             fontsize=12, color=TEAL_DARK, ha="center", va="center",
             style="italic")
    style(ax2)

    fig.text(0.995, 0.005, "schematic: a synthetic image, not a model's output",
             ha="right", va="bottom", fontsize=10, color=GRAY, style="italic")
    save(fig, "fig-denoise.svg")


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
    fig_pipeline()
    fig_encoders()
    fig_piper()
    fig_sdxl()
    fig_wan()
    fig_denoise()


if __name__ == "__main__":
    main()
