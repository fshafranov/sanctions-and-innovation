"""Fields ordered by their pre-war trade with the West: the denominator of the main ban coverage (14 Dec 2026; user
request). Matplotlib, figure_style.py.

Denominator of Total supplier export-ban coverage (rule V2, process_sanctioner_coverage.py):
    D_f = sum_hs w(hs,f) M_West(hs),   M_West = Russia's imports from the whole coalition, mean 2019-21 (BACI),
    sample manuf (HS chapters 28-97), one value per map (industry, product-name, ALP).
Not written by the pipeline; recovered exactly from its outputs. "own" and "supplier" coverage of Total share the
numerator N_f (Total's own banned imports), so
    D_f = N_f / cov_supplier = cov_own * B_f / cov_supplier,   B_f = Total's own trade base (field_sanctioner_trade_base.csv).
Check: D_f summed over fields equals the coalition's manufacturing imports routed through each map (printed).

fig165_west_trade_base  one row per field, ordered by the mean of D_f over the three maps; one dot per map
                        (industry blue, product-name orange, ALP aqua); log scale, US$ billion a year
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
SL = ROOT / "data" / "processed" / "sanction_lists"
MAPS = {"industry": ("Industry map", BLUE), "text": ("Product-name map", ORANGE), "alp": ("ALP map", AQUA)}

c = pd.read_csv(SL / "field_sanctioner_coverage_2023q1.csv").query(
    "sample == 'manuf' and flow == 'export' and sanctioner == 'Total' and weighting in ['own', 'supplier']")
c = c.pivot_table(index=["map", "field", "field_en"], columns="weighting", values="coverage").reset_index()
b = pd.read_csv(SL / "field_sanctioner_trade_base.csv").query("sample == 'manuf' and flow == 'export' and sanctioner == 'Total'")
d = c.merge(b[["map", "field", "base"]], on=["map", "field"], validate="1:1")
assert len(d) == 105 and (d.supplier > 0).all()
d["west"] = d["own"] * d["base"] / d["supplier"] / 1e6  # thousand US$ -> US$ billion a year
assert (d.west >= d.base / 1e6 - 1e-9).all()  # the whole coalition traded at least as much as the parsed members
print(d.groupby("map")[["west"]].sum().round(1).rename(columns={"west": "US$ bn, all fields"}))

order = d.groupby(["field", "field_en"]).west.mean().sort_values().reset_index()
pos = {f: i for i, f in enumerate(order.field)}
fig, ax = plt.subplots(figsize=(8.6, 9.5))
for i in range(len(order)):
    ax.axhline(i, color=GRID, lw=0.6, zorder=0)
for k, (m, (lab, col)) in enumerate(MAPS.items()):
    x = d[d["map"] == m]
    ax.scatter(x.west, x.field.map(pos) + (k - 1) * 0.18, s=22, color=col, edgecolor=SURFACE, linewidth=0.8, zorder=3, label=lab)
ax.set_yticks(range(len(order)))
ax.set_yticklabels([f"{f}. {n}" for f, n in zip(order.field, order.field_en)], fontsize=8)
ax.set_xscale("log")
ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20])
ax.set_xticklabels(["0.05", "0.1", "0.2", "0.5", "1", "2", "5", "10", "20"])
ax.set_xlabel("Russia's imports from the coalition attributed to the field, US$ billion a year (2019-21 mean, log scale)")
ax.set_ylim(-0.7, len(order) - 0.3)
ax.legend(loc="lower right", fontsize=8)
ax.grid(False)
fig.tight_layout()
title(fig, "Fields by pre-war trade with the West (denominator of ban coverage)",
      "Manufacturing products (HS 28-97) weighted by each map; fields ordered by the mean over the three maps")
save(fig, HERE / "figures", "fig165_west_trade_base")
