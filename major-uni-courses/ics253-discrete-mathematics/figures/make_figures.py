"""Draw the figures used in the ICS 253 notes.

Run:  python make_figures.py            (writes the .svg files next to this script)

Each figure is one function that returns a matplotlib Figure. Only matplotlib is needed.
The look matches the other subjects' figures: paper background, ink edges, the site's colours.
"""

from __future__ import annotations

import logging
from math import comb
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

PAPER = "#fffdf8"   # figure background (the site's card colour)
INK = "#1c1a17"     # text and outlines
GREY = "#6b6b6b"    # secondary text
SOFT = "#e9e3d6"    # unshaded regions
BLUE = "#1d4fd8"    # main colour
AMBER = "#b45309"   # second colour

HERE = Path(__file__).parent


def apply_style() -> None:
    """One look for all figures."""
    plt.rcParams.update({
        "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
        "font.family": ["Inter", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 10,
        "text.color": INK, "svg.fonttype": "path", "savefig.bbox": "tight",
    })


def bare_axes(ax) -> None:
    """An axes with equal scale and no frame, for diagrams."""
    ax.set_aspect("equal")
    ax.axis("off")


# ------------------------------------------------------------- Chapter 3 ----

def set_operations():
    """Four Venn diagrams: A ∩ B, A ∪ B, A − B and A ⊕ B, each with its region shaded."""
    import numpy as np

    fig, axes = plt.subplots(1, 4, figsize=(8.4, 2.4))
    xs, ys = np.meshgrid(np.linspace(-2.2, 2.2, 600), np.linspace(-1.5, 1.5, 420))
    in_a = (xs + 0.55) ** 2 + ys ** 2 <= 1.0
    in_b = (xs - 0.55) ** 2 + ys ** 2 <= 1.0
    regions = [("A ∩ B", in_a & in_b), ("A ∪ B", in_a | in_b), ("A − B", in_a & ~in_b), ("A ⊕ B", in_a ^ in_b)]
    for ax, (title, mask) in zip(axes, regions):
        ax.imshow(np.where(mask, 1.0, np.nan), extent=(-2.2, 2.2, -1.5, 1.5), origin="lower",
                  cmap=matplotlib.colors.ListedColormap([BLUE]), alpha=0.35, interpolation="nearest")
        ax.add_patch(Rectangle((-2.1, -1.4), 4.2, 2.8, fill=False, ec=INK, lw=1.2))
        for cx, name in ((-0.55, "A"), (0.55, "B")):
            ax.add_patch(Circle((cx, 0), 1.0, fill=False, ec=INK, lw=1.6))
            ax.text(cx * 2.6, 1.12, name, ha="center", va="center", fontsize=11)
        ax.text(-1.95, -1.22, "U", fontsize=9, color=GREY)
        ax.set_xlim(-2.2, 2.2)
        ax.set_ylim(-1.5, 1.5)
        ax.set_title(title, fontsize=11, loc="center")
        bare_axes(ax)
    fig.tight_layout()
    return fig


# ------------------------------------------------------------- Chapter 4 ----

def function_types():
    """Arrow diagrams of a one-to-one (not onto), an onto (not one-to-one), and a bijective function."""
    cases = [
        ("one-to-one, not onto", ["1", "2", "3"], ["a", "b", "c", "d"], [(0, 0), (1, 2), (2, 3)]),
        ("onto, not one-to-one", ["1", "2", "3", "4"], ["a", "b", "c"], [(0, 0), (1, 0), (2, 1), (3, 2)]),
        ("bijection", ["1", "2", "3"], ["a", "b", "c"], [(0, 1), (1, 2), (2, 0)]),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(8.4, 2.9))
    for ax, (title, left, right, arrows) in zip(axes, cases):
        def ys(n):
            return [1.5 - i * (3.0 / max(n - 1, 1)) * (0.75 if n < 4 else 1) for i in range(n)]
        yl, yr = ys(len(left)), ys(len(right))
        for x, items, yy, label in ((0, left, yl, "X"), (2.6, right, yr, "Y")):
            top, bottom = max(yy) + 0.55, min(yy) - 0.55
            ax.add_patch(matplotlib.patches.FancyBboxPatch((x - 0.45, bottom), 0.9, top - bottom,
                                                           boxstyle="round,pad=0.02,rounding_size=0.4",
                                                           fc=SOFT, ec=INK, lw=1.2))
            ax.text(x, top + 0.3, label, ha="center", fontsize=11)
            for name, y in zip(items, yy):
                ax.text(x, y, name, ha="center", va="center", fontsize=11)
        for i, j in arrows:
            ax.add_patch(FancyArrowPatch((0.3, yl[i]), (2.3, yr[j]), arrowstyle="-|>", mutation_scale=11,
                                         color=BLUE, lw=1.6))
        ax.set_xlim(-0.8, 3.4)
        ax.set_ylim(-2.4, 2.6)
        ax.set_title(title, fontsize=10, loc="center")
        bare_axes(ax)
    fig.tight_layout()
    return fig


# ------------------------------------------------------------- Chapter 7 ----

def pascal_triangle(rows: int = 7):
    """Pascal's triangle, rows 0 to rows-1, with C(5,2) = C(4,1) + C(4,2) highlighted."""
    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    pick = {(4, 1): AMBER, (4, 2): AMBER, (5, 2): BLUE}
    for n in range(rows):
        for k in range(n + 1):
            x, y = k - n / 2, -n
            colour = pick.get((n, k))
            ax.add_patch(Circle((x, y), 0.36, fc=colour if colour else SOFT, ec=INK, lw=1.0,
                                alpha=0.9 if colour else 1))
            ax.text(x, y, str(comb(n, k)), ha="center", va="center", fontsize=10,
                    color=PAPER if colour else INK, weight="bold" if colour else "normal")
        ax.text(-rows / 2 - 0.4, -n, f"n = {n}", ha="right", va="center", fontsize=9, color=GREY)
    for k in (1, 2):
        ax.add_patch(FancyArrowPatch((k - 2, -4), (2 - 2.5, -5), arrowstyle="-|>", mutation_scale=9,
                                     color=INK, lw=1.0, shrinkA=13, shrinkB=13))
    ax.text(rows / 2 + 0.3, -5, "10 = 4 + 6", va="center", fontsize=10, color=BLUE)
    ax.set_xlim(-rows / 2 - 1.6, rows / 2 + 2.6)
    ax.set_ylim(-rows + 0.4, 0.6)
    bare_axes(ax)
    return fig


# ------------------------------------------------------------- Chapter 9 ----

def inclusion_exclusion():
    """Three-set Venn diagram; each region shows the signed counts that the formula gives it."""
    fig, ax = plt.subplots(figsize=(4.6, 4.2))
    centres = {"A": (-0.6, 0.35), "B": (0.6, 0.35), "C": (0.0, -0.65)}
    for name, (cx, cy) in centres.items():
        ax.add_patch(Circle((cx, cy), 1.0, fc=BLUE, alpha=0.10, ec=INK, lw=1.6))
    for name, (x, y) in {"A": (-1.55, 1.3), "B": (1.55, 1.3), "C": (0.95, -1.6)}.items():
        ax.text(x, y, name, ha="center", va="center", fontsize=13)
    labels = [
        ((-1.05, 0.55), "+1"), ((1.05, 0.55), "+1"), ((0.0, -1.2), "+1"),
        ((0.0, 0.85), "+2 − 1"), ((-0.62, -0.35), "+2 − 1"), ((0.62, -0.35), "+2 − 1"),
        ((0.0, 0.05), "+3 − 3 + 1"),
    ]
    for (x, y), text in labels:
        ax.text(x, y, text, ha="center", va="center", fontsize=9)
    ax.text(0, -2.05, "Every region ends up counted exactly once.", ha="center", fontsize=9, color=GREY)
    ax.set_xlim(-1.9, 1.9)
    ax.set_ylim(-2.25, 1.75)
    bare_axes(ax)
    return fig


FIGURES = {
    "set-operations": set_operations,
    "function-types": function_types,
    "pascal-triangle": pascal_triangle,
    "inclusion-exclusion": inclusion_exclusion,
}

if __name__ == "__main__":
    apply_style()
    for name, make in FIGURES.items():
        fig = make()
        fig.savefig(HERE / f"{name}.svg")
        fig.savefig(f"/tmp/{name}.png", dpi=110)
        plt.close(fig)
        print("wrote", name)
