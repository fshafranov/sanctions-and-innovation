"""Time-varying EU ban coverage by field and period, and Russian patents by sanctions-package interval (TV1, 2 Dec 2026;
user request: coverage that changes with each sanctions package instead of the fixed end-2023 value).

Dose of product p on day t: b_pt = max(eu2022 share of p in the version in force on t, 2014 share of p). The 2014 list
(Annex II of Reg. 833/2014, oil-industry goods, an authorisation requirement since 12 Sep 2014; 26 HS codes, unchanged
across its five versions) is held in force after 2022. Field coverage C_ft = sum_p s_fp b_pt with the shares of
rule C1 (process_ban_coverage.py: 2019-21 Western imports, HS 28-97, product-to-field map); a version applies from its
own date. Before 28 Feb 2022 the dose is the 2014 list alone, constant over the sample (2015-2025).

Period schemes (coverage = mean over the period's days):
  year     2015-2025
  quarter  2015Q1-2025Q2 (the quarterly patent panel ends in 2025Q2)
  package  calendar quarters 2015Q1-2021Q4, 1 Jan-27 Feb 2022, then one interval per sanctions package: a new interval
           starts at each version that moves some field's coverage by at least 0.005, up to 30 Jun 2025. Within an
           interval the dose is constant.
Columns: cov22 (main since 2 Dec 2026: the 2022 bans alone, rule C1 in every version; the 2014 list is an authorisation
requirement, not a ban, so it is left out; zero before 28 Feb 2022, so every field starts untreated), cov (total dose
including the 2014 list), cov2014 (the 2014-list dose, constant per field), inc = cov - cov2014 (the dose added from
2022; robustness).

Input : data/clean/eu_sanctions/eu_ban_hs07.csv, data/processed/ru_imports/ru_imports_hs6.parquet,
        data/processed/hs_field_maps/hs07_field_{industry,text,alp}.csv (ALP map: process_alp_map.py),
        data/processed/patent_quality/ru_domestic_patent_quality.parquet
Output: data/processed/ban_coverage/field_ban_coverage_periods.csv  map, scheme, period, start, end, days, field, cov,
                                                                     cov2014, inc, cov22
        data/processed/ru_quarterly/ru_inv_field_package.csv          field, period, start, end, days, n
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
D0, D1 = pd.Timestamp("2015-01-01"), pd.Timestamp("2025-12-31")
PKG_END = pd.Timestamp("2025-06-30")
WAR_BANS = pd.Timestamp("2022-02-28")
MIN_JUMP = 0.005


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def daily_coverage():
    ban = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
    b14 = ban[ban.list == "oil2014"]
    check(b14.groupby("version").hs07.apply(frozenset).nunique() == 1, "2014 list changes across versions")
    b14 = b14[b14.version == b14.version.max()].set_index("hs07").share
    b22 = ban[ban.list == "eu2022"]
    imp = pd.read_parquet(PROC / "ru_imports" / "ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
    imp = imp[(imp.group == "west") & imp.year.isin(range(2019, 2022))]
    W = imp.groupby("hs07").v.mean().rename("W").reset_index()
    W = W[W.hs07.str[:2].astype(int).between(28, 97)]
    versions = sorted(b22.version.unique())
    days = pd.DataFrame({"date": pd.date_range(D0, D1)})
    vd = pd.to_datetime(pd.Series(versions), format="%Y%m%d")
    i = vd.searchsorted(days.date, side="right") - 1
    days["version"] = [versions[k] if k >= 0 else "none" for k in i]
    out = []
    for mname in ["industry", "text", "alp"]:
        mp = pd.read_csv(PROC / "hs_field_maps" / f"hs07_field_{mname}.csv", dtype={"hs07": str})
        x = W.merge(mp, on="hs07")
        x["den"] = x.w * x.W
        x["b14"] = x.hs07.map(b14).fillna(0)
        rows = []
        for v in ["none"] + versions:
            s22 = b22[b22.version == v].set_index("hs07").share if v != "none" else pd.Series(dtype=float)
            b22v = x.hs07.map(s22).fillna(0)
            den = x.den.groupby(x.field).sum()
            g = (x.den * np.maximum(b22v, x.b14)).groupby(x.field).sum() / den
            g22 = (x.den * b22v).groupby(x.field).sum() / den
            rows.append(pd.DataFrame({"version": v, "field": g.index, "cov": g.values, "cov22": g22.values}))
        cv = pd.concat(rows)
        c14 = cv[cv.version == "none"].set_index("field")["cov"].rename("cov2014")
        out.append(days.merge(cv, on="version").merge(c14, on="field").assign(map=mname))
    d = pd.concat(out)
    d["inc"] = d["cov"] - d.cov2014
    check((d.loc[d.date < WAR_BANS, "inc"].abs() < 1e-12).all(), "dose added before the first 2022 package")
    check((d.loc[d.date < WAR_BANS, "cov22"] == 0).all(), "2022 bans before the first 2022 package")
    return d, versions


def package_periods(d, versions):
    """Quarters to 2021Q4, the pre-ban weeks of 2022, then one interval per package that moves coverage."""
    versions = [v for v in versions if pd.Timestamp(v) <= D1]
    w = d[d["map"] == "industry"].pivot_table(index="version", columns="field", values="cov").loc[versions]
    jump = w.diff().abs().max(axis=1)
    jump.iloc[0] = w.iloc[0].max()
    starts = [pd.Timestamp(v) for v in jump[jump >= MIN_JUMP].index if pd.Timestamp(v) <= PKG_END]
    check(starts[0] == WAR_BANS, "first package interval must start on 28 Feb 2022")
    q = pd.period_range("2015Q1", "2021Q4", freq="Q")
    per = [(str(p), p.start_time, p.end_time.normalize()) for p in q]
    per.append(("2022-01-01 to 02-27", pd.Timestamp("2022-01-01"), WAR_BANS - pd.Timedelta(days=1)))
    for k, s in enumerate(starts):
        e = (starts[k + 1] - pd.Timedelta(days=1)) if k + 1 < len(starts) else PKG_END
        per.append((f"pkg {s:%Y-%m-%d}", s, e))
    return pd.DataFrame(per, columns=["period", "start", "end"])


def aggregate(d, periods, scheme):
    out = []
    for p in periods.itertuples():
        s = d[(d.date >= p.start) & (d.date <= p.end)]
        g = s.groupby(["map", "field"])[["cov", "cov2014", "inc", "cov22"]].mean().reset_index()
        out.append(g.assign(scheme=scheme, period=p.period, start=p.start.date(), end=p.end.date(),
                            days=(p.end - p.start).days + 1))
    return pd.concat(out)


def main():
    d, versions = daily_coverage()
    years = pd.DataFrame([(str(y), pd.Timestamp(f"{y}-01-01"), pd.Timestamp(f"{y}-12-31")) for y in range(2015, 2026)],
                         columns=["period", "start", "end"])
    qs = pd.period_range("2015Q1", "2025Q2", freq="Q")
    quarters = pd.DataFrame([(str(p), p.start_time, p.end_time.normalize()) for p in qs], columns=["period", "start", "end"])
    pk = package_periods(d, versions)
    res = pd.concat([aggregate(d, years, "year"), aggregate(d, quarters, "quarter"), aggregate(d, pk, "package")])
    res = res[["map", "scheme", "period", "start", "end", "days", "field", "cov", "cov2014", "inc", "cov22"]]
    check(res.groupby(["map", "scheme", "period"]).field.nunique().eq(35).all(), "35 fields in every period")
    # end-2023 check against rule C1 (eu2022 list alone): the 2014 list may only add coverage
    ref = pd.concat([pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage.csv"),
                     pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage_alp.csv")])
    ref = ref[(ref["sample"] == "manuf") & (ref.event == "eu2022") & (ref.year == 2023)].set_index(["map", "field"]).coverage
    e23 = d[d.date == "2023-12-31"].set_index(["map", "field"])["cov"]
    check(((e23 - ref) > -1e-9).all() and ((e23 - ref).max() < 0.03), "end-2023 dose inconsistent with rule C1 (the 2014 list adds at most 0.022, ALP map)")
    e22 = d[d.date == "2023-12-31"].set_index(["map", "field"])["cov22"]
    check((e22 - ref).abs().max() < 1e-9, "end-2023 cov22 must equal rule C1 coverage")
    print(f"end-2023: max addition from the 2014 list {(e23 - ref).max():.4f}")
    res.to_csv(PROC / "ban_coverage" / "field_ban_coverage_periods.csv", index=False)

    pat = pd.read_parquet(PROC / "patent_quality" / "ru_domestic_patent_quality.parquet", columns=["filing", "fields"])
    pat = pat[(pat.filing >= D0) & (pat.filing <= PKG_END + pd.Timedelta(hours=23))]
    f = pat.explode("fields").dropna(subset=["fields"])
    f["w"] = 1 / pat.fields.str.len().reindex(f.index)
    f["day"] = f.filing.dt.normalize()
    k = pk.start.searchsorted(f.day, side="right") - 1
    f["period"] = pk.period.values[k]
    n = f.groupby(["fields", "period"]).w.sum().rename("n").reset_index().rename(columns={"fields": "field"})
    full = pk.merge(pd.DataFrame({"field": range(1, 36)}), how="cross").merge(n, on=["field", "period"], how="left").fillna({"n": 0})
    full["days"] = (full.end - full.start).dt.days + 1
    qp = pd.read_csv(PROC / "ru_quarterly" / "ru_inv_field_quarter.csv")
    check(abs(full.n.sum() / qp[qp.quarter <= "2025Q2"].n.sum() - 1) < 0.001, "package panel total differs from the quarterly panel")
    full[["field", "period", "start", "end", "days", "n"]].to_csv(PROC / "ru_quarterly" / "ru_inv_field_package.csv", index=False)
    s = res[(res["map"] == "industry") & (res.scheme == "package") & (res.start >= pd.Timestamp("2021-10-01").date())]
    print(s.groupby(["period", "days"])[["cov", "inc"]].agg(["mean", "min", "max"]).round(3).to_string())
    print(full[full.start >= "2021-10-01"].groupby("period").n.sum().round(0).to_string())


if __name__ == "__main__":
    main()
