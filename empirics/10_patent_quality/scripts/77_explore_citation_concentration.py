"""Which holders receive and make the forward citations, and does leaving one out change the citation measures?
(28 Nov 2026; user question: which labs are the most citing, and would leave-one-out change much?) Descriptive.

Citations: as Q1a (process_patent_quality.py): citations to domestic invention patents (mass filers dropped) from
Russian inventions and utility models published within 3 years of the cited patent's filing date; filings 2015-2023
(window complete; filings after 9 Nov 2023 dropped). Holder = first holder, normalised as in 75_explore_health_growth_sources.py; self-citation =
citing and cited documents share any normalised holder name (as fwd3_x).
(1) Most cited holders: citations received, share of all, patents, citations per patent, self-citation share.
(2) Most citing holders: citations made to these patents, share, self-citation share.
(3) Leave one out over the 30 most cited holders: drop the holder's patents and recompute (a) the yearly mean of
    fwd3 and fwd3_x and its change from 2019-21 to 2022-23; (b) for each WIPO field, the change in citation-weighted
    patents (sum of fwd3, fractional over fields) from 2019-21 to 2022-23, as log ratio; reported: the largest
    deviation from the full-sample value per field and which holder causes it, and each field's top-holder share.
Output: empirics/10_patent_quality/tables/citations_top_cited_holders.csv, citations_top_citing_holders.csv,
        citations_loo_yearly.csv, citations_loo_fields.csv
"""
import importlib.util
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables
END = pd.Timestamp("2026-11-09")
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
NAMES = s10.concordance()[2]
PRE, POST = [2019, 2020, 2021], [2022, 2023]


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def norm(x):
    x = re.sub(r"\([A-Z]{2}\)\s*$", "", str(x or "")).lower().replace("ё", "е")
    return re.sub(r"\s+", " ", re.sub(r"[\"'«»“”]", "", x)).strip()


def short(name, n=70):
    s = re.sub(r"^(федеральное|государственное|автономная|частное)[^\"]*?(учреждение|организация)( высшего образования| науки)?\s*", "", name)
    return (s[:n] + "…") if len(s) > n else s


def main():
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["reg_no", "app_year", "filing", "fields", "holder_type", "fwd3", "fwd3_x"])
    q = q[q.app_year.between(2015, 2023)].copy()
    reg = pd.read_parquet(ROOT / "data" / "clean" / "rospatent" / "rospatent_inventions.parquet", columns=["reg_no", "holder1"])
    reg["reg_no"] = reg.reg_no.astype(str).str.replace("﻿", "")
    q = q.merge(reg, on="reg_no", how="left")
    q["holder"] = q.holder1.map(norm)
    check((q[q.fwd3.isna()].filing > END - pd.DateOffset(years=3)).all(), "fwd3 missing for a patent with a complete window")
    q = q[q.fwd3.notna()].copy()  # filings after 9 Nov 2023 have an incomplete 3-year window (missing by design)

    # citation edges (same rule as Q1a)
    cit = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_citations.parquet")
    c = cit[~cit.npl & (cit.cited_office == "RU") & cit.cited_kind.isin(["A", "A1", "A2", "C1", "C2"]) & cit.cited_no.isin(q.reg_no)]
    c = c.drop_duplicates(["citing_type", "citing_no", "cited_no"])
    c = c[~((c.citing_type == "inv") & (c.citing_no == c.cited_no))].merge(q[["reg_no", "filing", "holder"]], left_on="cited_no", right_on="reg_no")
    c = c[(pd.to_datetime(c.citing_pub, errors="coerce") - c.filing).dt.days / 365.25 <= 3]
    check(abs(len(c) - q.fwd3.sum()) / q.fwd3.sum() < 0.001, f"edges {len(c)} vs sum fwd3 {q.fwd3.sum()}")
    api = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet", columns=["reg_no", "holders"])
    um = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_um.parquet", columns=["reg_no", "holders"])
    hk = pd.concat([api.assign(t="inv"), um.assign(t="um", reg_no=um.reg_no.astype(str))])
    hk["first"] = hk.holders.apply(lambda l: norm(l[0]) if l is not None and len(l) else "")
    hk["all"] = hk.holders.apply(lambda l: frozenset(norm(x) for x in (l if l is not None else []) if x))
    c = c.merge(hk[["t", "reg_no", "first", "all"]].rename(columns={"t": "citing_type", "reg_no": "citing_no", "first": "citing_holder", "all": "citing_all"}),
                on=["citing_type", "citing_no"], how="left")
    own = dict(zip(api.reg_no, api.holders.apply(lambda l: frozenset(norm(x) for x in (l if l is not None else []) if x))))
    c["self"] = [bool(a & own.get(n, frozenset())) if isinstance(a, frozenset) else False for a, n in zip(c.citing_all, c.cited_no)]
    tot = len(c)
    print(f"citations 2015-2023 filings (3-year window): {tot}; self share {c.self.mean():.3f}")

    # (1) most cited
    g = q.groupby("holder").agg(patents=("reg_no", "size"), cites=("fwd3", "sum"), holder_type=("holder_type", "first"))
    g["self_share"] = c.groupby("holder").self.mean()
    g["share_of_all"] = g.cites / tot
    g["cites_per_patent"] = g.cites / g.patents
    top = g.sort_values("cites", ascending=False).head(30)
    top.insert(0, "short", top.index.map(short))
    top.to_csv(TAB / "citations_top_cited_holders.csv")
    # (2) most citing
    m = c.groupby("citing_holder").agg(made=("self", "size"), self_share=("self", "mean"))
    m["share_of_all"] = m.made / tot
    mt = m.sort_values("made", ascending=False).head(30)
    mt.insert(0, "short", mt.index.map(short))
    mt.to_csv(TAB / "citations_top_citing_holders.csv")
    pd.set_option("display.width", 250)
    print(top[["short", "holder_type", "patents", "cites", "share_of_all", "cites_per_patent", "self_share"]].round(3).head(20).to_string())
    print(mt[["short", "made", "share_of_all", "self_share"]].round(3).head(15).to_string())
    print(f"top 10 cited holders' share of all citations {top.cites.head(10).sum() / tot:.3f}; top 30 {top.cites.sum() / tot:.3f}")

    # (3) leave one out
    def yearly(d):
        y = d.groupby("app_year")[["fwd3", "fwd3_x"]].mean()
        return y, (y.loc[POST].mean() - y.loc[PRE].mean())

    def fields(d):
        x = d[["app_year", "fields", "fwd3"]].explode("fields").dropna(subset=["fields"])
        x["v"] = x.fwd3 / d.fields.str.len().reindex(x.index)
        f = x.groupby(["fields", "app_year"]).v.sum().unstack()
        return np.log(f[POST].mean(axis=1) / f[PRE].mean(axis=1))

    y0, d0 = yearly(q)
    f0 = fields(q)
    ly, lf = [], []
    for h in top.index:
        d = q[q.holder != h]
        y, dd = yearly(d)
        ly.append({"holder": short(h), "change_fwd3": dd.fwd3, "change_fwd3_x": dd.fwd3_x,
                   "max_abs_dev_yearly_mean": (y.fwd3 - y0.fwd3).abs().max()})
        lf.append(fields(d).rename(short(h)))
    ly = pd.DataFrame(ly)
    ly.loc[len(ly)] = {"holder": "FULL SAMPLE", "change_fwd3": d0.fwd3, "change_fwd3_x": d0.fwd3_x, "max_abs_dev_yearly_mean": 0}
    ly.to_csv(TAB / "citations_loo_yearly.csv", index=False)
    lf = pd.concat(lf, axis=1)
    dev = lf.sub(f0, axis=0)
    # each field's top cited holder share
    x = q[["holder", "fields", "fwd3"]].explode("fields").dropna(subset=["fields"])
    x["v"] = x.fwd3 / q.fields.str.len().reindex(x.index)
    fs = x.groupby(["fields", "holder"]).v.sum()
    topshare = (fs.groupby(level=0).max() / fs.groupby(level=0).sum())
    out = pd.DataFrame({"field": f0.index, "field_name": [NAMES.get(int(i)) for i in f0.index], "log_change_full": f0.values,
                        "max_abs_dev_loo": dev.abs().max(axis=1).values, "holder_max_dev": dev.abs().idxmax(axis=1).values,
                        "top_holder_share": topshare.reindex(f0.index).values})
    out.sort_values("max_abs_dev_loo", ascending=False).to_csv(TAB / "citations_loo_fields.csv", index=False)
    print(ly.round(4).to_string(index=False))
    print(out.sort_values("max_abs_dev_loo", ascending=False).round(3).head(12).to_string(index=False))
    print(f"fields: median max |deviation| {out.max_abs_dev_loo.median():.3f}; corr(full, any single LOO) min "
          f"{min(np.corrcoef(f0.values, lf[col].values)[0, 1] for col in lf):.3f}")


if __name__ == "__main__":
    main()
