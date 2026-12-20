"""Draw every figure used in the CS 232 (Applied Cryptography) notes.

Run:  python make_figures.py            (writes the .svg files next to this script)

Each figure is one function that returns a matplotlib Figure. Most are diagrams
built from boxes and arrows. Three are computed: the index-of-coincidence bars,
the birthday curve and the ECB picture (which uses real AES from the
`cryptography` package). One is a short animation (a .gif). Nothing here is a
real cipher implementation to reuse.
"""

from __future__ import annotations

import hashlib
import logging
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle, Wedge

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


# ------------------------------------------------------------- chapter 1 ----

def alice_bob_channel():
    fig, ax = canvas(42, "Two honest parties, one public channel, two kinds of attacker")
    box(ax, 4, 16, 18, 10, "Alice", fill=TINT)
    box(ax, 78, 16, 18, 10, "Bob", fill=TINT)
    arrow(ax, (22, 21), (78, 21), "public channel", shift=(-15, 2.2))
    box(ax, 33, 31, 34, 8, "Mallory: reads and changes", fill=WARM)
    box(ax, 39, 2, 22, 8, "Eve: only reads", fill=CARD)
    ax.plot([50, 50], [31, 23.5], color=GREY, lw=1.0, ls="--")
    ax.plot([50, 50], [10, 20.2], color=GREY, lw=1.0, ls="--")
    return fig


# ------------------------------------------------------------- chapter 2 ----

def transposition_grid():
    rows = ["ATTA", "CKAT", "DAWN"]
    fig, ax = canvas(44, "Write the message in rows, read it off in columns")
    size, x0, y0 = 8, 12, 4
    for r, row in enumerate(rows):
        for c, letter in enumerate(row):
            ax.add_patch(Rectangle((x0 + c * size, y0 + (2 - r) * size), size, size, fc=CARD, ec=INK, lw=1.1))
            ax.text(x0 + (c + 0.5) * size, y0 + (2.5 - r) * size, letter, ha="center", va="center", fontsize=10)
    for c in range(4):
        x = x0 + (c + 0.5) * size
        arrow(ax, (x, y0 + 3 * size + 7), (x, y0 + 3 * size + 1), color=BLUE)
        ax.text(x, y0 + 3 * size + 9.5, str(c + 1), ha="center", va="center", fontsize=10, color=INK)
    ax.text(52, 26, "message, written in rows of 4", fontsize=9, color=GREY)
    ax.text(52, 21, "ATTACKATDAWN", fontsize=10, family="DejaVu Sans Mono")
    ax.text(52, 13, "ciphertext, read down columns 1 to 4", fontsize=9, color=GREY)
    ax.text(52, 8, "ACD TKA TAW ATN", fontsize=10, family="DejaVu Sans Mono")
    return fig


SAMPLE_TEXT = (
    "the harbour was quiet when the first boats came back in the morning the men unloaded their nets on the "
    "stone quay and the children ran between the baskets counting the fish and shouting the numbers to each other "
    "an old woman sold bread and hot tea from a small cart near the steps and everyone who passed stopped to "
    "talk with her about the weather the tide and the price of salt by noon the sun was high the nets were "
    "hung out to dry along the wall and the whole town smelled of the sea then the wind changed and the "
    "sailors looked at the sky and said that there would be rain before the evening and that the boats "
    "should stay in the harbour until the storm had passed and the water was calm again"
)


def index_of_coincidence(letters):
    counts = np.bincount(letters, minlength=26)
    n = len(letters)
    return float((counts * (counts - 1)).sum() / (n * (n - 1)))


def ic_finds_key_length():
    plain = np.array([ord(ch) - 97 for ch in SAMPLE_TEXT if ch.isalpha()])
    key = np.array([ord(ch) - 65 for ch in "LOCK"])
    cipher = (plain + key[np.arange(len(plain)) % len(key)]) % 26
    guesses = np.arange(1, 13)
    average_ic = [np.mean([index_of_coincidence(cipher[start::guess]) for start in range(guess)]) for guess in guesses]
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    colors = [BLUE if guess % 4 == 0 else SOFT for guess in guesses]
    ax.bar(guesses, average_ic, width=0.62, color=colors, edgecolor=INK, linewidth=1.2)
    ax.axhline(0.066, color=GREY, lw=0.8, ls="--")
    ax.axhline(1 / 26, color=GREY, lw=0.8, ls="--")
    ax.text(12.7, 0.066, "English text", color=GREY, fontsize=9, va="center")
    ax.text(12.7, 1 / 26, "random letters", color=GREY, fontsize=9, va="center")
    ax.set(xlabel="guessed key length L′", ylabel="average index of coincidence", xticks=guesses, xlim=(0.4, 12.6), ylim=(0, 0.085),
           title="The index of coincidence jumps at the true key length 4 and its multiples")
    return fig


# ------------------------------------------------------------- chapter 3 ----

def eavesdropping_game():
    fig, ax = canvas(46, "The eavesdropping game: guess which message was encrypted")
    box(ax, 6, 34, 28, 8, "Adversary", fill=WARM)
    box(ax, 66, 34, 28, 8, "Challenger", fill=TINT)
    ax.plot([20, 20], [4, 34], color=SOFT, lw=1.0)
    ax.plot([80, 80], [4, 34], color=SOFT, lw=1.0)
    ax.text(83, 29.5, "picks a key k\nand a bit b", fontsize=9, va="center")
    arrow(ax, (20, 26), (80, 26), "two messages $m_0, m_1$")
    arrow(ax, (80, 17), (20, 17), "ciphertext $c = \\mathrm{Enc}_k(m_b)$")
    arrow(ax, (20, 8), (80, 8), "guess $b'$")
    ax.text(50, 2.5, "The adversary wins if $b' = b$.", ha="center", fontsize=9, color=GREY)
    return fig


# ------------------------------------------------------------- chapter 4 ----

def wep_packet():
    fig, ax = canvas(46, "A WEP packet: the IV travels in the clear and feeds the keystream")
    box(ax, 8, 31, 22, 9, "IV, 24 bits\n(in the clear)", fill=CARD)
    box(ax, 30, 31, 62, 9, "payload  |  CRC32      (encrypted)", fill=TINT)
    ax.text(8, 42.5, "what is sent", fontsize=9, color=GREY)
    box(ax, 12, 6, 20, 9, "RC4", fill=WARM)
    arrow(ax, (19, 31), (19, 15), "IV", shift=(-3, 0))
    arrow(ax, (2, 10.5), (12, 10.5), "key K", shift=(0, 2.2))
    xor(ax, 61, 10.5)
    arrow(ax, (32, 10.5), (59.4, 10.5), "keystream RC4(IV ‖ K)", shift=(0, 2.2))
    box(ax, 72, 6, 24, 9, "payload | CRC32", fill=CARD)
    arrow(ax, (72, 10.5), (62.6, 10.5))
    arrow(ax, (61, 12.1), (61, 31))
    return fig


def feistel_two_rounds():
    fig, ax = canvas(82, "Two Feistel rounds: only XORs need undoing, never f")
    left, right = 30, 70
    box(ax, left - 8, 73, 16, 7, "$L_0$", fill=TINT)
    box(ax, right - 8, 73, 16, 7, "$R_0$", fill=TINT)
    top = 73
    for i in (1, 2):
        y = top - 9
        ax.plot([left, left], [top, y + 1.6], color=INK, lw=1.5)
        ax.plot([right, right], [top, y - 6], color=INK, lw=1.5)
        box(ax, 43, y - 4, 14, 8, f"$f_{i}$", fill=WARM)
        arrow(ax, (right, y), (57, y))
        arrow(ax, (43, y), (left + 1.6, y))
        xor(ax, left, y)
        ax.plot([left, left], [y - 1.6, y - 6], color=INK, lw=1.5)
        ax.plot([left, right], [y - 6, y - 16], color=INK, lw=1.5)   # the two halves swap
        ax.plot([right, left], [y - 6, y - 16], color=INK, lw=1.5)
        ax.plot([left, left], [y - 16, y - 19], color=INK, lw=1.5)
        ax.plot([right, right], [y - 16, y - 19], color=INK, lw=1.5)
        box(ax, left - 8, y - 26, 16, 7, f"$L_{i}$", fill=TINT)
        box(ax, right - 8, y - 26, 16, 7, f"$R_{i}$", fill=TINT)
        ax.text(86, y, f"round {i}", fontsize=9, color=GREY, va="center")
        top = y - 26
    return fig


def meet_in_the_middle():
    fig, ax = canvas(40, "Meet in the middle: attack double encryption from both ends")
    box(ax, 3, 16, 14, 9, "P", fill=TINT)
    box(ax, 83, 16, 14, 9, "C", fill=TINT)
    box(ax, 38, 13, 24, 15, "table of\nmiddle values", fill=WARM)
    arrow(ax, (17, 20.5), (38, 20.5))
    arrow(ax, (83, 20.5), (62, 20.5))
    ax.text(27.5, 28.5, "encrypt P with\nevery key $K_1$", ha="center", fontsize=9)
    ax.text(72.5, 28.5, "decrypt C with\nevery key $K_2$", ha="center", fontsize=9)
    ax.text(27.5, 13, "$2^{56}$ steps", ha="center", fontsize=9, color=GREY)
    ax.text(72.5, 13, "$2^{56}$ steps", ha="center", fontsize=9, color=GREY)
    ax.text(50, 5, "A value found from both sides gives a candidate pair ($K_1$, $K_2$).", ha="center", fontsize=9)
    return fig


def aes_round():
    fig, ax = canvas(42, "One AES round: four steps on a 4 × 4 grid of bytes")
    cell = 4.4
    tints = ["#ffffff", "#dbe6ff", "#f6e3cf", "#d7efe6"]
    names = ["SubBytes", "ShiftRows", "MixColumns", "AddRoundKey"]
    captions = ["every byte goes\nthrough the S-box", "row r slides left\nby r places", "the four bytes of each\ncolumn are mixed", "a round key is\nXORed in"]
    for panel in range(4):
        x0, y0 = 4 + panel * 24.5, 12
        for r in range(4):
            for c in range(4):
                source_col = (c + r) % 4 if panel >= 1 else c       # ShiftRows moves the bytes
                byte = 4 * source_col + r
                ax.add_patch(Rectangle((x0 + c * cell, y0 + (3 - r) * cell), cell, cell, fc=tints[r], ec=INK, lw=1.0))
                ax.text(x0 + (c + 0.5) * cell, y0 + (3.5 - r) * cell, str(byte), ha="center", va="center", fontsize=8)
        if panel == 2:
            for c in range(4):
                ax.add_patch(FancyBboxPatch((x0 + c * cell + 0.5, y0 + 0.5), cell - 1.0, 4 * cell - 1.0,
                                            boxstyle="round,pad=0,rounding_size=0.8", fc="none", ec=BLUE, lw=1.6))
        ax.text(x0 + 2 * cell, y0 + 4 * cell + 3.2, names[panel], ha="center", fontsize=10)
        ax.text(x0 + 2 * cell, y0 - 5.2, captions[panel], ha="center", va="center", fontsize=8, color=GREY)
        if panel < 3:
            arrow(ax, (x0 + 4 * cell + 1.2, y0 + 2 * cell), (x0 + 24.5 - 1.2, y0 + 2 * cell))
    return fig


def ecb_vs_ctr():
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    side = 256
    yy, xx = np.mgrid[0:side, 0:side]
    picture = np.full((side, side), 255, dtype=np.uint8)
    face = (xx - 128) ** 2 + (yy - 128) ** 2
    picture[face < 100 ** 2] = 150                                               # the face
    picture[((xx - 92) ** 2 + (yy - 100) ** 2 < 14 ** 2) | ((xx - 164) ** 2 + (yy - 100) ** 2 < 14 ** 2)] = 30   # eyes
    picture[(face < 68 ** 2) & (face > 54 ** 2) & (yy > 150)] = 30               # the smile
    key = bytes(range(16))
    plain = picture.tobytes()
    ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor().update(plain)
    ctr = Cipher(algorithms.AES(key), modes.CTR(bytes(16))).encryptor().update(plain)
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.6), gridspec_kw={"wspace": 0.08})
    panels = [("the picture", plain), ("AES in ECB mode", ecb), ("AES in CTR mode", ctr)]
    for ax, (name, data) in zip(axes, panels):
        ax.imshow(np.frombuffer(data, dtype=np.uint8).reshape(side, side), cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_xlabel(name)
        ax.set(xticks=[], yticks=[])
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_linewidth(0.6)
    axes[0].set_title("Equal blocks in, equal blocks out: ECB leaves the picture visible")
    return fig


# ------------------------------------------------------------- chapter 5 ----

def toy_hash(text):
    """The 16-bit toy hash of the notes: the first 4 hex digits of SHA-256."""
    return hashlib.sha256(text.encode()).hexdigest()[:4]


def birthday_collision_curve():
    n_values = 2**16
    q = np.arange(0, 801)
    probability = 1 - np.exp(-q**2 / (2 * n_values))
    seen, first = {}, None
    for i in range(2000):                     # hash "0", "1", "2", ... until two digests match
        digest = toy_hash(str(i))
        if digest in seen:
            first = i + 1
            break
        seen[digest] = i
    half = int(np.argmax(probability >= 0.5))
    fig, ax = plt.subplots(figsize=(WIDTH, 3.4))
    ax.axhline(0.5, color=GREY, lw=0.8, ls="--")
    ax.plot(q, probability, color=BLUE)
    ax.plot(half, probability[half], "o", color=BLUE, ms=7)
    note(ax, f"even odds at about {half} hashes", (half, probability[half]), (360, 0.33))
    ax.axvline(first, color=AMBER, lw=1.2, ls="-.")
    ax.text(first - 10, 0.93, f"toy hash: first collision\nat input number {first}", fontsize=9, ha="right", va="top")
    ax.set(xlabel="number of inputs hashed", ylabel="P(at least one collision)", xlim=(0, 800), ylim=(-0.03, 1.03),
           title="A 16-bit hash has 65,536 values but collides after about 300 inputs")
    return fig


def merkle_damgard_chain():
    fig, ax = canvas(36, "Merkle–Damgård: one small compression function h, chained over the blocks")
    ax.text(4, 12, "IV", fontsize=10, ha="center", va="center")
    labels = ["$m_1$", "$m_2$", "$m_3$ + padding\n+ length"]
    for i in range(3):
        x = 18 + i * 26
        box(ax, x, 7, 12, 10, "h", fill=WARM, size=10)
        arrow(ax, (x - 12 if i else 7, 12), (x, 12), None if i == 0 else f"$z_{i}$", shift=(0, 2.2))
        ax.text(x + 6, 29, labels[i], ha="center", va="center", fontsize=9)
        arrow(ax, (x + 6, 25.5 if i < 2 else 24.5), (x + 6, 17))
    arrow(ax, (82, 12), (90, 12))
    ax.text(95, 12, "H(m)", fontsize=10, ha="center", va="center")
    return fig


def lamport_table():
    fig, ax = canvas(40, "Lamport: to sign 10, reveal one secret per bit")
    width, height, x0, y0 = 20, 9, 30, 6
    ax.text(x0 + width / 2, y0 + 2 * height + 4, "bit 1", ha="center", fontsize=9, color=GREY)
    ax.text(x0 + 1.5 * width, y0 + 2 * height + 4, "bit 2", ha="center", fontsize=9, color=GREY)
    ax.text(x0 - 3, y0 + 1.5 * height, "if the bit is 0", ha="right", va="center", fontsize=9, color=GREY)
    ax.text(x0 - 3, y0 + 0.5 * height, "if the bit is 1", ha="right", va="center", fontsize=9, color=GREY)
    message = "10"
    for position in (1, 2):
        for value in (0, 1):
            chosen = int(message[position - 1]) == value
            x, y = x0 + (position - 1) * width, y0 + (1 - value) * height
            ax.add_patch(Rectangle((x, y), width, height, fc=TINT if chosen else CARD, ec=BLUE if chosen else INK,
                                   lw=2.0 if chosen else 0.8, zorder=3 if chosen else 2))
            ax.text(x + width / 2, y + height / 2, f"$x_{{{position},{value}}}$", ha="center", va="center", fontsize=10, zorder=4)
    ax.text(74, 15, "revealed:\n$x_{1,1}$ and $x_{2,0}$", fontsize=9, va="center")
    ax.text(50, 34, "secret key: four random values.  public key: their four hashes.", ha="center", fontsize=9)
    return fig


def merkle_tree_proof():
    fig, ax = canvas(54, "A Merkle proof for item c: two sibling hashes rebuild the root")
    nodes = {"root": (50, 44, "b559"), "left": (26, 30, "7f70"), "right": (74, 30, "3ba3"),
             "a": (14, 16, "ca97"), "b": (38, 16, "3e23"), "c": (62, 16, "2e7d"), "d": (86, 16, "18ac")}
    path, proof = {"c", "right", "root"}, {"d", "left"}
    for parent, children in (("root", ("left", "right")), ("left", ("a", "b")), ("right", ("c", "d"))):
        for child in children:
            on_path = child in path and parent in path
            ax.plot([nodes[parent][0], nodes[child][0]], [nodes[parent][1] - 4, nodes[child][1] + 4],
                    color=BLUE if on_path else INK, lw=2.6 if on_path else 1.2)
    for name, (x, y, digest) in nodes.items():
        fill = TINT if name in path else WARM if name in proof else CARD
        box(ax, x - 8, y - 4, 16, 8, digest, fill=fill, edge=BLUE if name in path else INK)
    for name in "abcd":
        x = nodes[name][0]
        ax.text(x, 5, f"item {name}", ha="center", fontsize=9, color=INK if name == "c" else GREY)
        ax.plot([x, x], [7.5, 12], color=SOFT, lw=0.9)
    box(ax, 2, 44, 5, 4, "", fill=TINT, edge=BLUE)
    ax.text(8.5, 46, "recomputed by the verifier", fontsize=9, va="center")
    box(ax, 2, 38, 5, 4, "", fill=WARM)
    ax.text(8.5, 40, "sent as the proof", fontsize=9, va="center")
    return fig


# ------------------------------------------------------------- chapter 6 ----

def clock(ax, cx, cy, radius, size, marked, color, labels=()):
    """A clock face with `size` positions (0 at the top) and one marked position."""
    ax.add_patch(Circle((cx, cy), radius, fc=CARD, ec=INK, lw=1.4))
    for k in range(size):
        angle = math.pi / 2 - 2 * math.pi * k / size
        x, y = cx + radius * math.cos(angle), cy + radius * math.sin(angle)
        ax.plot([cx + 0.93 * radius * math.cos(angle), x], [cy + 0.93 * radius * math.sin(angle), y], color=GREY, lw=0.8)
        if k in labels or k == marked:
            ax.text(cx + 0.78 * radius * math.cos(angle), cy + 0.78 * radius * math.sin(angle), str(k), ha="center", va="center",
                    fontsize=8, color=INK, fontweight="bold" if k == marked else "regular")
    angle = math.pi / 2 - 2 * math.pi * marked / size
    ax.plot([cx, cx + 0.62 * radius * math.cos(angle)], [cy, cy + 0.62 * radius * math.sin(angle)], color=color, lw=2.2)
    ax.plot(cx, cy, "o", color=color, ms=5)


def two_clocks():
    fig, ax = canvas(52, "Values wrap around mod 17, but exponents wrap around mod 16")
    clock(ax, 24, 24, 15, 16, 4, AMBER, labels=(0, 4, 8, 12))
    clock(ax, 74, 24, 19, 17, 13, BLUE, labels=(0, 4, 8, 13))
    ax.text(24, 4.5, "exponents: mod φ(17) = 16\n100 lands on 4", ha="center", va="center", fontsize=9)
    ax.text(74, 1.2, "values: mod 17", ha="center", va="center", fontsize=9)
    arrow(ax, (41, 30), (53, 30), "$3^{100} = 3^4$", shift=(0, 3))
    ax.text(47, 25.5, "= 13", ha="center", fontsize=9)
    return fig


# ------------------------------------------------------------- chapter 7 ----

def oaep_padding():
    fig, ax = canvas(70, "OAEP: two hash masks mix the message with fresh randomness")
    left, right = 28, 72
    box(ax, left - 16, 60, 32, 7, "m, padded with zeros", fill=TINT)
    box(ax, right - 10, 60, 20, 7, "random r", fill=WARM)
    # first mask: G(r) is XORed into the left half
    ax.plot([left, left], [60, 50.6], color=INK, lw=1.5)
    ax.plot([right, right], [60, 34.6], color=INK, lw=1.5)
    box(ax, 44, 45, 12, 8, "G")
    arrow(ax, (right, 49), (56, 49))
    arrow(ax, (44, 49), (left + 1.6, 49))
    xor(ax, left, 49)
    # second mask: H(left half) is XORed into the right half
    ax.plot([left, left], [47.4, 21], color=INK, lw=1.5)
    box(ax, 44, 29, 12, 8, "H")
    arrow(ax, (left, 33), (44, 33))
    arrow(ax, (56, 33), (right - 1.6, 33))
    xor(ax, right, 33)
    ax.plot([right, right], [31.4, 21], color=INK, lw=1.5)
    box(ax, left - 16, 14, 32, 7, "masked message", fill=TINT)
    box(ax, right - 10, 14, 20, 7, "masked r", fill=WARM)
    ax.plot([left, left, 50], [14, 10, 10], color=INK, lw=1.5)
    ax.plot([right, right, 50], [14, 10, 10], color=INK, lw=1.5)
    arrow(ax, (50, 10), (50, 7))
    box(ax, 30, 0.5, 40, 6.5, "$c = x^e$ mod N", fill=CARD)
    ax.text(74, 3.7, "x = the two halves joined", fontsize=8, color=GREY, va="center")
    return fig


# ------------------------------------------------------------- chapter 8 ----

def diffie_hellman_exchange():
    fig, ax = canvas(48, "Diffie–Hellman: only $g^a$ and $g^b$ cross the public channel")
    box(ax, 5, 38, 24, 7, "Alice", fill=TINT)
    box(ax, 71, 38, 24, 7, "Bob", fill=TINT)
    ax.text(17, 33, "picks secret a", ha="center", fontsize=9, color=GREY)
    ax.text(83, 33, "picks secret b", ha="center", fontsize=9, color=GREY)
    ax.plot([50, 50], [9, 36], color=SOFT, lw=1.0, ls="--")
    ax.text(50, 38.5, "public", ha="center", fontsize=9, color=GREY)
    arrow(ax, (20, 26), (80, 26), "$A = g^a$", shift=(-14, 2.2))
    arrow(ax, (80, 17), (20, 17), "$B = g^b$", shift=(14, 2.2))
    box(ax, 3, 1.5, 28, 8, "$K = B^a = g^{ab}$", fill=WARM)
    box(ax, 69, 1.5, 28, 8, "$K = A^b = g^{ab}$", fill=WARM)
    return fig


def elliptic_curve_chord():
    def cubic(x):
        return x**3 - x + 1

    root = np.roots([1, 0, -1, 1])
    start = float(root[np.isreal(root)].real[0])          # the curve starts where x^3 - x + 1 = 0
    x = np.linspace(start, 3.5, 600)
    y = np.sqrt(np.clip(cubic(x), 0, None))
    p, q, r = (0, -1), (1, 1), (3, 5)                     # all three lie on the line y = 2x - 1
    total = (r[0], -r[1])
    fig, ax = plt.subplots(figsize=(WIDTH, 4.2))
    ax.axhline(0, color=SOFT, lw=0.8)
    ax.plot(np.concatenate([x[::-1], x]), np.concatenate([-y[::-1], y]), color=BLUE)
    line_x = np.array([-0.9, 3.45])
    ax.plot(line_x, 2 * line_x - 1, color=GREY, lw=1.1)
    ax.plot([r[0], r[0]], [r[1], total[1]], color=AMBER, lw=1.2, ls="--")
    for point in (p, q, r):
        ax.plot(*point, "o", color=INK, ms=6)
    ax.plot(*total, "o", color=AMBER, ms=8, mec=INK, mew=0.8)
    ax.text(p[0] + 0.12, p[1] - 0.45, "P", fontsize=10)
    ax.text(q[0] + 0.14, q[1] - 0.35, "Q", fontsize=10)
    ax.text(r[0] - 0.14, r[1] + 0.25, "R", fontsize=10, ha="right")
    ax.text(total[0] - 0.14, total[1] - 0.25, "P + Q", fontsize=10, ha="right", va="top")
    ax.text(3.08, 0.5, "reflect across\nthe x-axis", fontsize=9, color=INK, va="bottom")
    ax.text(-1.25, 2.5, "$y^2 = x^3 - x + 1$", fontsize=9, color=INK)
    ax.set(xlim=(-1.7, 4.3), ylim=(-6.6, 6.6), xlabel="x", ylabel="y",
           title="Adding points: draw the line through P and Q, then reflect the third point")
    return fig


# ------------------------------------------------------------- chapter 9 ----

def party(ax, x, y, name, fill=TINT):
    ax.add_patch(Circle((x, y), 4.2, fc=fill, ec=INK, lw=1.4))
    ax.text(x, y, name, ha="center", va="center", fontsize=9)


def ideal_vs_real_world():
    fig, ax = canvas(46, "A protocol is secure if the real world looks like the ideal one")
    ax.text(24, 41, "ideal world", ha="center", fontsize=10)
    ax.text(76, 41, "real world", ha="center", fontsize=10)
    ax.plot([50, 50], [0, 43], color=SOFT, lw=1.0)
    box(ax, 10, 26, 28, 9, "trusted party\ncomputes f", fill=WARM)
    for i, x in enumerate((9, 24, 39)):
        party(ax, x, 8, f"$P_{i + 1}$")
        ax.annotate("", xy=(14 + i * 10 - 0.9, 26), xytext=(x - 0.9, 12.2), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
        ax.annotate("", xy=(x + 0.9, 12.2), xytext=(14 + i * 10 + 0.9, 26), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4))
    ax.text(24, 1.2, "black: inputs go up.  blue: the output comes down.", ha="center", va="center", fontsize=8, color=GREY)
    spots = [(62, 10), (90, 10), (76, 31)]
    for a in range(3):
        for b in range(a + 1, 3):
            (x1, y1), (x2, y2) = spots[a], spots[b]
            ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                        arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.4, shrinkA=13, shrinkB=13))
    for i, (x, y) in enumerate(spots):
        party(ax, x, y, f"$P_{i + 1}$")
    ax.text(76, 1.2, "only protocol messages, no trusted party", ha="center", va="center", fontsize=8, color=GREY)
    return fig


def shamir_line():
    fig, ax = plt.subplots(figsize=(WIDTH, 3.8))
    x = np.array([0, 3.25])
    fan = np.array([0, 1.45])                                # the other lines stop soon after share 1
    for other_secret in (1, 3, 5, 9, 11, 13):                # other lines through the share at x = 1
        slope = 11 - other_secret
        ax.plot(fan, other_secret + slope * fan, color=SOFT, lw=0.9)
        ax.plot(0, other_secret, "o", color=SOFT, ms=4, clip_on=False)
    ax.plot(x, 7 + 4 * x, color=BLUE)
    ax.plot(0, 7, "*", color=AMBER, ms=16, mec=INK, mew=0.7, clip_on=False, zorder=5)
    ax.plot(0.2, 20.3, "*", color=AMBER, ms=12, mec=INK, mew=0.7)       # a one-line key for the star
    ax.text(0.3, 20.3, "the secret: f(0) = 7", fontsize=9, va="center")
    shares = [(1, 11, "share 1: 11"), (2, 15, "share 2: 15 ≡ 2 (mod 13)"), (3, 19, "share 3: 19 ≡ 6")]
    for px, py, text in shares:
        ax.plot(px, py, "o", color=BLUE, ms=7, mec=INK, mew=0.7, zorder=5)
        ax.text(px + 0.1, py - 1.6, text, fontsize=9, va="top")
    ax.text(1.75, 4.5, "grey: other lines through share 1 alone.\nEach one gives a different secret.", fontsize=9, color=GREY, va="center")
    ax.set(xlim=(0, 3.3), ylim=(-1, 23), xlabel="x (party number)", ylabel="f(x) = 7 + 4x, before reducing mod 13",
           xticks=[0, 1, 2, 3], title="Two shares fix the line; one share fits every secret")
    return fig


# ------------------------------------------------------------ chapter 10 ----

def ring_cave():
    fig, ax = canvas(52, "The cave: only someone who can open the door can come out on either side")
    cx, cy, outer, inner = 50, 27, 19, 12
    ax.add_patch(Wedge((cx, cy), outer, 0, 360, width=outer - inner, fc=WARM, ec=INK, lw=1.4))
    ax.add_patch(Rectangle((cx - 4, 0.5), 8, cy - inner - 0.5 - 6.9, fc=WARM, ec="none"))
    ax.add_patch(Rectangle((cx - 4, cy - outer - 0.6), 8, 1.4, fc=WARM, ec="none"))     # open the ring at the entrance
    ax.plot([cx - 4, cx - 4], [0.5, cy - outer + 0.42], color=INK, lw=1.4)
    ax.plot([cx + 4, cx + 4], [0.5, cy - outer + 0.42], color=INK, lw=1.4)
    ax.add_patch(Rectangle((cx - 1.1, cy + inner), 2.2, outer - inner, fc=INK, ec=INK))
    ax.text(cx, cy + outer + 2.5, "locked door", ha="center", fontsize=9)
    ax.text(cx + 6, 3.4, "entrance", ha="left", va="center", fontsize=9)
    ax.text(cx - outer - 2.5, cy, "path A", ha="right", va="center", fontsize=10)
    ax.text(cx + outer + 2.5, cy, "path B", ha="left", va="center", fontsize=10)
    ax.annotate("", xy=(cx - 13.5, cy - 8), xytext=(cx - 3, cy - 15), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2, connectionstyle="arc3,rad=-0.25"))
    ax.annotate("", xy=(cx + 13.5, cy - 8), xytext=(cx + 3, cy - 15), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2, connectionstyle="arc3,rad=0.25"))
    return fig


def snark_pipeline():
    fig, ax = canvas(22, "From a program to a short proof")
    labels = ["program", "arithmetic\ncircuit /\nconstraints", "polynomials", "commit, then\nevaluate at a\nrandom point s", "short\nproof π"]
    fills = [CARD, CARD, CARD, WARM, TINT]
    width, gap, x = 16, 4.5, 1.5
    for i, (label, fill) in enumerate(zip(labels, fills)):
        box(ax, x, 3, width, 13, label, fill=fill, size=8)
        if i < len(labels) - 1:
            arrow(ax, (x + width + 0.4, 9.5), (x + width + gap - 0.4, 9.5))
        x += width + gap
    return fig


# ------------------------------------------------------------ chapter 11 ----

def group_controller():
    fig, ax = canvas(44, "One controller, eight members, one shared key for the traffic")
    box(ax, 38, 33, 24, 8, "group controller", fill=WARM)
    ax.add_patch(FancyBboxPatch((4, 6), 92, 15, boxstyle="round,pad=0,rounding_size=2", fc="none", ec=BLUE, lw=1.2, ls="--"))
    for i in range(8):
        x = 11 + i * 11.2
        ax.plot([50, x], [33, 18.2], color=SOFT, lw=0.9)
        party(ax, x, 14, f"u{i + 1}")
    ax.text(50, 2.5, "dashed box: everyone inside holds the TEK", ha="center", va="center", fontsize=9, color=INK)
    ax.text(74, 31, "each line: an individual key", fontsize=9, color=GREY, va="center")
    return fig


def lkh_key_tree():
    fig, ax = canvas(60, "A key tree: member u1 holds the four keys on its path to the root")
    leaf_x = [8 + i * 12 for i in range(8)]
    levels = {
        3: [(50, 52, "$K_{1–8}$")],
        2: [(26, 39, "$K_{1–4}$"), (74, 39, "$K_{5–8}$")],
        1: [(14, 26, "$K_{12}$"), (38, 26, "$K_{34}$"), (62, 26, "$K_{56}$"), (86, 26, "$K_{78}$")],
        0: [(x, 13, f"$k_{i + 1}$") for i, x in enumerate(leaf_x)],
    }
    on_path = {(3, 0), (2, 0), (1, 0), (0, 0)}
    for level in (3, 2, 1):
        for i, (x, y, _) in enumerate(levels[level]):
            for child in (2 * i, 2 * i + 1):
                cx, cy, _ = levels[level - 1][child]
                hot = (level, i) in on_path and (level - 1, child) in on_path
                ax.plot([x, cx], [y - 3.5, cy + 3.5], color=BLUE if hot else INK, lw=2.8 if hot else 1.2)
    for level, nodes in levels.items():
        for i, (x, y, label) in enumerate(nodes):
            hot = (level, i) in on_path
            box(ax, x - 5.2, y - 3.5, 10.4, 7, label, fill=TINT if hot else CARD, edge=BLUE if hot else INK)
    for i, x in enumerate(leaf_x):
        ax.plot([x, x], [9.5, 7.3], color=SOFT, lw=0.9)
        ax.text(x, 4.5, f"u{i + 1}", ha="center", va="center", fontsize=9, fontweight="bold" if i == 0 else "regular")
    ax.text(58, 52, "root key = the TEK", fontsize=9, color=GREY, va="center")
    return fig


# ----------------------------------------------------------- animation ----

def birthday_animation(path, seed=16):
    """Random values land on a 16 x 16 board (an 8-bit toy hash) until two land on the same square."""
    side = 16
    rng = np.random.default_rng(seed)
    draws, seen = [], set()
    while True:                                   # draw until the first repeat
        value = int(rng.integers(side * side))
        draws.append(value)
        if value in seen:
            break
        seen.add(value)
    fig, ax = plt.subplots(figsize=(4.6, 5.0))
    fig.subplots_adjust(left=0.04, right=0.96, bottom=0.03, top=0.84)
    ax.set(xlim=(0, side), ylim=(0, side), xticks=[], yticks=[])
    ax.set_aspect("equal")
    for spine in ax.spines.values():
        spine.set_visible(True)
    for k in range(1, side):
        ax.plot([k, k], [0, side], color=SOFT, lw=0.5)
        ax.plot([0, side], [k, k], color=SOFT, lw=0.5)
    fig.suptitle("256 possible values, yet a repeat comes early", x=0.04, ha="left", fontsize=10)
    counter = fig.text(0.04, 0.875, "", fontsize=9, color=INK)
    squares = []

    def draw(frame):
        step = min(frame, len(draws) - 1)
        while len(squares) <= step:
            value = draws[len(squares)]
            repeat = len(squares) == len(draws) - 1
            square = Rectangle((value % side, value // side), 1, 1, fc=ALARM if repeat else BLUE, ec=INK, lw=0.8, zorder=3 if repeat else 2)
            ax.add_patch(square)
            squares.append(square)
        done = step == len(draws) - 1
        counter.set_text(f"input {step + 1}: collision (red square)" if done else f"input {step + 1}: no repeat yet")
        return squares + [counter]

    frames = len(draws) + 12                      # hold the last frame for a moment
    FuncAnimation(fig, draw, frames=frames, blit=False).save(path, writer=PillowWriter(fps=3), dpi=110)
    plt.close(fig)
    return len(draws)


# ---------------------------------------------------------------- main ----

FIGURES = {
    "alice-bob-channel": alice_bob_channel,
    "transposition-grid": transposition_grid,
    "ic-finds-key-length": ic_finds_key_length,
    "eavesdropping-game": eavesdropping_game,
    "wep-packet": wep_packet,
    "feistel-two-rounds": feistel_two_rounds,
    "meet-in-the-middle": meet_in_the_middle,
    "aes-round": aes_round,
    "ecb-vs-ctr": ecb_vs_ctr,
    "birthday-collision-curve": birthday_collision_curve,
    "merkle-damgard-chain": merkle_damgard_chain,
    "lamport-table": lamport_table,
    "merkle-tree-proof": merkle_tree_proof,
    "two-clocks": two_clocks,
    "oaep-padding": oaep_padding,
    "diffie-hellman-exchange": diffie_hellman_exchange,
    "elliptic-curve-chord": elliptic_curve_chord,
    "ideal-vs-real-world": ideal_vs_real_world,
    "shamir-line": shamir_line,
    "ring-cave": ring_cave,
    "snark-pipeline": snark_pipeline,
    "group-controller": group_controller,
    "lkh-key-tree": lkh_key_tree,
}


def main() -> None:
    apply_style()
    out = Path(__file__).resolve().parent
    for name, draw in FIGURES.items():
        fig = draw()
        fig.savefig(out / f"{name}.svg")
        plt.close(fig)
        print("wrote", f"{name}.svg")
    inputs = birthday_animation(out / "birthday-collision.gif")
    print("wrote birthday-collision.gif; first repeat at input", inputs)


if __name__ == "__main__":
    main()
