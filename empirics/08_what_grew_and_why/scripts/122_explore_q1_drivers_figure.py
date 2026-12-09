"""Figures for the Q1 drivers (QD1, 9 Dec 2026), from the tables of 120_explore_q1_drivers.py and
121_robust_q1_drivers.R (no estimation here). Matplotlib, figure_style.py; all three maps.

fig134_q1_groups          patents per year by holder group, index 2015-21 mean = 100, in the least-covered quartile of
                          fields (Q1, top row) and the other fields (bottom row), one column per map
fig135_q1_decomposition   share of the main coefficient carried by each group's post-war patenting: (A) the group's Q1
                          patenting held at its 2015-21 level, (B) its patenting in all fields held; dots per map
fig136_q1_top_holders     the 12 largest Q1 holders 2022-25 (industry map), patents per year in Q1 fields
"""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
TAB = HERE / "tables"
sys.path.insert(0, str(ROOT / "data" / "scripts" / "processing"))
from holder_names import core  # noqa: E402

MAPS = {"industry": "Industry map (main)", "text": "Product-name map", "alp": "ALP map"}
MAPCOL = {"industry": BLUE, "text": ORANGE, "alp": AQUA}
SHOW = {"universities: medical": ("Universities, medical", BLUE), "universities: other": ("Universities, other", AQUA),
        "research institutes: medical": ("Institutes, medical", ORANGE),
        "research institutes: other": ("Institutes, other", YELLOW), "firms": ("Firms", VIOLET),
        "individuals": ("Individuals", MAGENTA)}


def fig_groups():
    g = pd.read_csv(TAB / "q1_group_year.csv")
    g["group"] = g.group.where(~g.group.str.startswith("firms"), "firms")
    g = g.groupby(["map", "area", "group", "year"], as_index=False).patents.sum()
    g["idx"] = 100 * g.patents / g.groupby(["map", "area", "group"]).patents.transform(
        lambda s: s[g.loc[s.index, "year"].between(2015, 2021)].mean())
    fig, axes = facets(6, ncols=3, height=3.2)
    for i, (area, al) in enumerate([("Q1", "least-covered quartile (Q1)"), ("rest", "other fields")]):
        for j, mp in enumerate(MAPS):
            ax = axes[3 * i + j]
            ends = []
            for grp, (lab, col) in SHOW.items():
                s = g[(g["map"] == mp) & (g.area == area) & (g.group == grp)].sort_values("year")
                ax.plot(s.year, s.idx, color=col, lw=2)
                ends.append((s.idx.iloc[-2], lab, col))   # label at 2024 (2025 incomplete)
            prev = -1e9
            for y, lab, col in sorted(ends):
                y = max(y, prev + 7)
                prev = y
                if j == 2:
                    ax.text(2025.3, y, lab, color=col, fontsize=7.5, va="center")
            ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
            ax.axhline(100, color=MUTED, lw=0.6)
            ax.set_title(f"{MAPS[mp]}: {al}", fontsize=9)
    fig.tight_layout()
    title(fig, "Who patents in the least-covered fields",
          "Domestic inventions per filing year by first holder's group, 2015-21 mean = 100; 2025 incomplete (grant lag)")
    save(fig, HERE / "figures", "fig134_q1_groups")


def fig_decomposition():
    d = pd.read_csv(TAB / "q1_drivers_decomposition.csv")
    d = d[d.counterfactual != "none (main estimate)"]
    order = (d[(d["map"] == "industry") & d.counterfactual.str.startswith("A") & (d.group != "all groups")]
             .sort_values("share_of_beta").group.tolist())
    fig, axes = facets(2, height=3.6, width=11)
    for ax, (cf, lab) in zip(axes, [("A: frozen in Q1", "(A) group's Q1 patenting held at 2015-21 level"),
                                    ("B: frozen in all fields", "(B) group's patenting held at 2015-21 level everywhere")]):
        rows = (["all groups"] if cf.startswith("A") else []) + order
        for k, mp in enumerate(MAPS):
            s = d[(d.counterfactual == cf) & (d["map"] == mp)].set_index("group").reindex(rows)
            ax.scatter(100 * s.share_of_beta, [i + (k - 1) * 0.2 for i in range(len(rows))], color=MAPCOL[mp], s=30,
                       edgecolor=SURFACE, zorder=3, label=MAPS[mp])
        ax.set_yticks(range(len(rows)), [r.replace("research institutes", "institutes") for r in rows])
        ax.axvline(0, color=MUTED, lw=0.8)
        ax.set_xlabel("share of the main coefficient (%)")
        ax.set_title(lab, fontsize=9)
    axes[0].legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    title(fig, "How much of the main coefficient each group's post-war patenting carries",
          "Main PPML estimate minus the estimate with the group's post-2021 patents replaced by its 2015-21 field mean, as % of the main estimate")
    save(fig, HERE / "figures", "fig135_q1_decomposition")


LEGAL_WORDS = re.compile(r"^((федеральн|государственн|бюджетн|автономн|казенн|военн|научн|образовательн|учрежден|высшего|"
                         r"профессиональн|образования|предприяти|унитарн|организаци)\w*\s+)+")


def short(name):
    """display label: name core (HN1) without leading legal-form words, cut at 48 characters"""
    nm = LEGAL_WORDS.sub("", core(name))
    return nm if len(nm) <= 48 else nm[:46] + "..."


def fig_top():
    t = pd.read_csv(TAB / "q1_top_holders.csv")
    t = t[t["map"] == "industry"].head(12)
    yrs = [c for c in t.columns if c.isdigit()]
    fig, axes = facets(12, ncols=4, height=2.3)
    for ax, (_, r) in zip(axes, t.iterrows()):
        ax.plot([int(y) for y in yrs], r[yrs].values, color=BLUE if "medical" in r.group else ORANGE if "universit" in r.group else VIOLET)
        ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
        ax.set_title(short(r.holder), fontsize=7.5)
        ax.text(0.02, 0.88, r.group, transform=ax.transAxes, fontsize=7, color=INK2)
    fig.tight_layout()
    title(fig, "The 12 largest holders in the least-covered fields (industry map)",
          "Domestic inventions per filing year in Q1 fields (fractional); blue = medical, orange = other universities, violet = other")
    save(fig, HERE / "figures", "fig136_q1_top_holders")


fig_groups()
fig_decomposition()
fig_top()
