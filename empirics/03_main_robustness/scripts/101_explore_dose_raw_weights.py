"""101_explore_dose_raw_weights.py: what drives the main coefficient (CD1, 30 Nov 2026), from the tables of
99_robust_dose_bins.R; descriptive, shared matplotlib style.

fig112_dose_bins_raw: domestic invention patents summed by quartile of EU ban coverage, log change relative to 2021, no
    regression; facets: industry map (main), product-name map. The least-covered quartile (the effective comparison
    group) in orange, quartiles 2-4 in blues.
fig113_twfe_weights: how much each field counts in the comparison behind the main coefficient (Callaway, Goodman-Bacon
    and Sant'Anna, eq. 3.1): weights within the above-mean ("effective treated") and below-mean ("effective comparison")
    fields, against coverage; facets: linear TWFE weights (distance from mean coverage) and the PPML approximation
    (distance x pre-period patent count). Industry map.
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "empirics" / "common"))
from figure_style import BLUE, INK, INK2, MUTED, ORANGE, facets, save, title  # noqa: E402

TAB = Path(__file__).resolve().parents[1] / "tables"
FIG = Path(__file__).resolve().parents[1] / "figures"
QCOL = {1: ORANGE, 2: "#9ec5f0", 3: "#5b9be3", 4: "#1f5fae"}


def fig_raw():
    r = pd.read_csv(TAB / "dose_bins_raw.csv")
    fig, axes = facets(2, width=10, height=3.9)
    for ax, (mp, lab) in zip(axes, [("industry", "Industry map (main)"), ("text", "Product-name map")]):
        x = r[r["map"] == mp]
        for b, g in x.groupby("bin"):
            g = g.sort_values("year")
            ax.plot(g.year, 100 * g.log_rel_2021, color=QCOL[b], lw=2.4 if b == 1 else 2)
            ax.text(2025.25, 100 * g.log_rel_2021.iloc[-1], f"Q{b} ({g.cov_lo.iloc[0]:.2f}-{g.cov_hi.iloc[0]:.2f})",
                    color=INK, va="center", fontsize=7.5)
        ax.axhline(0, color=INK2, lw=0.8)
        ax.axvline(2021.5, color=MUTED, lw=1, ls="--")
        ax.set_title(lab, fontsize=9.5)
        ax.set_xlim(2015, 2027.4)
        ax.set_xticks(range(2015, 2026, 2))
    axes[0].set_ylabel("Log change vs 2021 (x100)")
    fig.tight_layout(rect=(0, 0.03, 1, 0.86))
    title(fig, "Most of the gap opens because the least-covered fields grew",
          "Domestic invention patents summed by quartile of EU ban coverage (range in brackets), relative to 2021")
    fig.text(0.01, 0.0, "Official IPC, fractional over fields, mass filers dropped; Q1 = least covered (pharma, biotech, "
             "medical, chemistry).", fontsize=7.5, color=MUTED)
    save(fig, FIG, "fig112_dose_bins_raw")


def fig_weights():
    w = pd.read_csv(TAB / "twfe_weights.csv").query("map == 'industry'")
    fig, axes = facets(2, width=10, height=4.0)
    for ax, (col, side, lab) in zip(axes, [("w_wald_ols", "side_ols", "Linear TWFE"),
                                          ("w_wald_ppml", "side_ppml", "PPML (approx.: distance x pre-period count)")]):
        for s, c in (("below mean (effective comparison)", ORANGE), ("above mean (effective treated)", BLUE)):
            g = w[w[side] == s]
            ax.vlines(g.coverage, 0, g[col], color=c, lw=1, alpha=0.5)
            ax.scatter(g.coverage, g[col], s=28, color=c, zorder=3, edgecolor="white", linewidth=0.8)
        top = w.nlargest(3, col).sort_values(col, ascending=False)
        placed = []  # stagger labels of nearby points so they do not overlap
        for _, r in top.iterrows():
            y = r[col]
            while any(abs(r.coverage - px) < 0.12 and abs(y - py) < 0.022 for px, py in placed):
                y -= 0.024
            placed.append((r.coverage, y))
            ax.text(r.coverage + 0.008, y, r.field_en, fontsize=7, color=INK, va="center")
        ax.set_title(lab, fontsize=9.5)
        ax.set_xlim(0, 0.75)
    axes[0].set_ylabel("Weight within its side")
    axes[0].set_xlabel("EU ban coverage (end-2023)")
    axes[1].set_xlabel("EU ban coverage (end-2023)")
    axes[0].text(0.02, 0.97, "comparison side", color=ORANGE, transform=axes[0].transAxes, fontsize=8, va="top")
    axes[0].text(0.98, 0.97, "treated side", color=BLUE, transform=axes[0].transAxes, fontsize=8, va="top", ha="right")
    fig.tight_layout(rect=(0, 0.03, 1, 0.86))
    title(fig, "The main coefficient compares high-coverage fields mainly with medical technology and pharma",
          "Implicit weights of the main regression within the below-mean and above-mean coverage groups (each side sums to 1)")
    fig.text(0.01, 0.0, "Callaway, Goodman-Bacon and Sant'Anna (2025), eq. 3.1; industry map; 35 WIPO fields.",
             fontsize=7.5, color=MUTED)
    save(fig, FIG, "fig113_twfe_weights")


def main():
    fig_raw()
    fig_weights()


if __name__ == "__main__":
    main()
