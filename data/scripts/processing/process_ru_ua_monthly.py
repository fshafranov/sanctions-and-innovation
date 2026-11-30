"""Domestic inventions and utility models by filing MONTH, Russia and Ukraine (UA7, 30 Nov 2026; user request: the
Russia-Ukraine totals figure by month instead of quarter). Same populations as the quarterly panels used in UA5/UA6,
so the monthly counts add up to the field-quarter panels (checked below).

Input : data/processed/patent_quality/ru_domestic_patent_quality.parquet (Russian domestic inventions, mass filers
        dropped, official IPC; filing date; = process_ru_quarterly_panels.py)
        data/clean/rospatent_api/rospatent_api_um.parquet (Russian utility models; population rebuilt with the rules
        of process_ru_um_panels.py: filing years 2005-2025, with IPC, domestic, individual mass filers dropped)
        data/processed/ua_panels/ua_domestic_records.parquet (Ukrainian domestic inventions and utility models,
        published; = process_ua_panels.py)
Output: data/processed/ip_types/ru_ua_monthly.csv  country, type (invention | utility_model), month (YYYY-MM), n
Counts: documents with at least one WIPO field (= the sum of the fractional field counts in the quarterly panels),
filing months 2015-01 to 2025-06.
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "ip_types"
sp = importlib.util.spec_from_file_location("um", ROOT / "data" / "scripts" / "processing" / "process_ru_um_panels.py")
um = importlib.util.module_from_spec(sp)
sp.loader.exec_module(um)
M0, M1 = "2015-01", "2025-06"


def monthly(country, typ, dates, has_field):
    m = pd.to_datetime(dates).dt.to_period("M").astype(str)
    m = m[has_field & m.between(M0, M1)]
    return m.value_counts().rename("n").rename_axis("month").reset_index().assign(country=country, type=typ)


def main():
    out = []
    inv = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet", columns=["filing", "fields"])
    out.append(monthly("Russia", "invention", inv.filing, inv.fields.str.len() > 0))

    d = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_um.parquet")
    d = d[d.app_year.between(2005, 2025) & (d.ipc.str.len() > 0)]
    d = d[d.holder_cc.apply(lambda c: "RU" in c or len(c) == 0)].copy()
    d["holder_type"] = d.holders.apply(um.holder_type)
    first = d.holders.apply(lambda h: re.sub(r"\s*\([A-Z]{2}\)\s*$", "", h[0]).strip() if len(h) else None)
    big = first[d.holder_type.eq("individual")].value_counts()
    d = d[~first.isin(set(big[big >= 1000].index))]
    has = d.ipc.apply(lambda cs: any(um.field_of(c) for c in cs))
    out.append(monthly("Russia", "utility_model", d.filing_date.str.replace(".", "-"), has))

    ua = pd.read_parquet(ROOT / "data" / "processed" / "ua_panels" / "ua_domestic_records.parquet", columns=["obj_type", "filing_date", "fields"])
    for typ in ["invention", "utility_model"]:
        g = ua[ua.obj_type == typ]
        out.append(monthly("Ukraine", typ, g.filing_date, g.fields.str.len() > 0))

    m = pd.concat(out)[["country", "type", "month", "n"]].sort_values(["country", "type", "month"])
    # check: quarterly sums equal the field-quarter panels (sum of fractional counts = documents with a field)
    q = m.assign(quarter=pd.PeriodIndex(m.month, freq="M").asfreq("Q").astype(str)).groupby(["country", "type", "quarter"]).n.sum()
    P = ROOT / "data" / "processed"
    ref = pd.concat([
        pd.read_csv(P / "ru_quarterly" / "ru_inv_field_quarter.csv").groupby("quarter").n.sum().rename("n").reset_index().assign(country="Russia", type="invention"),
        pd.read_csv(P / "ru_um_panels" / "ru_um_field_quarter.csv").groupby("quarter").n.sum().rename("n").reset_index().assign(country="Russia", type="utility_model"),
        pd.read_csv(P / "ua_panels" / "ua_field_quarter.csv").groupby(["obj_type", "quarter"]).n_frac.sum().rename("n").reset_index()
        .rename(columns={"obj_type": "type"}).assign(country="Ukraine"),
    ]).set_index(["country", "type", "quarter"]).n
    dev = (q.reindex(ref.index) / ref - 1).abs()
    print(f"quarterly sums vs the field-quarter panels: max abs relative deviation {dev.max():.4f}")
    assert dev.max() < 0.005, dev.sort_values().tail()
    OUT.mkdir(parents=True, exist_ok=True)
    m.to_csv(OUT / "ru_ua_monthly.csv", index=False)
    print(m.groupby(["country", "type"]).n.agg(["sum", "mean"]).round(0).to_string())


if __name__ == "__main__":
    main()
