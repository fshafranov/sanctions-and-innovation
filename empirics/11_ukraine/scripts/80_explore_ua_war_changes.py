"""Ukrainian domestic patenting before and after the full-scale invasion: the Russian analyses replicated for Ukraine
(UA4, 28 Nov 2026; user request: changes in patents associated with the war alone, Ukraine having no sanctions).
Descriptive.

Windows (UA2/UA3): pre = 2019Q4-2021Q4 (9 quarters after the fee increase of 19 July 2019), post = 2022Q2-2024Q4
(11 quarters; 2022Q1 is a transition quarter and is dropped). Utility models are registered within months, so 2024 is
complete; 2024 inventions are 88% published (18-month publication), so invention changes are slightly understated.
Benchmark (pre-war, before the fee increase): pre = 2015Q1-2017Q1, post = 2017Q2-2019Q1 (9 quarters each).
Rates are per quarter. Domestic records (UA1), inventions and utility models; fractional counts over fields.

(A) totals by type and holder type; (B) WIPO fields (log change post/pre, each type and both together), health
fields and defence-related subclasses; (C) oblasts and oblast groups (correspondence address without an attorney,
UA3; groups below are a descriptive grouping, not a measure of damage); (D) quality means (UQ1) pre vs post, raw and
holder-adjusted (x - pre-period mean of the holder type + pre-period mean); (E) inventors: incumbents (an earlier
record since 2005), newcomers; war episode and benchmark, as 75_explore_health_growth_sources.py; (F) Ukrainian vs
Russian change by WIPO field (Russia: domestic inventions, official IPC, 2019-21 vs 2023-24 yearly means) and Russia's
end-2023 ban coverage (industry map).
Output: empirics/11_ukraine/tables/ua_war_totals.csv, ua_war_fields.csv, ua_war_subclasses.csv, ua_war_oblasts.csv,
        ua_war_quality.csv, ua_war_inventors.csv, ua_war_ru_ua_fields.csv
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables
PROC = ROOT / "data" / "processed"
PRE, POST = ("2019Q4", "2021Q4"), ("2022Q2", "2024Q4")
BPRE, BPOST = ("2015Q1", "2017Q1"), ("2017Q2", "2019Q1")
HEALTH = {13, 14, 15, 16, 18}
DEFENCE = ["F41A", "F41B", "F41C", "F41F", "F41G", "F41H", "F41J", "F42B", "F42C", "F42D", "B64U", "B64C", "B64D", "G01S", "H04K"]
GROUP = {"Kyiv city": "Kyiv city", "Kyiv": "North (occupied Feb-Apr 2022)", "Chernihiv": "North (occupied Feb-Apr 2022)",
         "Sumy": "North (occupied Feb-Apr 2022)", "Kharkiv": "East and south (front line)", "Donetsk": "East and south (front line)",
         "Luhansk": "East and south (front line)", "Zaporizhzhia": "East and south (front line)", "Kherson": "East and south (front line)",
         "Mykolaiv": "East and south (front line)", "Crimea": "Crimea (occupied since 2014)", "Sevastopol": "Crimea (occupied since 2014)",
         "Lviv": "West", "Volyn": "West", "Rivne": "West", "Ternopil": "West", "Ivano-Frankivsk": "West", "Zakarpattia": "West",
         "Chernivtsi": "West", "Khmelnytskyi": "West"}
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
NAMES = s10.concordance()[2]


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def nq(w):
    return int(pd.Period(w[1], "Q").ordinal - pd.Period(w[0], "Q").ordinal + 1)


def rate(x, w, by, val=None):
    s = x[(x.quarter >= w[0]) & (x.quarter <= w[1])]
    return (s.groupby(by)[val].sum() if val else s.groupby(by).size()) / nq(w)


def change(x, by, val=None, w0=PRE, w1=POST):
    out = pd.concat([rate(x, w0, by, val).rename("pre"), rate(x, w1, by, val).rename("post")], axis=1).fillna(0)
    out["pct_change"] = out.post / out.pre - 1
    out["log_change"] = np.log(out.post / out.pre)
    return out


def main():
    q = pd.read_parquet(PROC / "ua_patent_quality" / "ua_patent_quality.parquet")
    check(nq(PRE) == 9 and nq(POST) == 11, "window lengths")
    tot = pd.concat([change(q, "obj_type").assign(group="all"),
                     change(q, ["obj_type", "holder_type"]).reset_index(level=1).rename(columns={"holder_type": "group"}),
                     change(q, "obj_type", w0=BPRE, w1=BPOST).assign(group="all, benchmark 2015Q1-17Q1 -> 17Q2-19Q1")])
    tot.to_csv(TAB / "ua_war_totals.csv")

    # (B) fields, fractional
    f = q[["obj_type", "quarter", "fields"]].explode("fields").dropna(subset=["fields"])
    f["w"] = 1 / q.fields.str.len().reindex(f.index)
    f["fields"] = f.fields.astype(int)
    fb = pd.concat([change(f, ["obj_type", "fields"], "w").reset_index(),
                    change(f, "fields", "w").reset_index().assign(obj_type="both")])
    fb["field_name"] = fb.fields.map(NAMES)
    fb["health"] = fb.fields.isin(HEALTH)
    fb.rename(columns={"fields": "field"}).to_csv(TAB / "ua_war_fields.csv", index=False)
    s = q[["obj_type", "quarter", "subs"]].explode("subs").dropna(subset=["subs"])
    s["w"] = 1 / q.subs.str.len().reindex(s.index)
    sb = change(s, "subs", "w").reset_index().rename(columns={"subs": "subclass"})
    sb["defence"] = sb.subclass.isin(DEFENCE)
    sb.sort_values("post", ascending=False).to_csv(TAB / "ua_war_subclasses.csv", index=False)

    # (C) oblasts
    o = q[q.oblast_ok].copy()
    o["region_group"] = o.oblast.map(GROUP).fillna("Centre")
    ob = pd.concat([change(o, "oblast").reset_index().rename(columns={"oblast": "unit"}).assign(level="oblast"),
                    change(o, "region_group").reset_index().rename(columns={"region_group": "unit"}).assign(level="group")])
    ob.to_csv(TAB / "ua_war_oblasts.csv", index=False)

    # (D) quality
    M = ["npl_any", "bwd_pat", "bwd_foreign", "bwd_ru", "bwd_west", "bwd_cn", "scope", "team", "n_claims", "first_claim_words", "newcomb"]
    rows = []
    for t in ["invention", "utility_model"]:
        x = q[q.obj_type == t]
        pre = x[(x.quarter >= PRE[0]) & (x.quarter <= PRE[1])]
        post = x[(x.quarter >= POST[0]) & (x.quarter <= POST[1])]
        for m in M:
            base = pre.groupby("holder_type")[m].mean()
            adj = lambda z: (z[m] - z.holder_type.map(base) + pre[m].mean()).mean()
            rows.append({"obj_type": t, "measure": m, "pre": pre[m].mean(), "post": post[m].mean(), "post_holder_adj": adj(post),
                         "n_pre": pre[m].notna().sum(), "n_post": post[m].notna().sum()})
    pd.DataFrame(rows).to_csv(TAB / "ua_war_quality.csv", index=False)

    # (E) inventors: incumbents vs newcomers (whole weight per inventor, fractional over nothing: record counts)
    inv = q[["obj_type", "quarter", "app_number", "inventors"]].explode("inventors").dropna(subset=["inventors"])
    inv = inv[inv.inventors.str.split().str.len() >= 3]
    first = inv.groupby("inventors").quarter.min()
    rows = []
    for ep, (w0, w1) in {"war": (PRE, POST), "benchmark": (BPRE, BPOST)}.items():
        for t in ["invention", "utility_model", "both"]:
            x = inv if t == "both" else inv[inv.obj_type == t]
            hist = set(x[x.quarter <= w0[1]].inventors)
            hist_any = set(inv[inv.quarter <= w0[1]].inventors)
            pre = x[(x.quarter >= w0[0]) & (x.quarter <= w0[1])]
            post = x[(x.quarter >= w1[0]) & (x.quarter <= w1[1])]
            grp = np.where(post.inventors.isin(hist), "incumbent", np.where(post.inventors.isin(hist_any), "switcher", "newcomer"))
            g = post.groupby(grp).size() / nq(w1)
            cont = pre.inventors.isin(set(post.inventors))
            rows.append({"episode": ep, "obj_type": t, "pre_total": len(pre) / nq(w0), "post_total": len(post) / nq(w1),
                         "pre_continuing": cont.sum() / nq(w0), "pre_exited": (~cont).sum() / nq(w0),
                         **{f"post_{k}": v for k, v in g.items()},
                         "newcomer_share_post": (grp == "newcomer").mean(),
                         "first_time_share_post": post.quarter.eq(post.inventors.map(first)).mean()})
    pd.DataFrame(rows).to_csv(TAB / "ua_war_inventors.csv", index=False)

    # (F) Russia vs Ukraine by field
    ru = pd.read_csv(PROC / "official_ipc_panels" / "ru_domestic_field_year_official.csv")
    ru = ru.groupby(["field", "year"]).n_frac.sum().unstack()
    ruc = np.log(ru[[2023, 2024]].mean(axis=1) / ru[[2019, 2020, 2021]].mean(axis=1)).rename("ru_log_change")
    cov = pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage.csv") if (PROC / "ban_coverage" / "field_ban_coverage.csv").exists() else None
    ua = fb[fb.obj_type.isin(["invention", "both"])].pivot(index="fields", columns="obj_type", values="log_change") \
        .rename(columns={"invention": "ua_inv_log_change", "both": "ua_all_log_change"})
    fr = ua.join(ruc).join(fb[fb.obj_type == "both"].set_index("fields")[["pre", "field_name"]].rename(columns={"pre": "ua_pre_all"}))
    fr["ru_pre"] = ru[[2019, 2020, 2021]].mean(axis=1)
    if cov is not None:
        print("coverage columns:", cov.columns.tolist())
    fr.reset_index().rename(columns={"fields": "field"}).to_csv(TAB / "ua_war_ru_ua_fields.csv", index=False)

    pd.set_option("display.width", 250)
    print(tot.round(3).to_string())
    print(fb[fb.obj_type == "both"].sort_values("log_change").round(3)[["fields", "field_name", "pre", "post", "pct_change"]].to_string(index=False))
    print(sb[sb.defence | (sb.pre >= 15)].sort_values("log_change", ascending=False).head(25).round(2).to_string(index=False))
    print(ob.round(3).to_string(index=False))
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    print(pd.read_csv(TAB / "ua_war_quality.csv").round(3).to_string(index=False))
    w = fr.dropna(subset=["ua_all_log_change", "ru_log_change"])
    print("corr(UA all, RU) across fields:", round(np.corrcoef(w.ua_all_log_change, w.ru_log_change)[0, 1], 3),
          "| weighted by UA pre:", round(np.cov(w.ua_all_log_change, w.ru_log_change, aweights=w.ua_pre_all)[0, 1] /
                                         np.sqrt(np.cov(w.ua_all_log_change, aweights=w.ua_pre_all) * np.cov(w.ru_log_change, aweights=w.ua_pre_all)), 3))


if __name__ == "__main__":
    main()
