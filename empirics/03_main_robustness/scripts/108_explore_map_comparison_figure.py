"""108_explore_map_comparison_figure.py: EU ban coverage of each WIPO field on the three product-to-field maps
(MAP3, 1 Dec 2026); descriptive, shared matplotlib style.

fig120_map_comparison: one row per field, sorted by industry-map coverage; dots for the industry (main), product-name
    and Lybbert-Zolas ALP maps (EU bans at end-2023, manufacturing imports, as in 104_robust_three_maps.R). Shaded rows
    are the industry map's least-covered quartile. Spearman correlations (all fields, heavily banned fields = industry
    quartiles 2-4) are printed to the log and to tables/map_correlations.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "empirics" / "common"))
from figure_style import AQUA, BLUE, GRID, INK2, ORANGE, SHADE, plt, save  # noqa: E402

TAB = Path(__file__).resolve().parents[1] / "tables"
FIG = Path(__file__).resolve().parents[1] / "figures"
COV = ROOT / "data" / "processed" / "ban_coverage"
MAPS = [("industry", "Industry map (main)", BLUE), ("text", "Product-name map", ORANGE), ("alp", "ALP map (Lybbert-Zolas)", AQUA)]

c = pd.concat([pd.read_csv(COV / "field_ban_coverage.csv"), pd.read_csv(COV / "field_ban_coverage_alp.csv")])
c = c[(c["sample"] == "manuf") & (c["event"] == "eu2022") & (c["year"] == 2023)]
w = c.pivot(index="field", columns="map", values="coverage")
assert w.shape == (35, 3) and not w.isna().any().any()
names = c.drop_duplicates("field").set_index("field")["field_en"]
w = w.sort_values("industry")
w["q1"] = w["industry"].rank(method="first") <= 9

rows = []
for lab, sub in [("all 35 fields", w), ("heavily banned (industry Q2-Q4, 26 fields)", w[~w.q1])]:
    r = sub[["industry", "text", "alp"]].corr("spearman")
    rows.append({"fields": lab, "industry_text": r.loc["industry", "text"], "industry_alp": r.loc["industry", "alp"],
                 "text_alp": r.loc["text", "alp"]})
corr = pd.DataFrame(rows)
corr.to_csv(TAB / "map_correlations.csv", index=False)
print(corr.round(2).to_string(index=False))

fig, ax = plt.subplots(figsize=(7.2, 8.2))
y = np.arange(len(w))
ax.axhspan(-0.5, w.q1.sum() - 0.5, color=SHADE, zorder=0)
for i, (_, r) in enumerate(w.iterrows()):
    lo, hi = r[["industry", "text", "alp"]].min(), r[["industry", "text", "alp"]].max()
    ax.plot([lo, hi], [i, i], color=GRID, lw=2.2, zorder=1, solid_capstyle="round")
for (mp, lab, col), mk in zip(MAPS, ["o", "s", "D"]):
    ax.scatter(w[mp], y, s=26, marker=mk, color=col, edgecolor="white", linewidth=0.6, zorder=3, label=lab)
ax.set_yticks(y, [names[f] for f in w.index], fontsize=7.5)
ax.set_xlim(0, 1)
ax.set_ylim(-0.7, len(w) - 0.3)
ax.grid(axis="x", color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.set_xlabel("Share of 2019-21 Western imports banned by end-2023", color=INK2)
ax.text(0.99, 4, "least-covered quartile\n(industry map)", ha="right", va="center", fontsize=7.5, color=INK2)
ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.06), ncol=3, fontsize=7.5, handletextpad=0.3)
fig.tight_layout()
fig.text(0.01, 1.0, "The three maps agree on the least-covered fields and disagree among the heavily banned",
         ha="left", va="bottom", fontweight="bold", fontsize=10.5)
save(fig, FIG, "fig120_map_comparison")
