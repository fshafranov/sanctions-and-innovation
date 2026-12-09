"""Figures for the health patent types (HT1, 9 Dec 2026), from the tables of 128_explore_health_patent_types.py (no
classification here). Matplotlib, figure_style.py. Filing years 2012-2024 (2025 truncated by the grant lag).

fig147_health_types         domestic health patents per year by type, levels, three facets: methods, products,
                            production processes
fig148_health_types_holders the same types per year by holder type (universities, research institutes, firms,
                            individuals), one facet per holder type
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parents[1]
TAB = HERE / "tables"
LAST = 2024
GROUPS = {
    "Methods": {"treatment method: procedure": ("Treatment: procedure", BLUE),
                "treatment method: drug": ("Treatment: with a drug", ORANGE),
                "diagnosis method": ("Diagnosis or prognosis", AQUA),
                "other method": ("Other method", MUTED)},
    "Products": {"medical device": ("Medical device", BLUE), "drug or compound": ("Drug or compound", ORANGE),
                 "biological material": ("Biological material", AQUA), "food or feed": ("Food or feed", YELLOW)},
    "Production processes": {"production: drug, bio, chemical": ("Drug, bio, chemical", ORANGE),
                             "production: food": ("Food", YELLOW)},
}
MAIN = {"treatment method: procedure": ("Treatment: procedure", BLUE),
        "treatment method: drug": ("Treatment: with a drug", ORANGE),
        "diagnosis method": ("Diagnosis or prognosis", AQUA), "medical device": ("Medical device", VIOLET),
        "drug or compound": ("Drug or compound", MAGENTA)}
HOLDERS = {"university": "Universities", "research": "Research institutes", "firm": "Firms", "individual": "Individuals"}


def labels(ax, ends, gap):
    prev = -1e9
    for y, lab, col in sorted(ends):
        y = max(y, prev + gap)
        ax.text(LAST + 0.3, y, lab, color=col, fontsize=7.5, va="center")
        prev = y


def fig_types(y):
    t = y.groupby(["app_year", "type"], as_index=False).patents.sum()
    t = t[t.app_year <= LAST]
    fig, axes = facets(3, height=3.6, width=14)
    for ax, (grp, types) in zip(axes, GROUPS.items()):
        ends = []
        for ty, (lab, col) in types.items():
            s = t[t.type == ty].sort_values("app_year")
            ax.plot(s.app_year, s.patents, color=col)
            ends.append((s.patents.iloc[-1], lab, col))
        labels(ax, ends, 30)
        ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
        ax.set_title(grp, fontsize=9)
        ax.set_xlim(2012, LAST + 4.5)
        ax.set_xticks(range(2012, LAST + 1, 3))
    axes[0].set_ylabel("Patents per filing year")
    fig.tight_layout()
    title(fig, "What kind of health patents Russian applicants file",
          "Granted domestic inventions in WIPO fields 13-16 and 18, by type from the title; filings to 2024")
    save(fig, HERE / "figures", "fig147_health_types")


def fig_holders(y):
    t = y[y.holder_type.isin(HOLDERS) & (y.app_year <= LAST)]
    t = t.groupby(["holder_type", "app_year", "type"], as_index=False).patents.sum()
    fig, axes = facets(4, ncols=4, height=3.4, width=16)
    for ax, (h, hl) in zip(axes, HOLDERS.items()):
        ends = []
        for ty, (lab, col) in MAIN.items():
            s = t[(t.holder_type == h) & (t.type == ty)].sort_values("app_year")
            ax.plot(s.app_year, s.patents, color=col)
            ends.append((s.patents.iloc[-1], lab, col))
        labels(ax, ends, 14)
        ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
        ax.set_title(hl, fontsize=9)
        ax.set_xlim(2012, LAST + 5.5)
        ax.set_xticks(range(2012, LAST + 1, 4))
    axes[0].set_ylabel("Patents per filing year")
    fig.tight_layout()
    title(fig, "Health patent types by holder",
          "Five main types; granted domestic inventions in WIPO fields 13-16 and 18; filings to 2024")
    save(fig, HERE / "figures", "fig148_health_types_holders")


def main():
    y = pd.read_csv(TAB / "health_type_year.csv")
    fig_types(y)
    fig_holders(y)


if __name__ == "__main__":
    main()
