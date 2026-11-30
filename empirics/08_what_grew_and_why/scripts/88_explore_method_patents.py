"""88_explore_method_patents.py: method vs product patents among Russian domestic inventions (FT2, 28 Nov 2026; user
question: was there a rise of method patents after 2022?). All 35 WIPO fields, ban coverage (industry map, end-2023).
Method = title starts with "Способ" (all years, Rospatent API biblio) or claim 1 is a method (full texts, filings from 2017).

Input : data/processed/patent_quality/ru_domestic_patent_quality.parquet, data/clean/rospatent_api/rospatent_api_biblio.parquet,
        data/processed/claims_text/ru_claims_text_field.csv, data/processed/ban_coverage/field_ban_coverage.csv
Output: empirics/08_what_grew_and_why/tables/method_share_by_year.csv (app_year, definition, n, method, share)
        empirics/08_what_grew_and_why/tables/method_change_by_field.csv (field, field_en, coverage, method and other patents per year
        in 2019-21 and 2023-24, changes, method shares)
        empirics/08_what_grew_and_why/tables/method_by_field_year.csv (field, field_en, app_year 2012-2025, method and other patents,
        fractional, title definition)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables


def main():
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet", columns=["reg_no", "app_year", "fields"])
    q["reg_no"] = q.reg_no.str.lstrip("﻿")
    b = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet", columns=["reg_no", "title_ru"])
    m = q.merge(b, on="reg_no", how="left", validate="1:1")
    assert m.title_ru.notna().mean() > 0.999
    m["mt"] = m.title_ru.fillna("").str.strip().str.upper().str.startswith("СПОСОБ")
    c = pd.read_csv(ROOT / "data" / "processed" / "claims_text" / "ru_claims_text_field.csv", dtype={"reg_no": str}).drop_duplicates("reg_no")

    y1 = m[m.app_year.between(2012, 2025)].groupby("app_year").agg(n=("mt", "size"), method=("mt", "sum")).assign(definition="title")
    y2 = c[c.method.notna()].groupby("app_year").agg(n=("method", "size"), method=("method", "sum")).assign(definition="claim 1")
    y = pd.concat([y1, y2]).reset_index()
    y["share"] = y.method / y.n
    y.to_csv(TAB / "method_share_by_year.csv", index=False)
    print(y.round(3).to_string())

    f = m[m.app_year.between(2012, 2025) & (m.fields.map(len) > 0)].copy()
    f["w"] = 1 / f.fields.map(len)
    f = f.explode("fields").assign(field=lambda d: d.fields.astype(int), wm=lambda d: d.w * d.mt)
    fy = f.groupby(["field", "app_year"]).agg(n=("w", "sum"), method=("wm", "sum")).reset_index()
    fy["other"] = fy.n - fy.method
    x = m[m.app_year.between(2019, 2024) & (m.app_year != 2022) & (m.fields.map(len) > 0)].copy()
    x["w"] = 1 / x.fields.map(len)
    x = x.explode("fields").assign(field=lambda d: d.fields.astype(int))
    x["per"] = (x.app_year >= 2023).map({False: "pre", True: "post"})
    x["wm"] = x.w * x.mt
    g = x.groupby(["field", "per"]).agg(n=("w", "sum"), method=("wm", "sum")).reset_index()
    g[["n", "method"]] = g[["n", "method"]].div(g.per.map({"pre": 3, "post": 2}), axis=0)  # per year
    g = g.pivot(index="field", columns="per", values=["n", "method"])
    g.columns = [f"{a}_{b}" for a, b in g.columns]
    g["other_pre"], g["other_post"] = g.n_pre - g.method_pre, g.n_post - g.method_post
    g["d_method"], g["d_other"] = g.method_post - g.method_pre, g.other_post - g.other_pre
    g["share_pre"], g["share_post"] = g.method_pre / g.n_pre, g.method_post / g.n_post
    cov = pd.read_csv(ROOT / "data" / "processed" / "ban_coverage" / "field_ban_coverage.csv").query(
        "sample == 'manuf' and event == 'eu2022' and year == 2023 and map == 'industry'")[["field", "field_en", "coverage"]]
    g = g.reset_index().merge(cov, on="field", validate="1:1")
    assert len(g) == 35
    g.to_csv(TAB / "method_change_by_field.csv", index=False)
    fy = fy.merge(cov[["field", "field_en"]], on="field", validate="m:1")
    assert fy.field.nunique() == 35
    fy.to_csv(TAB / "method_by_field_year.csv", index=False)
    print(f"method {g.d_method.sum():+.0f}, other {g.d_other.sum():+.0f} per year; corr(coverage, share change) "
          f"{g.coverage.corr(g.share_post - g.share_pre):.2f}")


if __name__ == "__main__":
    main()
