"""Draw every figure used in the CS 224 (Reinforcement Learning) notes.

Run:  python make_figures.py            (writes the .svg files and one .gif next to this script)

Each figure is one function that returns a matplotlib Figure. Most are diagrams
built from boxes and arrows. Four are computed by small simulations with fixed
seeds (TD against Monte Carlo, the cliff, the bias of a maximum, state
aggregation), and the animation runs value iteration on a small grid.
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
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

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


def curved(ax, start, end, rad, color=INK, lw=1.4, text=None, text_xy=None, size=9):
    """A curved arrow from `start` to `end`; `rad` sets how much it bends."""
    ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=12,
                                                         connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
    if text:
        ax.text(text_xy[0], text_xy[1], text, ha="center", va="center", fontsize=size, color=INK)


def state(ax, x, y, name, r=5.0, fill=TINT, size=10):
    ax.add_patch(Circle((x, y), r, fc=fill, ec=INK, lw=1.4))
    ax.text(x, y, name, ha="center", va="center", fontsize=size)


# ------------------------------------------------------------- chapter 1 ----

def agent_environment_loop():
    fig, ax = canvas(40, "The loop: act, get a reward, see the next state")
    box(ax, 6, 14, 24, 12, "Agent", fill=TINT, size=10)
    box(ax, 70, 14, 24, 12, "Environment", fill=WARM, size=10)
    curved(ax, (30, 24), (70, 24), -0.35, text="action $A_t$", text_xy=(50, 33.5))
    curved(ax, (70, 18), (30, 18), 0.0, text="reward $R_t$", text_xy=(50, 20))
    curved(ax, (70, 15), (30, 15), -0.35, text="next state $S_{t+1}$", text_xy=(50, 5.5))
    return fig


# ------------------------------------------------------------- chapter 2 ----

def markov_chain_cafe():
    fig, ax = canvas(56, "The café queue as a Markov chain: the arrows out of each state sum to 1")
    spots = {"E": (22, 14), "S": (50, 40), "L": (78, 14)}
    names = {"E": "Empty", "S": "Short", "L": "Long"}
    edges = [("E", "S", "0.4"), ("S", "E", "0.3"), ("S", "L", "0.3"), ("L", "S", "0.4"), ("E", "L", "0.1"), ("L", "E", "0.1")]
    for a, b, p in edges:
        (xa, ya), (xb, yb) = spots[a], spots[b]
        d = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / d, (yb - ya) / d
        nx, ny = uy, -ux                                  # to the right of the direction of travel
        start = (xa + ux * 7.4 + nx * 1.6, ya + uy * 7.4 + ny * 1.6)
        end = (xb - ux * 7.4 + nx * 1.6, yb - uy * 7.4 + ny * 1.6)
        ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4, mutation_scale=12, shrinkA=0, shrinkB=0))
        ax.text((start[0] + end[0]) / 2 + nx * 3.2, (start[1] + end[1]) / 2 + ny * 3.2, p, ha="center", va="center", fontsize=9)
    for key, (x, y) in spots.items():
        state(ax, x, y, names[key], r=6.5, size=9)
    loops = {"E": (-9.5, 0, 40, 320, "0.5", (-10.5, 7)), "S": (0, 9.5, -50, 230, "0.4", (8, 11.5)), "L": (9.5, 0, -140, 140, "0.5", (10.5, 7))}
    for key, (dx, dy, t1, t2, p, (lx, ly)) in loops.items():
        x, y = spots[key]
        ax.add_patch(matplotlib.patches.Arc((x + dx, y + dy), 9, 9, theta1=t1, theta2=t2, ec=INK, lw=1.4))
        ax.text(x + lx, y + ly, p, ha="center", va="center", fontsize=9)
    ax.text(50, 2, "the loops are the chances of staying put", ha="center", fontsize=8, color=GREY)
    return fig


# ------------------------------------------------------------- chapter 3 ----

def student_mdp():
    fig, ax = canvas(46, "The student MDP: two states, two actions, one random outcome")
    state(ax, 26, 22, "Fresh", r=7, size=10)
    state(ax, 74, 22, "Tired", r=7, size=10, fill=WARM)
    # Study in Fresh: to Tired with 0.4, back to Fresh with 0.6
    curved(ax, (32.5, 25), (67.5, 25), -0.28, color=BLUE, text="Study, +2\nw.p. 0.4", text_xy=(50, 36))
    ax.add_patch(matplotlib.patches.Arc((26, 31.5), 9, 9, theta1=-50, theta2=230, ec=BLUE, lw=1.4))
    ax.annotate("", xy=(29.2, 28.6), xytext=(30.3, 30.2), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4, mutation_scale=12))
    ax.text(26, 40.5, "Study, +2, w.p. 0.6", ha="center", fontsize=9)
    # Rest in Fresh: stay
    ax.add_patch(matplotlib.patches.Arc((15.5, 22), 9, 9, theta1=50, theta2=310, ec=AMBER, lw=1.4, ls="--"))
    ax.annotate("", xy=(19.2, 18.8), xytext=(17.6, 17.9), arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.4, mutation_scale=12))
    ax.text(8, 30.5, "Rest, 0", ha="center", fontsize=9)
    # Rest in Tired: back to Fresh
    ax.annotate("", xy=(32.5, 19), xytext=(67.5, 19), arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.4, mutation_scale=12, ls="--",
                                                                    connectionstyle="arc3,rad=-0.28", shrinkA=0, shrinkB=0))
    ax.text(50, 8, "Rest, 0", ha="center", fontsize=9)
    # Study in Tired: stay
    ax.add_patch(matplotlib.patches.Arc((84.5, 22), 9, 9, theta1=-130, theta2=130, ec=BLUE, lw=1.4))
    ax.annotate("", xy=(80.8, 18.8), xytext=(82.4, 17.9), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4, mutation_scale=12))
    ax.text(90, 30.5, "Study, +0.5", ha="center", fontsize=9)
    ax.text(50, 1.5, "solid blue: Study.   dashed amber: Rest.", ha="center", fontsize=8, color=GREY)
    return fig


# ------------------------------------------------------------- chapter 4 ----

def shortest_path_graph():
    fig, ax = canvas(40, "The courier's road network (minutes per road)")
    spots = {"S": (8, 20), "A": (30, 31), "B": (52, 10), "C": (72, 31), "E": (92, 20)}
    edges = [("S", "A", 2, (17, 28)), ("S", "B", 5, (29, 12)), ("A", "B", 1, (43.5, 22.5)), ("A", "C", 6, (51, 33.5)),
             ("B", "C", 2, (65.5, 19)), ("B", "E", 7, (73, 12)), ("C", "E", 1, (84, 28))]
    best = {("S", "A"), ("A", "B"), ("B", "C"), ("C", "E")}
    for a, b, cost, where in edges:
        (xa, ya), (xb, yb) = spots[a], spots[b]
        d = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / d, (yb - ya) / d
        hot = (a, b) in best
        ax.annotate("", xy=(xb - ux * 4.6, yb - uy * 4.6), xytext=(xa + ux * 4.6, ya + uy * 4.6),
                    arrowprops=dict(arrowstyle="-|>", color=BLUE if hot else INK, lw=2.4 if hot else 1.3, mutation_scale=12, shrinkA=0, shrinkB=0))
        ax.text(where[0], where[1], str(cost), ha="center", va="center", fontsize=10)
    for name, (x, y) in spots.items():
        state(ax, x, y, name, r=4.4, fill=WARM if name in "SE" else CARD)
    ax.text(50, 2, "blue: the best route when 4 steps are allowed, S→A→B→C→E, 6 minutes", ha="center", fontsize=8, color=GREY)
    return fig


# ------------------------------------------------------------- chapter 5 ----

def contraction_lines():
    fig, ax = canvas(38, "One application of T pulls any two guesses closer, by a factor γ or more")
    rows = [("before", 26, 22, 78), ("after applying T", 10, 39, 81.2)]
    for label, y, a, b in rows:
        ax.plot([8, 94], [y, y], color=SOFT, lw=1.2)
        ax.plot(a, y, "o", color=BLUE, ms=9, mec=INK, mew=1.0)
        ax.plot(b, y, "s", color=AMBER, ms=9, mec=INK, mew=1.0)
        ax.annotate("", xy=(b - 1.8, y + 3.4), xytext=(a + 1.8, y + 3.4), arrowprops=dict(arrowstyle="<|-|>", color=GREY, lw=1.1))
        ax.text(8, y + 7.5, label, fontsize=9, color=GREY)
    ax.text(50, 31.5, "gap c", ha="center", fontsize=9)
    ax.text(60.1, 15.5, "gap at most γ·c  (drawn for γ = 0.75)", ha="center", fontsize=9)
    ax.text(22, 21.5, "$v(s)$", ha="center", fontsize=9)
    ax.text(78, 21.5, "$w(s)$", ha="center", fontsize=9)
    ax.text(39, 5.3, "$(Tv)(s)$", ha="center", fontsize=9)
    ax.text(81.2, 5.3, "$(Tw)(s)$", ha="center", fontsize=9)
    return fig


def value_iteration_animation(path):
    """Value iteration on a 5 x 5 grid: +1 for stepping onto the goal, one wall, gamma = 0.9."""
    n, gamma = 5, 0.9
    goal, walls = (0, 4), {(1, 1), (2, 1), (3, 1), (1, 3)}
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def step(cell, move):
        r, c = cell[0] + move[0], cell[1] + move[1]
        if not (0 <= r < n and 0 <= c < n) or (r, c) in walls:
            return cell
        return (r, c)

    def backup(v):
        new, best = np.zeros_like(v), {}
        for r in range(n):
            for c in range(n):
                if (r, c) == goal or (r, c) in walls:
                    continue
                q = []
                for move in moves:
                    nxt = step((r, c), move)
                    q.append((1.0 if nxt == goal else 0.0) + gamma * v[nxt])
                new[r, c] = max(q)
                best[(r, c)] = moves[int(np.argmax(q))] if max(q) > 0 else None
        return new, best

    sweeps, v = [(np.zeros((n, n)), {})], np.zeros((n, n))
    for _ in range(9):
        v, best = backup(v)
        sweeps.append((v, best))
    fig, ax = plt.subplots(figsize=(4.4, 4.9))
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.02, top=0.86)
    fig.suptitle("Value iteration: the goal's value spreads one step per sweep", x=0.03, ha="left", fontsize=10)
    counter = fig.text(0.03, 0.89, "", fontsize=9)

    def draw(frame):
        k = min(frame // 2, len(sweeps) - 1)
        values, best = sweeps[k]
        ax.clear()
        ax.set(xlim=(0, n), ylim=(n, 0), xticks=[], yticks=[])
        ax.set_aspect("equal")
        for spine in ax.spines.values():
            spine.set_visible(True)
        for r in range(n):
            for c in range(n):
                if (r, c) in walls:
                    fill = INK
                elif (r, c) == goal:
                    fill = WARM
                else:
                    shade = values[r, c]                       # 0 (paper) to 1 (blue tint)
                    fill = tuple(1 - shade * (1 - channel) for channel in (0.56, 0.69, 1.0))
                ax.add_patch(Rectangle((c, r), 1, 1, fc=fill, ec=SOFT, lw=0.8))
                if (r, c) == goal:
                    ax.text(c + 0.5, r + 0.5, "goal\n+1", ha="center", va="center", fontsize=8)
                elif (r, c) not in walls:
                    ax.text(c + 0.5, r + 0.3, f"{values[r, c]:.2f}", ha="center", va="center", fontsize=8)
                    move = best.get((r, c))
                    if move:
                        ax.annotate("", xy=(c + 0.5 + 0.22 * move[1], r + 0.7 + 0.16 * move[0]), xytext=(c + 0.5 - 0.22 * move[1], r + 0.7 - 0.16 * move[0]),
                                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1, mutation_scale=9))
        counter.set_text(f"after {k} sweep{'s' if k != 1 else ''}   (γ = 0.9, black squares are walls)")
        return []

    FuncAnimation(fig, draw, frames=2 * len(sweeps) + 4, blit=False).save(path, writer=PillowWriter(fps=2), dpi=110)
    plt.close(fig)


# ------------------------------------------------------------- chapter 6 ----

def gpi_zigzag():
    fig, ax = canvas(50, "Generalized policy iteration: evaluate, improve, repeat")
    tip = (88, 23)
    ax.plot([8, tip[0]], [40, tip[1]], color=BLUE, lw=2.0)
    ax.plot([8, tip[0]], [6, tip[1]], color=AMBER, lw=2.0)
    ax.text(8, 44.5, "blue line: the values match the policy, $v = v_\\pi$", fontsize=9, va="center")
    ax.text(8, 2, "amber line: the policy is greedy for the values, $\\pi$ = greedy($v$)", fontsize=9, va="center")

    def on(line, x):                       # the point at horizontal position x on the upper or lower line
        slope = (tip[1] - (40 if line == "up" else 6)) / (tip[0] - 8)
        return (x, (40 if line == "up" else 6) + slope * (x - 8))

    xs = [14, 30, 44, 56, 66, 74, 80]
    points = [on("up" if i % 2 == 0 else "down", x) for i, x in enumerate(xs)]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, mutation_scale=11, shrinkA=1, shrinkB=1))
    ax.text(19, 21, "improve", fontsize=9, color=GREY, ha="right")
    ax.text(40, 19, "evaluate", fontsize=9, color=GREY, ha="left")
    ax.plot(*tip, "o", color=INK, ms=7)
    ax.text(tip[0] + 2, tip[1], "$(v^\\star, \\pi^\\star)$", fontsize=10, va="center")
    return fig


# ------------------------------------------------------------- chapter 7 ----

def importance_sampling_estimates():
    """The one-step example of the notes: every possible outcome of four samples, exactly."""
    counts = np.arange(5)                                   # how many of the 4 samples were action A
    prob = np.array([math.comb(4, int(k)) for k in counts]) / 16
    ordinary = 1.8 * counts / 4
    weighted = np.divide(1.8 * counts, 1.8 * counts + 0.2 * (4 - counts))
    fig, axes = plt.subplots(2, 1, figsize=(WIDTH, 3.6), sharex=True, gridspec_kw={"hspace": 0.5})
    rows = [("Ordinary: right on average (mean 0.9), but can leave the range of possible values", ordinary, BLUE),
            ("Weighted: always between 0 and 1, but a little low on average (mean 0.83)", weighted, AMBER)]
    for ax, (title, values, color) in zip(axes, rows):
        ax.axvspan(1.0, 2.0, color="#efe9dd", lw=0)
        ax.axvline(0.9, color=GREY, lw=1.0, ls="--")
        ax.vlines(values, 0, prob, color=color, lw=2.4)
        ax.plot(values, prob, "o", color=color, ms=7, mec=INK, mew=1.0)
        ax.set(ylim=(0, 0.47), yticks=[0, 0.25], xlim=(-0.05, 1.9))
        ax.set_title(title, loc="left", fontsize=9)
    axes[0].text(0.88, 0.42, "true value 0.9", ha="right", va="center", fontsize=8, color=GREY)
    axes[0].text(1.45, 0.42, "impossible values", ha="center", va="center", fontsize=8, color=GREY)
    axes[1].set_xlabel("estimate from four samples")
    fig.supylabel("probability", fontsize=10, x=0.03)
    return fig


# ------------------------------------------------------------- chapter 8 ----

def td_vs_mc_random_walk():
    """Five states in a row, start in the middle, +1 only for leaving on the right. Error of TD(0) and of MC."""
    true = np.arange(1, 6) / 6
    episodes, runs = 100, 200
    rng = np.random.default_rng(1)

    def episode():
        s, path = 2, [2]
        while 0 <= s <= 4:
            s += 1 if rng.random() < 0.5 else -1
            path.append(s)
        return path                                    # ends with -1 (left, reward 0) or 5 (right, reward 1)

    def run(method, alpha):
        v, errors = np.full(5, 0.5), []
        for _ in range(episodes):
            errors.append(np.sqrt(np.mean((v - true) ** 2)))
            path = episode()
            reward = 1.0 if path[-1] == 5 else 0.0
            if method == "TD":
                for s, nxt in zip(path, path[1:]):
                    target = reward if nxt in (-1, 5) else v[nxt]
                    v[s] += alpha * (target - v[s])
            else:
                for s in path[:-1]:
                    v[s] += alpha * (reward - v[s])
        return np.array(errors)

    fig, ax = plt.subplots(figsize=(WIDTH, 3.5))
    settings = [("TD", 0.05, BLUE, "-"), ("TD", 0.1, BLUE, "--"), ("MC", 0.02, AMBER, "-"), ("MC", 0.04, AMBER, "--")]
    ends = {}
    for method, alpha, color, style in settings:
        curve = np.mean([run(method, alpha) for _ in range(runs)], axis=0)
        ax.plot(curve, color=color, ls=style, lw=2.0)
        ends[(method, alpha)] = curve[-1]
    ax.text(101.5, ends[("TD", 0.05)] - 0.004, "TD, α = 0.05", fontsize=9, va="center")
    ax.text(101.5, ends[("TD", 0.1)] + 0.007, "TD, α = 0.1", fontsize=9, va="center")
    ax.text(101.5, ends[("MC", 0.02)], "MC, α = 0.02", fontsize=9, va="center")
    ax.text(101.5, ends[("MC", 0.04)], "MC, α = 0.04", fontsize=9, va="center")
    ax.set(xlabel="episodes", ylabel="error of the value estimates (RMS)", xlim=(0, 100), ylim=(0, 0.26),
           title="On a five-state random walk, TD learns faster than Monte Carlo")
    return fig


def cliff_walk():
    """SARSA and Q-learning on a 4 x 12 cliff grid, epsilon = 0.1: the paths they learn and what they earn."""
    rows, cols, eps, alpha = 4, 12, 0.1, 0.5
    start, goal = (3, 0), (3, 11)
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def step(cell, a):
        r = min(max(cell[0] + moves[a][0], 0), rows - 1)
        c = min(max(cell[1] + moves[a][1], 0), cols - 1)
        if r == 3 and 0 < c < 11:
            return start, -100.0
        return (r, c), -1.0

    def train(method, rng, episodes=500):
        q = np.zeros((rows, cols, 4))

        def act(cell):
            if rng.random() < eps:
                return int(rng.integers(4))
            values = q[cell]
            return int(rng.choice(np.flatnonzero(values == values.max())))

        earned = np.zeros(episodes)
        for e in range(episodes):
            cell, a = start, None
            a = act(cell)
            while cell != goal:
                nxt, reward = step(cell, a)
                nxt_a = act(nxt)
                future = q[nxt][nxt_a] if method == "SARSA" else q[nxt].max()
                q[cell][a] += alpha * (reward + (0.0 if nxt == goal else future) - q[cell][a])
                earned[e] += reward
                cell, a = nxt, nxt_a
        return q, earned

    def greedy_path(q):
        cell, path = start, [start]
        while cell != goal and len(path) < 60:
            cell, _ = step(cell, int(np.argmax(q[cell])))
            path.append(cell)
        return path

    rng = np.random.default_rng(4)
    results = {}
    for method in ("SARSA", "Q-learning"):
        outcomes = [train(method, rng) for _ in range(30)]
        results[method] = (np.mean([o[0] for o in outcomes], axis=0), np.mean([o[1] for o in outcomes], axis=0))

    fig, (grid, curve) = plt.subplots(2, 1, figsize=(WIDTH, 5.2), gridspec_kw={"height_ratios": [1, 1.25], "hspace": 0.32})
    grid.set(xlim=(0, cols), ylim=(rows, 0), xticks=[], yticks=[])
    grid.set_aspect("equal")
    for spine in grid.spines.values():
        spine.set_visible(False)
    for r in range(rows):
        for c in range(cols):
            cliff = r == 3 and 0 < c < 11
            grid.add_patch(Rectangle((c, r), 1, 1, fc="#d9d4c8" if cliff else CARD, ec=SOFT, lw=0.8))
    grid.text(6, 3.5, "cliff: −100, back to start", ha="center", va="center", fontsize=8)
    grid.text(0.5, 3.8, "S", ha="center", va="center", fontsize=8)
    grid.text(11.5, 3.8, "G", ha="center", va="center", fontsize=8)
    looks = {"SARSA": (AMBER, "--", -0.12), "Q-learning": (BLUE, "-", 0.12)}
    for method, (color, style, shift) in looks.items():
        path = greedy_path(results[method][0])
        grid.plot([c + 0.5 + shift for _, c in path], [r + 0.5 + shift for r, _ in path], color=color, ls=style, lw=2.2)
    grid.set_title("The routes they learn (dashed amber: SARSA, solid blue: Q-learning)", loc="left")
    for method, (color, style, _) in looks.items():
        smooth = np.convolve(results[method][1], np.ones(20) / 20, mode="valid")
        curve.plot(np.arange(len(smooth)) + 10, smooth, color=color, ls=style, lw=2.0)
    curve.text(495, -19, "SARSA", ha="right", fontsize=9)
    curve.text(495, -62, "Q-learning", ha="right", fontsize=9)
    curve.set(xlabel="episode", ylabel="reward per episode", ylim=(-110, 0), xlim=(0, 500))
    curve.set_title("What they earn per episode while still exploring (ε = 0.1)", loc="left")
    return fig


# ------------------------------------------------------------- chapter 9 ----

def state_aggregation():
    """A 1000-state random walk (jumps of 1 to 100 states either way, -1 off the left end, +1 off the right)."""
    n, jump = 1000, 100
    transition = np.zeros((n, n))
    reward = np.zeros(n)
    for s in range(n):
        for d in range(1, jump + 1):
            for target, payoff in ((s - d, -1.0), (s + d, 1.0)):
                if 0 <= target < n:
                    transition[s, target] += 1 / (2 * jump)
                else:
                    reward[s] += payoff / (2 * jump)
    true = np.linalg.solve(np.eye(n) - transition, reward)
    blocks = true.reshape(10, 100).mean(axis=1)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3))
    states = np.arange(1, n + 1)
    ax.plot(states, true, color=BLUE)
    ax.step(np.arange(0, n + 1, 100) + 0.5, np.append(blocks, blocks[-1]), where="post", color=AMBER, lw=2.0)
    note(ax, "true value of each state", (300, true[299]), (40, 0.62))
    note(ax, "10 parameters: one value per block of 100", (650, blocks[6]), (470, -0.62))
    ax.set(xlabel="state", ylabel="value", xlim=(0, 1000), ylim=(-1, 1), xticks=[1, 200, 400, 600, 800, 1000],
           title="State aggregation: a staircase stands in for a smooth curve")
    return fig


# ------------------------------------------------------------ chapter 10 ----

def xor_and_network():
    fig, ax = canvas(46, "XOR: no single line separates the classes, but two layers do")
    x0, y0, side = 8, 8, 26
    ax.add_patch(Rectangle((x0, y0), side, side, fc="none", ec=SOFT, lw=1.0))
    for (a, b) in ((0, 0), (1, 1)):
        ax.plot(x0 + a * side, y0 + b * side, "o", color=PAPER, ms=12, mec=INK, mew=1.6)
    for (a, b) in ((1, 0), (0, 1)):
        ax.plot(x0 + a * side, y0 + b * side, "s", color=BLUE, ms=12, mec=INK, mew=1.2)
    for (a, b) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        ax.text(x0 + a * side + (3.2 if a else -3.2), y0 + b * side + (2.6 if b else -2.6), f"({a},{b})", ha="left" if a else "right", va="center", fontsize=8, color=GREY)
    ax.plot([x0 - 4, x0 + side + 4], [y0 + 20, y0 + 2], color=ALARM, lw=1.2, ls="--")
    ax.text(x0 + side / 2, 41.5, "square: output 1.   circle: output 0.", ha="center", fontsize=8, color=GREY)
    ax.text(x0 + side / 2, 1.5, "any line leaves one point on the wrong side", ha="center", fontsize=8, color=GREY)
    ax.plot([47, 47], [3, 43], color=SOFT, lw=1.0)
    spots = {"$x_1$": (56, 31), "$x_2$": (56, 13), "OR": (72, 31), "NAND": (72, 13), "AND": (88, 22)}
    for a, b in (("$x_1$", "OR"), ("$x_1$", "NAND"), ("$x_2$", "OR"), ("$x_2$", "NAND"), ("OR", "AND"), ("NAND", "AND")):
        (xa, ya), (xb, yb) = spots[a], spots[b]
        d = math.hypot(xb - xa, yb - ya)
        ax.annotate("", xy=(xb - (xb - xa) / d * 5.2, yb - (yb - ya) / d * 5.2), xytext=(xa + (xb - xa) / d * (3.2 if a.startswith("$") else 5.2), ya + (yb - ya) / d * (3.2 if a.startswith("$") else 5.2)),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, mutation_scale=11))
    for name, (x, y) in spots.items():
        if name.startswith("$"):
            ax.text(x, y, name, ha="center", va="center", fontsize=10)
        else:
            state(ax, x, y, name, r=5, fill=WARM if name == "AND" else TINT, size=8)
    ax.text(72, 41.5, "hidden layer: two new features", ha="center", fontsize=8, color=GREY)
    ax.text(88, 13.5, "XOR", ha="center", fontsize=9)
    return fig


def gd_zigzag():
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.4), gridspec_kw={"wspace": 0.12})
    grid = np.linspace(-10, 10, 240)
    xx, yy = np.meshgrid(grid, np.linspace(-5, 5, 120))
    cases = [(10.0, 0.18, "Curvatures 1 and 10: zig-zag", (-9.0, 3.0)), (1.0, 0.5, "Equal curvatures: straight in", (-9.0, 3.0))]
    for ax, (curv, eta, title, start) in zip(axes, cases):
        ax.contour(xx, yy, 0.5 * (xx**2 + curv * yy**2), levels=[1, 4, 10, 20, 35, 55], colors=[SOFT], linewidths=1.0)
        point, path = np.array(start), [np.array(start)]
        for _ in range(25):
            point = point - eta * np.array([point[0], curv * point[1]])
            path.append(point)
        path = np.array(path)
        ax.plot(path[:, 0], path[:, 1], "-o", color=BLUE, ms=3.5, lw=1.4)
        ax.plot(0, 0, "*", color=AMBER, ms=13, mec=INK, mew=0.8, zorder=5)
        ax.set(xlim=(-10, 10), ylim=(-5, 5), xticks=[], yticks=[], xlabel=f"step size η = {eta}")
        ax.set_aspect("equal")
        ax.set_title(title, loc="left")
        for spine in ax.spines.values():
            spine.set_visible(False)
    return fig


# ------------------------------------------------------------ chapter 11 ----

def dqn_loop():
    fig, ax = canvas(48, "DQN: act, store, sample at random, and learn against a frozen copy")
    box(ax, 3, 30, 22, 10, "environment", fill=WARM)
    box(ax, 38, 30, 24, 10, "replay buffer\n(last N transitions)", fill=CARD)
    box(ax, 3, 6, 22, 10, "online network $q_\\theta$", fill=TINT)
    box(ax, 38, 6, 24, 10, "loss: $(y - q_\\theta(s,a))^2$", fill=CARD)
    box(ax, 75, 6, 22, 10, "target network $q_{\\theta^-}$", fill=TINT)
    arrow(ax, (25, 35), (38, 35), "$(s, a, r, s')$", shift=(0, 2.6))
    arrow(ax, (50, 30), (50, 16), "random\nmini-batch", shift=(8.5, 0))
    arrow(ax, (38, 11), (25, 11), "gradient", shift=(0, 2.4))
    arrow(ax, (75, 11), (62, 11), "target $y$", shift=(0, 2.4))
    arrow(ax, (14, 16), (14, 30), "ε-greedy\naction", shift=(-7.5, 0))
    ax.plot([14, 14, 86], [6, 2.6, 2.6], color=GREY, lw=1.2, ls="--")
    ax.annotate("", xy=(86, 6), xytext=(86, 2.6), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.2, mutation_scale=11, shrinkA=0, shrinkB=0))
    ax.text(50, 0.6, "copy the weights every C steps", ha="center", va="center", fontsize=8, color=GREY)
    return fig


def max_bias():
    n = np.arange(1, 11)
    expected = 1 - 2.0 ** (1 - n)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.1))
    ax.bar(n, expected, width=0.6, color=BLUE, edgecolor=INK, linewidth=1.2)
    ax.axhline(0, color=INK, lw=1.4)
    note(ax, "true value of every action: 0", (8.6, 0.0), (6.2, -0.14), color=GREY)
    ax.text(2, expected[1] + 0.03, "0.5", ha="center", fontsize=9)
    ax.set(xlabel="number of actions, each estimated as +1 or −1 by a coin flip", ylabel="expected maximum estimate", xticks=n, ylim=(-0.2, 1.08),
           title="The max over noisy estimates is too high, and worse with more actions")
    return fig


# ------------------------------------------------------------ chapter 12 ----

def actor_critic():
    fig, ax = canvas(46, "Actor-critic: the critic's TD error teaches both learners")
    box(ax, 6, 28, 26, 10, "actor $\\pi_\\theta$", fill=TINT, size=10)
    box(ax, 6, 6, 26, 10, "critic $v_w$", fill=WARM, size=10)
    box(ax, 68, 17, 26, 10, "environment", fill=CARD, size=10)
    curved(ax, (32, 35), (81, 27), -0.25, text="action $A_t$", text_xy=(62, 38.5))
    curved(ax, (81, 17), (32, 9), -0.25, text="$R_t$, $S_{t+1}$", text_xy=(62, 5.5))
    arrow(ax, (19, 16), (19, 28), "TD error $\\delta_t$", shift=(-9.5, 0), color=BLUE)
    ax.add_patch(matplotlib.patches.Arc((6, 11), 8, 7, theta1=60, theta2=300, ec=BLUE, lw=1.4))
    ax.annotate("", xy=(6.3, 8.2), xytext=(4.6, 7.7), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4, mutation_scale=11))
    ax.text(22, 22, "$\\delta_t = R_t + \\gamma v_w(S_{t+1}) - v_w(S_t)$", ha="left", va="center", fontsize=9)
    return fig


# ------------------------------------------------------------ chapter 13 ----

def surrogate_lower_bound():
    x = np.linspace(-1.2, 2.6, 400)
    true = 1.0 + 0.9 * x - 0.28 * x**2 - 0.02 * x**3
    slope = 0.9
    bound = 1.0 + slope * x - 0.9 * x**2
    best = slope / (2 * 0.9)
    fig, ax = plt.subplots(figsize=(WIDTH, 3.3))
    ax.plot(x, true, color=BLUE)
    ax.plot(x, bound, color=AMBER, ls="--")
    value = lambda v: 1.0 + 0.9 * v - 0.28 * v**2 - 0.02 * v**3
    ax.plot(0, 1.0, "o", color=INK, ms=7, zorder=5)
    ax.plot(best, value(best), "o", color=BLUE, ms=7, mec=INK, mew=1.0, zorder=5)
    ax.plot([best, best], [1.0 + slope * best - 0.9 * best**2, value(best)], color=GREY, lw=1.0, ls=":")
    ax.annotate("", xy=(best, 0.42), xytext=(0, 0.42), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.3))
    ax.text(best / 2, 0.3, "one update", ha="center", fontsize=9)
    note(ax, "current policy π: the two curves touch", (0, 1.0), (-1.15, 1.75))
    note(ax, "true performance J(π′)", (2.2, value(2.2)), (1.7, 0.9))
    note(ax, "lower bound M(π′)\n= surrogate − C · KL", (1.4, 1.0 + slope * 1.4 - 0.9 * 1.4**2), (1.78, 0.32))
    note(ax, "J is higher here", (best, value(best)), (0.95, 1.88))
    ax.set(xlabel="new policy π′ (schematic: one direction in policy space)", ylabel="performance", xlim=(-1.2, 2.6), ylim=(0, 2.0),
           xticks=[], yticks=[], title="Maximizing a lower bound that touches J can only raise J")
    return fig


def ppo_clip():
    r = np.linspace(0, 2, 400)
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.0), gridspec_kw={"wspace": 0.28})
    cases = [(2.0, "Good action, advantage +2", [(1.5, "flat: no\nmore credit", (1.3, 1.3)), (0.7, "sloped:\npulled back up", (0.05, 3.1))]),
             (-1.0, "Bad action, advantage −1", [(0.5, "flat:\nreduced enough", (0.05, -1.45)), (1.5, "sloped:\npulled back down", (1.3, -0.45))])]
    for ax, (adv, title, points) in zip(axes, cases):
        objective = np.minimum(r * adv, np.clip(r, 0.8, 1.2) * adv)
        ax.axvspan(0.8, 1.2, color=WARM, lw=0)
        ax.plot(r, r * adv, color=SOFT, ls="--", lw=1.4)
        ax.plot(r, objective, color=BLUE)
        for ratio, text, where in points:
            value = min(ratio * adv, float(np.clip(ratio, 0.8, 1.2)) * adv)
            ax.plot(ratio, value, "o", color=BLUE, ms=7, mec=INK, mew=1.0, zorder=5)
            note(ax, text, (ratio, value), where)
        ax.set(xlim=(0, 2), xticks=[0, 0.8, 1.2, 2])
        ax.set_title(title, loc="left")
    axes[0].set_ylabel("clipped objective")
    axes[0].text(1.0, 0.15, "clip\nrange", ha="center", va="bottom", fontsize=8, color=GREY)
    fig.supxlabel("ratio r = new probability of the action ÷ old probability   (ε = 0.2)", fontsize=10, y=-0.06)
    return fig


# ------------------------------------------------------------ chapter 14 ----

def transformer_block():
    fig, ax = canvas(64, "One transformer block: every token looks at every token, then a small network")
    tokens = ["The", "agent", "took", "it"]
    xs = [20, 36, 52, 68]
    weights = {0: 0.7, 1: 3.0, 2: 1.1}                      # how much "it" attends to the earlier tokens
    for x, token in zip(xs, tokens):
        box(ax, x - 6, 3, 12, 6, token, fill=CARD)
        box(ax, x - 6, 55, 12, 6, "", fill=TINT)
        ax.plot([x, x], [9, 21], color=SOFT, lw=1.0)
    for source, w in weights.items():
        ax.annotate("", xy=(xs[3] - 1.5, 9.3), xytext=(xs[source] + 1.5, 9.3),
                    arrowprops=dict(arrowstyle="-", color=BLUE, lw=w, connectionstyle="arc3,rad=-0.38", shrinkA=0, shrinkB=0))
    box(ax, 12, 21, 64, 9, "self-attention", fill=WARM, size=10)
    box(ax, 12, 38, 64, 9, "feed-forward network, applied to each position", fill=WARM, size=9)
    for x in xs:
        arrow(ax, (x, 30), (x, 38))
        arrow(ax, (x, 47), (x, 55))
    for y0, y1 in ((19.5, 32.5), (36.5, 49.5)):
        ax.annotate("", xy=(11, y1), xytext=(11, y0), arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.4, connectionstyle="arc3,rad=-0.9", mutation_scale=11))
    ax.text(80, 6, "tokens in", fontsize=9, color=GREY, va="center")
    ax.text(80, 58, "new vectors out", fontsize=9, color=GREY, va="center")
    ax.text(80, 15, "blue: how much \"it\"\nattends to each token\n(thicker = more)", fontsize=8, color=GREY, va="center")
    ax.text(80, 34, "green: residual\nconnection (the input\nis added back, then\nnormalized)", fontsize=8, color=GREY, va="center")
    return fig


def rlhf_pipeline():
    fig, ax = canvas(34, "RLHF in three steps")
    steps = [("1. Supervised fine-tuning", "pre-trained model\n+ human-written answers\n→ starting policy", TINT),
             ("2. Reward model", "people compare two answers\n→ a score for any answer\n(Bradley–Terry)", WARM),
             ("3. Reinforcement learning", "PPO raises the score,\nwith a KL penalty that keeps\nthe policy near step 1", TINT)]
    for i, (title, body, fill) in enumerate(steps):
        x = 2 + i * 33
        box(ax, x, 5, 29, 18, body, fill=fill, size=8)
        ax.text(x + 14.5, 26.5, title, ha="center", fontsize=9)
        if i < 2:
            arrow(ax, (x + 29.4, 14), (x + 32.6, 14))
    return fig


# ------------------------------------------------------------ chapter 15 ----

def toy_game_tree():
    fig, ax = canvas(50, "Left looks better on average, but O has a reply that wins")
    root, left, right = (50, 42), (26, 26), (78, 26)
    leaves_left = [(12, 9, "+1"), (26, 9, "+1"), (40, 9, "−1")]
    leaves_right = [(70, 9, "0"), (86, 9, "0")]
    for child, label, where in ((left, "Left", (33, 36.5)), (right, "Right", (69, 36.5))):
        ax.plot([root[0], child[0]], [root[1] - 4, child[1] + 4], color=INK, lw=1.3)
        ax.text(where[0], where[1], label, ha="center", fontsize=9)
    for parent, leaves in ((left, leaves_left), (right, leaves_right)):
        for x, y, payoff in leaves:
            bad = payoff == "−1"
            ax.plot([parent[0], x], [parent[1] - 4, y + 3.2], color=ALARM if bad else INK, lw=2.2 if bad else 1.3)
            box(ax, x - 4.5, y - 3.2, 9, 6.4, payoff, fill=ALARM_TINT if bad else CARD, edge=ALARM if bad else INK, size=10)
    state(ax, *root, "X", r=4, fill=TINT)
    state(ax, *left, "O", r=4, fill=WARM)
    state(ax, *right, "O", r=4, fill=WARM)
    ax.text(58, 42, "X moves", fontsize=9, color=GREY, va="center")
    ax.text(3, 26, "O replies", fontsize=9, color=GREY, va="center")
    ax.text(26, 1.2, "average +1/3, but worth −1 against good play", ha="center", fontsize=8, color=GREY)
    ax.text(78, 1.2, "average 0, worth 0", ha="center", fontsize=8, color=GREY)
    return fig


# ---------------------------------------------------------------- main ----

FIGURES = {
    "agent-environment-loop": agent_environment_loop,
    "markov-chain-cafe": markov_chain_cafe,
    "student-mdp": student_mdp,
    "shortest-path-graph": shortest_path_graph,
    "contraction-lines": contraction_lines,
    "gpi-zigzag": gpi_zigzag,
    "importance-sampling-estimates": importance_sampling_estimates,
    "td-vs-mc-random-walk": td_vs_mc_random_walk,
    "cliff-walk": cliff_walk,
    "state-aggregation": state_aggregation,
    "xor-and-network": xor_and_network,
    "gd-zigzag": gd_zigzag,
    "dqn-loop": dqn_loop,
    "max-bias": max_bias,
    "actor-critic": actor_critic,
    "surrogate-lower-bound": surrogate_lower_bound,
    "ppo-clip": ppo_clip,
    "transformer-block": transformer_block,
    "rlhf-pipeline": rlhf_pipeline,
    "toy-game-tree": toy_game_tree,
}


def main() -> None:
    apply_style()
    out = Path(__file__).resolve().parent
    for name, draw in FIGURES.items():
        fig = draw()
        fig.savefig(out / f"{name}.svg")
        plt.close(fig)
        print("wrote", f"{name}.svg")
    value_iteration_animation(out / "value-iteration.gif")
    print("wrote value-iteration.gif")


if __name__ == "__main__":
    main()
