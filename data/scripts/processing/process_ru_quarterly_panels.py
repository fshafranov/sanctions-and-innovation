"""Russian domestic invention panels by filing QUARTER (UA5, 28 Nov 2026; for the Ukraine placebo and the
Russia-minus-Ukraine triple difference on the clean Ukrainian window, which needs quarters: Ukraine's pre-period
starts after the fee increase of 19 July 2019, UA2).

Population as the official-IPC panels (O1-O2): domestic invention patents, mass filers dropped, official IPC, by
filing date; grants by filing quarter stand in for filings (more than 90% of patents are granted within 1.5 years of
filing; 2024Q4 filings are about 23 months old at the end of the extract). Counts fractional over a patent's
distinct WIPO fields / IPC subclasses; industries via the Dorner-Harhoff manufacturing weights exactly as IND1.
Input : data/processed/patent_quality/ru_domestic_patent_quality.parquet (process_patent_quality.py)
Output: data/processed/ru_quarterly/ru_inv_field_quarter.csv     field, quarter, n
        data/processed/ru_quarterly/ru_inv_industry_quarter.csv  nace3, quarter, n
Russian utility models by quarter: process_ru_um_panels.py (ru_um_field_quarter.csv, ru_um_industry_quarter.csv).
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "ru_quarterly"
Q0, Q1 = "2015Q1", "2025Q2"


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def dh_table():
    t = pd.read_stata(ROOT / "data" / "raw" / "concordances" / "iab_dorner_harhoff" / "horizontal tables" / "corrtab_ipc4_frac_w08_3_ano.dta")
    t = t.melt(id_vars="ipc4", var_name="col", value_name="w")
    t["nace3"] = t.col.str.split("_").str[-1].astype(int)
    t = t[(t.nace3 // 10).between(10, 32) & (t.w > 0)]
    t["w"] = t.w / t.groupby("ipc4").w.transform("sum")
    return t[["ipc4", "nace3", "w"]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["filing", "fields", "subs"])
    d["quarter"] = d.filing.dt.to_period("Q").astype(str)
    d = d[(d.quarter >= Q0) & (d.quarter <= Q1)]
    f = d[["quarter", "fields"]].explode("fields").dropna(subset=["fields"])
    f["w"] = 1 / d.fields.str.len().reindex(f.index)
    fq = f.groupby(["fields", "quarter"]).w.sum().rename("n").reset_index().rename(columns={"fields": "field"})
    check(fq.field.nunique() == 35, "expected 35 fields")
    fq.to_csv(OUT / "ru_inv_field_quarter.csv", index=False)
    s = d[["quarter", "subs"]].explode("subs").dropna(subset=["subs"])
    s["w"] = 1 / d.subs.str.len().reindex(s.index)
    s = s.groupby(["subs", "quarter"]).w.sum().reset_index().merge(dh_table().rename(columns={"w": "dh"}), left_on="subs", right_on="ipc4")
    s["n"] = s.w * s.dh
    s.groupby(["nace3", "quarter"]).n.sum().reset_index().to_csv(OUT / "ru_inv_industry_quarter.csv", index=False)
    y = fq.assign(year=fq.quarter.str[:4].astype(int)).groupby("year").n.sum()
    yo = pd.read_csv(ROOT / "data" / "processed" / "official_ipc_panels" / "ru_domestic_field_year_official.csv").groupby("year").n_frac.sum()
    cmp_ = pd.concat([y.rename("quarterly_sum"), yo.rename("official_yearly")], axis=1).loc[2015:2024]
    print(cmp_.round(0).to_string())
    # the patent-level file needs an API record; the official panel falls back to Google IPC for the few patents
    # without one (1.4% of 2021 filings, O3), so sums agree to within 2%
    check((np.abs(cmp_.quarterly_sum / cmp_.official_yearly - 1) < 0.02).all(), "quarterly sums differ from the yearly panel by >2%")
    print(fq.groupby("quarter").n.sum().loc["2019Q1":"2025Q2"].round(0).to_string())


if __name__ == "__main__":
    main()
