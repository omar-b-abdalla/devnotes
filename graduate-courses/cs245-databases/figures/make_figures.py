"""Draw every figure used in the CS 245 (Databases) notes.

Run:  python make_figures.py            (writes the .svg files and one .gif next to this script)

Each figure is one function that returns a matplotlib Figure. Most are diagrams
built from boxes and arrows. A few are computed from the numbers in the notes
(join costs, Bloom filter error, the LSH S-curve) or from a small simulation
with a fixed seed (distances in high dimensions).
"""

from __future__ import annotations

import logging
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle, Wedge

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # quiet when a listed font is missing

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



CARD = "#ffffff"    # fill of plain boxes
TINT = "#dbe6ff"    # light blue fill for highlighted boxes
WARM = "#f6e3cf"    # light amber fill


def log_ticks(axis, values, labels):
    axis.set_ticks(values)
    axis.set_ticklabels(labels)
    axis.set_minor_locator(matplotlib.ticker.NullLocator())


def canvas(height, title=None, width=100):
    """A blank drawing area `width` by `height` units, with no axes."""
    fig, ax = plt.subplots(figsize=(WIDTH, WIDTH * height / width))
    ax.set(xlim=(0, width), ylim=(0, height))
    ax.set_aspect("equal")
    ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.9 if title else 0.99)
    if title:
        ax.set_title(title)
    return fig, ax


def box(ax, x, y, w, h, text="", fill=CARD, edge=INK, color=INK, size=9, dashed=False, weight="regular"):
    """A rounded box with centred text. (x, y) is the lower-left corner."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fill, ec=edge,
                                lw=1.4, ls="--" if dashed else "-"))
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", color=color, fontsize=size, fontweight=weight)


def arrow(ax, start, end, text=None, color=INK, shift=(0, 1.8), size=9, dashed=False, ha="center"):
    """An arrow from `start` to `end`, with optional text next to its middle."""
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5, ls="--" if dashed else "-", shrinkA=0, shrinkB=0,
                                mutation_scale=13))
    if text:
        ax.text((start[0] + end[0]) / 2 + shift[0], (start[1] + end[1]) / 2 + shift[1], text,
                ha=ha, va="center", color=INK, fontsize=size)


def xor(ax, x, y, r=1.6):
    """The XOR symbol: a circle with a plus."""
    ax.add_patch(Circle((x, y), r, fc=PAPER, ec=INK, lw=1.4))
    ax.plot([x - r, x + r], [y, y], color=INK, lw=1.4)
    ax.plot([x, x], [y - r, y + r], color=INK, lw=1.4)


GREEN_TINT = "#d7efe6"   # light green fill
ALARM_TINT = "#f7d5dd"   # light red fill, only for misses


def vline(ax, x, y0, y1, color=INK, lw=1.5, dashed=False):
    ax.plot([x, x], [y0, y1], color=color, lw=lw, ls="--" if dashed else "-")


# ------------------------------------------------------------- chapter 1 ----

def three_levels():
    fig, ax = canvas(52, "Three levels: each one hides the level below it")
    for i, name in enumerate(["view: front desk", "view: doctors", "view: billing"]):
        box(ax, 8 + i * 29, 41, 26, 7, name, fill=TINT)
        arrow(ax, (21 + i * 29, 41), (21 + i * 29, 33.5))
    box(ax, 8, 25, 84, 8, "conceptual level: tables, columns, constraints", fill=WARM)
    arrow(ax, (50, 25), (50, 17.5))
    box(ax, 8, 9, 84, 8, "physical level: files, pages, indexes", fill=CARD)
    ax.text(53, 21.2, "mapping", fontsize=9, color=GREY, va="center")
    ax.text(82, 37.2, "mappings", fontsize=9, color=GREY, va="center")
    ax.text(50, 3.5, "Change a level, redefine its mapping, and the levels above don't notice.", ha="center", fontsize=9, color=GREY)
    return fig


def dbms_layers():
    fig, ax = canvas(74, "Inside a DBMS: a query travels down, pages travel up")
    layers = [("parser", CARD), ("optimizer", CARD), ("execution engine", CARD), ("access methods: files and indexes", TINT),
              ("buffer manager", TINT), ("disk manager", TINT)]
    ax.text(30, 69.5, "SQL query", ha="center", va="center", fontsize=10)
    y = 58
    arrow(ax, (30, 67.5), (30, 65))
    for i, (name, fill) in enumerate(layers):
        box(ax, 6, y, 48, 7, name, fill=fill)
        if i < len(layers) - 1:
            arrow(ax, (30, y), (30, y - 2.6))
        y -= 9.6
    arrow(ax, (30, y + 9.6), (30, y + 6.4))
    ax.add_patch(Ellipse((30, y + 3.4), 22, 5.5, fc=WARM, ec=INK, lw=1.4))
    ax.text(30, y + 3.4, "disk", ha="center", va="center", fontsize=9)
    box(ax, 66, 20, 30, 26, "transaction\nmanager\n\nlocks + log", fill=WARM)
    for target in (42.3, 32.7, 23.1):
        ax.annotate("", xy=(54, target), xytext=(66, target), arrowprops=dict(arrowstyle="<|-|>", color=GREY, lw=1.2))
    ax.text(58, 63.5, "query processor", fontsize=9, color=GREY, va="center")
    ax.plot([56, 56], [39.5, 65], color=SOFT, lw=1.0)
    return fig


# ------------------------------------------------------------- chapter 4 ----

def warehouse_pipeline():
    fig, ax = canvas(44, "From the systems that run the business to the ones that study it")
    for i, name in enumerate(["OLTP database", "CRM", "logs"]):
        box(ax, 2, 30 - i * 11, 20, 7, name, fill=CARD)
        arrow(ax, (22, 33.5 - i * 11), (30, 24 + (1 - i) * 2.2))
    box(ax, 30, 17, 14, 12, "ETL", fill=WARM, size=10)
    arrow(ax, (44, 23), (52, 23))
    ax.add_patch(Rectangle((52, 13), 18, 18, fc=TINT, ec="none"))
    ax.plot([52, 52], [13, 31], color=INK, lw=1.4)
    ax.plot([70, 70], [13, 31], color=INK, lw=1.4)
    ax.add_patch(Ellipse((61, 31), 18, 5, fc=TINT, ec=INK, lw=1.4))
    ax.add_patch(Ellipse((61, 13), 18, 5, fc=TINT, ec=INK, lw=1.4, zorder=1))
    ax.add_patch(Rectangle((52.3, 13), 17.4, 3, fc=TINT, ec="none", zorder=2))
    ax.text(61, 21.5, "data\nwarehouse", ha="center", va="center", fontsize=9)
    box(ax, 79, 28, 19, 7, "data marts", fill=CARD)
    box(ax, 79, 10, 19, 7, "BI dashboards", fill=CARD)
    arrow(ax, (70, 25), (79, 31))
    arrow(ax, (70, 19), (79, 14))
    ax.text(12, 3, "operational sources", ha="center", fontsize=9, color=GREY)
    ax.text(37, 11.5, "extract, transform,\nload", ha="center", va="center", fontsize=8, color=GREY)
    return fig


def data_cube():
    fig, ax = canvas(62, "A cube of facts: each cell is one measure for one combination")
    n, s = 3, 9.0                      # cells per side, cell size
    dx, dy = 4.2, 3.2                  # how far one cell goes "back" on the page
    x0, y0 = 30, 12
    dates = ["1 Mar", "2 Mar", "3 Mar"]
    routes = ["RUH–JED", "RUH–DXB", "JED–CAI"]
    fares = ["Economy", "Business", "First"]

    def front(i, j, fill):
        ax.add_patch(Rectangle((x0 + i * s, y0 + j * s), s, s, fc=fill, ec=INK, lw=1.0))

    def top(i, k, fill):
        x, y = x0 + i * s + k * dx, y0 + n * s + k * dy
        ax.add_patch(Polygon([(x, y), (x + s, y), (x + s + dx, y + dy), (x + dx, y + dy)], closed=True, fc=fill, ec=INK, lw=1.0))

    def side(j, k, fill):
        x, y = x0 + n * s + k * dx, y0 + j * s + k * dy
        ax.add_patch(Polygon([(x, y), (x + dx, y + dy), (x + dx, y + dy + s), (x, y + s)], closed=True, fc=fill, ec=INK, lw=1.0))

    hot = (0, 2, 0)                    # date index, fare index (height), route index (depth)
    for i in range(n):
        for j in range(n):
            front(i, j, TINT if (i, j) == (hot[0], hot[1]) else CARD)
    for i in range(n):
        for k in range(n):
            top(i, k, TINT if (i, k) == (hot[0], 0) else WARM)
    for j in range(n):
        for k in range(n):
            side(j, k, "#efe9dd")
    for i, name in enumerate(dates):
        ax.text(x0 + (i + 0.5) * s, y0 - 3, name, ha="center", fontsize=8)
    ax.text(x0 + 1.5 * s, y0 - 7.5, "Date", ha="center", fontsize=10)
    for j, name in enumerate(fares):
        ax.text(x0 - 2, y0 + (2 - j + 0.5) * s, name, ha="right", va="center", fontsize=8)
    ax.text(x0 - 18, y0 + 1.5 * s, "Fare\nclass", ha="center", va="center", fontsize=10)
    for k, name in enumerate(routes):
        ax.text(x0 + n * s + (k + 0.5) * dx + 2.2, y0 + (k + 0.5) * dy - 2.2, name, ha="left", va="center", fontsize=8)
    ax.text(x0 + n * s + 22, y0 + 9, "Route", ha="left", va="center", fontsize=10)
    note(ax, "revenue for\n(1 Mar, RUH–JED, Economy)", (x0 + 0.5 * s, y0 + 2.5 * s), (4, 52), ha="left")
    return fig


def view_lattice():
    sizes = {"rdf": "1,000,000", "rd": "500,000", "rf": "20,000", "df": "300,000", "r": "5,000", "d": "3,650", "f": "5", "∅": "1"}
    spots = {"rdf": (50, 50), "rd": (22, 36), "rf": (50, 36), "df": (78, 36), "r": (22, 22), "d": (50, 22), "f": (78, 22), "∅": (50, 8)}
    edges = [("rdf", "rd"), ("rdf", "rf"), ("rdf", "df"), ("rd", "r"), ("rd", "d"), ("rf", "r"), ("rf", "f"),
             ("df", "d"), ("df", "f"), ("r", "∅"), ("d", "∅"), ("f", "∅")]
    picked = {"rdf": "always stored", "rf": "greedy pick 1", "df": "greedy pick 2"}
    fig, ax = canvas(60, "The lattice of groupings: a view can answer everything below it")
    for a, b in edges:
        ax.plot([spots[a][0], spots[b][0]], [spots[a][1] - 4, spots[b][1] + 4], color=INK, lw=1.1)
    for name, (x, y) in spots.items():
        chosen = name in picked
        rows = "1 row" if sizes[name] == "1" else f"{sizes[name]} rows"
        text = f"{name}:  {rows}" + (f"\n{picked[name]}" if chosen else "")
        box(ax, x - 11, y - 4, 22, 8, text, fill=TINT if chosen else CARD, edge=BLUE if chosen else INK, size=8)
    ax.text(3, 5, "r = route, d = day, f = fare class", fontsize=9, color=GREY)
    return fig


# ------------------------------------------------------------- chapter 5 ----

def disk_anatomy():
    fig, ax = canvas(52, "A disk from the side and from above")
    # side view: three platters on a spindle, one arm per surface
    ax.add_patch(Rectangle((20.5, 8), 3, 34, fc=SOFT, ec=INK, lw=1.2))
    for y in (14, 24, 34):
        ax.add_patch(Rectangle((6, y), 32, 2.2, fc=WARM, ec=INK, lw=1.2))
        ax.add_patch(Rectangle((30.5, y - 0.6), 2.4, 3.4, fc="none", ec=BLUE, lw=2.0))   # the same track on every platter
        ax.plot([33, 45], [y + 3.6, y + 3.6], color=INK, lw=1.6)
        ax.plot(33, y + 3.6, "v", color=INK, ms=6)
    ax.add_patch(Rectangle((45, 10), 2.5, 32, fc=SOFT, ec=INK, lw=1.2))
    ax.text(22, 45, "spindle", ha="center", fontsize=9)
    ax.text(46.2, 45, "arm assembly", ha="center", fontsize=9)
    ax.text(6, 9.5, "platter", fontsize=9)
    note(ax, "cylinder: the same track\non every surface", (31.7, 13.2), (16, 3), ha="left")
    ax.text(34.5, 39.6, "head", fontsize=8, color=GREY, va="bottom")
    # top view: tracks, one sector, the arm
    cx, cy = 76, 25
    for radius in (19, 15.5, 12, 8.5, 5):
        ax.add_patch(Circle((cx, cy), radius, fc=WARM if radius == 19 else "none", ec=SOFT if radius != 12 else BLUE, lw=1.0 if radius != 12 else 2.2))
    ax.add_patch(Circle((cx, cy), 19, fc="none", ec=INK, lw=1.4))
    ax.add_patch(Circle((cx, cy), 1.6, fc=SOFT, ec=INK, lw=1.2))
    ax.add_patch(Wedge((cx, cy), 15.5, 200, 235, width=3.5, fc=AMBER, ec=INK, lw=1.0))
    ax.plot([98, cx + 12 * math.cos(0.5)], [46, cy + 12 * math.sin(0.5)], color=INK, lw=2.0)
    ax.plot(cx + 12 * math.cos(0.5), cy + 12 * math.sin(0.5), "o", color=INK, ms=6)
    ax.text(cx, cy + 20.5, "one surface", ha="center", fontsize=9)
    note(ax, "track", (cx + 12 * math.cos(-0.9), cy + 12 * math.sin(-0.9)), (93, 4), ha="left")
    note(ax, "sector", (cx + 13.7 * math.cos(3.8), cy + 13.7 * math.sin(3.8)), (52, 6), ha="left")
    return fig


def slotted_page():
    fig, ax = canvas(56, "A slotted page: records from the top, slot directory from the bottom")
    x, w = 22, 46
    ax.add_patch(Rectangle((x, 4), w, 48, fc=CARD, ec=INK, lw=1.6))
    records = [("record A (60 bytes)", 44, 8), ("record B (30 bytes)", 39, 5), ("record C (45 bytes)", 32.5, 6.5)]
    for name, y, h in records:
        ax.add_patch(Rectangle((x, y), w, h, fc=TINT, ec=INK, lw=1.0))
        ax.text(x + w / 2, y + h / 2, name, ha="center", va="center", fontsize=9)
    ax.text(x + w / 2, 23, "free space", ha="center", va="center", fontsize=9, color=GREY)
    cells = [("slot 3\n(90, 45)", 10), ("slot 2\n(60, 30)", 10), ("slot 1\n(0, 60)", 10), ("3\nslots", 7), ("free\nat 135", 9)]
    cx = x
    for text, width in cells:
        ax.add_patch(Rectangle((cx, 4), width, 9, fc=WARM, ec=INK, lw=1.0))
        ax.text(cx + width / 2, 8.5, text, ha="center", va="center", fontsize=8)
        cx += width
    ax.annotate("", xy=(x + w + 4, 31), xytext=(x + w + 4, 51), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
    ax.text(x + w + 6, 41, "records\ngrow down", fontsize=9, color=GREY, va="center")
    ax.annotate("", xy=(x + w + 4, 15), xytext=(x + w + 4, 5), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2))
    ax.text(x + w + 6, 10, "directory\ngrows up", fontsize=9, color=GREY, va="center")
    ax.text(x - 2, 8.5, "slot directory:\n(offset, length)", ha="right", va="center", fontsize=9, color=INK)
    ax.annotate("", xy=(x + 4, 32.5), xytext=(x + 5, 13), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.3, connectionstyle="arc3,rad=-0.25"))
    ax.text(x - 2, 23, "slot 3 points\nto record C", ha="right", va="center", fontsize=9, color=INK)
    return fig


def lru_vs_mru():
    requests = list("ABCD" * 3)

    def run(policy):
        frames, last_used, misses = [], {}, []
        for t, page in enumerate(requests):
            miss = page not in frames
            if miss:
                if len(frames) == 3:
                    pick = min if policy == "LRU" else max
                    victim = pick(frames, key=lambda p: last_used[p])
                    frames.remove(victim)
                frames.append(page)
            last_used[page] = t
            misses.append(miss)
        return misses

    fig, ax = canvas(34, "Three frames, a four-page file scanned three times")
    for row, policy in enumerate(("LRU", "MRU")):
        misses = run(policy)
        y = 18 - row * 12
        ax.text(7, y + 3, policy, ha="right", va="center", fontsize=10)
        for t, (page, miss) in enumerate(zip(requests, misses)):
            x = 10 + t * 5.6 + (t // 4) * 2.2
            ax.add_patch(Rectangle((x, y), 5.6, 6, fc=ALARM_TINT if miss else CARD, ec=INK, lw=1.0))
            ax.text(x + 2.8, y + 3, page, ha="center", va="center", fontsize=9, fontweight="bold" if miss else "regular")
        ax.text(86, y + 3, f"{sum(misses)} disk reads", va="center", fontsize=9)
    for scan in range(3):
        ax.text(10 + scan * 24.6 + 11.2, 27, f"scan {scan + 1}", ha="center", fontsize=9, color=GREY)
    ax.add_patch(Rectangle((10, 0.6), 4, 3, fc=ALARM_TINT, ec=INK, lw=1.0))
    ax.text(15.5, 2.1, "shaded: the page was not in the buffer, so it is read from disk", fontsize=8, color=GREY, va="center")
    return fig


# ------------------------------------------------------------- chapter 6 ----

def node(ax, x, y, keys, cell=6.5, h=6, fill=CARD, edge=INK):
    """A tree node drawn as a row of key cells, centred at x. Returns its width."""
    width = cell * len(keys)
    for i, key in enumerate(keys):
        ax.add_patch(Rectangle((x - width / 2 + i * cell, y), cell, h, fc=fill, ec=edge, lw=1.2))
        ax.text(x - width / 2 + (i + 0.5) * cell, y + h / 2, str(key), ha="center", va="center", fontsize=9)
    return width


def bplus_tree():
    fig, ax = canvas(40, "A B+-tree: keys in the root only guide the search, the leaves hold the entries")
    node(ax, 50, 27, [20, 40], fill=WARM)
    leaves = [(18, [5, 10, 15]), (50, [20, 25, 30, 35]), (83, [40, 50])]
    starts = [43.5, 50, 56.5]
    labels = ["keys below 20", "20 up to 39", "40 and above"]
    for (x, keys), start, label in zip(leaves, starts, labels):
        node(ax, x, 8, keys, fill=TINT)
        arrow(ax, (start, 27), (x, 14))
        ax.text((start + x) / 2 + (7.5 if x == 50 else (-9 if x < 50 else 9)), 20.5, label, ha="center", fontsize=8, color=GREY)
    for a, b in ((27.75, 37), (63, 76.5)):
        ax.annotate("", xy=(b, 11), xytext=(a, 11), arrowprops=dict(arrowstyle="<|-|>", color=BLUE, lw=1.4))
    ax.text(50, 3, "the leaves are linked, so a range search walks sideways", ha="center", fontsize=9, color=GREY)
    ax.text(60, 30, "root", fontsize=9, color=GREY, va="center")
    return fig


# ------------------------------------------------------------- chapter 7 ----

def merge_passes():
    fig, ax = canvas(50, "Sorting 200 pages with 6 buffers: 34 runs, then 5-way merges")
    levels = [(34, 6, "pass 0: 34 sorted runs of 6 pages"), (7, 16, "pass 1: 7 runs"), (2, 27, "pass 2: 2 runs"), (1, 38, "pass 3: 1 sorted file")]
    width = 62
    centres = {}
    for count, y, label in levels:
        cell = width / 34 * (34 / count)
        centres[count] = []
        for i in range(count):
            gap = 0.5 if count > 1 else 0
            ax.add_patch(Rectangle((4 + i * cell + gap / 2, y), cell - gap, 5, fc=TINT if count == 1 else CARD, ec=INK, lw=1.0))
            centres[count].append(4 + (i + 0.5) * cell)
        ax.text(69, y + 2.5, label, fontsize=9, va="center")
    chain = [34, 7, 2, 1]
    ys = {34: 6, 7: 16, 2: 27, 1: 38}
    for lower, upper in zip(chain, chain[1:]):
        for i, x in enumerate(centres[lower]):
            parent = centres[upper][i // 5]
            ax.plot([x, parent], [ys[lower] + 5, ys[upper]], color=SOFT, lw=0.8)
    ax.text(4, 1.5, "Every pass reads and writes all 200 pages: 4 passes × 400 = 1,600 I/Os.", fontsize=9, color=GREY)
    return fig


def join_costs():
    names = ["tuple nested loops", "page nested loops", "index nested loops", "block nested loops", "sort-merge", "hash join"]
    costs = [50_001_000, 501_000, 221_000, 10_500, 7_500, 4_500]
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3))
    positions = np.arange(len(names))[::-1]
    ax.barh(positions, costs, height=0.6, color=[SOFT, SOFT, SOFT, BLUE, BLUE, BLUE], edgecolor=INK, linewidth=1.2)
    for y, cost in zip(positions, costs):
        ax.text(cost * 1.25, y, f"{cost:,}", va="center", fontsize=9)
    ax.set_xscale("log")
    ax.set(yticks=positions, yticklabels=names, xlim=(1_000, 2e9), xlabel="page I/Os (log scale)",
           title="The same join, six ways: from 50 million I/Os down to 4,500")
    log_ticks(ax.xaxis, [1e3, 1e4, 1e5, 1e6, 1e7, 1e8], ["1k", "10k", "100k", "1M", "10M", "100M"])
    ax.tick_params(axis="y", length=0)
    return fig


# ------------------------------------------------------------- chapter 8 ----

def mbr_false_positive():
    fig, ax = canvas(46, "The MBR test can say yes when the object says no")
    shape = [(22, 8), (62, 8), (62, 18), (36, 18), (36, 38), (22, 38)]
    ax.add_patch(Polygon(shape, closed=True, fc=TINT, ec=INK, lw=1.4))
    ax.add_patch(Rectangle((22, 8), 40, 30, fc="none", ec=GREY, lw=1.4, ls="--"))
    ax.add_patch(Rectangle((48, 25), 11, 9, fc=ALARM_TINT, ec=ALARM, lw=1.6))
    ax.text(29, 13, "object", ha="center", va="center", fontsize=9)
    note(ax, "its MBR (dashed)", (62, 36), (68, 41), ha="left")
    note(ax, "query window: overlaps the MBR\nbut not the object.\nA false positive, removed\nby the refine step.", (59, 29), (68, 24), ha="left")
    return fig


def rtree():
    fig, ax = canvas(50, "An R-tree groups nearby objects into rectangles, which may overlap")
    groups = {
        "R1": [(5, 30, 6, 4), (14, 36, 5, 5), (8, 22, 7, 3), (16, 27, 5, 4)],
        "R2": [(22, 33, 6, 5), (33, 38, 5, 4), (36, 29, 6, 4), (28, 24, 4, 4)],
        "R3": [(12, 6, 6, 4), (22, 10, 5, 5), (31, 5, 7, 4), (38, 13, 5, 4)],
    }
    colours = {"R1": BLUE, "R2": AMBER, "R3": GREEN}
    letters = iter("abcdefghijkl")
    names = {}
    for group, rects in groups.items():
        xs0 = min(r[0] for r in rects); ys0 = min(r[1] for r in rects)
        xs1 = max(r[0] + r[2] for r in rects); ys1 = max(r[1] + r[3] for r in rects)
        ax.add_patch(Rectangle((xs0 - 1, ys0 - 1), xs1 - xs0 + 2, ys1 - ys0 + 2, fc="none", ec=colours[group], lw=1.6, ls="--"))
        if group == "R3":
            ax.text(xs0 - 0.5, ys0 - 2, group, fontsize=9, color=INK, va="top")
        else:
            ax.text(xs0 - 0.5 if group == "R1" else xs1 - 2.5, ys1 + 2, group, fontsize=9, color=INK, va="bottom")
        names[group] = []
        for (x, y, w, h) in rects:
            letter = next(letters)
            names[group].append(letter)
            ax.add_patch(Rectangle((x, y), w, h, fc=CARD, ec=INK, lw=1.1))
            ax.text(x + w / 2, y + h / 2, letter, ha="center", va="center", fontsize=8)
    ax.plot([50, 50], [2, 46], color=SOFT, lw=1.0)
    node(ax, 76, 34, ["R1", "R2", "R3"], cell=7, fill=WARM)
    for i, group in enumerate(("R1", "R2", "R3")):
        x = 60 + i * 16
        node(ax, x, 14, names[group], cell=3.6, h=5.5, fill=CARD, edge=INK)
        arrow(ax, (69 + i * 7, 34), (x, 19.5), color=colours[group])
    ax.text(76, 42.5, "root", ha="center", fontsize=9, color=GREY)
    ax.text(76, 9, "leaves: one entry per object", ha="center", fontsize=9, color=GREY)
    return fig


def distance_concentration():
    rng = np.random.default_rng(0)                 # the same draws as the table in the notes
    dims = (2, 10, 100, 1000)
    fig, axes = plt.subplots(1, 4, figsize=(WIDTH, 2.5), sharey=True, gridspec_kw={"wspace": 0.12})
    for ax, d in zip(axes, dims):
        points, query = rng.random((10_000, d)), rng.random(d)
        dist = np.sqrt(((points - query) ** 2).sum(axis=1))
        ax.hist(dist / dist.mean(), bins=np.linspace(0, 2.2, 45), color=BLUE, alpha=0.45, ec="none")
        ax.set_title(f"d = {d:,}\nratio {dist.max() / dist.min():.3g}", loc="center", fontsize=9)
        ax.set(xlim=(0, 2.2), xticks=[0, 1, 2], yticks=[])
        ax.spines["left"].set_visible(False)
    fig.supxlabel("distance from the query ÷ average distance.  ratio = farthest ÷ nearest.\n10,000 uniform random points per panel, simulated with seed 0.", fontsize=9, y=-0.16)
    fig.suptitle("As the dimension grows, every point ends up about equally far away", x=0.125, ha="left", fontsize=10, y=1.16)
    return fig


def lsh_projection():
    rng = np.random.default_rng(3)
    points = np.array([[2.0, 6.5], [2.8, 7.4], [3.4, 6.1], [6.3, 8.6], [7.0, 7.7], [8.0, 6.4], [8.9, 5.6], [5.0, 4.6]])
    direction = np.array([math.cos(0.35), math.sin(0.35)])
    origin = np.array([1.0, 0.6])
    w = 2.4
    fig, ax = plt.subplots(figsize=(WIDTH, 3.9))
    t = np.array([0, 4 * w + 0.6])
    ax.plot(origin[0] + t * direction[0], origin[1] + t * direction[1], color=INK, lw=1.6)
    normal = np.array([-direction[1], direction[0]])
    for k in range(5):
        p = origin + k * w * direction
        ax.plot([p[0] - 0.22 * normal[0], p[0] + 0.22 * normal[0]], [p[1] - 0.22 * normal[1], p[1] + 0.22 * normal[1]], color=INK, lw=1.6)
        if k < 4:
            mid = origin + (k + 0.5) * w * direction - 0.55 * normal
            ax.text(mid[0], mid[1], f"bucket {k}", ha="center", va="center", fontsize=9, rotation=math.degrees(0.35))
    palette = [BLUE, AMBER, GREEN, GREY]
    markers = ["o", "s", "^", "D"]
    for point in points:
        along = float((point - origin) @ direction)
        foot = origin + along * direction
        bucket = int(along // w)
        ax.plot([point[0], foot[0]], [point[1], foot[1]], color=SOFT, lw=1.0, ls=":")
        ax.plot(*point, markers[bucket], color=palette[bucket], ms=8, mec=INK, mew=1.0)
    ax.text(6.6, 1.2, "points with the same marker\nland in the same bucket", fontsize=9, va="top")
    ax.set_aspect("equal")
    ax.set(xlim=(0, 11.5), ylim=(-0.3, 9.6), xticks=[], yticks=[],
           title="One LSH function: project onto a random line, cut the line into buckets of width w")
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig


def lsh_s_curve():
    p = np.linspace(0, 1, 400)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.5))
    ax.plot(p, p, color=SOFT, ls="--")
    ax.plot(p, 1 - (1 - p**4) ** 8, color=BLUE)
    for prob, text, xytext in ((0.4, "far pair, p = 0.4:\na candidate 18.7% of the time", (0.5, 0.11)),
                               (0.8, "close pair, p = 0.8:\nfound 98.5% of the time", (0.04, 0.9))):
        value = 1 - (1 - prob**4) ** 8
        ax.plot(prob, value, "o", color=BLUE, ms=7, mec=INK, mew=1.0)
        note(ax, text, (prob, value), xytext)
    note(ax, "one hash function\nalone (dashed)", (0.3, 0.3), (0.04, 0.6), color=GREY)
    ax.text(0.71, 0.5, "k = 4, L = 8", fontsize=9, color=INK)
    ax.set(xlabel="p: chance that one hash function puts the two points together", ylabel="chance the pair becomes a candidate",
           xlim=(0, 1), ylim=(0, 1.03), title="AND then OR turns a weak hash into a sharp S-curve")
    return fig


# ------------------------------------------------------------- chapter 9 ----

LIBRARY = [  # (name, parent index, x, y, pre, post)
    ("library", None, 50, 44, 1, 12),
    ("book", 0, 22, 31, 2, 5), ("book", 0, 56, 31, 7, 9), ("journal", 0, 82, 31, 11, 11),
    ("title", 1, 7, 17, 3, 1), ("author", 1, 17, 17, 4, 2), ("author", 1, 27, 17, 5, 3), ("price", 1, 37, 17, 6, 4),
    ("title", 2, 46, 17, 8, 6), ("author", 2, 56, 17, 9, 7), ("price", 2, 66, 17, 10, 8),
    ("title", 3, 82, 17, 12, 10),
]


def xml_tree():
    fig, ax = canvas(52, "The library document as a tree")
    texts = {4: "Data at\nScale", 5: "Hana", 6: "Yusuf", 7: "40", 8: "Query\nEngines", 9: "Hana", 10: "55", 11: "Systems\nReview"}
    attributes = {1: '@id = "b1"\n@year = "2019"', 2: '@id = "b2"\n@year = "2023"', 3: '@id = "j1"\n@year = "2023"'}
    for name, parent, x, y, _, _ in LIBRARY:
        if parent is not None:
            ax.plot([LIBRARY[parent][2], x], [LIBRARY[parent][3] - 3, y + 3], color=INK, lw=1.1)
    for i, (name, parent, x, y, _, _) in enumerate(LIBRARY):
        box(ax, x - 4.6, y - 3, 9.2, 6, name, fill=WARM if parent is None else TINT if i < 4 else CARD, size=8)
        if i in texts:
            ax.plot([x, x], [y - 3, y - 5.5], color=SOFT, lw=1.0)
            ax.text(x, y - 6.2, texts[i], ha="center", va="top", fontsize=8, color=GREY)
        if i in attributes:
            side = -1 if i == 1 else 1
            ax.text(x + side * 5.6, y, attributes[i], ha="right" if side == -1 else "left", va="center", fontsize=7, color=AMBER)
    ax.text(3, 2, "boxes: elements.  grey: text.  @: attributes.", fontsize=9, color=GREY)
    return fig


def pre_post_plane():
    fig = plt.figure(figsize=(WIDTH, 3.6))
    left = fig.add_axes([0.0, 0.0, 0.56, 0.86])
    left.set(xlim=(0, 90), ylim=(8, 50))
    left.axis("off")
    in_b2 = {8, 9, 10}
    for name, parent, x, y, _, _ in LIBRARY:
        if parent is not None:
            left.plot([LIBRARY[parent][2], x], [LIBRARY[parent][3] - 2.6, y + 2.6], color=INK, lw=1.0)
    for i, (name, parent, x, y, pre, post) in enumerate(LIBRARY):
        fill = WARM if i == 2 else TINT if i in in_b2 else CARD
        left.add_patch(FancyBboxPatch((x - 4.6, y - 2.6), 9.2, 5.2, boxstyle="round,pad=0,rounding_size=1", fc=fill, ec=INK, lw=1.2))
        left.text(x, y, f"{pre}/{post}", ha="center", va="center", fontsize=8)
        if i == 0:
            left.text(x + 5.6, y, name, ha="left", va="center", fontsize=7.5, color=GREY)
        elif i < 4:
            left.text(x - 5.6, y, name + (" b1" if i == 1 else " b2" if i == 2 else ""), ha="right", va="center", fontsize=7.5, color=GREY)
        else:
            left.text(x, y - 4.8, name, ha="center", va="center", fontsize=7.5, color=GREY)
    left.set_title("Each element gets pre/post numbers", loc="left")
    right = fig.add_axes([0.66, 0.16, 0.33, 0.70])
    right.add_patch(Rectangle((7, 0), 6, 9, fc=TINT, ec="none"))
    for i, (name, parent, x, y, pre, post) in enumerate(LIBRARY):
        right.plot(pre, post, "s" if i == 2 else "o", color=AMBER if i == 2 else BLUE if i in in_b2 else GREY, ms=7 if i == 2 else 5.5, mec=INK, mew=0.8)
    right.plot([7, 7], [0, 9], color=AMBER, lw=1.0, ls="--")
    right.plot([7, 13], [9, 9], color=AMBER, lw=1.0, ls="--")
    right.text(6.5, 9, "book b2 (7/9)", fontsize=8, va="center", ha="right")
    right.text(12.7, 1.0, "its descendants", fontsize=8, ha="right", va="bottom")
    right.set(xlim=(0, 13), ylim=(0, 13), xlabel="pre", ylabel="post", xticks=[1, 4, 7, 10], yticks=[1, 5, 9, 12])
    right.set_title("Descendants of b2", loc="left")
    return fig


# ------------------------------------------------------------ chapter 10 ----

def lsm_tree():
    fig, ax = canvas(56, "An LSM tree: writes land in memory and sink down level by level")
    ax.plot([2, 98], [40, 40], color=SOFT, lw=1.0, ls="--")
    ax.text(97, 42, "memory", ha="right", fontsize=9, color=GREY)
    ax.text(97, 36.5, "disk", ha="right", fontsize=9, color=GREY)
    ax.text(6, 50, "write", fontsize=9, va="center")
    arrow(ax, (13, 50), (28, 48))
    arrow(ax, (13, 49), (12, 37.5))
    box(ax, 28, 43, 30, 8, "memtable (sorted)", fill=TINT)
    box(ax, 3, 30, 20, 7, "write-ahead log", fill=CARD)
    arrow(ax, (43, 43), (43, 35.5))
    ax.text(45, 37.6, "flush", fontsize=9, va="center")
    for i in range(4):
        box(ax, 30 + i * 8, 29, 6.5, 6, "", fill=WARM)
    ax.text(64, 32, "L0: small SSTables, newest first", fontsize=9, va="center")
    arrow(ax, (43, 29), (43, 23.5), "compact", shift=(7, 0))
    box(ax, 24, 17, 40, 6, "", fill=WARM)
    ax.text(66, 20, "L1: one sorted run", fontsize=9, va="center")
    arrow(ax, (43, 17), (43, 11.5), "compact", shift=(7, 0))
    box(ax, 8, 5, 72, 6, "", fill=WARM)
    ax.text(82, 8, "L2: T times\nlarger", fontsize=9, va="center")
    ax.text(3, 1.2, "A read checks the memtable, then L0, L1, L2, and stops at the first version it finds.", fontsize=8, color=GREY)
    return fig


def nsm_dsm_pax():
    fig, ax = canvas(50, "One table, three layouts on disk")
    cols = [TINT, WARM, GREEN_TINT]
    values = [["1", "Ali", "RUH"], ["2", "Mona", "JED"], ["3", "Omar", "RUH"], ["4", "Sara", "CAI"]]
    w, h = 6.6, 4.6

    def cell(x, y, text, fill):
        ax.add_patch(Rectangle((x, y), w, h, fc=fill, ec=INK, lw=0.9))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8)

    ax.text(3, 45.5, "the table", fontsize=9, color=GREY, va="center")
    for r, row in enumerate(values):
        for c, text in enumerate(row):
            cell(3 + c * w, 37.5 - r * h, text, cols[c])
    ax.text(3, 15, "colours follow\nthe columns", fontsize=8, color=GREY, va="center")

    ax.text(30, 45.5, "NSM (row store): whole rows, one after another", fontsize=9, va="center")
    for r, row in enumerate(values[:2]):
        for c, text in enumerate(row):
            cell(30 + (r * 3 + c) * w + r * 1.0, 37.5, text, cols[c])
    ax.text(30 + 6 * w + 2.4, 39.8, "…", fontsize=11, va="center")

    for x0, heading in ((30, "DSM (column store):\none file per column"), (64, "PAX: one page,\na minipage per column")):
        ax.text(x0, 30.5, heading, fontsize=9, va="center")
        for c in range(3):
            for r, row in enumerate(values):
                cell(x0 + r * w, 21.5 - c * (h + 1.0), row[c], cols[c])
    ax.add_patch(Rectangle((63, 9.3), 4 * w + 2, 17.8, fc="none", ec=INK, lw=1.4))
    return fig


def bloom_fpr():
    k = np.arange(1, 15)
    fpr = (1 - np.exp(-k / 10)) ** k
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3))
    ax.plot(k, fpr, "-o", color=BLUE, ms=5)
    ax.plot(7, fpr[6], "o", color=AMBER, ms=9, mec=INK, mew=1.0)
    note(ax, f"k = 7: about {fpr[6]:.4f}", (7, fpr[6]), (8.3, 0.03))
    ax.set_yscale("log")
    log_ticks(ax.yaxis, [0.01, 0.02, 0.05, 0.1], ["1%", "2%", "5%", "10%"])
    ax.set(xlabel="number of hash functions k", ylabel="false-positive rate", xticks=k, ylim=(0.006, 0.13),
           title="With 10 bits per key, 7 hash functions give the fewest false positives")
    return fig


# ------------------------------------------------------------ chapter 11 ----

def hash_ring():
    fig, ax = canvas(60, "Consistent hashing: adding a machine at 55 moves only the keys in (40, 55]")
    cx, cy, r = 38, 28, 20

    def at(position, radius=r):
        angle = math.pi / 2 - 2 * math.pi * position / 100
        return cx + radius * math.cos(angle), cy + radius * math.sin(angle)

    ax.add_patch(Wedge((cx, cy), r + 1.6, 90 - 3.6 * 55, 90 - 3.6 * 40, width=3.2, fc=WARM, ec="none"))
    ax.add_patch(Circle((cx, cy), r, fc="none", ec=INK, lw=1.4))
    for tick in range(0, 100, 10):
        x0, y0 = at(tick, r - 1); x1, y1 = at(tick, r + 1)
        ax.plot([x0, x1], [y0, y1], color=GREY, lw=1.0)
        tx, ty = at(tick, r - 4)
        ax.text(tx, ty, str(tick), ha="center", va="center", fontsize=7, color=GREY)
    for machine in (10, 40, 75):
        x, y = at(machine)
        ax.plot(x, y, "o", color=BLUE, ms=11, mec=INK, mew=1.0)
        tx, ty = at(machine, r + 6.5)
        ax.text(tx, ty, f"machine\nat {machine}", ha="center", va="center", fontsize=8)
    x, y = at(55)
    ax.plot(x, y, "s", color=AMBER, ms=11, mec=INK, mew=1.0)
    tx, ty = at(55, r + 6.5)
    ax.text(tx - 2, ty, "new machine\nat 55", ha="center", va="center", fontsize=8)
    for key in (5, 33, 60, 90):
        x, y = at(key)
        ax.plot(x, y, "o", color=PAPER, ms=7, mec=INK, mew=1.4)
    rows = [("key 5", "machine 10"), ("key 33", "machine 40"), ("key 60", "machine 75"), ("key 90", "wraps around to machine 10")]
    ax.text(70, 48, "each key goes clockwise\nto the next machine", fontsize=9, va="center")
    for i, (key, target) in enumerate(rows):
        ax.text(70, 39 - i * 5, f"{key}  →  {target}", fontsize=9, va="center")
    ax.plot(71.5, 14, "o", color=PAPER, ms=7, mec=INK, mew=1.4)
    ax.text(74, 14, "a key", fontsize=9, va="center")
    ax.add_patch(Rectangle((70, 6.5), 3, 3, fc=WARM, ec=INK, lw=0.8))
    ax.text(74, 8, "keys here move from 75 to 55", fontsize=9, va="center")
    return fig


# ------------------------------------------------------------ chapter 12 ----

def rdf_graph():
    fig, ax = canvas(50, "The triples as a graph (the two name triples are left out)")
    spots = {"Headache": (11, 34), "Aspirin": (45, 42), "Ibuprofen": (45, 28), "Celecoxib": (45, 14),
             "COX1": (82, 39), "COX2": (82, 21), "Inflammation": (82, 5)}
    edges = [("Aspirin", "Headache", "treats"), ("Ibuprofen", "Headache", "treats"), ("Aspirin", "COX1", "targets"),
             ("Ibuprofen", "COX1", "targets"), ("Ibuprofen", "COX2", "targets"), ("Celecoxib", "COX2", "targets"),
             ("COX2", "Inflammation", "involvedIn")]
    drugs = {"Aspirin", "Ibuprofen", "Celecoxib"}
    half = {name: (10.5 if name == "Inflammation" else 9.5) for name in spots}
    for a, b, label in edges:
        (xa, ya), (xb, yb) = spots[a], spots[b]
        if xa == xb:                                   # straight down
            start, end = (xa, ya - 3.5), (xb, yb + 3.5)
        elif xb < xa:                                  # to the left
            start, end = (xa - half[a], ya), (xb + half[b], yb)
        else:                                          # to the right
            start, end = (xa + half[a], ya), (xb - half[b], yb)
        ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.3, mutation_scale=12))
        ax.text((start[0] + end[0]) / 2, (start[1] + end[1]) / 2, label, ha="center", va="center", fontsize=8, color=INK,
                bbox=dict(fc=PAPER, ec="none", pad=1.2))
    for name, (x, y) in spots.items():
        box(ax, x - half[name], y - 3.5, 2 * half[name], 7, name, fill=TINT if name in drugs else WARM if name.startswith("COX") else CARD, size=9)
    ax.text(2, 2, "blue: drugs.  amber: proteins.\nwhite: conditions.", fontsize=8, color=GREY, va="center")
    return fig


# ----------------------------------------------------------- animation ----

def pregel_animation(path):
    """Example 12.2: four vertices in a path pass the largest value along, one hop per superstep."""
    steps = [[3, 6, 2, 1], [6, 6, 6, 2], [6, 6, 6, 6], [6, 6, 6, 6]]
    captions = ["superstep 0: everyone sends its value", "superstep 1: keep the largest value seen", "superstep 2: the 6 reaches D", "superstep 3: nothing changed, all halt"]
    fig, ax = plt.subplots(figsize=(5.2, 2.5))
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.04, top=0.80)
    ax.set(xlim=(0, 100), ylim=(0, 40))
    ax.axis("off")
    fig.suptitle("Pregel: the maximum spreads one hop per superstep", x=0.03, ha="left", fontsize=10)
    caption = ax.text(2, 36, "", fontsize=9)
    xs = [14, 38, 62, 86]
    for a, b in zip(xs, xs[1:]):
        ax.plot([a + 7, b - 7], [16, 16], color=INK, lw=1.5)
    circles, labels = [], []
    for x, name in zip(xs, "ABCD"):
        circle = Circle((x, 16), 7, fc=CARD, ec=INK, lw=1.5)
        ax.add_patch(circle)
        circles.append(circle)
        labels.append(ax.text(x, 16, "", ha="center", va="center", fontsize=13))
        ax.text(x, 4.5, name, ha="center", va="center", fontsize=9, color=GREY)

    def draw(frame):
        step = min(frame // 3, len(steps) - 1)          # hold each superstep for three frames
        for i, value in enumerate(steps[step]):
            changed = step > 0 and value != steps[step - 1][i]
            circles[i].set_facecolor(WARM if changed else TINT if value == 6 else CARD)
            labels[i].set_text(str(value))
        caption.set_text(captions[step])
        return circles + labels + [caption]

    FuncAnimation(fig, draw, frames=3 * len(steps) + 3, blit=False).save(path, writer=PillowWriter(fps=1.5), dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- main ----

FIGURES = {
    "three-levels": three_levels,
    "dbms-layers": dbms_layers,
    "warehouse-pipeline": warehouse_pipeline,
    "data-cube": data_cube,
    "view-lattice": view_lattice,
    "disk-anatomy": disk_anatomy,
    "slotted-page": slotted_page,
    "lru-vs-mru": lru_vs_mru,
    "bplus-tree": bplus_tree,
    "merge-passes": merge_passes,
    "join-costs": join_costs,
    "mbr-false-positive": mbr_false_positive,
    "rtree": rtree,
    "distance-concentration": distance_concentration,
    "lsh-projection": lsh_projection,
    "lsh-s-curve": lsh_s_curve,
    "xml-tree": xml_tree,
    "pre-post-plane": pre_post_plane,
    "lsm-tree": lsm_tree,
    "nsm-dsm-pax": nsm_dsm_pax,
    "bloom-fpr": bloom_fpr,
    "hash-ring": hash_ring,
    "rdf-graph": rdf_graph,
}


def main() -> None:
    apply_style()
    out = Path(__file__).resolve().parent
    for name, draw in FIGURES.items():
        fig = draw()
        fig.savefig(out / f"{name}.svg")
        plt.close(fig)
        print("wrote", f"{name}.svg")
    pregel_animation(out / "pregel-max.gif")
    print("wrote pregel-max.gif")


if __name__ == "__main__":
    main()
