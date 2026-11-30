"""93_explore_inventor_moves.py: do inventors move from high- to low-ban-coverage fields after 2022? (IM1, 28 Nov 2026;
user request: inventor-level moves, the same inventor's later patents in another field, as a sharper test of
reallocation than holder-level switching.) Descriptive.

Data: inventor panel (process_inventor_panel.py, IV1-IV4): domestic applications 2010-2025, inventor = full name with
patronymic, field weights fractional over an application's WIPO fields; each inventor gets the full weight.
Episodes (applications, so no grant lag; publication 18 months after filing, so 2024 is nearly complete by the data):
  war        before 2019-2021, after 2022-2024
  benchmark  before 2015-2017, after 2018-2020 (pre-war normal mobility)
Continuing inventors = output in both windows. Main field before = largest field share in the before window.
Ban coverage: EU 2022 ban coverage at end-2023 (industry map); high = above the median field.
Measures per episode:
  - outside share: share of continuing inventors' after output outside their main field before
  - into low: share of after output in low-coverage fields, by the before group (main field high / low)
  - field level: outside share by main field before, war minus benchmark, against the field's coverage
  - flows: after output of continuing inventors in low-coverage fields that comes from inventors whose main field
    before was high-coverage (patents per year)
Robustness: inventors with uncommon surnames only (flag `common`, homonym risk).
Output: empirics/08_what_grew_and_why/tables/inventor_moves_summary.csv, inventor_moves_by_field.csv, inventor_moves_flows.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables
EPI = {"benchmark": ((2015, 2017), (2018, 2020)), "war": ((2019, 2021), (2022, 2024))}


def episode(d, cov, before, after):
    b = d[d.year.between(*before)].groupby(["name", "field"]).w.sum().reset_index()
    a = d[d.year.between(*after)].groupby(["name", "field"]).w.sum().reset_index()
    main = b.sort_values("w").drop_duplicates("name", keep="last").set_index("name").field.rename("main")
    cont = main.index.intersection(a.name.unique())
    a = a[a.name.isin(cont)].join(main, on="name").merge(cov, on="field")
    a["outside"] = a.field != a.main
    a["main_high"] = a.main.map(cov.set_index("field").high)
    years_after = after[1] - after[0] + 1
    s = {"continuing": len(cont), "inventors_before": len(main), "continuation_rate": len(cont) / len(main),
         "outside_share": (a.w * a.outside).sum() / a.w.sum()}
    for g, x in a.groupby("main_high"):
        s[f"into_low_from_{'high' if g else 'low'}"] = (x.w * ~x.high).sum() / x.w.sum()
    s["flow_high_to_low_per_year"] = a[a.main_high & ~a.high].w.sum() / years_after
    s["flow_low_to_high_per_year"] = a[~a.main_high & a.high].w.sum() / years_after
    by = a.groupby("main").apply(lambda x: pd.Series({"outside": (x.w * x.outside).sum() / x.w.sum(), "w": x.w.sum(),
                                                       "n": x["name"].nunique()}), include_groups=False)
    return s, by, a


def main():
    d = pd.read_parquet(ROOT / "data" / "processed" / "inventor_panel" / "inventor_year_field.parquet", columns=["name", "year", "field", "w", "common"])
    d["field"] = d.field.astype(int)
    cov = pd.read_csv(ROOT / "data" / "processed" / "ban_coverage" / "field_ban_coverage.csv").query(
        "sample == 'manuf' and event == 'eu2022' and year == 2023 and map == 'industry'")[["field", "field_en", "coverage"]]
    assert len(cov) == 35
    cov["high"] = cov.coverage > cov.coverage.median()
    rows, fields, flows = [], [], []
    for sample, dd in [("all", d), ("uncommon surnames", d[~d.common])]:
        for ep, (bef, aft) in EPI.items():
            s, by, a = episode(dd, cov[["field", "coverage", "high"]], bef, aft)
            rows.append({"sample": sample, "episode": ep, **s})
            if sample == "all":
                fields.append(by.reset_index().assign(episode=ep))
                f = a.groupby(["main", "field"]).w.sum().reset_index().assign(episode=ep)
                flows.append(f)
    s = pd.DataFrame(rows)
    s.to_csv(TAB / "inventor_moves_summary.csv", index=False)
    print(s.round(3).to_string())
    f = pd.concat(fields).pivot(index="main", columns="episode", values=["outside", "w"])
    f.columns = [f"{a}_{b}" for a, b in f.columns]
    f = f.reset_index().rename(columns={"main": "field"}).merge(cov, on="field")
    f["d_outside"] = f.outside_war - f.outside_benchmark
    assert len(f) == 35
    f.to_csv(TAB / "inventor_moves_by_field.csv", index=False)
    print(f.sort_values("coverage")[["field_en", "coverage", "outside_benchmark", "outside_war", "d_outside"]].round(3).to_string())
    print("corr(coverage, change in outside share)", round(f.coverage.corr(f.d_outside), 2),
          "| weighted slope", round(np.polyfit(f.coverage, f.d_outside, 1, w=np.sqrt(f.w_war))[0], 3))
    pd.concat(flows).to_csv(TAB / "inventor_moves_flows.csv", index=False)

    # yearly rolling version (28 Nov 2026, user request: lines by year instead of before/after windows): for each filing
    # year t, continuing inventors = active in t-3..t-1 and in t; main field from t-3..t-1; measures in year t
    yr = []
    for sample, dd in [("all", d), ("uncommon surnames", d[~d.common])]:
        for t in range(2013, 2025):
            s, _, a = episode(dd, cov[["field", "coverage", "high"]], (t - 3, t - 1), (t, t))
            for g, x in a.groupby("main_high"):
                s[f"outside_from_{'high' if g else 'low'}"] = (x.w * x.outside).sum() / x.w.sum()
            yr.append({"sample": sample, "year": t, **s})
    yr = pd.DataFrame(yr)
    assert len(yr) == 24
    yr.to_csv(TAB / "inventor_moves_yearly.csv", index=False)
    print(yr[yr["sample"] == "all"].drop(columns="sample").round(3).to_string())


if __name__ == "__main__":
    main()
