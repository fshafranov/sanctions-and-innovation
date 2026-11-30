"""Claims and text measures of Russian domestic invention patents, one row per patent x WIPO field (FT2, 28 Nov 2026;
user request: preliminary check on the full texts downloaded so far; all 35 WIPO fields and ban coverage, as the main
design, no health split).

Input : data/clean/rospatent_api/rospatent_api_docs.parquet (clean_rospatent_api_docs.py)
        data/processed/patent_quality/ru_domestic_patent_quality.parquet (filing year, fields, holder type, grant lag)
Output: data/processed/claims_text/ru_claims_text_field.csv
  reg_no, app_year, holder_type, grant_lag (years), field (WIPO 1-35), w (1 / number of the patent's fields),
  n_claims, n_indep, first_claim_words, method (claim 1 is a method), use (claim 1 is a "use of"), abstract_words,
  description_words, n_drawings
Checks: every document matches a patent of the quality file; weights sum to 1 per patent; years covered printed
(the download runs from 2021 backwards, so the earliest years may be partial).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "claims_text"
M = ["n_claims", "n_indep", "first_claim_words", "abstract_words", "description_words", "n_drawings"]


def main():
    d = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_docs.parquet")
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["reg_no", "app_year", "holder_type", "grant_lag", "fields"])
    q["reg_no"] = q.reg_no.str.lstrip("﻿")
    m = d.merge(q, on="reg_no", how="left", validate="1:1")
    assert m.app_year.notna().all(), f"{m.app_year.isna().sum()} documents without a patent in the quality file"
    m["method"] = (m.claim1_type == "method").astype(float).where(m.claim1_type.notna())
    m["use"] = (m.claim1_type == "use").astype(float).where(m.claim1_type.notna())
    m = m[m.fields.map(len) > 0]
    m["w"] = 1 / m.fields.map(len)
    long = m.explode("fields").rename(columns={"fields": "field"})
    long["field"] = long.field.astype(int)
    assert (long.groupby("reg_no").w.sum().sub(1).abs() < 1e-9).all()
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["reg_no", "app_year", "holder_type", "grant_lag", "field", "w"] + M + ["method", "use"]
    long[cols].to_csv(OUT / "ru_claims_text_field.csv", index=False)
    print(f"{len(m)} patents, {len(long)} patent x field rows")
    print(m.groupby("app_year").size().to_string())


if __name__ == "__main__":
    main()
