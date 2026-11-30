"""Who drove the post-2022 rise in health patents? Incumbents, switchers from other fields, or newcomers (28 Nov
2026; user question: is it increased productivity of existing researchers or new ones from related fields?).
Descriptive.

Health = WIPO fields 13 medical technology, 14 organic fine chemistry, 15 biotechnology, 16 pharmaceuticals, 18 food
chemistry (as 63_explore_growth_subclasses.py). Output is fractional: a patent's (application's) weight is split
equally over its distinct fields, and only the health part counts.

Two units:
  holders   first holder of each granted domestic invention patent (mass filers dropped; Rospatent register holder1,
            normalised: lower case, quotes and spaces collapsed), patents filed 2005-2025.
  inventors inventor panel (process_inventor_panel.py, IV1-IV4): domestic applications 2010-2025, inventor = full name
            with patronymic; each inventor gets the full weight of each of their applications.

Episode: pre = mean per year 2019-2021, post = mean per year 2023-2024 (2025 truncated by the grant lag).
History = all filings from the start of the data (2005 holders, 2010 inventors) to the end of the pre-period (2021).
A unit active in the post-period is
  incumbent  health output in the history window
  switcher   output in the history window, none in health (its main earlier field is recorded)
  newcomer   no output in the history window
Change in health output, post - pre = incumbents' change (continuing incumbents' growth minus exits) + switchers'
post output + newcomers' post output (switchers and newcomers have zero health output before by definition).
Benchmark (same rules, shifted): pre 2015-2017, post 2019-2020, history to 2017 (pre-war normal churn). Also run
for the non-health fields.
Output: empirics/08_what_grew_and_why/tables/health_growth_sources.csv (unit, sector, episode, group, pre, post, change, share of
        post output, number of units), health_growth_inventor_holdertype.csv (inventors, war episode: post output by
        group and holder type, and pre output), health_growth_top_holders.csv (largest holder increases with group and former
        main field), health_growth_top_holders_yearly.csv (yearly health output 2012-2025 of nine of them, English
        short names; name variants merged by keyword), health_growth_switcher_origin.csv (switchers' main earlier field, inventors and holders)
"""
import importlib.util
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables
HEALTH = {13, 14, 15, 16, 18}
EPISODES = {"war: 2019-21 -> 2023-24": ([2019, 2020, 2021], [2023, 2024]),
            "benchmark: 2015-17 -> 2019-20": ([2015, 2016, 2017], [2019, 2020])}
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
NAMES = s10.concordance()[2]
SHORT = {  # holders with the largest increases in health output (health_growth_top_holders.csv), keyword -> short name
    "пермский государственный национальный исследовательский": "Perm State University",
    "курский государственный медицинский": "Kursk State Medical University",
    "башкирский государственный медицинский": "Bashkir State Medical University",
    "федеральный центр охраны здоровья животных": "Federal Centre for Animal Health",
    "микрохирургия глаза": "Fyodorov Eye Microsurgery Centre",
    "кубанский государственный аграрный": "Kuban State Agrarian University",
    "самарский государственный медицинский": "Samara State Medical University",
    "северо-западный государственный медицинский": "North-Western State Medical University",
    "сеченов": "Sechenov University",
}


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def norm(x):
    x = re.sub(r"\([A-Z]{2}\)\s*$", "", str(x or "")).lower().replace("ё", "е")
    return re.sub(r"\s+", " ", re.sub(r"[\"'«»“”]", "", x)).strip()


def unit_year(df, unit, sector):
    """unit x year output in the sector (fractional), plus total output and main field."""
    s = df[df.field.isin(HEALTH) == (sector == "health")]
    return s.groupby([unit, "year"]).w.sum().rename("w").reset_index(), df.groupby([unit, "year"]).w.sum().rename("all").reset_index()


def decompose(df, unit, sector, pre, post):
    out, allw = unit_year(df, unit, sector)
    hist = out[out.year <= pre[-1]]
    act_hist = set(allw[allw.year <= pre[-1]][unit])
    inc = set(hist[unit])
    po = out[out.year.isin(post)].groupby(unit).w.sum() / len(post)
    pr = out[out.year.isin(pre)].groupby(unit).w.sum() / len(pre)
    u = pd.concat([pr.rename("pre"), po.rename("post")], axis=1).fillna(0)
    u["group"] = np.where(u.index.isin(inc), "incumbent", np.where(u.index.isin(act_hist), "switcher", "newcomer"))
    check(u[u.group != "incumbent"].pre.sum() == 0, "switchers/newcomers must have no earlier sector output")
    u["sub"] = np.where((u.group == "incumbent") & (u.post == 0), "incumbent, exited",
                        np.where(u.group == "incumbent", "incumbent, continuing", u.group))
    g = u.groupby("sub").agg(pre=("pre", "sum"), post=("post", "sum"), units_post=("post", lambda s: (s > 0).sum()))
    g["change"] = g.post - g.pre
    g["share_of_post"] = g.post / g.post.sum()
    g["share_of_change"] = g.change / g.change.sum()
    return g.reset_index().rename(columns={"sub": "group"}), u


def main():
    # inventors
    inv = pd.read_parquet(ROOT / "data" / "processed" / "inventor_panel" / "inventor_year_field.parquet",
                          columns=["name", "year", "field", "w"])
    # holders: first holder of granted domestic patents, fractional over fields
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["reg_no", "app_year", "fields", "holder_type"])
    reg = pd.read_parquet(ROOT / "data" / "clean" / "rospatent" / "rospatent_inventions.parquet", columns=["reg_no", "holder1"])
    reg["reg_no"] = reg.reg_no.astype(str).str.replace("﻿", "")
    h = q[q.app_year >= 2005].merge(reg, on="reg_no", how="left")
    check(h.holder1.notna().mean() > 0.99, "holder names missing for >1% of patents")
    h["holder"] = h.holder1.map(norm)
    h = h.explode("fields").rename(columns={"app_year": "year", "fields": "field"}).dropna(subset=["field"])  # a few patents have no WIPO field
    h["field"] = h.field.astype(int)
    h["w"] = 1 / h.groupby("reg_no").reg_no.transform("size")

    rows, top, origin = [], [], []
    for unit, df, key in [("holders", h, "holder"), ("inventors", inv, "name")]:
        main_field = df[df.year <= 2021].groupby([key, "field"]).w.sum().reset_index().sort_values("w").drop_duplicates(key, keep="last") \
            .set_index(key).field
        for sector in ["health", "non-health"]:
            for ep, (pre, post) in EPISODES.items():
                g, u = decompose(df, key, sector, pre, post)
                rows.append(g.assign(unit=unit, sector=sector, episode=ep))
                if sector == "health" and ep.startswith("war"):
                    sw = u[u.group == "switcher"].join(main_field.rename("former_main_field"))
                    o = sw.groupby("former_main_field").post.sum().sort_values(ascending=False)
                    origin.append(pd.DataFrame({"unit": unit, "former_main_field": o.index, "field_name": o.index.map(NAMES),
                                                "health_output_post": o.values, "share": o.values / o.sum()}))
                    if unit == "holders":
                        t = u.assign(change=u.post - u.pre).join(main_field.rename("former_main_field")).sort_values("change", ascending=False).head(30)
                        t["former_main_field_name"] = t.former_main_field.map(NAMES)
                        top.append(t.reset_index().rename(columns={"index": "holder", key: "holder"}))
    res = pd.concat(rows)[["unit", "sector", "episode", "group", "pre", "post", "change", "share_of_post", "share_of_change", "units_post"]]
    res.to_csv(TAB / "health_growth_sources.csv", index=False)
    # inventors, war episode, health: post output by group and holder type; one-off newcomers
    hl = inv[inv.field.isin(HEALTH)].merge(pd.read_parquet(ROOT / "data" / "processed" / "inventor_panel" / "inventor_year_field.parquet",
                                                             columns=["name", "year", "field", "holder_type_mode"]), on=["name", "year", "field"])
    hist, act = set(hl[hl.year <= 2021].name), set(inv[inv.year <= 2021].name)
    po = hl[hl.year.isin([2023, 2024])].copy()
    po["group"] = np.where(po.name.isin(hist), "incumbent", np.where(po.name.isin(act), "switcher", "newcomer"))
    ht = (po.groupby(["holder_type_mode", "group"]).w.sum() / 2).unstack()
    ht["pre_all"] = hl[hl.year.isin([2019, 2020, 2021])].groupby("holder_type_mode").w.sum() / 3
    ht.to_csv(TAB / "health_growth_inventor_holdertype.csv")
    one = po[po.group == "newcomer"].groupby("name").w.sum()
    print(ht.round(0).to_string())
    print(f"newcomer inventors {len(one)}; share with at most one health application in 2023-24: {(one <= 1).mean():.2f}")
    pd.concat(top).to_csv(TAB / "health_growth_top_holders.csv", index=False)
    # yearly health output 2012-2025 of the holders with the largest increases, English short names (name variants of
    # the same organisation are merged by keyword)
    hh = h[h.field.isin(HEALTH)].copy()
    hh["label"] = None
    for kw, lab in SHORT.items():
        hh.loc[hh.label.isna() & hh.holder.str.contains(kw, regex=False), "label"] = lab
    yr = hh.dropna(subset=["label"]).groupby(["label", "year"]).w.sum().unstack(fill_value=0).reindex(columns=range(2012, 2026), fill_value=0)
    yr.stack().rename("health_patents").reset_index().to_csv(TAB / "health_growth_top_holders_yearly.csv", index=False)
    print(yr.round(0).to_string())
    pd.concat(origin).to_csv(TAB / "health_growth_switcher_origin.csv", index=False)
    pd.set_option("display.width", 250)
    print(res.round(3).to_string(index=False))
    print(pd.concat(top)[["holder", "pre", "post", "change", "group", "former_main_field_name"]].round(1).to_string(index=False))
    print(pd.concat(origin).groupby("unit").head(8).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
