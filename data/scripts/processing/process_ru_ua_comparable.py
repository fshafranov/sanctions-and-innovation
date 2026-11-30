"""Comparable Russia-Ukraine panels: patent types made legally comparable, by holder type (UA8, 30 Nov 2026; user
request: estimates that make Russia and Ukraine comparable although the war hits them differently and their patents
differ structurally).

Structural differences handled here (UM2, ANALYSIS_PLAN.md):
  - Russian utility models protect devices only (Civil Code art. 1351); Ukrainian utility models also protect methods
    and substances (46% of Ukrainian domestic utility models 2015-24 are titled "Спосіб ..."). Ukrainian utility models
    are split by title: method / use (title starts with спосіб, метод, застосування), substance (one of the first three
    words names a composition, preparation, strain, compound, mixture, solution, alloy, ...), device (the rest).
    Sample "um_device" = all Russian utility models + Ukrainian device-type utility models.
  - Holder composition differs (Ukraine: more universities and individuals, many records without an applicant name):
    panels keep the holder type so that estimates can use holder x period fixed effects.
Inventions have the same legal scope in both countries and are kept whole (sample "inv").

Input : data/processed/patent_quality/ru_domestic_patent_quality.parquet (Russian domestic inventions, mass filers
        dropped; = process_ru_quarterly_panels.py)
        data/clean/rospatent_api/rospatent_api_um.parquet (Russian utility models, rules of process_ru_um_panels.py)
        data/processed/ua_panels/ua_domestic_records.parquet (Ukrainian domestic inventions and utility models)
        Dorner-Harhoff IPC4 -> NACE weights (as process_ru_quarterly_panels.py)
Output: data/processed/ru_ua_comparable/field_quarter.csv     country, sample, holder, field, quarter, n (fractional)
        data/processed/ru_ua_comparable/industry_quarter.csv  country, sample, holder, nace3, quarter, n
        data/processed/ru_ua_comparable/ua_um_kinds.csv       Ukrainian utility models by kind and filing year
Filing quarters 2015Q1-2025Q2. Holder types: firm, university, research, individual, unknown (no name; Russian "none").
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "ru_ua_comparable"
_um = importlib.util.spec_from_file_location("um", ROOT / "data" / "scripts" / "processing" / "process_ru_um_panels.py")
um = importlib.util.module_from_spec(_um)
_um.loader.exec_module(um)
_q = importlib.util.spec_from_file_location("q", ROOT / "data" / "scripts" / "processing" / "process_ru_quarterly_panels.py")
qp = importlib.util.module_from_spec(_q)
_q.loader.exec_module(qp)
Q0, Q1 = "2015Q1", "2025Q2"
METHOD = re.compile(r"^(спосіб|способи|метод|методика|застосування)\b")
SUBST = re.compile(r"композиці|композиційн|\bсклад\b|\bзасіб\b|штам|препарат|сполук|суміш|речовин|розчин|сплав|мазь|"
                   r"емульсі|концентрат|добрив|\bкорм|фармацевтичн|лікарськ|харчов|напій|напою|екстракт|похідн|"
                   r"аерогелев|біопрепарат|вакцин|сироватк|бетон|цемент|кераміч|скло\b|полімерн")


def ua_kind(title):
    t = str(title or "").strip().lower()
    if METHOD.match(t):
        return "method"
    if SUBST.search(" ".join(t.split()[:3])):
        return "substance"
    return "device"


def panels(d):
    """d: country, sample, holder, quarter, fields, subs -> fractional field and industry panels"""
    keys = ["country", "sample", "holder", "quarter"]
    f = d[keys + ["fields"]].explode("fields").dropna(subset=["fields"])
    f["n"] = 1 / d.fields.str.len().reindex(f.index)
    fq = f.groupby(keys + ["fields"]).n.sum().reset_index().rename(columns={"fields": "field"})
    s = d[keys + ["subs"]].explode("subs").dropna(subset=["subs"])
    s["w"] = 1 / d.subs.str.len().reindex(s.index)
    s = s.groupby(keys + ["subs"]).w.sum().reset_index().merge(qp.dh_table().rename(columns={"w": "dh"}), left_on="subs", right_on="ipc4")
    s["n"] = s.w * s.dh
    iq = s.groupby(keys + ["nace3"]).n.sum().reset_index()
    return fq, iq


def main():
    rows = []
    inv = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                          columns=["filing", "holder_type", "fields", "subs"])
    rows.append(inv.assign(country="Russia", sample="inv", holder=inv.holder_type.replace({"none": "unknown"}),
                           quarter=inv.filing.dt.to_period("Q").astype(str)))

    d = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_um.parquet")
    d = d[d.app_year.between(2005, 2025) & (d.ipc.str.len() > 0)]
    d = d[d.holder_cc.apply(lambda c: "RU" in c or len(c) == 0)].copy()
    d["holder"] = d.holders.apply(um.holder_type)
    first = d.holders.apply(lambda h: re.sub(r"\s*\([A-Z]{2}\)\s*$", "", h[0]).strip() if len(h) else None)
    big = first[d.holder.eq("individual")].value_counts()
    d = d[~first.isin(set(big[big >= 1000].index))].copy()
    d["fields"] = d.ipc.apply(lambda cs: sorted({f for f in map(um.field_of, cs) if f}))
    d["subs"] = d.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
    d["quarter"] = pd.to_datetime(d.filing_date.str.replace(".", "-"), errors="coerce").dt.to_period("Q").astype(str)
    rows.append(d.assign(country="Russia", sample="um_device"))

    ua = pd.read_parquet(ROOT / "data" / "processed" / "ua_panels" / "ua_domestic_records.parquet",
                         columns=["obj_type", "filing_date", "holder_type", "fields", "subs", "title_uk", "year"])
    ua["kind"] = ua.title_uk.map(ua_kind)
    ua["quarter"] = ua.filing_date.dt.to_period("Q").astype(str)
    k = ua[ua.obj_type == "utility_model"].groupby(["year", "kind"]).size().unstack(fill_value=0)
    OUT.mkdir(parents=True, exist_ok=True)
    k.to_csv(OUT / "ua_um_kinds.csv")
    print("Ukrainian utility models by kind (share), 2015-2024:\n",
          (k.loc[2015:2024].div(k.loc[2015:2024].sum(axis=1), axis=0)).round(3).to_string())
    ex = ua[(ua.obj_type == "utility_model")].groupby("kind").title_uk.apply(lambda s: s.sample(4, random_state=1).tolist())
    print("examples:\n", ex.to_string())
    rows.append(ua[ua.obj_type == "invention"].assign(country="Ukraine", sample="inv", holder=lambda x: x.holder_type))
    rows.append(ua[(ua.obj_type == "utility_model") & (ua.kind == "device")].assign(country="Ukraine", sample="um_device",
                                                                                    holder=lambda x: x.holder_type))
    a = pd.concat([r[["country", "sample", "holder", "quarter", "fields", "subs"]] for r in rows], ignore_index=True)
    a = a[a.quarter.between(Q0, Q1)]
    assert a.holder.isin(["firm", "university", "research", "individual", "unknown"]).all(), a.holder.unique()
    fq, iq = panels(a)
    assert fq.field.nunique() == 35
    fq.to_csv(OUT / "field_quarter.csv", index=False)
    iq.to_csv(OUT / "industry_quarter.csv", index=False)
    s = fq[fq.quarter.between("2019Q3", "2024Q4")].groupby(["country", "sample", "holder"]).n.sum().unstack().round(0)
    print("documents 2019Q3-2024Q4 by holder type:\n", s.to_string())


if __name__ == "__main__":
    main()
