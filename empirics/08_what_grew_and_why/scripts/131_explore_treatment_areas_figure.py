"""Figures for the treatment and diagnosis method patents by medical area (HT2, 9 Dec 2026), from the tables of
130_explore_treatment_areas.py (no classification here). Matplotlib, figure_style.py. Filing years 2012-2024.

fig149_treatment_areas  treatment and diagnosis method patents per year, one facet per medical area (ordered by the
                        2018-21 -> 2023-24 rise in treatment methods), shared axes
fig150_war_terms        treatment and diagnosis method patents per year whose title mentions war-related terms
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

HERE = Path(__file__).resolve().parents[1]
TAB = HERE / "tables"
GROUPS = {"treatment": ("Treatment methods", BLUE), "diagnosis": ("Diagnosis methods", AQUA)}
WAR = {"gunshot or blast injury": ("Gunshot or blast injury", ORANGE), "other wound": ("Other wound", MAGENTA),
       "rehabilitation": ("Rehabilitation", BLUE), "post-traumatic stress": ("Post-traumatic stress", VIOLET),
       "amputation or stump": ("Amputation or stump", AQUA), "burn": ("Burn", YELLOW)}


def fig_areas():
    a = pd.read_csv(TAB / "treat_area_year.csv").groupby(["group", "area", "app_year"], as_index=False).patents.sum()
    tr = a[a.group == "treatment"]
    rise = (tr[tr.app_year.between(2023, 2024)].groupby("area").patents.sum() / 2
            - tr[tr.app_year.between(2018, 2021)].groupby("area").patents.sum() / 4)
    order = [x for x in rise.sort_values(ascending=False).index if x != "unclassified"] + ["unclassified"]
    fig, axes = facets(len(order), ncols=5, height=2.4, width=16)
    for ax, ar in zip(axes, order):
        for g, (lab, col) in GROUPS.items():
            s = a[(a.group == g) & (a.area == ar)].sort_values("app_year")
            ax.plot(s.app_year, s.patents, color=col, label=lab)
        ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
        ax.set_title(ar[0].upper() + ar[1:], fontsize=9)
        ax.set_xticks(range(2012, 2025, 4))
    axes[0].legend(fontsize=7.5, loc="upper left")
    for i in range(0, len(order), 5):
        axes[i].set_ylabel("Patents per year")
    fig.tight_layout()
    title(fig, "Treatment and diagnosis method patents by medical area",
          "Granted domestic inventions in the health fields; area from title keywords; ordered by the rise in "
          "treatment methods, 2018-21 to 2023-24")
    save(fig, HERE / "figures", "fig149_treatment_areas")


def fig_war():
    w = pd.read_csv(TAB / "treat_war_terms_year.csv")
    fig, axes = facets(1, height=3.6, width=7.5)
    ax = axes[0]
    ends = []
    for k, (lab, col) in WAR.items():
        s = w[w.term == k].sort_values("app_year")
        ax.plot(s.app_year, s.patents, color=col)
        ends.append((s.patents.iloc[-1], lab, col))
    prev = -1e9
    for y, lab, col in sorted(ends):
        y = max(y, prev + 3.2)
        ax.text(2024.3, y, lab, color=col, fontsize=7.5, va="center")
        prev = y
    ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
    ax.set_xlim(2012, 2028.5)
    ax.set_xticks(range(2012, 2025, 3))
    ax.set_ylabel("Patents per filing year")
    fig.tight_layout()
    title(fig, "War-related terms in treatment and diagnosis method titles",
          "Granted domestic inventions in the health fields; a title can mention several terms")
    save(fig, HERE / "figures", "fig150_war_terms")


def main():
    fig_areas()
    fig_war()


if __name__ == "__main__":
    main()
