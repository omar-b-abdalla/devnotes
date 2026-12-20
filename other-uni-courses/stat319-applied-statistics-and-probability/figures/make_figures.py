"""Draw every figure used in the STAT 319 notes.

Run:  python make_figures.py            (writes the .svg files next to this script)

Each figure is one function that returns a matplotlib Figure. The functions use
fixed random seeds, so the pictures are the same on every run. Only numpy,
scipy and matplotlib are needed.
"""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # quiet when a listed font is missing
import numpy as np
from scipy import stats

# ---------------------------------------------------------------- style ----

PAPER = "#fffdf8"   # figure background (the site's card colour)
INK = "#1c1a17"     # text and axes
GREY = "#6b6b6b"    # secondary text, reference lines
SOFT = "#b9b2a5"    # context marks
BLUE = "#1d4fd8"    # main series
AMBER = "#b45309"   # second series
GREEN = "#0b7a5c"   # third series
ALARM = "#c0264a"   # reserved for misses and errors

WIDTH = 6.4         # inches; text sizes below are chosen for this width


def apply_style() -> None:
    """Set one look for all figures: open frame, three text sizes, paper background."""
    plt.rcParams.update({
        "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
        "font.family": ["Inter", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
        "axes.titlesize": 10, "axes.labelsize": 10, "legend.fontsize": 9,
        "xtick.labelsize": 8, "ytick.labelsize": 8,
        "axes.titleweight": "regular", "axes.titlelocation": "left", "axes.titlepad": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK, "ytick.color": INK,
        "xtick.direction": "out", "ytick.direction": "out",
        "axes.linewidth": 1.4, "lines.linewidth": 2.4,
        "xtick.major.width": 1.4, "ytick.major.width": 1.4, "xtick.major.size": 4.5, "ytick.major.size": 4.5,
        "patch.linewidth": 1.2, "lines.markeredgewidth": 1.0,
        "legend.frameon": False, "axes.grid": False,
        "svg.fonttype": "path", "savefig.bbox": "tight", "savefig.dpi": 200,
    })


def note(ax, text, xy, xytext, color=INK, ha="left", va="center", arrow=True):
    """A short label, with a thin leader line when `arrow` is true."""
    props = dict(arrowstyle="-", color=GREY, lw=0.7, shrinkA=2, shrinkB=3) if arrow else None
    ax.annotate(text, xy=xy, xytext=xytext, color=color, fontsize=9, ha=ha, va=va, arrowprops=props)



def bare(ax, title=None):
    """An axes with only the x and y arrows, for sketches where the numbers don't matter."""
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("x", loc="right")
    ax.set_ylabel("y", loc="top", rotation=0)
    if title:
        ax.set_title(title, fontsize=9)


# ------------------------------------------------------------ chapter 6 ----

def strength_histogram():
    """The 80 compressive strengths of chapter 6, read from the stem-and-leaf diagram."""
    leaves = {7: "6", 8: "7", 9: "7", 10: "51", 11: "580", 12: "103", 13: "413535", 14: "29583169",
              15: "471340886808", 16: "3073050879", 17: "8544162106", 18: "0361410", 19: "960934",
              20: "7108", 21: "8", 22: "189", 23: "7", 24: "5"}
    data = [10 * stem + int(leaf) for stem, row in leaves.items() for leaf in row]
    assert len(data) == 80
    fig, ax = plt.subplots(figsize=(WIDTH, 3.0))
    counts, _, _ = ax.hist(data, bins=np.arange(70, 251, 20), color="#dbe6ff", edgecolor=BLUE, linewidth=1.2)
    for left, count in zip(np.arange(70, 250, 20), counts):
        ax.text(left + 10, count + 0.4, f"{count:.0f}", ha="center", fontsize=8, color=GREY)
    ax.set(xticks=np.arange(70, 251, 20), xlabel="compressive strength (psi)", ylabel="frequency", ylim=(0, 25))
    ax.set_title("80 specimens, classes of width 20")
    return fig


# ------------------------------------------------------------ chapter 8 ----

def t_vs_normal():
    x = np.linspace(-4.5, 4.5, 400)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.8))
    ax.plot(x, stats.norm.pdf(x), color=INK, label="standard normal")
    ax.plot(x, stats.t.pdf(x, 13), color=BLUE, ls="--", label="t, 13 degrees of freedom")
    ax.plot(x, stats.t.pdf(x, 5), color=AMBER, ls=":", label="t, 5 degrees of freedom")
    ax.legend(loc="upper right")
    note(ax, "fatter tails", (2.9, stats.t.pdf(2.9, 5)), (3.0, 0.12))
    ax.set(yticks=[], xlabel="t", ylim=(0, 0.44))
    ax.spines["left"].set_visible(False)
    ax.set_title("Fewer degrees of freedom, fatter tails")
    return fig


def repeated_intervals():
    rng = np.random.default_rng(3)
    mu, sigma, n, z = 50, 10, 25, 1.96
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    missed = 0
    for i in range(50):
        xbar = rng.normal(mu, sigma, n).mean()
        half = z * sigma / np.sqrt(n)
        hit = xbar - half <= mu <= xbar + half
        missed += not hit
        color = BLUE if hit else ALARM
        ax.plot([i, i], [xbar - half, xbar + half], color=color, lw=1.6)
        ax.plot(i, xbar, "o", color=color, ms=3)
    ax.axhline(mu, color=INK, lw=1.0, ls="--")
    ax.text(50.5, mu, "true μ", va="center", fontsize=9)
    ax.set(xticks=[], xlabel="50 samples, each with n = 25", ylabel="95% interval for μ")
    ax.set_title(f"{50 - missed} of 50 intervals contain μ; the {missed} in red miss it")
    return fig


# ----------------------------------------------------------- chapter 9 ----

def rejection_regions():
    x = np.linspace(-3.6, 3.6, 400)
    y = stats.norm.pdf(x)
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.0), sharey=True)
    cases = [("Right-tailed: H₁ is μ > μ₀", [(1.645, 3.6)], "α"), ("Left-tailed: H₁ is μ < μ₀", [(-3.6, -1.645)], "α"),
             ("Two-tailed: H₁ is μ ≠ μ₀", [(-3.6, -1.96), (1.96, 3.6)], "α/2")]
    for ax, (title, tails, label) in zip(axes, cases):
        ax.plot(x, y, color=INK, lw=1.6)
        for a, b in tails:
            mask = (x >= a) & (x <= b)
            ax.fill_between(x[mask], y[mask], color=ALARM, alpha=0.35, lw=0)
            edge = a if a > 0 else b
            ax.plot([edge, edge], [0, stats.norm.pdf(edge) + 0.12], color=ALARM, lw=1.0)
            ax.text((a + b) / 2, 0.09, label, ha="center", fontsize=8, color=ALARM)
        ax.text(0, -0.07, "do not reject H₀", ha="center", fontsize=7.5, color=GREY)
        ax.set_title(title, fontsize=8)
        ax.set(xticks=[], yticks=[], ylim=(-0.11, 0.45))
        ax.spines["left"].set_visible(False)
    fig.text(0.5, -0.08, "red: rejection region, past the critical value", ha="center", fontsize=8, color=GREY)
    return fig


# ---------------------------------------------------------- chapter 11 ----

def relationship_types():
    rng = np.random.default_rng(11)
    x = np.sort(rng.uniform(0, 10, 24))
    noise = rng.normal(0, 1, 24)
    panels = [("positive linear", 1 + 0.8 * x + noise, lambda t: 1 + 0.8 * t),
              ("negative linear", 9 - 0.8 * x + noise, lambda t: 9 - 0.8 * t),
              ("curved: a hump", 8 - 0.3 * (x - 5) ** 2 + 0.6 * noise, lambda t: 8 - 0.3 * (t - 5) ** 2),
              ("curved: growing fast", 0.5 + 0.02 * x ** 3 + 0.6 * noise, lambda t: 0.5 + 0.02 * t ** 3),
              ("no relationship", 5 + 2.2 * rng.normal(0, 1, 24), None),
              ("no relationship (flat)", 5 + 0.4 * noise, lambda t: 5 + 0 * t)]
    fig, axes = plt.subplots(2, 3, figsize=(WIDTH, 3.6))
    grid = np.linspace(0, 10, 100)
    for ax, (title, y, curve) in zip(axes.flat, panels):
        ax.plot(x, y, "o", color=BLUE, ms=4)
        if curve:
            ax.plot(grid, curve(grid), color=INK, lw=1.2)
        bare(ax, title)
    fig.tight_layout()
    return fig


def correlation_values():
    rng = np.random.default_rng(5)
    fig, axes = plt.subplots(1, 5, figsize=(WIDTH, 1.6))
    for ax, rho in zip(axes, (-1, -0.6, 0, 0.3, 1)):
        x = rng.normal(0, 1, 40)
        x = (x - x.mean()) / x.std()
        e = rng.normal(0, 1, 40)
        e = e - e.mean() - (e @ x / (x @ x)) * x        # noise with no correlation with x
        e = e / e.std()
        y = rho * x + np.sqrt(1 - rho ** 2) * e           # so the sample r is exactly rho
        r = np.corrcoef(x, y)[0, 1]
        ax.plot(x, y, "o", color=BLUE, ms=2.5)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"r = {0.0 if abs(r) < 0.05 else r:.1f}", fontsize=9, loc="center")
    return fig


def variation_decomposition():
    fig, ax = plt.subplots(figsize=(WIDTH, 3.2))
    b0, b1, ybar, xi, yi = 0.2, 0.6, 4.0, 8.0, 8.0
    grid = np.linspace(0, 8.6, 50)
    ax.plot(grid, b0 + b1 * grid, color=BLUE, label="fitted line ŷ")
    ax.axhline(ybar, color=GREY, lw=1.0, ls="--")
    ax.text(0.2, ybar + 0.2, "ȳ", fontsize=10, color=GREY)
    yhat = b0 + b1 * xi
    ax.plot(xi, yi, "o", color=AMBER, ms=8, zorder=5)
    for (lo, hi, dx, label, color) in [(ybar, yi, -0.35, "total: yᵢ − ȳ  (SST)", INK),
                                       (ybar, yhat, 0.35, "explained: ŷᵢ − ȳ  (SSR)", BLUE),
                                       (yhat, yi, 0.35, "unexplained: yᵢ − ŷᵢ  (SSE)", ALARM)]:
        ax.annotate("", xy=(xi + dx, hi), xytext=(xi + dx, lo), arrowprops=dict(arrowstyle="<->", color=color, lw=1.4))
        ax.text(xi + dx + (0.15 if dx > 0 else -0.15), (lo + hi) / 2, label, color=color, fontsize=8,
                ha="left" if dx > 0 else "right", va="center")
    ax.text(xi - 0.2, yi + 0.35, "observed yᵢ", fontsize=8, ha="right")
    ax.set(xlim=(0, 13), ylim=(0, 10), xticks=[xi], xticklabels=["xᵢ"], yticks=[])
    ax.legend(loc="upper left")
    ax.set_title("Each point's distance from ȳ splits into two parts")
    return fig


def confidence_vs_prediction():
    rng = np.random.default_rng(8)
    n = 20
    x = rng.uniform(0.9, 1.6, n)
    y = 74.3 + 14.9 * x + rng.normal(0, 1.1, n)
    b1, b0 = np.polyfit(x, y, 1)
    resid = y - (b0 + b1 * x)
    s2 = resid @ resid / (n - 2)
    sxx = ((x - x.mean()) ** 2).sum()
    t = stats.t.ppf(0.975, n - 2)
    grid = np.linspace(0.8, 1.7, 100)
    fit = b0 + b1 * grid
    ci = t * np.sqrt(s2 * (1 / n + (grid - x.mean()) ** 2 / sxx))
    pi = t * np.sqrt(s2 * (1 + 1 / n + (grid - x.mean()) ** 2 / sxx))
    fig, ax = plt.subplots(figsize=(WIDTH, 3.2))
    ax.fill_between(grid, fit - pi, fit + pi, color="#f6e3cf", lw=0, label="95% prediction interval (one new y)")
    ax.fill_between(grid, fit - ci, fit + ci, color="#dbe6ff", lw=0, label="95% confidence interval (mean of y)")
    ax.plot(grid, fit, color=BLUE, lw=1.8)
    ax.plot(x, y, "o", color=INK, ms=4)
    ax.axvline(x.mean(), color=GREY, lw=0.8, ls=":")
    ax.text(x.mean(), ax.get_ylim()[0] if False else fit.min() - 3.2, "x̄", ha="center", fontsize=9, color=GREY)
    ax.set(xlabel="hydrocarbon level x (%)", ylabel="purity y (%)")
    ax.legend(loc="upper left")
    ax.set_title("Both bands are narrowest at x̄; the prediction band is wider")
    return fig


def residual_patterns():
    rng = np.random.default_rng(2)
    x = np.linspace(0, 10, 40)
    panels = [("curve: not linear", 2.2 * np.cos(x / 3.2) + 0.4 * rng.normal(0, 1, 40), True),
              ("wave: not independent", 1.6 * np.sin(x * 1.3) + 0.3 * rng.normal(0, 1, 40), True),
              ("funnel: non-constant variance", (0.15 + 0.25 * x) * rng.normal(0, 1, 40), True),
              ("random band: all good", rng.normal(0, 1, 40), False)]
    fig, axes = plt.subplots(2, 2, figsize=(WIDTH, 3.4), sharey=True)
    for ax, (title, r, bad) in zip(axes.flat, panels):
        ax.axhline(0, color=GREY, lw=0.8)
        ax.plot(x, r, "o", color=ALARM if bad else GREEN, ms=2.8)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=9)
        ax.set_ylabel("residual", fontsize=8)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------- chapter 12 ----

def residuals_vs_fitted():
    rng = np.random.default_rng(12)
    f = np.linspace(1, 10, 45)
    panels = [("(a) no pattern: ideal", rng.normal(0, 1, 45), False),
              ("(b) funnel: unequal variance", 0.25 * f * rng.normal(0, 1, 45), True),
              ("(c) widening: unequal variance", (0.1 + 0.02 * f ** 2) * rng.normal(0, 1, 45), True),
              ("(d) curve: linear form not right", 0.18 * (f - 5.5) ** 2 - 1.8 + 0.4 * rng.normal(0, 1, 45), True)]
    fig, axes = plt.subplots(2, 2, figsize=(WIDTH, 3.6), sharey=True)
    for ax, (title, r, bad) in zip(axes.flat, panels):
        ax.axhline(0, color=GREY, lw=0.8)
        ax.plot(f, r, "o", color=ALARM if bad else GREEN, ms=2.8)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("fitted ŷ", fontsize=8)
        ax.set_ylabel("residual", fontsize=8)
    fig.tight_layout()
    return fig


FIGURES = {
    "strength-histogram": strength_histogram,
    "t-vs-normal": t_vs_normal,
    "repeated-intervals": repeated_intervals,
    "rejection-regions": rejection_regions,
    "relationship-types": relationship_types,
    "correlation-values": correlation_values,
    "variation-decomposition": variation_decomposition,
    "confidence-vs-prediction": confidence_vs_prediction,
    "residual-patterns": residual_patterns,
    "residuals-vs-fitted": residuals_vs_fitted,
}


def main() -> None:
    apply_style()
    out = Path(__file__).resolve().parent
    for name, draw in FIGURES.items():
        fig = draw()
        fig.savefig(out / f"{name}.svg")
        plt.close(fig)
        print("wrote", f"{name}.svg")


if __name__ == "__main__":
    main()
