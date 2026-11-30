"""Quality measures for Ukrainian domestic inventions and utility models (UQ1, 28 Nov 2026; user request: replicate
the Russian analyses for Ukraine to see changes associated with the war alone). Counterpart of
process_patent_quality.py (Q1); definitions as there unless stated.

Population: ua_domestic_records.parquet (process_ua_panels.py, UA1/UA3): domestic, published, filing years 2005-2025.
Measures per record:
  bwd_pat      patent references in the search report (I_56). A reference is a patent document when its text starts
               with a two-letter office code (optionally after "Заявка"); else, or when its category is 3, it is
               non-patent literature. The category code G is not used for offices: some foreign documents carry G=1.
  npl_any      cites any non-patent literature
  bwd_foreign  share of patent references to offices other than UA and SU
  bwd_ru       share to RU (Russian Federation); bwd_su share to SU (Soviet Union); bwd_west share to 2022-coalition
               offices plus EP; bwd_cn share to CN
  scope        distinct IPC subclasses; team = listed inventors (I_72), at least 1
  n_claims, first_claim_words   claims and words in the first claim (clean_ua_sis.py); granted inventions and
               registered utility models only
  newcomb      a pair of IPC subclasses that no Ukrainian record (any applicant, inventions and utility models, filed
               from 2000) combined in an earlier filing year, counting only subclasses used before 2010 (as Q1j')
Search reports exist mainly for inventions (utility models are registered without examination); invention references
cover 61% of 2023 filings and 25% of 2024 filings (examination lag), so invention citation measures end with 2023.
Forward citations are not built: Ukrainian examination takes years, so they are unobservable for wartime filings.
Output: data/processed/ua_patent_quality/ua_patent_quality.parquet (one row per record)
        data/processed/ua_patent_quality/ua_quality_period_means.csv (obj_type x half-year means, 2015H1-2025H1, with
            the share of records that carry each measure)
"""
import importlib.util
import re
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "ua_patent_quality"
sp = importlib.util.spec_from_file_location("cr", ROOT / "data" / "scripts" / "cleaning" / "clean_rospatent.py")
cr = importlib.util.module_from_spec(sp)
sp.loader.exec_module(cr)
WEST = cr.COALITION | {"EP"}
OFFICE = re.compile(r"^\s*(?:Заявка\s+|заявка\s+)?([A-Z]{2})[\s\-]*[\da-zA-Z]")


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def refs(cites):
    offices, npl = [], False
    for x in cites if cites is not None else []:
        g, _, t = x.partition("|")
        m = OFFICE.match(t)
        if g == "3" or not m:
            npl = True
        else:
            offices.append(m.group(1))
    return offices, npl


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = pd.read_parquet(ROOT / "data" / "processed" / "ua_panels" / "ua_domestic_records.parquet")
    r = [refs(c) for c in d.cites]
    d["has_report"] = d.cites.str.len() > 0
    d["bwd_pat"] = [len(o) for o, _ in r]
    d["npl_any"] = [float(n) for _, n in r]
    def share(pred):
        return [np.mean([pred(x) for x in o]) if o else np.nan for o, _ in r]
    d["bwd_foreign"] = share(lambda x: x not in ("UA", "SU"))
    d["bwd_ru"] = share(lambda x: x == "RU")
    d["bwd_su"] = share(lambda x: x == "SU")
    d["bwd_west"] = share(lambda x: x in WEST)
    d["bwd_cn"] = share(lambda x: x == "CN")
    for c in ["bwd_pat", "npl_any"]:
        d.loc[~d.has_report, c] = np.nan
    d["scope"] = d.subs.str.len()
    d["team"] = d.inventors.str.len().clip(lower=1)

    # new combinations against all Ukrainian records (any applicant) from 2000, pre-2010 subclasses only
    a = pd.read_parquet(ROOT / "data" / "clean" / "ua_sis" / "ua_sis_records.parquet", columns=["filing_year", "ipc", "has_biblio"])
    a = a[a.has_biblio & a.filing_year.between(2000, 2025)]
    a["subs"] = a.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
    first, first_sub = {}, {}
    for y, ss in zip(a.filing_year.astype(int), a.subs):
        for x in ss:
            first_sub[x] = min(first_sub.get(x, 9999), y)
        for pr in combinations(ss, 2):
            first[pr] = min(first.get(pr, 9999), y)
    old = {x for x, y in first_sub.items() if y < 2010}
    d["newcomb"] = [float(any(first.get(pr) == y for pr in combinations([x for x in ss if x in old], 2)))
                    for y, ss in zip(d.year, d.subs)]
    d.loc[d.year < 2010, "newcomb"] = np.nan

    d["half"] = d.filing_date.dt.year.astype(str) + "H" + np.where(d.filing_date.dt.month <= 6, "1", "2")
    keep = ["obj_type", "app_number", "year", "quarter", "half", "filing_date", "holder_type", "oblast", "oblast_ok", "fields",
            "subs", "has_report", "bwd_pat", "npl_any", "bwd_foreign", "bwd_ru", "bwd_su", "bwd_west", "bwd_cn", "scope",
            "team", "n_claims", "first_claim_words", "newcomb", "fee_years_paid", "lapsed_nonpayment", "inventors", "applicants"]
    d[keep].to_parquet(OUT / "ua_patent_quality.parquet", index=False)
    M = ["has_report", "bwd_pat", "npl_any", "bwd_foreign", "bwd_ru", "bwd_su", "bwd_west", "bwd_cn", "scope", "team",
         "n_claims", "first_claim_words", "newcomb"]
    x = d[(d.half >= "2015H1") & (d.half <= "2025H1")]
    g = x.groupby(["obj_type", "half"])
    pm = g[M].mean().join(g.size().rename("n")).join(g.n_claims.apply(lambda s: s.notna().mean()).rename("share_with_claims"))
    pm.to_csv(OUT / "ua_quality_period_means.csv")
    pd.set_option("display.width", 250)
    for t in ["invention", "utility_model"]:
        print(t); print(pm.loc[t].round(3).to_string())
    check(d.app_number.is_unique or d.duplicated(["obj_type", "app_number"]).sum() == 0, "duplicate records")


if __name__ == "__main__":
    main()
