"""Draw every figure for the deck from the numbers in stats.py.

Run from the deck root:

    python3 figs/makefigs.py

Each figure is a standalone SVG with its text converted to paths, so the deck
needs no fonts from the page and works offline. The figures are generated,
not drawn by hand: change the data or the split and they change with it.
"""

import os

os.environ.setdefault("MPLCONFIGDIR", "/tmp/.mplconfig")

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "path"
matplotlib.rcParams["font.size"] = 14

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

import evaluation as ev
import mechanism as mech
import recsys as rc
import regression as rg
import stats as st
import structure as su
import text as tx

FIGDIR = os.path.dirname(os.path.abspath(__file__))

VIOLET = "#4c1d95"
AMBER = "#b45309"
TEAL = "#0f766e"
ROSE = "#be185d"
GRAY = "#6b7280"
INK = "#1f2937"
PALETTE = [VIOLET, AMBER, TEAL, ROSE, "#1d4ed8", "#15803d",
           "#a21caf", "#0e7490", "#b91c1c", "#4d7c0f"]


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


def digit(ax, img, cmap="Purples", vmax=16):
    ax.imshow(img.reshape(8, 8), cmap=cmap, vmin=0, vmax=vmax,
              interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def fig_digit(s):
    """One digit, blown up, with every pixel value written in."""
    idx = int(np.where(s["y"] == 3)[0][4])
    img = s["X"][idx].reshape(8, 8)
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    ax.imshow(img, cmap="Purples", vmin=0, vmax=16, interpolation="nearest")
    for r in range(8):
        for c in range(8):
            v = int(img[r, c])
            ax.text(c, r, str(v), ha="center", va="center", fontsize=11,
                    color="white" if v > 9 else INK)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    save(fig, "fig-digit.svg")


def fig_variance(s):
    """How much each of the 64 pixels moves across the whole dataset."""
    sd = s["X"].std(axis=0).reshape(8, 8)
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    im = ax.imshow(sd, cmap="Purples", interpolation="nearest")
    for r in range(8):
        for c in range(8):
            ax.text(c, r, f"{sd[r, c]:.0f}", ha="center", va="center",
                    fontsize=9,
                    color="white" if sd[r, c] > sd.max() * 0.55 else INK)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.72, pad=0.03)
    cb.set_label("spread of the pixel", fontsize=9, color=GRAY)
    cb.ax.tick_params(labelsize=8, colors=GRAY)
    save(fig, "fig-variance.svg")


def fig_digits(s):
    """Four examples of every class: the dataset at a glance."""
    rng = np.random.default_rng(0)
    fig, axes = plt.subplots(4, 10, figsize=(11, 4.6))
    for d in range(10):
        idx = np.where(s["y"] == d)[0]
        pick = rng.choice(idx, 4, replace=False)
        for r in range(4):
            digit(axes[r, d], s["X"][pick[r]])
            if r == 0:
                axes[r, d].set_title(str(d), color=VIOLET, fontweight="bold",
                                     fontsize=13)
    save(fig, "fig-digits.svg")


def fig_neighbours(s):
    """The example digit, its ten nearest neighbours, and the vote."""
    ex = s["example"]
    fig = plt.figure(figsize=(12, 2.1))
    gs = fig.add_gridspec(1, 11, width_ratios=[1.35] + [1] * 10,
                          wspace=0.12)
    ax = fig.add_subplot(gs[0, 0])
    digit(ax, ex["image"])
    ax.set_title(f"test digit: {ex['true']}", color=ROSE, fontweight="bold",
                 fontsize=12)
    for j in range(10):
        ax = fig.add_subplot(gs[0, j + 1])
        label = int(ex["neighbour_labels"][j])
        digit(ax, ex["neighbour_images"][j])
        color = VIOLET if label == ex["true"] else AMBER
        ax.set_title(f"{label}", color=color, fontweight="bold", fontsize=12)
        ax.set_xlabel(f"{ex['neighbour_dists'][j]:.0f}", fontsize=9,
                      color=GRAY, labelpad=1)
    vote = {int(k): int(round(v * 10)) for k, v in enumerate(ex["vote"]) if v}
    agree = vote.get(ex["true"], 0)
    fig.text(0.5, -0.04,
             f"the ten nearest neighbours: {agree} say {ex['true']}, "
             f"the rest say " +
             ", ".join(f"{k}" for k in vote if k != ex["true"]),
             ha="center", fontsize=12, color=GRAY)
    save(fig, "fig-neighbours.svg")


def fig_tree(s, path=False, name="fig-tree.svg"):
    clf = DecisionTreeClassifier(max_depth=3, random_state=0).fit(
        s["Xtr"], s["ytr"])
    t = clf.tree_
    depth = {}
    order = []

    def walk(node, d):
        depth[node] = d
        order.append(node)
        if t.children_left[node] != -1:
            walk(t.children_left[node], d + 1)
            walk(t.children_right[node], d + 1)

    walk(0, 0)
    xs = {}
    counter = [0]

    def place(node):
        if t.children_left[node] == -1:
            xs[node] = counter[0]
            counter[0] += 1
        else:
            place(t.children_left[node])
            place(t.children_right[node])
            xs[node] = (xs[t.children_left[node]] +
                        xs[t.children_right[node]]) / 2

    place(0)
    on_path = set()
    if path:
        i = s["example"]["index"]
        on_path = set(clf.decision_path(s["Xte"][i:i + 1]).indices)
    fig, ax = plt.subplots(figsize=(12.4, 4.6))
    ax.set_xlim(-0.7, counter[0] - 0.3)
    ax.set_ylim(-3.95, 0.70)
    ax.axis("off")
    for node in order:
        d = depth[node]
        x = xs[node]
        leaf = t.children_left[node] == -1
        if leaf:
            cls = int(np.argmax(t.value[node][0]))
            text = f"→ {cls}\n({t.n_node_samples[node]})"
            face = PALETTE[cls]
            alpha = 0.22
        else:
            feat = t.feature[node]
            r, c = divmod(int(feat), 8)
            thr = t.threshold[node]
            q = "dark?" if thr == 0.5 else f"≤ {thr:.0f}?"
            text = f"pixel ({r},{c})\n{q}"
            face = "#ede9fe"
            alpha = 1.0
        hot = node in on_path
        box = FancyBboxPatch((x - 0.44, -d * 1.12 - 0.34), 0.88, 0.62,
                             boxstyle="round,pad=0.03,rounding_size=0.08",
                             facecolor=face,
                             edgecolor=ROSE if hot else VIOLET,
                             linewidth=2.4 if hot else 1.0,
                             alpha=alpha)
        ax.add_patch(box)
        ax.text(x, -d * 1.12 - 0.03, text, ha="center", va="center",
                fontsize=9.5, color=INK)
        if not leaf:
            for child in (t.children_left[node], t.children_right[node]):
                hot = child in on_path and node in on_path
                ax.annotate("",
                            xy=(xs[child], -depth[child] * 1.12 + 0.28),
                            xytext=(x, -d * 1.12 - 0.34),
                            arrowprops=dict(arrowstyle="-|>",
                                            color=ROSE if hot else GRAY,
                                            lw=2.2 if hot else 1.0,
                                            shrinkA=0, shrinkB=0))
    save(fig, name)


def fig_tree_path(s):
    """The same tree, with the path this digit takes highlighted."""
    fig_tree(s, path=True, name="fig-tree-path.svg")


def fig_distance(s):
    """Why 'closest' is a real measurement: two digits and their difference."""
    ex = s["example"]
    a = ex["image"].reshape(8, 8)
    b = ex["neighbour_images"][0].reshape(8, 8)
    d = np.abs(a - b)
    total = float(np.sqrt((d ** 2).sum()))
    fig, axes = plt.subplots(1, 3, figsize=(9.8, 3.6))
    digit(axes[0], a)
    axes[0].set_title("the digit to classify", fontsize=11, color=INK)
    digit(axes[1], b)
    axes[1].set_title(f"its nearest neighbour: a {int(ex['neighbour_labels'][0])}",
                      fontsize=11, color=INK)
    axes[2].imshow(d, cmap="Reds", interpolation="nearest", vmin=0, vmax=16)
    axes[2].set_xticks([])
    axes[2].set_yticks([])
    for spine in axes[2].spines.values():
        spine.set_visible(False)
    axes[2].set_title("the difference, pixel by pixel", fontsize=11, color=INK)
    fig.text(0.5, -0.02,
             f"add up the squared differences and take the square root: "
             f"distance {total:.0f}",
             ha="center", fontsize=11, color=GRAY)
    save(fig, "fig-distance.svg")


def fig_overfit(s):
    depths = [row[0] for row in s["depth_curve"]]
    train = [row[1] for row in s["depth_curve"]]
    test = [row[2] for row in s["depth_curve"]]
    labels = [str(d) if d is not None else "∞" for d in depths]
    xs = list(range(len(depths)))
    fig, ax = plt.subplots(figsize=(8.4, 4.0))
    ax.plot(xs, train, "-o", color=GRAY, lw=2.4, ms=5,
            label="training accuracy")
    ax.plot(xs, test, "-o", color=VIOLET, lw=3, ms=5,
            label="test accuracy")
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_xlabel("how deep the tree is allowed to grow", fontsize=12,
                  color=GRAY)
    ax.set_ylabel("accuracy", fontsize=12, color=GRAY)
    ax.set_ylim(0, 1.02)
    ax.axvspan(xs[-3], xs[-1], color=AMBER, alpha=0.08)
    ax.annotate("memorizing", (xs[-1] - 0.25, 0.12), ha="right", fontsize=11,
                color=AMBER)
    ax.legend(frameon=False, fontsize=11, loc="upper left")
    style(ax)
    save(fig, "fig-overfit.svg")


def fig_forest(s):
    ns = [row[0] for row in s["forest_curve"]]
    acc = [row[1] for row in s["forest_curve"]]
    single = s["results"]["tree"]["test"]
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    ax.axhline(single, color=GRAY, ls="--", lw=1.6)
    ax.text(ns[-1], single - 0.006, f"one tree: {single:.1%}", ha="right",
            va="top", fontsize=11, color=GRAY)
    ax.plot(ns, acc, "-o", color=VIOLET, lw=3, ms=5)
    ax.set_xscale("log")
    ax.set_xticks(ns)
    ax.set_xticklabels([str(n) for n in ns], fontsize=10)
    ax.set_xlabel("how many trees vote", fontsize=12, color=GRAY)
    ax.set_ylabel("accuracy", fontsize=12, color=GRAY)
    ax.set_ylim(min(acc) - 0.03, 1.0)
    ax.annotate(f"100 trees: {acc[ns.index(100)]:.1%}", (100, acc[ns.index(100)]),
                xytext=(35, 0.93), fontsize=12, color=AMBER,
                arrowprops=dict(arrowstyle="-", color=AMBER, lw=1))
    style(ax)
    save(fig, "fig-forest.svg")


def fig_scoreboard(s):
    keep = ["knn1", "tree", "forest"]
    rows = [(s["majority"]["label"], s["majority"]["test"], True)]
    rows += [(s["results"][k]["label"], s["results"][k]["test"], False)
             for k in keep]
    rows.sort(key=lambda row: row[1])
    names = [row[0] for row in rows]
    vals = [row[1] for row in rows]
    colors = [GRAY if row[2] else VIOLET for row in rows]
    fig, ax = plt.subplots(figsize=(8.6, 3.0))
    ax.barh(range(len(vals)), vals, color=colors, height=0.6)
    for i, v in enumerate(vals):
        ax.text(v + 0.008, i, f"{v:.1%}", va="center", fontsize=11, color=GRAY)
    ax.set_yticks(range(len(vals)))
    ax.set_yticklabels(names, fontsize=12)
    ax.set_xlim(0, 1.08)
    ax.set_xlabel("accuracy on the 540 digits it never saw", fontsize=12,
                  color=GRAY)
    style(ax)
    save(fig, "fig-scoreboard.svg")


def fig_probs(s):
    ex = s["example"]
    vote = ex["vote"]
    colors = [VIOLET if d == ex["true"] else
              (AMBER if vote[d] else "#e5e7eb") for d in range(10)]
    fig, ax = plt.subplots(figsize=(7.4, 3.2))
    ax.bar(range(10), vote, color=colors, width=0.7)
    ax.set_xticks(range(10))
    ax.set_xlabel("digit", fontsize=12, color=GRAY)
    ax.set_ylabel("share of the ten neighbours", fontsize=12, color=GRAY)
    ax.set_ylim(0, 1.0)
    ax.text(ex["true"], vote[ex["true"]] + 0.04,
            f"{vote[ex['true']]:.0%}", ha="center", fontsize=12, color=VIOLET)
    for d in range(10):
        if vote[d] and d != ex["true"]:
            ax.text(d, vote[d] + 0.04, f"{vote[d]:.0%}", ha="center",
                    fontsize=12, color=AMBER)
    style(ax)
    save(fig, "fig-probs.svg")


def fig_nextchar():
    train_text, _ = tx.load_split()
    model = tx.train(train_text)
    ctx = "lord, "
    dist = tx.distribution(model, ctx)
    top = dist.most_common(10)
    total = sum(dist.values())
    labels = [q(ch) for ch, _ in top]
    vals = [n / total for _, n in top]
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    ax.barh(range(len(top))[::-1], vals, color=VIOLET, height=0.68)
    ax.set_yticks(range(len(top))[::-1])
    ax.set_yticklabels(labels, fontsize=12)
    ax.set_xlabel(f"probability of being the next character after “{ctx}”",
                  fontsize=11, color=GRAY)
    for i, v in enumerate(vals):
        ax.text(v + 0.004, len(top) - 1 - i, f"{v:.0%}", va="center",
                fontsize=10, color=GRAY)
    ax.set_xlim(0, max(vals) * 1.2)
    ax.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
    ax.set_xticklabels(["0%", "5%", "10%", "15%", "20%"])
    style(ax)
    save(fig, "fig-nextchar.svg")


# --- Part I: regression, overfitting, forecasting ---------------------------

def fig_tips():
    r = rg.tips()
    # The problem slide shows only the data and the free answer (the mean);
    # the fitted line belongs to the approach slide.
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    ax.scatter(r["X"], r["y"], s=18, color=VIOLET, alpha=0.55,
               edgecolors="none")
    ax.axhline(r["mean"], color=GRAY, ls="--", lw=1.8,
               label=f"guess the mean tip (${r['mean']:.2f})")
    ax.set_xlabel("total bill ($)", fontsize=12, color=GRAY)
    ax.set_ylabel("tip ($)", fontsize=12, color=GRAY)
    ax.set_ylim(0, 10.6)
    ax.legend(frameon=False, fontsize=11, loc="upper left")
    style(ax)
    save(fig, "fig-tips.svg")


def fig_residuals():
    r = rg.tips()
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.scatter(r["pred"], r["y"], s=16, color=VIOLET, alpha=0.5,
               edgecolors="none")
    lim = [0, max(r["y"].max(), r["pred"].max()) * 1.04]
    ax.plot(lim, lim, color=GRAY, ls="--", lw=1.5)
    ax.set_xlabel("tip the line predicts ($)", fontsize=12, color=GRAY)
    ax.set_ylabel("tip actually left ($)", fontsize=12, color=GRAY)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    style(ax)
    save(fig, "fig-residuals.svg")


def fig_forecast():
    f = rg.forecast()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.0, 4.2),
        gridspec_kw={"width_ratios": [2.2, 1]})
    dates = f["df"]["month"]
    # only the last five years: the forecast lives at the right edge, and the
    # whole series would squeeze it into a sliver.
    tail = 60
    ax1.plot(dates.iloc[-tail:], f["y"][-tail:], color="#c4b5fd", lw=1.8,
             zorder=1)
    ax1.axvline(dates.iloc[-12], color=GRAY, lw=1.0, ls=":", zorder=2)
    ax1.plot(dates.iloc[-12:], f["test"], color=INK, lw=2.6, zorder=3,
             label="the 12 months we hid")
    ax1.plot(dates.iloc[-12:], f["calendar"], color=VIOLET, lw=2.6, zorder=4,
             label=f"trend + calendar (MAE {f['calendar_mae']:.0f})")
    ax1.plot(dates.iloc[-12:], f["trend"], color=AMBER, ls="--", lw=2.0,
             zorder=4, label=f"trend only (MAE {f['trend_mae']:.0f})")
    ax1.set_ylabel("passengers (thousands)", fontsize=11, color=GRAY)
    ax1.set_title("the last five years, and the twelve we hid", fontsize=11,
                  color=INK)
    ax1.legend(frameon=False, fontsize=9, loc="upper left")
    style(ax1)

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    ax2.bar(range(12), f["monthly"].to_numpy(), color=VIOLET, width=0.72)
    ax2.set_xticks(range(12))
    ax2.set_xticklabels(months, fontsize=8, rotation=45)
    ax2.set_ylabel("average passengers", fontsize=10, color=GRAY)
    ax2.set_title("the calendar, learned", fontsize=11, color=INK)
    style(ax2)
    save(fig, "fig-forecast.svg")


# --- Part III: clustering and anomaly ---------------------------------------

def fig_kmeans():
    k = su.kmeans()
    sample, labels = k["sample"], k["labels"]
    fig, ax = plt.subplots(figsize=(7.2, 6.8))
    for i in range(5):
        m = labels == i
        ax.scatter(sample["lon"][m], sample["lat"][m], s=2.5,
                   color=PALETTE[i], alpha=0.45, linewidths=0)
    centers = k["centers"]
    ax.scatter(centers[:, 1], centers[:, 0], marker="X", s=190,
               facecolors="white", edgecolors=INK, linewidths=1.6, zorder=5)
    top = sample[sample["address"] == k["top_address"]]
    if len(top):
        ax.scatter(top["lon"], top["lat"], marker="*", s=320, color=ROSE,
                   edgecolors="white", linewidths=1.0, zorder=6)
    ax.set_aspect(1.0 / np.cos(np.deg2rad(40.7)))
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    save(fig, "fig-kmeans.svg")


def fig_geo():
    """The same 4,000 points, with no clusters drawn: the problem as given."""
    k = su.kmeans()
    sample = k["sample"]
    fig, ax = plt.subplots(figsize=(6.6, 6.2))
    ax.scatter(sample["lon"], sample["lat"], s=3.4, color="#4b5563", alpha=0.6,
               linewidths=0)
    ax.set_aspect(1.0 / np.cos(np.deg2rad(40.7)))
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    save(fig, "fig-geo.svg")


def fig_elbow():
    rows = su.elbow()
    ks = [row[0] for row in rows]
    share = [row[1] / rows[0][1] for row in rows]
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ax.plot(ks, share, "-o", color=VIOLET, lw=2.6, ms=6)
    ax.axvline(5, color=AMBER, ls="--", lw=1.6)
    ax.annotate("the bend: k = 5", (5, share[4]), xytext=(5.4, 0.55),
                fontsize=12, color=AMBER,
                arrowprops=dict(arrowstyle="->", color=AMBER, lw=1))
    ax.set_xlabel("k — how many groups", fontsize=12, color=GRAY)
    ax.set_ylabel("share of spread left", fontsize=12, color=GRAY)
    ax.set_xticks(ks)
    style(ax)
    save(fig, "fig-elbow.svg")


def fig_addresses():
    a = su.addresses().head(15).iloc[::-1]
    names = [x.title().replace("  ", " ") for x in a["address"]]
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    top = a["complaints"].max()
    colors = [AMBER if v == top else VIOLET for v in a["complaints"]]
    ax.barh(range(len(a)), a["complaints"], color=colors, height=0.7)
    ax.set_xscale("log")
    ax.set_yticks(range(len(a)))
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xlabel("complaints at one address, November 2025 (log scale)",
                  fontsize=11, color=GRAY)
    ax.text(top * 1.06, len(a) - 1, f"{int(top):,}", ha="left", va="center",
            fontsize=11, color=AMBER, fontweight="bold")
    style(ax)
    save(fig, "fig-addresses.svg")


# --- Part IV: PCA ------------------------------------------------------------

def fig_pca_axes():
    p = su.pca_axes()
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.scatter(p["X"][:, 0], p["X"][:, 1], s=12, color=VIOLET, alpha=0.45,
               linewidths=0)
    colors = [AMBER, TEAL]
    for i in range(2):
        vec = p["vectors"][:, i] * 2.1
        ax.annotate("", xy=vec, xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=colors[i], lw=3))
        ax.text(vec[0] * 1.12, vec[1] * 1.12, f"PC {i + 1}", color=colors[i],
                fontsize=13, fontweight="bold", ha="center")
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    save(fig, "fig-pca-axes.svg")


def fig_pca():
    p = su.pca_digits()
    fig, ax = plt.subplots(figsize=(7.6, 5.4))
    tab = plt.get_cmap("tab10").colors
    for d in range(10):
        m = p["y"] == d
        ax.scatter(p["coords"][m, 0], p["coords"][m, 1], s=7,
                   color=tab[d], label=str(d), alpha=0.7, linewidths=0)
    ax.set_xlabel(f"PC 1 — {p['explained'][0]:.0%} of the spread",
                  fontsize=11, color=GRAY)
    ax.set_ylabel(f"PC 2 — {p['explained'][1]:.0%}", fontsize=11, color=GRAY)
    ax.legend(ncol=5, frameon=False, fontsize=10, markerscale=2.2,
              loc="upper center", bbox_to_anchor=(0.5, -0.14))
    style(ax)
    save(fig, "fig-pca.svg")


def fig_pca_recon():
    r = su.pca_reconstruction()
    fig, axes = plt.subplots(1, 7, figsize=(11.4, 1.9))
    digit(axes[0], r["X"][r["idx"]])
    axes[0].set_title("original", fontsize=10, color=INK)
    for ax, (k, img) in zip(axes[1:], r["images"].items()):
        digit(ax, img)
        ax.set_title(f"{k} PC{'s' if k > 1 else ''}\n"
                     f"{r['variance'][k]:.0%}", fontsize=9, color=GRAY)
    save(fig, "fig-pca-recon.svg")


# --- Part V: recommendation --------------------------------------------------

def fig_ratings():
    _, matrix, titles = rc.load()
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    cmap = plt.get_cmap("Purples").copy()
    cmap.set_bad("#e5e7eb")
    data = np.ma.masked_invalid(matrix.to_numpy())
    im = ax.imshow(data, cmap=cmap, vmin=0.5, vmax=5, aspect="auto")
    short = [t.split(" (")[0][:26] for t in titles.reindex(matrix.index)]
    ax.set_yticks(range(len(matrix.index)))
    ax.set_yticklabels(short, fontsize=9)
    ax.set_xticks(range(0, len(matrix.columns), 2))
    ax.set_xticklabels([str(u) for u in matrix.columns[::2]], fontsize=8)
    ax.set_xlabel("users", fontsize=11, color=GRAY)
    for spine in ax.spines.values():
        spine.set_visible(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02)
    cb.set_label("rating", fontsize=10, color=GRAY)
    save(fig, "fig-ratings.svg")


def fig_recommend():
    e = rc.example()
    matrix, titles = e["matrix"], e["titles"]
    rows = sorted(e["predictions"].items(), key=lambda kv: kv[1])
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    for i, (movie, pred) in enumerate(rows):
        rated = not np.isnan(matrix.loc[movie, e["user"]])
        ax.barh(i, pred, color=VIOLET if rated else AMBER, height=0.68,
                alpha=0.9)
        if movie == e["movie"]:
            ax.scatter([e["actual"]], [i], s=70, color=INK, zorder=5)
    labels = [titles[m].split(" (")[0] for m, _ in rows]
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlim(0, 5.7)
    ax.set_xlabel("predicted rating", fontsize=11, color=GRAY)
    target_i = [i for i, (m, _) in enumerate(rows) if m == e["movie"]][0]
    ax.text(e["actual"] + 0.1, target_i, f"actual {e['actual']:.1f}",
            fontsize=10, color=INK, va="center")
    ax.legend(handles=[
        Rectangle((0, 0), 1, 1, color=VIOLET, label="already rated"),
        Rectangle((0, 0), 1, 1, color=AMBER, label="not rated — a recommendation"),
    ], frameon=False, fontsize=9, loc="upper center",
        bbox_to_anchor=(0.5, -0.16), ncol=2)
    style(ax)
    save(fig, "fig-recommend.svg")


# --- Part II: evaluation, and Part VII: cross-validation --------------------
def fig_confusion():
    b = ev.binary()
    d = b["default"]
    cm = np.array([[d["tp"], d["fn"]], [d["fp"], d["tn"]]])
    fig, ax = plt.subplots(figsize=(5.6, 4.4))
    ax.imshow(cm, cmap="Purples", vmin=0, vmax=cm.max())
    tags = [["TP", "FN"], ["FP", "TN"]]
    for i in range(2):
        for j in range(2):
            dark = cm[i, j] > cm.max() * 0.55
            ax.text(j, i - 0.13, tags[i][j], ha="center", va="center",
                    fontsize=11, color="white" if dark else GRAY)
            ax.text(j, i + 0.14, f"{cm[i, j]}", ha="center", va="center",
                    fontsize=22, color="white" if dark else INK)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["predicted 3", "predicted not 3"], fontsize=11)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["actually 3", "actually not 3"], fontsize=11)
    ax.set_xlabel(f"precision {d['precision']:.0%}  ·  recall {d['recall']:.0%}",
                  fontsize=12, color=VIOLET, labelpad=14)
    for spine in ax.spines.values():
        spine.set_visible(False)
    save(fig, "fig-confusion.svg")


# --- The mechanism figures: how each method computes ------------------------

def q(ch):
    """A character, quoted so 'I', 'l' and '1' cannot be confused."""
    if ch == " ":
        return "space"
    if ch == "\n":
        return "newline"
    return f"'{ch}'"


def fig_least_squares():
    """Three candidate lines and the total squared miss under each."""
    d = mech.least_squares()
    fig, axes = plt.subplots(1, 3, figsize=(12.4, 3.8))
    order = ["too steep", "too shallow", "least squares"]
    xs = np.linspace(2, 54, 60)
    for ax, name in zip(axes, order):
        line = d["lines"][name]
        best = name == "least squares"
        color = VIOLET if best else AMBER
        yhat = line["intercept"] + line["slope"] * d["x"]
        for x, y, h in zip(d["x"], d["y"], yhat):
            ax.plot([x, x], [y, h], color=INK, lw=1.5, alpha=0.55, zorder=2)
        ax.plot(xs, line["intercept"] + line["slope"] * xs, color=color, lw=2.8,
                zorder=3)
        ax.scatter(d["x"], d["y"], s=40, color=INK, zorder=4,
                   edgecolors="white", linewidths=0.6)
        ax.set_title(f"{name}\ntotal squared miss {line['total']:.0f}",
                     fontsize=12, color=color)
        ax.set_xlim(0, 56)
        ax.set_ylim(0, 11)
        ax.set_xlabel("bill ($)", fontsize=10, color=GRAY)
        style(ax)
    axes[0].set_ylabel("tip ($)", fontsize=10, color=GRAY)
    save(fig, "fig-leastsquares.svg")


def fig_one_table():
    """One table, followed through: bill -> what the line says -> what was left."""
    o = mech.one_table()
    fig, ax = plt.subplots(figsize=(9.4, 4.3))
    ax.scatter(o["x"], o["y"], s=13, color="#c4b5fd", linewidths=0, zorder=1)
    xs = np.linspace(0, 52, 60)
    ax.plot(xs, o["intercept"] + o["slope"] * xs, color=VIOLET, lw=2.4, zorder=2)
    bx, by, bp = o["bill"], o["tip"], o["pred"]
    ax.plot([bx, bx], [by, bp], color=ROSE, lw=2.2, ls="--", zorder=4)
    ax.scatter([bx], [by], s=130, color=ROSE, zorder=5,
               edgecolors="white", linewidths=1.2)
    ax.scatter([bx], [bp], s=70, color=VIOLET, zorder=5,
               edgecolors="white", linewidths=1.0)
    ax.annotate(f"the tip was ${by:.2f}", (bx, by), xytext=(bx + 5, by - 2.4),
                fontsize=11, color=ROSE,
                arrowprops=dict(arrowstyle="->", color=ROSE, lw=1.2))
    ax.annotate(f"the line says ${bp:.2f}", (bx, bp), xytext=(bx + 5, bp + 2.4),
                fontsize=11, color=VIOLET,
                arrowprops=dict(arrowstyle="->", color=VIOLET, lw=1.2))
    ax.text(bx - 0.8, (by + bp) / 2, f"miss\n${abs(o['miss']):.2f}",
            ha="right", va="center", fontsize=10, color=ROSE)
    ax.set_xlabel("bill ($)", fontsize=11, color=GRAY)
    ax.set_ylabel("tip ($)", fontsize=11, color=GRAY)
    ax.set_xlim(0, 54)
    ax.set_ylim(0, 11)
    style(ax)
    save(fig, "fig-one-table.svg")


def fig_kmeans_loop():
    """The loop, four states, on the same 311 sample the map uses."""
    k = mech.kmeans_steps(n=1200)
    P = k["points"]
    fig, axes = plt.subplots(1, 4, figsize=(12.8, 4.7))
    panels = [
        ("1  drop five centres", k["start"], None),
        ("2  assign each point\nto its nearest centre", k["start"], k["labels0"]),
        ("3  move each centre to\nthe mean of its points", k["moved1"], k["labels0"]),
        ("4  repeat until\nnothing moves", k["moved2"], k["labels1"]),
    ]
    for ax, (title, C, labels) in zip(axes, panels):
        if labels is None:
            ax.scatter(P[:, 1], P[:, 0], s=2.4, color="#4b5563", alpha=0.6,
                       linewidths=0)
        else:
            for j in range(len(C)):
                m = labels == j
                ax.scatter(P[m, 1], P[m, 0], s=2.4, color=PALETTE[j],
                           alpha=0.7, linewidths=0)
        ax.scatter(C[:, 1], C[:, 0], marker="X", s=120, facecolors="white",
                   edgecolors=INK, linewidths=1.5, zorder=5)
        ax.set_title(title, fontsize=11, color=INK)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect(1.0 / np.cos(np.deg2rad(40.7)))
        for spine in ax.spines.values():
            spine.set_visible(False)
    # arrows from where each centre was to where it went
    for a, b in zip(k["start"], k["moved1"]):
        axes[2].annotate("", xy=(b[1], b[0]), xytext=(a[1], a[0]),
                         arrowprops=dict(arrowstyle="->", color=INK, lw=1.1))
    save(fig, "fig-kmeans-loop.svg")


def fig_projection():
    """What a projection is: drop each point onto one axis, keep one number."""
    p = mech.projection()
    C = p["coords"]
    idx = p["idx"]
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.6, 3.9),
        gridspec_kw={"width_ratios": [1.55, 1]})
    ax1.scatter(C[:, 0], C[:, 1], s=5, color="#ddd6fe", linewidths=0)
    ax1.axhline(0, color=INK, lw=1.8, zorder=2)
    ax1.text(30, 1.6, "PC 1", color=INK, fontsize=12, fontweight="bold")
    for i in idx:
        x, y = C[i]
        ax1.plot([x, x], [y, 0], color=ROSE, lw=1.1, ls="--", zorder=3)
        ax1.scatter([x], [y], s=46, color=ROSE, zorder=4)
        ax1.scatter([x], [0], s=26, color=ROSE, zorder=4)
    ax1.set_title("drop each digit straight down onto the axis",
                  fontsize=11, color=INK)
    ax1.set_xticks([])
    ax1.set_yticks([])
    for spine in ax1.spines.values():
        spine.set_visible(False)

    vals = C[idx, 0]
    ax2.axhline(0, color=INK, lw=1.6)
    ax2.scatter(vals, np.zeros(len(vals)), s=90, color=ROSE, zorder=3)
    ax2.set_title("each one is now a single number", fontsize=11, color=INK)
    ax2.set_yticks([])
    ax2.set_ylim(-0.2, 0.2)
    ax2.set_xlabel("PC 1 value", fontsize=10, color=GRAY)
    for side in ("left", "right", "top"):
        ax2.spines[side].set_visible(False)
    ax2.spines["bottom"].set_color(GRAY)
    ax2.tick_params(colors=GRAY)
    save(fig, "fig-projection.svg")


def fig_sampling():
    """The same row read two ways: take the biggest, or roll a weighted die."""
    s = mech.sampling()
    labels = [q(c) for c, _ in s["top"]]
    vals = [v for _, v in s["top"]]
    colors = []
    for c, _ in s["top"]:
        if c == s["argmax"]:
            colors.append(VIOLET)
        elif c == s["pick"]:
            colors.append(AMBER)
        else:
            colors.append("#c4b5fd")
    fig, ax = plt.subplots(figsize=(9.4, 3.6))
    ys = range(len(vals))[::-1]
    ax.barh(list(ys), vals, color=colors, height=0.7)
    for y, v, c in zip(ys, vals, [c for c, _ in s["top"]]):
        ax.text(v + 0.004, y, f"{v:.0%}", va="center", fontsize=10, color=GRAY)
    ax.set_yticks(list(ys))
    ax.set_yticklabels(labels, fontsize=12)
    ax.set_xlim(0, max(vals) * 1.35)
    ax.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
    ax.set_xticklabels(["0%", "5%", "10%", "15%", "20%"])
    ax.set_xlabel(f"what followed “{s['context']}” in the training text",
                  fontsize=10, color=GRAY)
    ai = s["argmax"]
    ax.text(0.205, len(vals) - 1, f"predict takes '{ai}'", va="center",
            fontsize=11, color=VIOLET, fontweight="bold")
    pi = s["pick"]
    row = [i for i, (c, _) in enumerate(s["top"]) if c == pi][0]
    ax.text(0.205, len(vals) - 1 - row, f"sample rolled '{pi}'", va="center",
            fontsize=11, color=AMBER, fontweight="bold")
    style(ax)
    save(fig, "fig-sampling.svg")


def fig_accuracy():
    """46.6% against 1.5% for guessing: the same chart as every other topic."""
    train_text, test_text = tx.load_split()
    model = tx.train(train_text)
    acc = tx.accuracy(model, test_text)
    chance = 1.0 / len(set(train_text))
    fig, ax = plt.subplots(figsize=(7.6, 2.4))
    ax.barh([1, 0], [acc, chance], color=[VIOLET, GRAY], height=0.5)
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["this model", "guessing at random"], fontsize=12)
    ax.text(acc + 0.012, 1, f"{acc:.1%}", va="center", fontsize=12,
            color=VIOLET)
    ax.text(chance + 0.012, 0, f"{chance:.1%}", va="center", fontsize=12,
            color=GRAY)
    ax.set_xlim(0, 0.62)
    ax.set_xticks([0, 0.2, 0.4, 0.6])
    ax.set_xticklabels(["0%", "20%", "40%", "60%"])
    ax.set_xlabel("how often the top choice is the right character",
                  fontsize=10, color=GRAY)
    style(ax)
    save(fig, "fig-accuracy.svg")


def main():
    _, s = st.load()
    fig_digit(s)
    fig_variance(s)
    fig_digits(s)
    fig_neighbours(s)
    fig_overfit(s)
    fig_forest(s)
    fig_tree(s)
    fig_tree_path(s)
    fig_distance(s)
    fig_scoreboard(s)
    fig_probs(s)
    fig_nextchar()
    fig_tips()
    fig_residuals()
    fig_forecast()
    fig_geo()
    fig_kmeans()
    fig_elbow()
    fig_addresses()
    fig_pca_axes()
    fig_pca()
    fig_pca_recon()
    fig_ratings()
    fig_recommend()
    fig_confusion()
    fig_least_squares()
    fig_one_table()
    fig_kmeans_loop()
    fig_projection()
    fig_sampling()
    fig_accuracy()
    print("done")


if __name__ == "__main__":
    main()
