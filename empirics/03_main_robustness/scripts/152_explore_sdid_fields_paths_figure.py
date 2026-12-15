"""Per-field synthetic DiD figures (14 Dec 2026), from the tables of 150_robust_sdid_fields.R (donor pool: the same
field abroad, main). Matplotlib, figure_style.py. Filing years 2015-2024; outcome = patents relative to the unit's
own 2015-21 mean.

fig163_sdid_fields_dose   per-field effect (Russia minus synthetic, 2022-24) against Total supplier ban coverage in
                          2023Q1, one facet per map, OLS line
fig164_sdid_fields_paths  Russia and its synthetic counterpart by year, one facet per field
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
TAB = HERE / "tables"
MAPS = {"industry": ("Industry map", BLUE), "text": ("Product-name map", ORANGE), "alp": ("ALP map", AQUA)}

tau = pd.read_csv(TAB / "sdid_fields.csv").query("pool == 'same field'")
dose = pd.read_csv(TAB / "sdid_fields_dose.csv").query("pool == 'same field' and weights == 'none'").set_index("map")
cov = pd.read_csv(ROOT / "data" / "processed" / "sanction_lists" / "field_sanctioner_coverage_2023q1.csv").query(
    "sample == 'manuf' and flow == 'export' and weighting == 'supplier' and sanctioner == 'Total'")[["map", "field", "coverage"]]


def fig_dose():
    fig, axes = facets(3, height=3.6)
    for ax, (m, (lab, col)) in zip(axes, MAPS.items()):
        d = tau.merge(cov[cov["map"] == m], on="field")
        ax.axhline(0, color=MUTED, lw=0.8)
        ax.scatter(d.coverage, d.tau_sdid, s=22, color=col, edgecolor=SURFACE, linewidth=0.8, zorder=3)
        b1, b0 = np.polyfit(d.coverage, d.tau_sdid, 1)
        xs = np.linspace(d.coverage.min(), d.coverage.max(), 50)
        ax.plot(xs, b0 + b1 * xs, color=col, lw=1.6)
        for _, r in d[d.field.isin([13, 15, 16, 7, 8, 32])].iterrows():
            ax.annotate(r.field_en.split(",")[0], (r.coverage, r.tau_sdid), xytext=(4, 3), textcoords="offset points",
                        fontsize=7, color=INK2)
        r = dose.loc[m]
        ax.set_title(f"{lab}: {r.b:+.3f} per SD ({r.se:.3f})", fontsize=9, loc="left")
        ax.set_xlabel("Total supplier ban coverage, 2023Q1")
    axes[0].set_ylabel("Russia minus synthetic, 2022-24")
    fig.tight_layout()
    title(fig, "Per-field synthetic DiD effect against ban coverage",
          "Donors: the same field at 12 other national offices; effect relative to the field's own 2015-21 mean")
    save(fig, HERE / "figures", "fig163_sdid_fields_dose")


def fig_paths():
    p = pd.read_csv(TAB / "sdid_fields_paths.csv").query("pool == 'same field'")
    names = tau.set_index("field").field_en
    fig, axes = facets(35, ncols=7, height=1.9, width=17)
    for ax, (f, d) in zip(axes, p.groupby("field")):
        ax.axvline(2021.5, color=MUTED, lw=0.7, ls="--")
        ax.plot(d.year, d.synthetic, color=MUTED, lw=1.4, label="Synthetic (other countries)")
        ax.plot(d.year, d.treated, color=BLUE, lw=1.6, label="Russia")
        ax.set_title(f"{f}. {names[f][:30]}", fontsize=7.5, loc="left")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    title(fig, "Russia and its synthetic counterpart, by field",
          "Patents relative to the unit's own 2015-21 mean; synthetic = weighted same field at other national offices, shifted by the pre-war gap")
    save(fig, HERE / "figures", "fig164_sdid_fields_paths")


fig_dose()
fig_paths()
