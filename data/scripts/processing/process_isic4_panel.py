"""Patents and EU ban coverage by ISIC Rev. 4 four-digit manufacturing class (SP4, 2 Dec 2026; user request: an industry
counterpart of the subclass "own vs rest of field" spillover check, one level finer than the NACE 3-digit industries).

Outcome side: official-IPC domestic patents by subclass x year (fractional) distributed to ISIC 4-digit classes with the
Lybbert-Zolas ALP crosswalk (v2209, excluding services, ipc4_to_isic_rev4_4: probability weights, sum to 1 per
subclass), restricted to manufacturing divisions 10-32 and renormalised within manufacturing. The Dorner-Harhoff table
used for the 3-digit industries (process_industry_panel.py) stops at three digits, so this level rests on ALP only.
Treatment side: as process_industry_panel.py (rule IND1) without the step to NACE: HS07 -> ISIC4 (concord_hs_isic4.csv),
links to ISIC 33xx dropped, equal split over the remaining links; coverage = banned share (end-2023 EU list) of the
class's 2019-21 Western imports, manufactured goods (HS 28-97).
Rest of group / division: import-weighted coverage of the OTHER classes in the same ISIC 3-digit group / 2-digit
division (sum of their banned imports / sum of their imports), as the subclass "rest of field" in 34_analyze_spillovers.R.

Input : data/raw/alp_crosswalk/ALP_IPC_Patent_v2209_Excl_Service.zip (ISIC_Rev4/ipc4_to_isic_rev4_4_excl_service.txt)
        data/processed/official_ipc_panels/ru_domestic_subclass_year_official.csv, concord_hs_isic4.csv,
        ru_imports_hs6.parquet, eu_ban_hs07.csv
Output: data/processed/isic4_panel/isic4_year_patents.csv   isic4, year, n
        data/processed/isic4_panel/isic4_ban_coverage.csv   isic4, group3, division, coverage, west_imports, n_hs,
                                                           rest_group, n_group, rest_division, n_division
"""
import io
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "isic4_panel"
ALP = ROOT / "data" / "raw" / "alp_crosswalk" / "ALP_IPC_Patent_v2209_Excl_Service.zip"
MEMBER = "ALP_IPC_excl_service/ISIC_Rev4/ipc4_to_isic_rev4_4_excl_service.txt"


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def rest(cov, key):
    """import-weighted coverage of the other classes with the same key (NaN if the class is alone)"""
    g = cov.groupby(key)[["num", "den"]].transform("sum")
    n = cov.groupby(key).isic4.transform("size")
    out = (g.num - cov.num) / (g.den - cov.den)
    return out.where(n > 1), n


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ALP) as z:
        a = pd.read_csv(io.BytesIO(z.read(MEMBER)), dtype={"ipc4": str, "isic_rev4_4": str})
    a = a.rename(columns={"isic_rev4_4": "isic4", "probability_weight": "w"})
    a = a[a.isic4.str[:2].astype(int).between(10, 32) & (a.w > 0)]
    a["w"] = a.w / a.groupby("ipc4").w.transform("sum")

    s = pd.read_csv(ROOT / "data" / "processed" / "official_ipc_panels" / "ru_domestic_subclass_year_official.csv")
    s = s[s.year.between(2005, 2025)]
    share = s[s.subclass.isin(a.ipc4)].n_frac.sum() / s.n_frac.sum()
    print(f"ALP: {a.ipc4.nunique()} subclasses with manufacturing weight, {a.isic4.nunique()} classes; "
          f"share of domestic patents (2005-25) in covered subclasses {share:.3f}")
    p = s.merge(a, left_on="subclass", right_on="ipc4")
    p["n"] = p.n_frac * p.w
    p = p.groupby(["isic4", "year"]).n.sum().reset_index()
    check(abs(p.n.sum() / s[s.subclass.isin(a.ipc4)].n_frac.sum() - 1) < 1e-9, "patents lost in the crosswalk")
    p.to_csv(OUT / "isic4_year_patents.csv", index=False)

    c = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_hs_isic4.csv", dtype=str) \
        .rename(columns={"HS_6d": "hs07", "ISIC4_4d": "isic4"})
    c = c[c.isic4.str.fullmatch(r"\d{4}", na=False)].drop_duplicates()
    c = c[c.isic4.str[:2] != "33"]
    c["k"] = 1 / c.groupby("hs07").isic4.transform("size")
    imp = pd.read_parquet(ROOT / "data" / "processed" / "ru_imports" / "ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
    W = imp[(imp.group == "west") & imp.year.between(2019, 2021) & imp.hs07.str[:2].astype(int).between(28, 97)] \
        .groupby("hs07").v.mean().rename("W").reset_index()
    ban = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
    b = ban[(ban.list == "eu2022") & (ban.version <= "20231231")]
    b = b[b.version == b.version.max()][["hs07", "share"]]
    x = W.merge(c, on="hs07").merge(b, on="hs07", how="left").fillna({"share": 0})
    x["den"] = x.k * x.W
    cov = x.assign(num=x.den * x.share).groupby("isic4").agg(num=("num", "sum"), den=("den", "sum"),
                                                              n_hs=("hs07", "nunique")).reset_index()
    cov = cov[cov.isic4.str[:2].astype(int).between(10, 32) & (cov.den > 0)]
    cov["group3"], cov["division"] = cov.isic4.str[:3], cov.isic4.str[:2]
    cov["coverage"] = cov.num / cov.den
    cov["rest_group"], cov["n_group"] = rest(cov, "group3")
    cov["rest_division"], cov["n_division"] = rest(cov, "division")
    out = cov.rename(columns={"den": "west_imports"})[["isic4", "group3", "division", "coverage", "west_imports", "n_hs",
                                                        "rest_group", "n_group", "rest_division", "n_division"]]
    check(out.coverage.between(0, 1).all(), "coverage outside [0, 1]")
    out.to_csv(OUT / "isic4_ban_coverage.csv", index=False)

    pre = p[p.year.between(2015, 2019)].groupby("isic4").n.mean()
    o = out.assign(pat=out.isic4.map(pre))
    keep = o[o.pat >= 10]
    print(f"classes with imports: {len(out)}; with >= 10 patents/yr (2015-19): {len(keep)}; of these with a sibling in "
          f"their 3-digit group: {keep.rest_group.notna().sum()}")
    print(f"corr(own, rest of group) {keep.coverage.corr(keep.rest_group):.2f}; "
          f"corr(own, rest of division) {keep.coverage.corr(keep.rest_division):.2f}")


if __name__ == "__main__":
    main()
