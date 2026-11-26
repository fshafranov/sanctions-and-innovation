"""2022 dual-use ban as an addition to EU ban coverage (rule DU2, 26 Nov 2026; not pre-specified, robustness).

Article 2 of Reg. 833/2014 bans, from 24 Feb 2022, all exports to Russia of dual-use items (Annex I of Reg. 2021/821).
They are not in any 833/2014 annex, so the main coverage (process_ban_coverage.py) omits them. The Commission's
dual-use correlation tables link each control number to the CN codes it can be declared under.

Input : data/raw/circabc/<year> - Dual use correlation table ....xlsx: the table in force at the end of each year
        (2022: January 2022 "New HS"; 2023: January 2023; 2024: 8 Nov-31 Dec 2024; 2025: 15 Nov-31 Dec 2025;
        2026: 1 January 2026); CN 10-digit codes (HS 2022 vintage)
        data/clean/concordances/concord_hsvintage_hs07.csv, eu_ban_hs07.csv, ru_imports_hs6.parquet,
        hs07_field_{industry,text}.csv, concord_hs_isic4.csv + UNSD ISIC-NACE (isic_nace.py), Dorner-Harhoff table
Output: data/processed/dualuse_2022/hs07_dualuse_2022.csv   year, hs07, du_broad, du_narrow
        data/processed/dualuse_2022/field_coverage_du.csv   map, year, field, coverage, cov_union_broad, cov_union_narrow,
                                                              du_broad, du_narrow
        data/processed/dualuse_2022/industry_coverage_du.csv nace3, year, coverage, cov_union_broad, cov_union_narrow,
                                                              du_broad, du_narrow
Rules (DU2):
  - du_broad: share of the HS07 code's HS2022 source codes under which any dual-use item can be declared (any CN
    10-digit line listed); du_narrow: only HS2022 codes listed as a whole (CN line ending in 0000), as DU1 (2014);
  - union = max(ban share, du share) per HS07 and year-end, i.e. a product counts as banned to the larger extent;
  - coverage formula, weights (2019-21 Western manufactured imports) and maps exactly as the main measure (fields:
    process_ban_coverage; industries: process_industry_panel); the "coverage" column reproduces the official files
    (asserted). du_broad is an upper bound: not every good under a listed code is a dual-use item.
"""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW, CLEAN, PROC = ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "data" / "processed"
OUT = PROC / "dualuse_2022"
TABLES = {2022: "2022 - Dual use correlation table January 2022- New HS.xlsx",
          2023: "2023 - Dual use correlation table January 2023.xlsx",
          2024: "2024 - Dual use correlation table  8 November - 31 December 2024.xlsx",
          2025: "2025 - Dual use correlation table  15 November - 31 December 2025.xlsx",
          2026: "2026 - Dual use correlation table 1 January 2026.xlsx"}
_isn = importlib.util.spec_from_file_location("isic_nace", Path(__file__).resolve().parent / "isic_nace.py")
isic_nace = importlib.util.module_from_spec(_isn)
_isn.loader.exec_module(isic_nace)


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def coverage(W, m, unit):
    x = W.merge(m, on="hs07")
    x["den"] = x.W * x.w
    num = x.groupby(unit).apply(lambda t: pd.Series({c: (t.den * t[c]).sum() / t.den.sum()
                                                       for c in ["share", "u_broad", "u_narrow", "du_broad", "du_narrow"]}),
                                include_groups=False)
    return num.rename(columns={"share": "coverage", "u_broad": "cov_union_broad", "u_narrow": "cov_union_narrow"}).reset_index()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    conc = pd.read_csv(CLEAN / "concordances" / "concord_hsvintage_hs07.csv", dtype=str)
    conc = conc[conc.vintage == "HS2022"].copy()
    ban = pd.read_csv(CLEAN / "eu_sanctions" / "eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
    ban = ban[ban.list == "eu2022"]
    imp = pd.read_parquet(PROC / "ru_imports" / "ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
    W0 = imp[(imp.group == "west") & imp.year.between(2019, 2021) & imp.hs07.str[:2].astype(int).between(28, 97)] \
        .groupby("hs07").v.mean().rename("W").reset_index()
    du_rows, fields, inds = [], [], []
    fmaps = {mp: pd.read_csv(PROC / "hs_field_maps" / f"hs07_field_{mp}.csv", dtype={"hs07": str}) for mp in ["industry", "text"]}
    # industry design map (process_industry_panel): repair links dropped, groups of the Dorner-Harhoff table
    t = pd.read_stata(RAW / "concordances" / "iab_dorner_harhoff" / "horizontal tables" / "corrtab_ipc4_frac_w08_3_ano.dta")
    t = t.melt(id_vars="ipc4", var_name="col", value_name="w")
    t["nace3"] = t.col.str.split("_").str[-1].astype(int)
    groups = sorted(t[(t.nace3 // 10).between(10, 32) & (t.w > 0)].nace3.unique())
    c = pd.read_csv(CLEAN / "concordances" / "concord_hs_isic4.csv", dtype=str).rename(columns={"HS_6d": "hs07", "ISIC4_4d": "isic4"})
    c = c[c.isic4.str.fullmatch(r"\d{4}", na=False)].drop_duplicates()
    c = c[c.isic4.str[:2] != "33"]
    c["k"] = 1 / c.groupby("hs07").isic4.transform("size")
    mi = isic_nace.to_nace3(c, "k", groups=groups).groupby(["hs07", "nace3"]).k.sum().reset_index().rename(columns={"k": "w"})

    for y, fname in TABLES.items():
        d = pd.read_excel(RAW / "circabc" / fname, sheet_name=0, header=None, dtype=str).iloc[:, :3]
        d.columns = ["cn", "du", "ctrl"]
        d["cn"] = d.cn.str.replace(" ", "", regex=False)
        d = d[d.cn.str.fullmatch(r"\d{10}", na=False)]
        broad, narrow = set(d.cn.str[:6]), set(d.loc[d.cn.str[6:] == "0000", "cn"].str[:6])
        miss = broad - set(conc.src)
        print(f"{y}: {len(d)} CN lines, {d.ctrl.nunique()} control numbers, {len(broad)} HS2022 codes ({len(narrow)} whole);"
              f" not in the HS2022->HS07 concordance: {len(miss)}")
        check(len(miss) <= 0.02 * len(broad), f"{y}: too many dual-use HS2022 codes outside the concordance")
        h = conc.assign(b=conc.src.isin(broad), n=conc.src.isin(narrow)).groupby("hs07").agg(du_broad=("b", "mean"), du_narrow=("n", "mean")).reset_index()
        h = h[h.du_broad > 0]
        du_rows.append(h.assign(year=y))
        v = ban[ban.version <= f"{y}1231"].version.max()
        b = ban[ban.version == v][["hs07", "share"]]
        W = W0.merge(b, on="hs07", how="left").merge(h, on="hs07", how="left").fillna({"share": 0, "du_broad": 0, "du_narrow": 0})
        W["u_broad"] = W[["share", "du_broad"]].max(axis=1)
        W["u_narrow"] = W[["share", "du_narrow"]].max(axis=1)
        tw = W.W.sum()
        print(f"   share of Western manufactured imports: ban {(W.W * W.share).sum() / tw:.3f}, dual-use broad "
              f"{(W.W * W.du_broad).sum() / tw:.3f}, union broad {(W.W * W.u_broad).sum() / tw:.3f}, union narrow {(W.W * W.u_narrow).sum() / tw:.3f}")
        for mp, m in fmaps.items():
            fields.append(coverage(W, m, "field").assign(map=mp, year=y))
        inds.append(coverage(W, mi, "nace3").assign(year=y))

    du = pd.concat(du_rows)[["year", "hs07", "du_broad", "du_narrow"]].sort_values(["year", "hs07"])
    f = pd.concat(fields)[["map", "year", "field", "coverage", "cov_union_broad", "cov_union_narrow", "du_broad", "du_narrow"]].sort_values(["map", "year", "field"])
    i = pd.concat(inds)[["nace3", "year", "coverage", "cov_union_broad", "cov_union_narrow", "du_broad", "du_narrow"]].sort_values(["year", "nace3"])
    # the ban-only column must reproduce the official coverage files
    off = pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage.csv")
    off = off[(off["sample"] == "manuf") & (off.event == "eu2022")][["map", "year", "field", "coverage"]]
    mm = f.merge(off, on=["map", "year", "field"], suffixes=("", "_off"))
    check(len(mm) == len(f) and (mm.coverage - mm.coverage_off).abs().max() < 1e-9, "field coverage does not reproduce field_ban_coverage.csv")
    io = pd.read_csv(PROC / "industry_panel" / "industry_ban_coverage.csv")[["nace3", "coverage"]]
    mi23 = i[i.year == 2023].merge(io, on="nace3", suffixes=("", "_off"))
    check(len(mi23) == len(io) and (mi23.coverage - mi23.coverage_off).abs().max() < 1e-9, "industry coverage does not reproduce industry_ban_coverage.csv")
    check((f.cov_union_broad >= f.coverage - 1e-12).all() and (f.cov_union_broad >= f.cov_union_narrow - 1e-12).all(), "union must weakly exceed ban and narrow union")
    du.to_csv(OUT / "hs07_dualuse_2022.csv", index=False)
    f.to_csv(OUT / "field_coverage_du.csv", index=False)
    i.to_csv(OUT / "industry_coverage_du.csv", index=False)
    e = f[f.year == 2023]
    for mp in ["industry", "text"]:
        x = e[e["map"] == mp]
        print(f"{mp} map, end-2023: corr(ban, union broad) {x.coverage.corr(x.cov_union_broad):.3f}, "
              f"corr(ban, union narrow) {x.coverage.corr(x.cov_union_narrow):.3f}")


if __name__ == "__main__":
    main()
