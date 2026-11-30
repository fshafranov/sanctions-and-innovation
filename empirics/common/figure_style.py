"""Shared matplotlib style for paper figures (30 Nov 2026; user preference: the style of the soviet-borders-conflict
figures: warm off-white surface, recessive axes, horizontal grid only, thick lines, direct labels, bold left title,
blue #2a78d6 and orange #eb6834). Several panels in one figure are facets: shared axes, short strip titles.

Usage (from empirics/<topic>/scripts/NN_x.py):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
    from figure_style import *          # sets rcParams; gives the colours, facets(), save()
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# reference palette (dataviz skill, light mode; validated: CVD and normal-vision separation pass)
SURFACE, INK, INK2, MUTED, GRID, SHADE = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#f1f0ec"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#6250d6"
CATEGORICAL = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, VIOLET]

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlelocation": "left",
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "lines.linewidth": 2,
    "pdf.fonttype": 42,
})


def facets(n, ncols=None, width=None, height=3.6, **kw):
    """n facets in one row (or ncols per row) sharing both axes, y grid only"""
    ncols = ncols or n
    nrows = -(-n // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(width or 4.2 * ncols, height * nrows), sharex=True, sharey=True,
                             squeeze=False, **kw)
    for ax in axes.flat:
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    for ax in axes.flat[n:]:
        ax.set_visible(False)
    return fig, axes.flat[:n]


def title(fig, text, sub=None):
    """bold left-aligned title (and optional one-line subtitle) above the facets; call after tight_layout"""
    top = max(ax.get_position().y1 for ax in fig.axes if ax.get_visible())
    h = fig.get_figheight()
    y_sub = top + 0.42 / h  # inches above the top facet, so spacing does not depend on figure height
    fig.text(0.01, y_sub + (0.22 / h if sub else 0), text, ha="left", va="bottom", fontweight="bold", fontsize=11, color=INK)
    if sub:
        fig.text(0.01, y_sub, sub, ha="left", va="bottom", fontsize=8.5, color=INK2)


def coefs(ax, x, beta, se, color, label=None, z=1.96):
    """event-study coefficients: 95% CI as a round-capped line, estimate as a dot with a surface ring"""
    import numpy as np
    x, beta, se = map(np.asarray, (x, beta, se))
    ax.vlines(x, beta - z * se, beta + z * se, color=color, lw=1.8, capstyle="round", label=None)
    ax.scatter(x, beta, s=26, color=color, edgecolor=SURFACE, linewidth=1.2, zorder=3, label=label)


def pfmt(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def save(fig, fig_dir, name):
    fig_dir = Path(fig_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(fig_dir / f"{name}.{ext}", dpi=200, bbox_inches="tight", metadata={"Creator": None} if ext == "pdf" else None)
    plt.close(fig)
