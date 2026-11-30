"""95_explore_ip_type_composition.py: how much each type of protection takes from the total, Russia and Ukraine
(IP1, 30 Nov 2026; user request, before deciding which types to compare beyond inventions and utility models).

Input : data/processed/ip_types/ip_type_counts.csv (process_ip_type_counts.py): domestic documents granted or
        registered, by type and year of registration
Output: tables/ip_type_shares.csv  country, year, type, n, total, share (registration year 2015-2025)
        figures/fig106_ip_type_composition.{pdf,png}: share of each type in all domestic documents registered per year,
        stacked, one facet per country; dashed line at 2022
Descriptive; no estimates. Registration year (complete for every type up to 2025), not filing year (truncated by
examination lags that differ by type). Russian registries start in 2015 in usable form (see the processing script).
"""
import sys
from pathlib import Path

import pandas as pd
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "empirics" / "common"))
from figure_style import AQUA, BLUE, INK2, MAGENTA, ORANGE, SURFACE, VIOLET, YELLOW, facets, save, title  # noqa: E402

TAB = Path(__file__).resolve().parents[1] / "tables"
FIG = Path(__file__).resolve().parents[1] / "figures"
TYPES = [("invention", "Inventions", BLUE), ("utility_model", "Utility models", ORANGE),
         ("design", "Industrial designs", AQUA), ("software", "Software", YELLOW),
         ("database", "Databases", MAGENTA), ("chip_layout", "Chip layouts", VIOLET)]
Y0, Y1 = 2015, 2025


def main():
    d = pd.read_csv(ROOT / "data" / "processed" / "ip_types" / "ip_type_counts.csv")
    d = d[(d.basis == "registration") & d.year.between(Y0, Y1)]
    w = (d.pivot_table(index=["country", "year"], columns="type", values="n", aggfunc="sum")
         .reindex(columns=[t for t, _, _ in TYPES]).fillna(0))
    assert len(w) == 2 * (Y1 - Y0 + 1), "a country-year is missing"
    total = w.sum(axis=1)
    sh = w.div(total, axis=0)
    TAB.mkdir(parents=True, exist_ok=True)
    (w.stack().rename("n").reset_index().merge(total.rename("total").reset_index(), on=["country", "year"])
     .assign(share=lambda x: x.n / x.total).to_csv(TAB / "ip_type_shares.csv", index=False))

    fig, axes = facets(2, width=10, height=4.2)
    for ax, c in zip(axes, ["Russia", "Ukraine"]):
        s = sh.loc[c]
        ax.stackplot(s.index, [s[t] for t, _, _ in TYPES], colors=[col for _, _, col in TYPES],
                     edgecolor=SURFACE, linewidth=0.6)
        ax.axvline(2022, color=INK2, lw=1, ls="--")
        ax.set_title(f"{c}  ·  {int(total.loc[c].loc[Y0]):,} in {Y0}, {int(total.loc[c].loc[Y1]):,} in {Y1}",
                     fontsize=9.5)
        ax.set_xlim(Y0, Y1)
        ax.set_ylim(0, 1)
        ax.set_xticks(range(Y0, Y1 + 1, 2))
        ax.grid(False)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    axes[0].set_ylabel("Share of domestic documents registered")
    fig.legend(handles=[Patch(color=col, label=lab) for _, lab, col in TYPES], loc="lower center", ncol=6,
               bbox_to_anchor=(0.5, -0.04), handlelength=1.2, columnspacing=1.4)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    title(fig, "What domestic IP protection consists of, Russia and Ukraine",
          "Share of each type in all documents granted or registered to domestic holders, by year of registration")
    save(fig, FIG, "fig106_ip_type_composition")
    print((sh.round(3) * 100).to_string())


if __name__ == "__main__":
    main()
