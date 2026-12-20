"""Draw every figure used in the STAT 220 notes.

Run:  python make_figures.py            (writes the .svg files next to this script)

Each figure is one function that returns a matplotlib Figure. The functions use
fixed random seeds, so the pictures are the same on every run. Only numpy,
scipy and matplotlib are needed.
"""

from __future__ import annotations

import itertools
import math
import statistics
from pathlib import Path

import logging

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


def staircase(ax, xs, heights, x_min, x_max, color=BLUE):
    """Draw a right-continuous step CDF: closed dot where the step starts, open dot where it ends."""
    levels = [0.0] + list(heights)
    edges = [x_min] + list(xs) + [x_max]
    for i, level in enumerate(levels):
        ax.plot([edges[i], edges[i + 1]], [level, level], color=color, solid_capstyle="butt")
        if i > 0:
            ax.plot([edges[i]] * 2, [levels[i - 1], level], color=color, lw=0.8, ls=":")
            ax.plot(edges[i], level, "o", color=color, ms=6)
            ax.plot(edges[i], levels[i - 1], "o", mfc=PAPER, mec=color, ms=6)


def log_ticks(axis, values, labels):
    axis.set_ticks(values)
    axis.set_ticklabels(labels)
    axis.set_minor_locator(matplotlib.ticker.NullLocator())


# ------------------------------------------------------------- chapter 1 ----

def birthday_curve():
    n = np.arange(1, 61)
    p_shared = np.array([1 - math.prod((365 - i) / 365 for i in range(k)) for k in n])
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    ax.axhline(0.5, color=GREY, lw=0.8, ls="--")
    ax.plot(n, p_shared, color=BLUE)
    ax.plot(23, p_shared[22], "o", color=BLUE, ms=7)
    note(ax, f"23 people: {p_shared[22]:.3f}", (23, p_shared[22]), (30, 0.36))
    ax.text(1.5, 0.52, "even odds", color=GREY, fontsize=9, va="bottom")
    ax.set(xlabel="People in the room", ylabel="P(at least one shared birthday)",
           xlim=(0, 61), ylim=(-0.03, 1.03),
           title="With 23 people, a shared birthday is already more likely than not")
    return fig


# ------------------------------------------------------------- chapter 2 ----

def cdf_three_flips():
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    staircase(ax, [0, 1, 2, 3], [1 / 8, 4 / 8, 7 / 8, 1], -1, 4)
    for x, lo, hi, jump in [(0, 0, 1 / 8, "1/8"), (1, 1 / 8, 4 / 8, "3/8"), (2, 4 / 8, 7 / 8, "3/8"), (3, 7 / 8, 1, "1/8")]:
        ax.text(x + 0.1, (lo + hi) / 2, f"jump {jump}", color=GREY, fontsize=9, va="center")
    ax.set(xlabel="x (number of heads)", ylabel="F(x) = P(X ≤ x)", xlim=(-1, 4), ylim=(-0.06, 1.08),
           xticks=[0, 1, 2, 3], yticks=[0, 1 / 8, 4 / 8, 7 / 8, 1],
           title="Each jump of the CDF is the probability of that value")
    ax.set_yticklabels(["0", "1/8", "4/8", "7/8", "1"])
    return fig


def joint_density_slice():
    fig, (left, right) = plt.subplots(1, 2, figsize=(WIDTH, 3.1), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.7})
    grid = np.linspace(0, 1, 200)
    xx, yy = np.meshgrid(grid, grid)
    image = left.pcolormesh(xx, yy, xx + yy, cmap="Blues", vmin=0, vmax=2, shading="auto", rasterized=True)
    left.axvline(0.3, color=AMBER, lw=2)
    left.text(0.33, 0.06, "slice at x = 0.3", color=INK, fontsize=9, rotation=90, va="bottom")
    left.set(xlabel="x", ylabel="y", aspect="equal", xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
             title="Joint density f(x, y) = x + y")
    bar = fig.colorbar(image, ax=left, fraction=0.046, pad=0.04, ticks=[0, 1, 2])
    bar.set_label("density", fontsize=9)
    bar.outline.set_visible(False)
    y = np.linspace(0, 1, 100)
    conditional = (0.3 + y) / 0.8
    right.fill_between(y, conditional, color=AMBER, alpha=0.18, lw=0)
    right.plot(y, conditional, color=AMBER)
    right.text(0.5, 0.45, "area = 1", color=INK, fontsize=9, ha="center")
    right.set(xlabel="y", ylabel="f(y | x = 0.3)", xlim=(0, 1), ylim=(0, 1.8), xticks=[0, 0.5, 1],
              title="The slice, rescaled")
    right.set_box_aspect(1)
    return fig


def sum_of_two_uniforms():
    s = 0.7
    fig, (left, right) = plt.subplots(1, 2, figsize=(WIDTH, 3.1), gridspec_kw={"wspace": 0.4})
    left.fill([0, s, 0], [0, 0, s], color=BLUE, alpha=0.22, lw=0)
    left.plot([0, s], [s, 0], color=BLUE)
    left.plot([0, 1, 1, 0, 0], [0, 0, 1, 1, 0], color=INK, lw=0.8)
    left.text(0.08, 0.14, "area\n0.245", color=INK, fontsize=9)
    left.text(0.36, 0.44, "x + y = 0.7", color=INK, fontsize=9, rotation=-45, rotation_mode="anchor")
    left.set(xlabel="x", ylabel="y", aspect="equal", xlim=(-0.03, 1.03), ylim=(-0.03, 1.03),
             xticks=[0, 0.5, 1], yticks=[0, 0.5, 1], title="P(S ≤ 0.7) is an area")
    left.spines[["left", "bottom"]].set_visible(False)
    grid = np.linspace(0, 2, 201)
    density = np.where(grid <= 1, grid, 2 - grid)
    right.plot(grid, density, color=BLUE)
    mask = grid <= s
    right.fill_between(grid[mask], density[mask], color=BLUE, alpha=0.22, lw=0)
    right.text(0.47, 0.12, "0.245", color=INK, fontsize=9, ha="center")
    right.set(xlabel="s", ylabel="density of S = X + Y", xlim=(0, 2), ylim=(0, 1.1), xticks=[0, 0.7, 1, 2],
              title="The density of the sum is a triangle")
    right.set_xticklabels(["0", "0.7", "1", "2"])
    right.set_box_aspect(1)
    return fig


def named_distributions():
    fig, axes = plt.subplots(2, 3, figsize=(WIDTH, 4.2), gridspec_kw={"hspace": 0.75, "wspace": 0.3})
    discrete = [("Binomial(10, 0.3)", np.arange(0, 11), stats.binom.pmf(np.arange(0, 11), 10, 0.3)),
                ("Poisson(3)", np.arange(0, 11), stats.poisson.pmf(np.arange(0, 11), 3)),
                ("Geometric(0.3)", np.arange(1, 12), stats.geom.pmf(np.arange(1, 12), 0.3))]
    for ax, (name, k, pmf) in zip(axes[0], discrete):
        ax.vlines(k, 0, pmf, color=BLUE, lw=1.2)
        ax.plot(k, pmf, "o", color=BLUE, ms=4)
        ax.set(title=name, ylim=(0, 0.34), xticks=[k[0], 5, 10], yticks=[0, 0.15, 0.3])
    x_normal, x_positive, x_unit = np.linspace(-4, 4, 200), np.linspace(0, 6, 200), np.linspace(0, 1, 200)
    continuous = [("Normal(0, 1)", x_normal, stats.norm.pdf(x_normal), [-4, 0, 4]),
                  ("Exponential(1)", x_positive, stats.expon.pdf(x_positive), [0, 3, 6]),
                  ("Beta(2, 5)", x_unit, stats.beta.pdf(x_unit, 2, 5), [0, 0.5, 1])]
    for ax, (name, x, pdf, ticks) in zip(axes[1], continuous):
        ax.fill_between(x, pdf, color=AMBER, alpha=0.18, lw=0)
        ax.plot(x, pdf, color=AMBER)
        ax.set(title=name, ylim=(0, None), xticks=ticks)
    axes[0, 0].set_ylabel("probability")
    axes[1, 0].set_ylabel("density")
    fig.text(0.125, 0.98, "Discrete: heights are probabilities", fontsize=10, color=GREY)
    fig.text(0.125, 0.49, "Continuous: areas are probabilities", fontsize=10, color=GREY)
    return fig


# ------------------------------------------------------------- chapter 3 ----

def running_mean_normal_vs_cauchy():
    rng = np.random.default_rng(20)
    n = np.arange(1, 10_001)
    keep = np.unique(np.round(np.logspace(0, 4, 700)).astype(int)) - 1
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.1), gridspec_kw={"wspace": 0.35})
    series = [("Normal: the average settles at 0", rng.standard_normal(10_000), BLUE),
              ("Cauchy: the average keeps jumping", rng.standard_cauchy(10_000), AMBER)]
    for ax, (title, draws, color) in zip(axes, series):
        running = np.cumsum(draws) / n
        ax.axhline(0, color=GREY, lw=0.8, ls="--")
        ax.plot(n[keep], running[keep], color=color, lw=1.4)
        ax.set_xscale("log")
        log_ticks(ax.xaxis, [1, 10, 100, 1000, 10000], ["1", "10", "100", "1k", "10k"])
        ax.set(title=title, xlabel="Number of draws")
        ax.margins(y=0.08)
    axes[0].set_ylabel("Running average")
    return fig


def tail_bounds():
    t = np.linspace(1, 4, 200)
    curves = [("Chebyshev (uses the variance)", 1 / t**2, GREEN, "-."),
              ("Mill's (uses the Normal shape)", np.sqrt(2 / np.pi) * np.exp(-t**2 / 2) / t, AMBER, "--"),
              ("true P(|Z| > t)", 2 * stats.norm.sf(t), BLUE, "-")]
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    for label, values, color, dash in curves:
        ax.plot(t, values, color=color, ls=dash)
    ax.text(2.55, 0.26, "Chebyshev (uses only the variance)", color=INK, fontsize=9)
    note(ax, "Mill's (uses the Normal shape)", (2.9, curves[1][1][np.searchsorted(t, 2.9)]), (3.0, 0.03))
    note(ax, "true P(|Z| > t)", (2.0, 2 * stats.norm.sf(2.0)), (1.15, 0.0025))
    ax.set_yscale("log")
    log_ticks(ax.yaxis, [1, 0.1, 0.01, 0.001, 0.0001], ["1", "0.1", "0.01", "0.001", "0.0001"])
    ax.set(xlabel="t (standard deviations from the mean)", ylabel="Probability or bound",
           xlim=(1, 4), ylim=(2e-5, 1.5), title="The more a bound assumes, the closer it sits to the truth")
    return fig


def jensen_tangent():
    g = lambda x: 0.5 * x**2 + 0.4
    x1, x2, mu = 0.6, 2.6, 1.6
    grid = np.linspace(0, 3.2, 200)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.6))
    ax.plot(grid, g(grid), color=BLUE)
    tangent_x = grid[grid >= 0.85]
    ax.plot(tangent_x, g(mu) + mu * (tangent_x - mu), color=GREY, lw=0.9, ls="--")
    ax.plot([x1, x2], [g(x1), g(x2)], color=AMBER, lw=1.2)
    ax.plot([x1, x2], [g(x1), g(x2)], "o", color=AMBER, ms=6)
    mean_of_g = (g(x1) + g(x2)) / 2
    ax.plot([mu, mu], [g(mu), mean_of_g], color=INK, lw=0.8, ls=":")
    ax.plot(mu, mean_of_g, "s", color=AMBER, ms=7)
    ax.plot(mu, g(mu), "o", color=BLUE, ms=7)
    note(ax, "E g(X): average of the two heights", (mu, mean_of_g), (0.15, 3.5))
    note(ax, "g(E X): the curve at the average", (mu, g(mu)), (1.95, 0.9))
    ax.text(2.75, 2.75, "tangent at\nthe mean", color=GREY, fontsize=9, va="top")
    ax.set(xlabel="x", ylabel="g(x)", xlim=(0, 3.2), ylim=(0, 5.6), xticks=[x1, mu, x2],
           title="For a convex g, the average of g(X) sits above g of the average")
    ax.set_xticklabels(["x₁", "E X", "x₂"])
    return fig


# ------------------------------------------------------------- chapter 4 ----

def lln_proportion_of_sixes():
    rng = np.random.default_rng(6)
    rolls = rng.integers(1, 7, size=5000)
    n = np.arange(1, 5001)
    running = np.cumsum(rolls == 6) / n
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    ax.axhline(1 / 6, color=GREY, lw=0.8, ls="--")
    ax.plot(n, running, color=BLUE, lw=1.4)
    ax.text(4800, 0.19, "1/6", color=GREY, fontsize=9, ha="right", va="bottom")
    ax.set_xscale("log")
    log_ticks(ax.xaxis, [1, 10, 100, 1000, 5000], ["1", "10", "100", "1k", "5k"])
    ax.set(xlabel="Number of rolls", ylabel="Share of sixes so far", ylim=(-0.02, 0.52),
           title="The share of sixes wobbles early, then settles at 1/6")
    return fig


def clt_exponential_means():
    rng = np.random.default_rng(4)
    z = np.linspace(-3.5, 4.5, 200)
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.9), sharey=True, gridspec_kw={"wspace": 0.06})
    for ax, n in zip(axes, (1, 5, 30)):
        means = rng.exponential(1.0, size=(40_000, n)).mean(axis=1)
        standardized = (means - 1) * math.sqrt(n)
        ax.hist(standardized, bins=np.linspace(-3.5, 4.5, 41), density=True, color=BLUE, alpha=0.45, lw=0)
        ax.plot(z, stats.norm.pdf(z), color=AMBER)
        ax.text(0.97, 0.93, f"n = {n}", transform=ax.transAxes, ha="right", va="top", fontsize=10)
        ax.set(xlim=(-3.5, 4.5), xticks=[-2, 0, 2, 4])
    axes[0].set_ylabel("density")
    axes[1].set_xlabel("Standardized mean of n Exponential(1) draws (40,000 simulated means each)")
    axes[0].set_title("The skew fades as n grows, and the N(0, 1) curve takes over")
    axes[2].text(1.05, 0.33, "N(0, 1)", color=INK, fontsize=9)
    axes[2].plot([0.75, 1.0], [0.3, 0.33], color=GREY, lw=0.7)
    return fig


def delta_method_tangent():
    g = np.exp
    mu, sd = 0.8, 0.11
    slope = g(mu)
    x = np.linspace(0.2, 1.45, 200)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.8))
    ax.plot(x, g(x), color=BLUE)
    tangent_x = x[x >= 0.27]
    ax.plot(tangent_x, g(mu) + slope * (tangent_x - mu), color=GREY, lw=0.9, ls="--")
    bell_x = np.linspace(mu - 3.5 * sd, mu + 3.5 * sd, 120)
    ax.fill_between(bell_x, 1.0, 1.0 + 0.16 * stats.norm.pdf(bell_x, mu, sd), color=AMBER, alpha=0.35, lw=0)
    bell_y = np.linspace(g(mu) - 3.5 * slope * sd, g(mu) + 3.5 * slope * sd, 120)
    ax.fill_betweenx(bell_y, 0.2, 0.2 + 0.085 * stats.norm.pdf(bell_y, g(mu), slope * sd), color=GREEN, alpha=0.35, lw=0)
    for dx in (-sd, sd):
        ax.plot([mu + dx, mu + dx, 0.2], [1.0, g(mu) + slope * dx, g(mu) + slope * dx], color=INK, lw=0.6, ls=":")
    ax.text(mu + 0.2, 1.22, "spread of the average:\nsd = σ/√n", color=INK, fontsize=9, va="center")
    ax.text(0.37, 2.9, "spread of g(average):\nsd ≈ |g′(μ)| σ/√n", color=INK, fontsize=9, va="center")
    ax.text(1.24, 3.05, "tangent at μ", color=GREY, fontsize=9)
    ax.text(1.3, 3.95, "g", color=BLUE, fontsize=10)
    ax.set(xlabel="value of the average", ylabel="g(value of the average)", xlim=(0.2, 1.45), ylim=(1.0, 4.3),
           xticks=[mu], yticks=[g(mu)], title="Near μ the curve acts like its tangent, so the spread is multiplied by the slope")
    ax.set_xticklabels(["μ"])
    ax.set_yticklabels(["g(μ)"])
    return fig


# ------------------------------------------------------------- chapter 5 ----

def sampling_distribution_worlds():
    rng = np.random.default_rng(3)
    theta, sd, n = 5.0, 2.0, 12
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(WIDTH, 4.6), sharex=True, gridspec_kw={"height_ratios": [1.25, 1], "hspace": 0.42})
    for world in range(8):
        sample = rng.normal(theta, sd, n)
        top.plot(sample, np.full(n, 8 - world), "o", color=SOFT, ms=4)
        top.plot([sample.mean()] * 2, [8 - world - 0.32, 8 - world + 0.32], color=BLUE, lw=2.4)
    top.axvline(theta, color=GREY, lw=0.8, ls="--")
    top.set(yticks=[8, 1], ylim=(0.3, 8.7), title="Eight worlds: each has its own sample (dots) and its own estimate (bar)")
    top.set_yticklabels(["world 1", "world 8"])
    top.spines["left"].set_visible(False)
    top.tick_params(left=False)
    estimates = rng.normal(theta, sd, (1000, n)).mean(axis=1)
    bottom.hist(estimates, bins=np.linspace(3, 7, 33), color=BLUE, alpha=0.45, lw=0)
    bottom.axvline(theta, color=GREY, lw=0.8, ls="--")
    bottom.text(theta + 0.08, 112, "true θ", color=GREY, fontsize=9, va="top")
    bottom.set(xlabel="value", ylabel="worlds", xlim=(-1.5, 11.5), ylim=(0, 115),
               title="1,000 worlds: their estimates form the sampling distribution")
    return fig


def ci_coverage():
    rng = np.random.default_rng(20)
    theta, sd, n, worlds = 0.0, 1.0, 30, 50
    means = rng.normal(theta, sd, (worlds, n)).mean(axis=1)
    half = 1.96 * sd / math.sqrt(n)
    misses = np.abs(means - theta) > half
    fig, ax = plt.subplots(figsize=(WIDTH, 4.6))
    ax.axvline(theta, color=INK, lw=0.9)
    for i, (mean, miss) in enumerate(zip(means, misses), start=1):
        color, width, marker = (ALARM, 2.2, "X") if miss else (BLUE, 1.2, "o")
        ax.plot([mean - half, mean + half], [i, i], color=color, lw=width, solid_capstyle="butt")
        ax.plot(mean, i, marker, color=color, ms=6 if miss else 3.5)
    hits = int(worlds - misses.sum())
    ax.plot([], [], "-o", color=BLUE, lw=1.2, ms=3.5, label="catches the true value")
    ax.plot([], [], "-X", color=ALARM, lw=2.2, ms=6, label="misses it")
    ax.legend(loc="center right")
    ax.set(xlabel="estimate and its 95% interval", ylabel="world", xlim=(-0.95, 1.6), ylim=(0, worlds + 1), yticks=[1, 25, 50],
           xticks=[-0.5, 0, 0.5],
           title=f"{hits} of these {worlds} intervals catch the true value (vertical line)")
    return fig


# ------------------------------------------------------------- chapter 6 ----

def ecdf_four_points():
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3))
    staircase(ax, [2, 5, 9], [1 / 4, 3 / 4, 1], 0, 11)
    ax.text(2.2, 0.125, "jump 1/4", color=GREY, fontsize=9, va="center")
    ax.text(5.2, 0.5, "jump 2/4: two data points are equal to 5", color=GREY, fontsize=9, va="center")
    ax.text(9.2, 0.875, "jump 1/4", color=GREY, fontsize=9, va="center")
    ax.set(xlabel="x", ylabel="empirical CDF", xlim=(0, 11), ylim=(-0.06, 1.08), xticks=[2, 5, 9], yticks=[0, 0.25, 0.75, 1],
           title="The empirical CDF of (2, 5, 5, 9) jumps 1/4 at each data point")
    ax.set_yticklabels(["0", "1/4", "3/4", "1"])
    return fig


def dkw_band():
    rng = np.random.default_rng(12)
    n = 100
    data = np.sort(rng.standard_normal(n))
    eps = math.sqrt(math.log(2 / 0.05) / (2 * n))
    xs = np.concatenate([[-3.2], data, [3.2]])
    ecdf = np.concatenate([[0], np.arange(1, n + 1) / n, [1]])
    grid = np.linspace(-3.2, 3.2, 300)
    truth = stats.norm.cdf(grid)
    inside = bool(np.all(np.abs(np.searchsorted(data, grid, side="right") / n - truth) <= eps))
    fig, ax = plt.subplots(figsize=(WIDTH, 3.6))
    ax.fill_between(xs, np.clip(ecdf - eps, 0, 1), np.clip(ecdf + eps, 0, 1), step="post", color=BLUE, alpha=0.16, lw=0,
                    label=f"95% band: empirical CDF ± {eps:.3f}")
    ax.step(xs, ecdf, where="post", color=BLUE, lw=1.4, label="empirical CDF, n = 100")
    ax.plot(grid, truth, color=AMBER, ls="--", label="true CDF")
    ax.legend(loc="upper left")
    verdict = "holds the whole true CDF" if inside else "misses part of the true CDF"
    ax.set(xlabel="x", ylabel="F(x)", xlim=(-3.2, 3.2), ylim=(-0.03, 1.03), title=f"For this sample the DKW band {verdict}")
    return fig


def bootstrap_median_bars():
    data = (2, 5, 5, 9)
    medians = [statistics.median(r) for r in itertools.product(data, repeat=4)]
    values = sorted(set(medians))
    counts = [medians.count(v) for v in values]
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3))
    ax.bar(values, counts, width=0.42, color=BLUE, lw=0)
    ax.text(5, counts[values.index(5.0)] + 3, "128 of 256", ha="center", fontsize=9)
    ax.set(xlabel="median of the resample", ylabel="resamples (out of 256)", xticks=values, ylim=(0, 142),
           title="Half of all resamples of (2, 5, 5, 9) have median 5")
    ax.set_xticklabels(["2", "3.5", "5", "5.5", "7", "9"])
    return fig


# ------------------------------------------------------------- chapter 7 ----

def uniform_likelihood():
    x_max, n = 4.2, 5
    theta = np.linspace(x_max, 9, 200)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    ax.plot([0, x_max], [0, 0], color=BLUE)
    ax.plot(theta, (x_max / theta) ** n, color=BLUE)
    ax.plot([x_max] * 2, [0, 1], color=BLUE, lw=0.8, ls=":")
    ax.plot(x_max, 0, "o", mfc=PAPER, mec=BLUE, ms=6)
    ax.plot(x_max, 1, "o", color=BLUE, ms=6)
    note(ax, "the peak is at the jump:\nMLE = largest observation", (x_max, 1), (5.4, 0.82))
    ax.text(1.0, 0.07, "impossible: θ is below\nsome observation", color=GREY, fontsize=9)
    ax.set(xlabel="θ", ylabel="likelihood (peak = 1)", xlim=(0, 9), ylim=(-0.06, 1.1), xticks=[0, x_max, 9],
           title="Uniform(0, θ): the likelihood jumps at the largest observation, then falls")
    ax.set_xticklabels(["0", "largest\nobservation", "9"])
    return fig


def fisher_information_curvature():
    lam = np.linspace(0.8, 5.2, 300)
    peak = 2.5
    fig, ax = plt.subplots(figsize=(WIDTH, 3.5))
    for n, color, dash in ((40, BLUE, "-"), (4, AMBER, "--")):
        relative = n * (peak * np.log(lam / peak) - (lam - peak))
        relative[relative < -5] = np.nan   # stop each curve at the bottom of the frame
        ax.plot(lam, relative, color=color, ls=dash)
    ax.axvline(peak, color=GREY, lw=0.8, ls=":")
    ax.text(3.45, -3.6, "n = 40: sharp peak,\nhigh information", color=INK, fontsize=9)
    ax.text(4.0, -0.55, "n = 4: flat peak,\nlow information", color=INK, fontsize=9, va="top")
    ax.set(xlabel="λ", ylabel="log-likelihood minus its maximum", xlim=(0.8, 5.2), ylim=(-5, 0.3), xticks=[1, 2.5, 4],
           title="Same peak at 2.5, different curvature: more data pins λ down")
    return fig


# ------------------------------------------------------------- chapter 8 ----

def power_curve():
    mu = np.linspace(-1, 1, 300)
    shift = math.sqrt(25) * mu
    power = stats.norm.sf(1.96 - shift) + stats.norm.cdf(-1.96 - shift)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    ax.axhline(0.05, color=GREY, lw=0.8, ls="--")
    ax.plot(mu, power, color=BLUE)
    for m in (0.25, 0.5):
        p = stats.norm.sf(1.96 - 5 * m) + stats.norm.cdf(-1.96 - 5 * m)
        ax.plot(m, p, "o", color=BLUE, ms=6)
    note(ax, "μ = 0.25: power 0.24", (0.25, 0.24), (0.42, 0.14))
    note(ax, "μ = 0.5: power 0.71", (0.5, 0.705), (0.62, 0.58))
    ax.text(-0.98, 0.07, "size 0.05", color=GREY, fontsize=9, va="bottom")
    ax.set(xlabel="true mean μ", ylabel="probability of rejecting H₀", xlim=(-1.02, 1.02), ylim=(0, 1.04),
           title="Power is lowest at the null and climbs with the size of the effect (n = 25, σ = 1)")
    return fig


def p_value_two_tails():
    w = 0.018 / math.sqrt(0.048 * 0.952 / 1000 + 0.066 * 0.934 / 1000)
    z = np.linspace(-4, 4, 400)
    density = stats.norm.pdf(z)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.2))
    ax.plot(z, density, color=BLUE)
    for side in (z <= -w, z >= w):
        ax.fill_between(z[side], density[side], color=BLUE, alpha=0.35, lw=0)
    ax.axvline(w, color=INK, lw=0.9)
    ax.text(w + 0.08, 0.36, f"observed W = {w:.2f}", fontsize=9, va="center")
    tail = stats.norm.sf(w)
    note(ax, f"area {tail:.3f}", (2.1, 0.02), (2.7, 0.12))
    note(ax, f"area {tail:.3f}", (-2.1, 0.02), (-2.7, 0.12), ha="right")
    ax.set(xlabel="Wald statistic if H₀ were true", ylabel="density", xlim=(-4, 4), ylim=(0, 0.43), xticks=[-4, -2, 0, 2, 4],
           title=f"The p-value {2 * tail:.3f} is the area at least as far out as the observed statistic")
    return fig


def bh_procedure():
    p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.060, 0.074, 0.205, 0.212, 0.216])
    rank = np.arange(1, 11)
    line = rank * 0.05 / 10
    rejected = rank <= np.max(rank[p <= line])
    fig, ax = plt.subplots(figsize=(WIDTH, 3.6))
    ax.plot(rank, line, color=AMBER)
    ax.axhline(0.005, color=GREY, lw=0.8, ls="--")
    ax.plot(rank[rejected], p[rejected], "o", color=BLUE, ms=7)
    ax.plot(rank[~rejected], p[~rejected], "o", mfc=PAPER, mec=BLUE, ms=7)
    ax.plot([], [], "o", color=BLUE, ms=7, label="rejected")
    ax.plot([], [], "o", mfc=PAPER, mec=BLUE, ms=7, label="not rejected")
    ax.legend(loc="lower right")
    ax.text(5.3, 0.0135, "BH line: rank × 0.05 / 10", color=INK, fontsize=9)
    ax.text(3.2, 0.0056, "Bonferroni threshold 0.005", color=GREY, fontsize=9, va="bottom")
    ax.set_yscale("log")
    log_ticks(ax.yaxis, [0.001, 0.01, 0.1], ["0.001", "0.01", "0.1"])
    ax.set(xlabel="rank of the p-value (smallest first)", ylabel="p-value", xticks=rank, xlim=(0.5, 10.5), ylim=(0.0006, 0.4),
           title="Benjamini–Hochberg rejects the two p-values that lie under its line")
    return fig


# ------------------------------------------------------------------ story ----

def ab_gap_under_no_difference():
    pooled = (48 + 66) / 2000
    sd = math.sqrt(2 * 1000 * pooled * (1 - pooled))
    gap = np.linspace(-42, 42, 400)
    density = stats.norm.pdf(gap, 0, sd)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.2))
    ax.plot(gap, density, color=BLUE)
    for side in (gap <= -18, gap >= 18):
        ax.fill_between(gap[side], density[side], color=BLUE, alpha=0.35, lw=0)
    ax.axvline(18, color=INK, lw=0.9)
    ax.text(19, 0.035, "observed gap: 18", fontsize=9, va="center")
    both = 2 * stats.norm.sf(18 / sd)
    note(ax, f"luck gives a gap this big\nabout {both:.0%} of the time", (-22, 0.004), (-41, 0.022))
    ax.set(xlabel="gap in buyers between two equally good buttons (Normal approximation)", ylabel="density",
           xlim=(-42, 42), ylim=(0, 0.042), xticks=[-36, -18, 0, 18, 36],
           title="If the buttons were equally good, how big a gap would luck produce?")
    return fig


FIGURES = {
    "birthday-curve": birthday_curve,
    "cdf-three-flips": cdf_three_flips,
    "named-distributions": named_distributions,
    "joint-density-slice": joint_density_slice,
    "sum-of-two-uniforms": sum_of_two_uniforms,
    "running-mean-normal-vs-cauchy": running_mean_normal_vs_cauchy,
    "tail-bounds": tail_bounds,
    "jensen-tangent": jensen_tangent,
    "lln-proportion-of-sixes": lln_proportion_of_sixes,
    "clt-exponential-means": clt_exponential_means,
    "delta-method-tangent": delta_method_tangent,
    "sampling-distribution-worlds": sampling_distribution_worlds,
    "ci-coverage": ci_coverage,
    "ecdf-four-points": ecdf_four_points,
    "dkw-band": dkw_band,
    "bootstrap-median-bars": bootstrap_median_bars,
    "uniform-likelihood": uniform_likelihood,
    "fisher-information-curvature": fisher_information_curvature,
    "power-curve": power_curve,
    "p-value-two-tails": p_value_two_tails,
    "bh-procedure": bh_procedure,
    "ab-gap-under-no-difference": ab_gap_under_no_difference,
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
