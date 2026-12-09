"""Which technology fields grew in each country? Yearly field shares, Russia against other countries (QC2, 9 Dec 2026;
user request: visualise which fields have been growing in the comparison countries). Descriptive, matplotlib.

Field share s_cft = P_cft / sum_f P_cft (fractional patents of country c in field f, filing year t); index = 100 x
s_cft / mean_{2015-2021} s_cft. Same panels as 123/125: national offices (12 countries; Russia from the Rospatent
register) and PCT applications by applicant country (the 15 largest PCT countries 2015-21, plus Russia).
fig141_field_growth_national   35 facets (one per WIPO field), other countries grey, Russia black; "Q1" in the title
                               marks the least-covered quartile on the industry map (main)
fig142_field_growth_pct        the same for PCT applications
fig143_country_fields_national one heatmap per country: rows = the 35 fields (Q1 fields of the industry map marked),
                               columns = filing years 2015-2024, colour = log2(index / 100) (orange: field's share grew,
                               blue: shrank; capped at a doubling or halving)
fig144_country_fields_pct      the same for PCT applications (15 largest countries and Russia)
fig145_country_groups          one panel per country (national offices; Russia first): share of the country's patents in
                               7 technology groups (own grouping, GROUPS below), percent, by year, direct labels
fig146_country_movers          one panel per country: the 3 fields whose share index rose most and the 3 that fell most
                               (ranked by the mean index 2022-24; ranking only), coloured and labelled; others faint grey
Output tables: empirics/08_what_grew_and_why/tables/field_share_index.csv (source, country, field, year, share, index)
"""
import importlib.util
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common"))
from figure_style import *  # noqa: E402,F403

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
_, _, NAMES = s10.concordance()
YEARS = range(2015, 2025)

ru = pd.read_csv(P / "official_ipc_panels" / "ru_domestic_field_year_official.csv").rename(columns={"n_frac": "n"})
ru = ru.assign(country="RU")[["country", "field", "year", "n"]]
tot = pd.read_csv(P / "country_field_panel" / "country_year_totals.csv")
bad = set(tot[tot.year.isin(YEARS) & tot["break"]].office) | {"RU", "UA", "BY", "IR", "KZ"}
nat = pd.read_csv(P / "country_field_panel" / "country_field_year.csv").rename(columns={"office": "country"})
nat = pd.concat([nat[~nat.country.isin(bad)], ru])
pct = pd.read_csv(P / "country_field_panel" / "pct_field_year.csv")
big = pct[pct.year.between(2015, 2021)].groupby("country").n.sum().nlargest(15).index.tolist()
pct = pct[pct.country.isin(big + ["RU"])]

cov = pd.read_csv(P / "ban_coverage" / "field_ban_coverage.csv")
cov = cov[(cov["sample"] == "manuf") & (cov.event == "eu2022") & (cov.year == 2023) & (cov["map"] == "industry")]
q1 = set(cov[cov.coverage <= cov.coverage.quantile(0.25)].field)

rows = []
for src, d in [("national offices", nat), ("PCT", pct)]:
    d = d[d.year.isin(YEARS)].copy()
    d["share"] = d.n / d.groupby(["country", "year"]).n.transform("sum")
    base = d[d.year <= 2021].groupby(["country", "field"]).share.mean().rename("base")
    d = d.join(base, on=["country", "field"])
    d["index"] = 100 * d.share / d.base
    rows.append(d.assign(source=src)[["source", "country", "field", "year", "share", "index"]])
out = pd.concat(rows)
out.to_csv(HERE / "tables" / "field_share_index.csv", index=False)


def fig(src, name, sub):
    d = out[out.source == src]
    fig, axes = facets(35, ncols=7, height=1.9, width=17)
    for ax, f in zip(axes, range(1, 36)):
        x = d[d.field == f]
        for c, g in x.groupby("country"):
            if c != "RU":
                ax.plot(g.year, g["index"].clip(upper=300), color=MUTED, lw=0.7, alpha=0.6)
        r = x[x.country == "RU"].sort_values("year")
        ax.plot(r.year, r["index"].clip(upper=300), color=INK, lw=2)
        ax.axhline(100, color=GRID, lw=0.8)
        ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
        nm = NAMES.get(f, str(f))
        ax.set_title(f"{f} {nm[:26]}" + ("  [Q1]" if f in q1 else ""), fontsize=7.2,
                     color=ORANGE if f in q1 else INK)
        ax.set_ylim(40, 250)
    fig.tight_layout()
    title(fig, f"Which fields grew: share of each country's patents in the field ({src})", sub)
    save(fig, HERE / "figures", name)


fig("national offices", "fig141_field_growth_national",
    "Index 2015-21 = 100 (capped at 300); black: Russia (Rospatent register), grey: 12 countries' resident filings; orange titles [Q1]: least-covered quartile, industry map")
fig("PCT", "fig142_field_growth_pct",
    "Index 2015-21 = 100 (capped at 300); black: Russia, grey: the 15 largest PCT countries; orange titles [Q1]: least-covered quartile, industry map")


def heatmaps(src, name, sub):
    import numpy as np
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("div", [BLUE, SURFACE, ORANGE])
    d = out[out.source == src]
    order = ["RU"] + sorted(c for c in d.country.unique() if c != "RU")
    ncol = 7
    nrow = -(-len(order) // ncol)
    fig, axes = plt.subplots(nrow, ncol, figsize=(2.6 * ncol, 5.4 * nrow), sharey=True, squeeze=False)
    yrs = list(YEARS)
    for ax, c in zip(axes.flat, order):
        m = d[d.country == c].pivot_table(index="field", columns="year", values="index").reindex(index=range(1, 36), columns=yrs)
        z = np.log2((m / 100).clip(lower=0.5, upper=2.0))
        ax.imshow(z.values, aspect="auto", cmap=cmap, vmin=-1, vmax=1, interpolation="nearest")
        ax.set_xticks([0, 3, 6, 9], [str(yrs[i])[2:] for i in (0, 3, 6, 9)], fontsize=7)
        ax.axvline(6.5, color=INK, lw=0.8)
        ax.set_title("Russia (Rospatent register)" if c == "RU" and src == "national offices" else c, fontsize=9)
        for sp_ in ax.spines.values():
            sp_.set_visible(False)
    labels = [f"{f} {NAMES.get(f, '')[:22]}" + (" [Q1]" if f in q1 else "") for f in range(1, 36)]
    for ax in axes[:, 0]:
        ax.set_yticks(range(35), labels, fontsize=6.3)
        for t, f in zip(ax.get_yticklabels(), range(1, 36)):
            t.set_color(ORANGE if f in q1 else INK2)
    for ax in axes.flat[len(order):]:
        ax.set_visible(False)
    fig.tight_layout()
    title(fig, f"Which fields grew or shrank in each country ({src})", sub)
    save(fig, HERE / "figures", name)


heatmaps("national offices", "fig143_country_fields_national",
         "Share of the country's patents in the field, index 2015-21 = 100, log2 scale capped at x2 / x0.5; orange: grew, blue: shrank; line after 2021; [Q1] = least-covered quartile, industry map")
heatmaps("PCT", "fig144_country_fields_pct",
         "PCT applications by applicant country; share index 2015-21 = 100, log2 scale capped at x2 / x0.5; orange: grew, blue: shrank; line after 2021")


GROUPS = {"Health & life sciences": [11, 13, 14, 15, 16], "Digital & IT": [4, 5, 6, 7],
          "Electrical & electronics": [1, 2, 3, 8, 9], "Instruments & control": [10, 12],
          "Chemistry & materials": [17, 18, 19, 20, 21, 22, 23, 24], "Mechanical & transport": list(range(25, 33)),
          "Other (consumer, civil eng.)": [33, 34, 35]}
GCOL = {"Health & life sciences": ORANGE, "Digital & IT": BLUE, "Electrical & electronics": VIOLET,
        "Instruments & control": YELLOW, "Chemistry & materials": AQUA, "Mechanical & transport": INK2,
        "Other (consumer, civil eng.)": MAGENTA}
f2g = {f: g for g, fs in GROUPS.items() for f in fs}


def label_ends(ax, items, x, gap):
    """direct labels at the right end, spread so they do not overlap"""
    prev = -1e9
    for y, lab, col in sorted(items):
        y = max(y, prev + gap)
        prev = y
        ax.text(x, y, lab, color=col, fontsize=6.5, va="center")


def fig_groups(src, name, sub):
    d = out[out.source == src].copy()
    d["group"] = d.field.map(f2g)
    g = d.groupby(["country", "group", "year"], as_index=False).share.sum()
    order = ["RU"] + sorted(c for c in g.country.unique() if c != "RU")
    fig, axes = facets(len(order), ncols=5, height=2.9, width=19)
    for ax, c in zip(axes, order):
        ends = []
        for grp, col in GCOL.items():
            x = g[(g.country == c) & (g.group == grp)].sort_values("year")
            ax.plot(x.year, 100 * x.share, color=col, lw=2.4 if grp.startswith("Health") else 1.6)
            ends.append((100 * x.share.iloc[-1], grp.split(" ")[0], col))
        label_ends(ax, ends, 2024.4, 2.6)
        ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
        ax.set_title("Russia (Rospatent register)" if c == "RU" else c, fontsize=9)
        ax.set_xlim(2015, 2027.5)
        ax.set_xticks([2015, 2018, 2021, 2024])
    axes[0].set_ylabel("% of the country's patents")
    fig.tight_layout()
    title(fig, f"What each country patents: shares of 7 technology groups ({src})", sub)
    save(fig, HERE / "figures", name)


def fig_movers(src, name, sub):
    d = out[out.source == src]
    order = ["RU"] + sorted(c for c in d.country.unique() if c != "RU")
    fig, axes = facets(len(order), ncols=5, height=2.9, width=19)
    for ax, c in zip(axes, order):
        x = d[d.country == c]
        rank = x[x.year.between(2022, 2024)].groupby("field")["index"].mean().sort_values()
        up, down = rank.index[-3:][::-1].tolist(), rank.index[:3].tolist()
        for f, gf in x.groupby("field"):
            if f not in up + down:
                ax.plot(gf.year, gf["index"].clip(upper=300), color=GRID, lw=0.8)
        ends = []
        for fs, col in [(up, ORANGE), (down, BLUE)]:
            for f in fs:
                gf = x[x.field == f].sort_values("year")
                ax.plot(gf.year, gf["index"].clip(upper=300), color=col, lw=1.8)
                ends.append((min(gf["index"].iloc[-1], 300), NAMES.get(f, str(f))[:18], col))
        label_ends(ax, ends, 2024.4, 14)
        ax.axhline(100, color=MUTED, lw=0.6)
        ax.axvline(2021.5, color=MUTED, lw=0.6, ls="--")
        ax.set_title("Russia (Rospatent register)" if c == "RU" else c, fontsize=9)
        ax.set_xlim(2015, 2028.5)
        ax.set_ylim(0, 310)
        ax.set_xticks([2015, 2018, 2021, 2024])
    axes[0].set_ylabel("share index, 2015-21 = 100")
    fig.tight_layout()
    title(fig, f"Each country's fastest-rising and fastest-falling fields ({src})", sub)
    save(fig, HERE / "figures", name)


fig_groups("national offices", "fig145_country_groups",
           "Resident filings at national offices (Russia: Rospatent register); groups of WIPO fields: health = 11, 13-16; digital = 4-7; electrical = 1-3, 8, 9; instruments = 10, 12; chemistry = 17-24; mechanical = 25-32; other = 33-35")
fig_movers("national offices", "fig146_country_movers",
           "Orange: the 3 fields with the highest mean share index 2022-24; blue: the 3 lowest; grey: other fields; index 2015-21 = 100, capped at 300")
