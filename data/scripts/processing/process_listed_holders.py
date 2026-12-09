"""Russian patent holders matched to Western sanctions and export-control listings, and a holder x year panel of
domestic inventions (EL1, 9 Dec 2026; user request: firm-level check of entity listings, after Zhang, Liu and Liu 2026).

Match (rule EL-M): a holder (first holder of an organisation's domestic invention) belongs to a listed organisation
when the name cores (rule HN1) are equal to one of its Cyrillic aliases. All name variants of one listed organisation
form one unit; any other holder is one unit per name core. Exact matching on cores: name variants that differ in
more than brackets and legal-form words are missed (a lower bound), and an acronym alias can match an unrelated
holder (e.g. "ФИЗТЕХ"); only the first holder is used.

Panel: unit x filing year 2008-2025, inventions (count of patents), with the unit's holder type and ownership (most
patents), main WIPO field (most patents 2008-13), list_year (first year on the US Entity List or SDN, EU or UK list,
from clean_opensanctions.py), status: "dated" (listed with a year), "undated" (listed, year unknown: left out of
treated and comparison groups downstream), "never" (on no Western list).

Input : data/processed/holder_ownership/org_patents.parquet (process_holder_ownership.py),
        data/clean/opensanctions/ru_listed_orgs.csv, ru_listed_aliases.csv (clean_opensanctions.py)
Output: data/processed/listed_holders/holder_matches.csv   holder1, unit, id, listed_name, n_patents
        data/processed/listed_holders/unit_year_panel.csv  unit, year, pat, htype, own, main_field, n_2008_13, status,
                                                           list_year, on_us_el, on_us_sdn, on_eu, on_uk
        data/processed/listed_holders/match_summary.csv    list, listed, matched, patents_2015_21_share
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from holder_names import core  # noqa: E402

OUT = ROOT / "data" / "processed" / "listed_holders"
OUT.mkdir(parents=True, exist_ok=True)
CL = ROOT / "data" / "clean" / "opensanctions"


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


orgs = pd.read_csv(CL / "ru_listed_orgs.csv")
alias = pd.read_csv(CL / "ru_listed_aliases.csv")
p = pd.read_parquet(ROOT / "data/processed/holder_ownership/org_patents.parquet")
p["core"] = p.holder1.map(core)
p = p[p.core.str.len() >= 5]

names = p.groupby(["holder1", "core"]).size().rename("n_patents").reset_index()
m = names.merge(alias[["id", "core"]].drop_duplicates(), on="core", how="left").merge(
    orgs[["id", "name"]].rename(columns={"name": "listed_name"}), on="id", how="left")
check(not m.holder1.duplicated().any(), "a holder name matched two listed organisations")
m["unit"] = m.id.fillna("H:" + m.core)
m[["holder1", "unit", "id", "listed_name", "n_patents"]].sort_values("n_patents", ascending=False) \
    .to_csv(OUT / "holder_matches.csv", index=False)

p = p.merge(m[["holder1", "unit"]], on="holder1")
info = p.groupby("unit").agg(htype=("holder_type", lambda s: s.mode().iat[0]), own=("own", lambda s: s.mode().iat[0]),
                             n_2008_13=("year", lambda y: int((y <= 2013).sum())))
info["main_field"] = p[p.year <= 2013].dropna(subset=["f_first"]).groupby("unit").f_first.agg(lambda s: s.mode().iat[0])
info = info.join(orgs.set_index("id")[["list_year", "undated", "on_us_el", "on_us_sdn", "on_eu", "on_uk"]], how="left")
info["status"] = "never"
info.loc[info.list_year.notna(), "status"] = "dated"
info.loc[info.undated.fillna(False).astype(bool), "status"] = "undated"
info = info.drop(columns="undated")

pan = (p.groupby(["unit", "year"]).size().rename("pat")
       .reindex(pd.MultiIndex.from_product([info.index, range(2008, 2026)], names=["unit", "year"]), fill_value=0)
       .reset_index().join(info, on="unit"))
pan.to_csv(OUT / "unit_year_panel.csv", index=False)

pre = p[p.year.between(2015, 2021)].merge(info[["status"]], left_on="unit", right_index=True)
lst = orgs.set_index("id")
rows = []
for lab in ["us_el", "us_sdn", "eu", "uk"]:
    ids = set(lst.index[lst[f"on_{lab}"]])
    rows.append((lab, len(ids), len(ids & set(m.id.dropna())), pre.unit.isin(ids).mean()))
ids = set(lst.index)
rows.append(("any Western", len(ids), len(ids & set(m.id.dropna())), pre.unit.isin(ids).mean()))
summ = pd.DataFrame(rows, columns=["list", "listed", "matched", "patents_2015_21_share"])
summ.to_csv(OUT / "match_summary.csv", index=False)
print(summ.round(3).to_string(index=False))
print("units:", len(info), "| by status (units with >= 3 patents 2008-13):")
print(info[info.n_2008_13 >= 3].groupby(["status", "own"]).size().unstack(fill_value=0).to_string())
print(info[(info.n_2008_13 >= 3) & (info.status == "dated")].list_year.value_counts().sort_index().to_string())
