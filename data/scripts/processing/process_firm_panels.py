"""Field x year panels of Russian domestic invention patents by holder group, for the firm channel (FC1, 30 Nov 2026;
user request: is the main effect present among firms, where import bans should bite through inputs?).

Input : data/processed/patent_quality/ru_domestic_patent_quality.parquet (domestic inventions, mass filers dropped,
        official IPC fields, holder type of the first holder; the main-test population)
        data/clean/rospatent/rospatent_inventions.parquet (first holder name)
Output: data/processed/firm_panels/field_year_groups.csv  group, field, year, n (fractional over fields)
Groups (first holder):
  firms_all        holder type firm
  firms_estab      firms with >= 1 patent filed 2012-2016 (same normalised name), filing years 2017-2025 only
  firms_large      firms with >= 10 patents filed 2012-2016, filing years 2017-2025 only
  firms_other      firms without a patent filed 2012-2016, filing years 2017-2025 only
  nonfirm          universities, research institutes, individuals
Firm groups are defined on 2012-2016, before the panel they enter (2017-2025), so membership does not depend on the
pre-period used in the estimates (a 2017-21 definition would make every pre-period filer an incumbent by construction).
Names are normalised (upper case, ё -> е, quotes and punctuation removed, legal-form words dropped) so that "АО" and
"ОАО" versions of one firm match. Filing years 2015-2025. Checks: group totals by year printed.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "firm_panels"
FORMS = r"\b(ОБЩЕСТВО С ОГРАНИЧЕННОЙ ОТВЕТСТВЕННОСТЬЮ|ПУБЛИЧНОЕ АКЦИОНЕРНОЕ ОБЩЕСТВО|ОТКРЫТОЕ АКЦИОНЕРНОЕ ОБЩЕСТВО|" \
        r"ЗАКРЫТОЕ АКЦИОНЕРНОЕ ОБЩЕСТВО|НЕПУБЛИЧНОЕ АКЦИОНЕРНОЕ ОБЩЕСТВО|АКЦИОНЕРНОЕ ОБЩЕСТВО|ООО|ПАО|ОАО|ЗАО|АО|НАО)\b"


def norm(s):
    s = str(s or "").upper().replace("Ё", "Е")
    s = re.sub(r"\(\s*[A-Z]{2}\s*\)\s*$", "", s)
    s = re.sub(FORMS, " ", s)
    s = re.sub(r"[^А-ЯA-Z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["reg_no", "app_year", "holder_type", "fields"])
    q["reg_no"] = q.reg_no.str.lstrip("﻿")
    reg = pd.read_parquet(ROOT / "data" / "clean" / "rospatent" / "rospatent_inventions.parquet", columns=["reg_no", "holder1"])
    reg["reg_no"] = reg.reg_no.astype(str).str.replace("﻿", "")
    d = q[q.app_year.between(2012, 2025)].merge(reg, on="reg_no", how="left", validate="1:1")
    assert d.holder1.notna().mean() > 0.99
    d["name"] = d.holder1.map(norm)
    f = d[d.holder_type == "firm"]
    prior = f[f.app_year.between(2012, 2016)].groupby("name").size()
    f15, f17 = f[f.app_year >= 2015], f[f.app_year >= 2017]
    groups = {
        "firms_all": f15,
        "firms_estab": f17[f17.name.isin(prior.index)],
        "firms_large": f17[f17.name.isin(prior[prior >= 10].index)],
        "firms_other": f17[~f17.name.isin(prior.index)],
        "nonfirm": d[(d.app_year >= 2015) & d.holder_type.isin(["university", "research", "individual"])],
    }
    out = []
    for g, x in groups.items():
        e = x[["app_year", "fields"]].explode("fields").dropna()
        e["n"] = 1 / x.fields.str.len().reindex(e.index)
        out.append(e.groupby(["fields", "app_year"]).n.sum().rename_axis(["field", "year"]).reset_index().assign(group=g))
    p = pd.concat(out)
    p["year"] = p.year.astype(int)
    OUT.mkdir(parents=True, exist_ok=True)
    p[["group", "field", "year", "n"]].to_csv(OUT / "field_year_groups.csv", index=False)
    print(f"firms with a patent 2012-16: {len(prior)}, of which >= 10 patents: {(prior >= 10).sum()}")
    print(p.groupby(["year", "group"]).n.sum().unstack().round(0).to_string())


if __name__ == "__main__":
    main()
