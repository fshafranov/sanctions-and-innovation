"""Coverage by sanctioner (US, EU, UK, Other = Japan/Korea/Taiwan, Total) and direction (export bans, import bans, both): national series over
time and agreement of the 12 field measures (descriptive; no estimation).

Input : data/processed/sanction_lists/national_sanctioner_coverage.csv, field_sanctioner_coverage.csv
        (process_sanctioner_coverage.py), ban_hs07.csv (process_sanction_lists_hs07.py),
        data/clean/concordances/concord_hsvintage_hs07.csv (product universe)
Output: empirics/02_main_design/figures/fig127_sanctioner_coverage_national.{pdf,png}
          quarter-end coverage of Russia's 2019-21 manufactured trade, own-trade, supplier and list weighting
        empirics/02_main_design/figures/fig128_sanctioner_coverage_field_corr.{pdf,png}
          correlation across the 35 fields of the 15 end-2023 measures (supplier weighting), industry and ALP maps
        empirics/02_main_design/figures/fig129_sanctioned_product_counts.{pdf,png}
          number of manufactured HS 2007 products with any ban, by group and direction (no trade weights);
          counts also in data/processed/sanction_lists/national_sanctioned_product_counts.csv
        empirics/02_main_design/tables/tab_sanctioner_coverage_fields.tex
          field coverage at end-2023, 15 measures, ALP map, manufacturing sample, supplier weighting
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed" / "sanction_lists"
GROUPS = ["EU", "US", "UK", "Other", "Total"]
COL = {"EU": BLUE, "US": ORANGE, "UK": VIOLET, "Other": AQUA, "Total": INK}
FLOWS = {"export": "Export bans", "import": "Import bans", "both": "Both directions"}


def fig_national():
    n = pd.read_csv(D / "national_sanctioner_coverage.csv", parse_dates=["date"])
    n = n[(n["sample"] == "manuf") & n.sanctioner.isin(GROUPS)]
    fig, axes = facets(9, ncols=3, height=2.9)
    for i, (w, wl) in enumerate([("own", "share of own trade"), ("supplier", "share of coalition trade"),
                                 ("list", "list-weighted")]):
        for j, (fl, fll) in enumerate(FLOWS.items()):
            ax = axes[3 * i + j]
            ends = {}
            for g in GROUPS:
                s = n[(n.weighting == w) & (n.flow == fl) & (n.sanctioner == g)].sort_values("date")
                ax.plot(s.date, s.coverage, color=COL[g], lw=1.8 if g != "Total" else 2.4)
                ends[g] = (s.date.iloc[-1], s.coverage.iloc[-1])
            if j == 2:  # direct labels, spread so that they do not overlap
                prev = -1
                for g, (d, y) in sorted(ends.items(), key=lambda kv: kv[1][1]):
                    y = max(y, prev + 0.06)
                    prev = y
                    ax.text(d + pd.Timedelta(days=40), y, g, color=COL[g], fontsize=8, va="center")
            ax.set_title(f"{fll}, {wl}", fontsize=9)
            ax.set_ylim(0, 1)
            ax.axvline(pd.Timestamp("2022-02-24"), color=MUTED, lw=0.6)
    fig.tight_layout()
    title(fig, "Ban coverage of Russia's pre-war manufactured trade",
          "Quarter ends; BACI 2019-21 weights, HS 28-97; rows: own bans / own trade, own bans / coalition trade, any member's list on coalition trade")
    save(fig, HERE / "figures", "fig127_sanctioner_coverage_national")


def fig_counts():
    """number of manufactured HS 2007 products (chapters 28-97) with any ban by a group member, quarter ends;
    a product counts once even if only part of it ("ex" code, or one of several national lines) is banned"""
    ban = pd.read_csv(D / "ban_hs07.csv", dtype={"version": str, "hs07": str})
    ban = ban[ban.hs07.str[:2].astype(int).between(28, 97) & (ban.share > 0)]
    conc = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_hsvintage_hs07.csv", dtype=str)
    universe = conc.hs07[conc.hs07.str[:2].astype(int).between(28, 97)].nunique()
    members = {"EU": ["EU"], "US": ["US"], "UK": ["UK"], "Other": ["JP", "KR", "TW"], "Total": ["EU", "US", "UK", "JP", "KR", "TW"]}
    dates = pd.date_range("2021-12-31", "2026-09-30", freq="QE")

    def banned(country, flow, t):
        g = ban[(ban.country == country) & (ban.flow == flow) & (ban.version <= t.strftime("%Y%m%d"))]
        return set(g.hs07[g.version == g.version.max()]) if not g.empty else set()

    rows = []
    for t in dates:
        for G, cs in members.items():
            s = {fl: set().union(*[banned(c, fl, t) for c in cs]) for fl in ["export", "import"]}
            s["both"] = s["export"] | s["import"]
            rows += [{"date": t, "sanctioner": G, "flow": fl, "n": len(v)} for fl, v in s.items()]
    n = pd.DataFrame(rows)
    n.to_csv(D / "national_sanctioned_product_counts.csv", index=False)

    fig, axes = facets(3, ncols=3, height=3.0)
    for ax, (fl, fll) in zip(axes, FLOWS.items()):
        ends = {}
        for g in GROUPS:
            s = n[(n.flow == fl) & (n.sanctioner == g)].sort_values("date")
            ax.plot(s.date, s.n, color=COL[g], lw=1.8 if g != "Total" else 2.4)
            ends[g] = (s.date.iloc[-1], s.n.iloc[-1])
        if fl == "both":
            prev = -1e9
            for g, (d, y) in sorted(ends.items(), key=lambda kv: kv[1][1]):
                y = max(y, prev + 0.06 * universe)
                prev = y
                ax.text(d + pd.Timedelta(days=40), y, g, color=COL[g], fontsize=8, va="center")
        ax.set_title(fll, fontsize=9)
        ax.set_ylim(0, universe)
        ax.axhline(universe, color=MUTED, lw=0.6, ls=":")
        ax.axvline(pd.Timestamp("2022-02-24"), color=MUTED, lw=0.6)
    fig.tight_layout()
    title(fig, "Number of manufactured products with a ban",
          f"Quarter ends; HS 2007 6-digit products in chapters 28-97 (dotted line: all {universe:,}); "
          "a product counts if any part of it is banned; no trade weights")
    save(fig, HERE / "figures", "fig129_sanctioned_product_counts")
    print(n[n.date.dt.month == 12].pivot_table(index=["flow", "sanctioner"], columns=n.date.dt.year, values="n")
          .to_string())
    print("universe:", universe)


def fig_corr():
    f = pd.read_csv(D / "field_sanctioner_coverage.csv")
    f = f[(f.date == "2023-12-31") & (f["sample"] == "manuf") & (f.weighting == "supplier") & f.sanctioner.isin(GROUPS)]
    labels = [f"{g} {fl if fl == 'both' else fl[:3]}" for fl in FLOWS for g in GROUPS]
    fig, axes = facets(2, ncols=2, height=5.4, width=11.5)
    for ax, m in zip(axes, ["industry", "alp"]):
        x = f[f["map"] == m].pivot_table(index="field", columns=["flow", "sanctioner"], values="coverage")
        x = x[[(fl, g) for fl in FLOWS for g in GROUPS]]
        c = x.corr().values
        ax.imshow(c, cmap="RdBu_r", vmin=-1, vmax=1)
        ax.grid(False)
        for a in range(15):
            for b in range(15):
                ax.text(b, a, f"{c[a, b]:.1f}", ha="center", va="center", fontsize=4.8,
                        color="white" if abs(c[a, b]) > 0.6 else INK)
        ax.set_xticks(range(15), labels, rotation=90, fontsize=7)
        ax.set_yticks(range(15), labels, fontsize=7)
        ax.set_title("industry map" if m == "industry" else "ALP map", fontsize=9)
    fig.tight_layout()
    title(fig, "How the field measures agree", "Correlation across 35 fields, end-2023, manufacturing, supplier weighting")
    save(fig, HERE / "figures", "fig128_sanctioner_coverage_field_corr")


def table():
    f = pd.read_csv(D / "field_sanctioner_coverage.csv")
    f = f[(f.date == "2023-12-31") & (f["sample"] == "manuf") & (f.weighting == "supplier") & (f["map"] == "alp")
          & f.sanctioner.isin(GROUPS)]
    x = f.pivot_table(index=["field", "field_en"], columns=["flow", "sanctioner"], values="coverage")
    x = x[[(fl, g) for fl in FLOWS for g in GROUPS]].reset_index()
    lines = [r"\begin{tabular}{rl" + "r" * 15 + "}", r"\toprule",
             r" & & \multicolumn{5}{c}{Export bans} & \multicolumn{5}{c}{Import bans} & \multicolumn{5}{c}{Both}\\",
             r"\cmidrule(lr){3-7}\cmidrule(lr){8-12}\cmidrule(lr){13-17}",
             r" & Field & " + " & ".join(GROUPS * 3) + r"\\", r"\midrule"]
    for _, r in x.iterrows():
        vals = " & ".join(f"{100 * v:.0f}" for v in r.values[2:])
        name = str(r.values[1])[:38].replace("&", r"\&")
        lines.append(f"{int(r.values[0])} & {name} & {vals}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (HERE / "tables").mkdir(exist_ok=True)
    (HERE / "tables" / "tab_sanctioner_coverage_fields.tex").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    fig_national()
    fig_counts()
    fig_corr()
    table()
