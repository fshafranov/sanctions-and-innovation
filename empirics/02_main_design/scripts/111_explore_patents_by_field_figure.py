"""111_explore_patents_by_field_figure.py: domestic invention patents per WIPO field and filing year, in levels (FD1,
2 Dec 2026; user request: a picture of how many patents each field has). Descriptive, shared matplotlib style.

fig122_patents_by_field: 35 small multiples, ordered by EU ban coverage at end-2023 (industry map, as the main test),
    least covered first; the least-covered quartile (9 fields) in orange, the rest in blue. Outcome: fractional counts
    (official IPC; a patent with k fields adds 1/k to each), 2010-2025. Each panel has its own y-scale starting at zero,
    because fields differ in size by two orders of magnitude; the panel title gives the field's coverage and its
    2019-21 mean. 2025 filings are incomplete (grants by filing year).
Input : data/processed/final_panels/wipo_field_panel.csv
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "empirics" / "common"))
from figure_style import BLUE, GRID, INK2, MUTED, ORANGE, plt, save, title  # noqa: E402

FIG = Path(__file__).resolve().parents[1] / "figures"
w = pd.read_csv(ROOT / "data" / "processed" / "final_panels" / "wipo_field_panel.csv")
w = w[w.year.between(2010, 2025)]
cov = w.drop_duplicates("field").set_index("field")[["field_name", "coverage"]].sort_values("coverage")
assert len(cov) == 35 and w.groupby("field").year.nunique().eq(16).all()
q1 = set(cov.index[:9])
pre = w[w.year.between(2019, 2021)].groupby("field").n_frac.mean()

fig, axes = plt.subplots(7, 5, figsize=(12, 13.5), sharex=True)
for ax, (f, r) in zip(axes.flat, cov.iterrows()):
    s = w[w.field == f].sort_values("year")
    col = ORANGE if f in q1 else BLUE
    ax.plot(s.year, s.n_frac, color=col, lw=1.8)
    ax.axvline(2021.5, color=MUTED, lw=0.8, ls=":")
    ax.set_ylim(0, s.n_frac.max() * 1.12)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    name = r.field_name if len(r.field_name) <= 30 else r.field_name[:28] + "..."
    ax.set_title(name, fontsize=8, pad=11)
    ax.text(0, 1.01, f"coverage {r.coverage:.2f} | 2019-21: {pre[f]:,.0f}/yr", transform=ax.transAxes, fontsize=6.6,
            color=INK2, va="bottom")
    ax.tick_params(labelsize=7)
    ax.set_xticks([2010, 2015, 2020, 2025])
fig.tight_layout(h_pad=1.6)
fig.subplots_adjust(top=0.92)
title(fig, "Domestic invention patents by technology field, 2010-2025",
      "Fractional counts per filing year; fields ordered by EU ban coverage at end-2023 (orange: least-covered quarter); "
      "own y-scale per panel; 2025 incomplete.")
save(fig, FIG, "fig122_patents_by_field")
