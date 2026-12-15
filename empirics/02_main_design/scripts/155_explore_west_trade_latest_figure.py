"""Pre-war vs latest trade with the West by field: the denominator of ban coverage (fig165) next to the same basket in
the last year of trade data (14 Dec 2026; user request). Matplotlib, figure_style.py.

Basket of field f in year t (same rules as the denominator of Total supplier coverage, process_sanctioner_coverage.py,
rule V2, sample manuf = HS chapters 28-97):
    D_f(t) = sum_hs w(hs,f) M_West(hs,t),   M_West = Russia's imports from all coalition members (EU27, US, GB, CA, JP,
             KR, TW, SG, AU, NZ, CH, NO, IS, LI; China and other countries excluded), BACI HS07 V202601, thousand
             current US$. Russia stops reporting in 2022: from then on BACI rests on the partners' export reports.
    pre-war = mean of 2019-21 (equals fig165, checked); latest = 2024, the last year in the release. Nominal US$.
Output: empirics/02_main_design/tables/west_trade_base_years.csv  map, field, field_en, year, west (US$ bn)
fig166_west_trade_latest  one facet per map; per field the pre-war basket (grey) and 2024 (map colour), joined by a
                          line; fields ordered by the pre-war mean over the three maps; log scale
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
PROC = ROOT / "data" / "processed"
MAPS = {"industry": ("Industry map", BLUE), "text": ("Product-name map", ORANGE), "alp": ("ALP map", AQUA)}
YEARS = range(2019, 2025)

tr = pd.read_parquet(PROC / "ru_trade" / "ru_trade_partner_hs6.parquet")
tr = tr[(tr.flow == "ru_imports") & tr.year.isin(YEARS) & ~tr.partner.isin(["CN", "XX"])]
tr = tr[tr.hs6.str[:2].astype(int).between(28, 97)]
M = tr.groupby(["hs6", "year"]).v.sum().unstack(fill_value=0)
M["pre"] = M[[2019, 2020, 2021]].mean(axis=1)

names = pd.read_csv(PROC / "sanction_lists" / "field_sanctioner_coverage_2023q1.csv")[["field", "field_en"]].drop_duplicates()
out = []
for m in MAPS:
    w = pd.read_csv(PROC / "hs_field_maps" / f"hs07_field_{m}.csv", dtype={"hs07": str})[["hs07", "field", "w"]]
    W = w.pivot_table(index="hs07", columns="field", values="w", aggfunc="sum").reindex(M.index, fill_value=0).fillna(0)
    D = (W.T @ M) / 1e6  # field x year, US$ bn
    out.append(D.stack().rename("west").reset_index().rename(columns={"level_1": "year"}).assign(map=m))
d = pd.concat(out).merge(names, on="field")
d["year"] = d["year"].astype(str)
d[["map", "field", "field_en", "year", "west"]].to_csv(HERE / "tables" / "west_trade_base_years.csv", index=False)

# check against the coverage denominator recovered in fig165 (own * base / supplier)
c = pd.read_csv(PROC / "sanction_lists" / "field_sanctioner_coverage_2023q1.csv").query(
    "sample == 'manuf' and flow == 'export' and sanctioner == 'Total' and weighting in ['own', 'supplier']")
c = c.pivot_table(index=["map", "field"], columns="weighting", values="coverage").reset_index()
b = pd.read_csv(PROC / "sanction_lists" / "field_sanctioner_trade_base.csv").query("sample == 'manuf' and flow == 'export' and sanctioner == 'Total'")
c = c.merge(b[["map", "field", "base"]], on=["map", "field"])
c["den"] = c["own"] * c["base"] / c["supplier"] / 1e6
chk = d[d.year == "pre"].merge(c, on=["map", "field"])
print("max |pre-war basket - coverage denominator| (US$ bn):", round(float((chk.west - chk.den).abs().max()), 6))
assert (chk.west - chk.den).abs().max() < 1e-3

p = d.pivot_table(index=["map", "field", "field_en"], columns="year", values="west").reset_index()
print("total US$ bn a year by map:")
print(p.groupby("map")[["pre"] + [str(y) for y in YEARS]].sum().round(1).to_string())
p["ratio"] = p["2024"] / p["pre"]
print("2024 / pre-war, by map: median", p.groupby("map").ratio.median().round(2).to_dict())

order = p.groupby(["field", "field_en"]).pre.mean().sort_values().reset_index()
pos = {f: i for i, f in enumerate(order.field)}
fig, axes = facets(3, height=10.5, width=14)
for ax, (m, (lab, col)) in zip(axes, MAPS.items()):
    x = p[p["map"] == m]
    y = x.field.map(pos)
    for i in range(len(order)):
        ax.axhline(i, color=GRID, lw=0.5, zorder=0)
    ax.hlines(y, x["2024"], x["pre"], color=col, lw=1.2, alpha=0.6, zorder=1)
    ax.scatter(x["pre"], y, s=20, color=MUTED, edgecolor=SURFACE, linewidth=0.7, zorder=3, label="2019-21 mean (pre-war)")
    ax.scatter(x["2024"], y, s=24, color=col, edgecolor=SURFACE, linewidth=0.7, zorder=4, label="2024")
    ax.set_xscale("log")
    ax.set_xticks([0.01, 0.1, 1, 10])
    ax.set_xticklabels(["0.01", "0.1", "1", "10"])
    tot_pre, tot_24 = x["pre"].sum(), x["2024"].sum()
    ax.set_title(f"{lab}: {tot_pre:.0f} -> {tot_24:.0f} bn", fontsize=9, loc="left")
    ax.grid(False)
    ax.legend(loc="lower right", fontsize=7.5)
axes[0].set_yticks(range(len(order)))
axes[0].set_yticklabels([f"{f}. {n}" for f, n in zip(order.field, order.field_en)], fontsize=8)
axes[0].set_ylim(-0.7, len(order) - 0.3)
axes[1].set_xlabel("Russia's imports from the coalition attributed to the field, US$ billion a year (nominal, log scale)")
fig.tight_layout()
title(fig, "Trade with the West by field: pre-war basket (coverage denominator) and 2024",
      "Manufacturing products (HS 28-97); BACI, partner reports after 2021; fields ordered by the pre-war mean over the three maps")
save(fig, HERE / "figures", "fig166_west_trade_latest")
