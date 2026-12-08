"""All parsed national ban lists (EU, US, UK, Japan, Korea, Taiwan; export and import bans) on one product scale:
the share of each HS 2007 6-digit product that a country bans, by version date. Built from the official texts only;
the Egorov et al. data are not used (they are a cross-check, data/scripts/checks/check_sanction_lists_egorov.py).

Input : data/clean/sanctions_lists/{eu,us,uk,jp,kr,tw}_ban_codes.csv  (clean_eu_import_bans.py, clean_us_sanctions.py,
        clean_uk_sanctions.py, clean_jp_sanctions.py, clean_kr_tw_sanctions.py)
        data/clean/concordances/concord_hsvintage_hs07.csv               (clean_concordances.R)
Output: data/processed/sanction_lists/ban_hs07.csv  country, flow, version, hs07, share, ex_only

Rules (L1-L2)
  L1 a code covers every national tariff line starting with its first min(length, 6) digits (rule B2); share = banned
     source codes / all source codes of the HS07 product; ex_only = banned only through "ex" (partial) codes.
  L2 HS vintage of the codes by version date, as rule B3: HS2012 before 2017, HS2017 2017-2021, HS2022 from 2022.
     Same rule for every country (the US supplements cite the 2023 HTS, i.e. HS2022).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "data" / "clean" / "sanctions_lists"
OUT = ROOT / "data" / "processed" / "sanction_lists" / "ban_hs07.csv"


def vintage(date):
    return "HS2012" if date < "20170101" else ("HS2017" if date < "20220101" else "HS2022")


def main():
    conc = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_hsvintage_hs07.csv", dtype=str)
    conc["n_src"] = conc.groupby(["vintage", "hs07"]).src.transform("size")
    codes = pd.concat([pd.read_csv(SRC / f"{c}_ban_codes.csv", dtype={"version": str, "code": str})
                       for c in ["eu", "us", "uk", "jp", "kr", "tw"]])
    res = []
    for (cty, flow, ver), g in codes.groupby(["country", "flow", "version"]):
        c = conc[conc.vintage == vintage(ver)]
        g = g.assign(pre=g.code.str[:6])
        hits = [c[c.src.str.startswith(pre)][["src"]].assign(ex=ex) for pre, ex in g.groupby("pre").ex.all().items()]
        h = pd.concat(hits).groupby("src").ex.all().reset_index()
        m = c.merge(h, on="src")
        agg = m.groupby("hs07").agg(n_ban=("src", "nunique"), n_src=("n_src", "first"), ex_only=("ex", "all"))
        agg["share"] = agg.n_ban / agg.n_src
        res.append(agg.reset_index().assign(country=cty, flow=flow, version=ver)[
            ["country", "flow", "version", "hs07", "share", "ex_only"]])
    r = pd.concat(res)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r.to_csv(OUT, index=False)
    s = r.groupby(["country", "flow", "version"]).agg(hs07=("hs07", "size"), share_sum=("share", "sum")).round(0)
    print(s.to_string())


if __name__ == "__main__":
    main()
