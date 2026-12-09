"""Who drives patenting in the least-covered fields (Q1), which carry most of the main coefficient? (QD1, 9 Dec 2026;
user request: more investigation of the Q1 issue, who drives the results there). Descriptive tables; the
coefficient decomposition is in 121_robust_q1_drivers.R.

Q1 = the least-covered quartile of the 35 WIPO fields by end-2023 EU ban coverage (manuf, eu2022), separately for
each map: industry (main), product-name (text), ALP (Lybbert-Zolas) - as 104_robust_three_maps.R.
Patents: domestic inventions by filing year (process_holder_ownership.py; the official field panel's population),
fractional over a patent's distinct fields; a patent's Q1 part = its weight in Q1 fields.
Holder groups (mutually exclusive, first holder): universities and research institutes split into medical / other
(rule QD-M: the name contains a medical word - медицин, здравоохран, клиник, больниц, онколог, кардиолог, хирург,
фармац, педиатр, стоматолог, эндокрин, психиатр, трансплант, гематолог, офтальмолог, травматолог, нейрохирург,
акушер, перинатал, радиолог, фтизи, туберкул, инфекц, эпидеми, вакцин, санитар); firms by ownership from the legal
form (state, JSC, private; rule HN2); individuals.

Output: empirics/08_what_grew_and_why/tables/
  q1_fields.csv            map, field, field_en, coverage, q1
  q1_group_year.csv        map, area (Q1 / rest), group, year, patents
  q1_top_holders.csv       map, holder, group, patents per year 2015-2025 in Q1 (the 25 largest Q1 holders 2022-25)
  q1_concentration.csv     map, area, year, patents, top10_share, top50_share, holders
  q1_field_year_group.csv  map, field, year, group, patents (for the coefficient decomposition)
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"
MED = re.compile(r"медицин|здравоохран|клиник|больниц|онколог|кардиолог|хирург|фармац|педиатр|стоматолог|эндокрин|"
                 r"психиатр|трансплант|гематолог|офтальмолог|травматолог|нейрохирург|акушер|перинатал|радиолог|фтизи|"
                 r"туберкул|инфекц|эпидеми|вакцин|санитар")
YEARS = range(2015, 2026)


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


cov = pd.concat([pd.read_csv(ROOT / "data/processed/ban_coverage/field_ban_coverage.csv"),
                 pd.read_csv(ROOT / "data/processed/ban_coverage/field_ban_coverage_alp.csv")])
cov = cov[(cov["sample"] == "manuf") & (cov.event == "eu2022") & (cov.year == 2023)]
cov["q1"] = cov.groupby("map").coverage.transform(lambda c: c <= c.quantile(0.25))
check(cov.groupby("map").size().eq(35).all(), "coverage: not 35 fields per map")
q1 = cov[["map", "field", "field_en", "coverage", "q1"]].sort_values(["map", "coverage"])
q1.to_csv(TAB / "q1_fields.csv", index=False)
for mp, g in q1[q1.q1].groupby("map"):
    print(f"Q1 {mp}: " + ", ".join(f"{f} {n}" for f, n in zip(g.field, g.field_en)))

d = pd.read_parquet(ROOT / "data/processed/holder_ownership/domestic_patents.parquet")
d = d[d.year.isin(YEARS) & d.holder_type.isin(["university", "research", "firm", "individual"])].copy()
med = d.holder1.fillna("").str.lower().str.contains(MED)
d["group"] = "individuals"
d.loc[d.holder_type == "university", "group"] = "universities: " + med.map({True: "medical", False: "other"})
d.loc[d.holder_type == "research", "group"] = "research institutes: " + med.map({True: "medical", False: "other"})
for o, lab in [("state", "state"), ("jsc", "JSC"), ("private", "private"), ("unknown", "private")]:
    d.loc[(d.holder_type == "firm") & (d.own == o), "group"] = "firms: " + lab
d["holder"] = d.holder1.fillna("").str.lower().str.replace("ё", "е").str.replace(r"[«»“”„\"']", "", regex=True) \
    .str.replace(r"\s+", " ", regex=True).str.strip()
x = d[["reg_no", "year", "group", "holder", "fields"]].explode("fields").dropna(subset=["fields"])
x["w"] = 1 / d.fields.str.len().reindex(x.index)
x["field"] = x.fields.astype(int)

fy, gy, top, conc = [], [], [], []
for mp in ["industry", "text", "alp"]:
    s = set(q1.loc[(q1["map"] == mp) & q1.q1, "field"])
    y = x.assign(area=x.field.isin(s).map({True: "Q1", False: "rest"}))
    gy.append(y.groupby(["area", "group", "year"]).w.sum().rename("patents").reset_index().assign(map=mp))
    fy.append(y.groupby(["field", "year", "group"]).w.sum().rename("patents").reset_index().assign(map=mp))
    hq = y[y.area == "Q1"].groupby(["holder", "group", "year"]).w.sum().unstack("year", fill_value=0)
    big = hq[[c for c in hq.columns if c >= 2022]].sum(axis=1).nlargest(25).index
    top.append(hq.loc[big].reset_index().assign(map=mp))
    for (a, yr), g in y.groupby(["area", "year"]):
        h = g.groupby("holder").w.sum().sort_values(ascending=False)
        conc.append(dict(map=mp, area=a, year=yr, patents=h.sum(), top10_share=h.head(10).sum() / h.sum(),
                         top50_share=h.head(50).sum() / h.sum(), holders=len(h)))
gy = pd.concat(gy); fy = pd.concat(fy)
check(abs(gy[gy["map"] == "industry"].patents.sum() - x.w.sum()) < 1e-6, "group totals do not add up")
gy.to_csv(TAB / "q1_group_year.csv", index=False)
fy.to_csv(TAB / "q1_field_year_group.csv", index=False)
pd.concat(top).to_csv(TAB / "q1_top_holders.csv", index=False)
pd.DataFrame(conc).to_csv(TAB / "q1_concentration.csv", index=False)

t = gy[gy["map"] == "industry"].pivot_table(index=["area", "group"], columns="year", values="patents").round(0)
print(t.to_string())
