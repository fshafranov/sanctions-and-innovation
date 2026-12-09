"""132_explore_ministry_holders.py: holder x year panel for the ministry test (MT1, 9 Dec 2026; research-state next
step 1, user go-ahead 9 Dec): do organisations supervised by the federal Ministry of Health (Минздрав России) patent
more after 2022 than comparable organisations under other supervisors?

Population: domestic inventions by filing year with a state university or research institute as first holder
(process_holder_ownership.py: holder_type university / research, own = state from the legal form, rule HN2), filings
2012-2024 (2025 truncated by the grant lag).
Holder key (rule MT-K): holder_names.core() of the name, cut before the supervisor phrase ("министерства ...",
"минздрава ...", "федерального ... агентства", "федеральной службы ...", "департамента/комитета здравоохранения"), then
generic words dropped (legal-form words such as федеральное, государственное, бюджетное, учреждение, высшего
образования; "им"/"имени"; the prefix "национальный медицинский исследовательский центр/комплекс" added when a body
became a national medical research centre, NMIC), so that a body keeps one key when its legal form, ministry phrase or
NMIC status changes. Bodies renamed in substance (e.g. an institute turned into an NMIC under a new name) still get
new keys.
Supervisor (rule MT-S), from all of a key's patents (majority, so that a few mistyped names do not decide):
  moh        at least half of the key's patents name the federal Ministry of Health ("министерства здравоохранения российской федерации",
             "минздрава россии", earlier "министерства здравоохранения и социального развития российской федерации")
  med_other  not moh, and at least half of the key's patents have a medical word in the name (rule QD-M of 120_explore_q1_drivers.py): Federal
             Medical-Biological Agency (FMBA), Rospotrebnadzor institutes, Academy of Sciences medical institutes,
             regional and Moscow health departments' hospitals and institutes, other medical bodies
  other      the remaining state universities and research institutes
Sample (rule MT-P): keys with at least one patent filed 2015-2021 (active before the war), all years 2012-2024 kept
with zeros.
Outcomes per key x year: patents (whole count, first holder), health (fractional part in WIPO fields 13-16, 18),
nonhealth (patents - health).

Output: empirics/08_what_grew_and_why/tables/ministry_holder_year.csv (key, group, holder_type, year, patents, health,
        nonhealth)
        empirics/08_what_grew_and_why/tables/ministry_holders.csv (key, group, holder_type, name variant with most
        patents, patents 2015-21 and 2022-24)
        empirics/08_what_grew_and_why/tables/ministry_group_year.csv (group, year, holders, patents, health, nonhealth)
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"
sys.path.insert(0, str(ROOT / "data" / "scripts" / "processing"))
from holder_names import core  # noqa: E402

HEALTH = {13, 14, 15, 16, 18}
MOH = re.compile(r"министерства здравоохранения российской федерации|минздрава россии|минздрава рф|"
                 r"министерства здравоохранения рф|министерства здравоохранения и социального развития российской")
MED = re.compile(r"медицин|здравоохран|клиник|больниц|онколог|кардиолог|хирург|фармац|педиатр|стоматолог|эндокрин|"
                 r"психиатр|трансплант|гематолог|офтальмолог|травматолог|нейрохирург|акушер|перинатал|радиолог|фтизи|"
                 r"туберкул|инфекц|эпидеми|вакцин|санитар")
GENERIC = re.compile(r"\b(федеральн\w*|государственн\w*|бюджетн\w*|автономн\w*|казенн\w*|образовательн\w*|учреждени\w*|"
                     r"высшего|профессионального|образования|дополнительного|научное|науки|им|имени|военное)\b")
NMIC = re.compile(r"\bнациональн\w* медицинск\w* (исследовательск\w* )?(центр|комплекс)\b")
CUT = re.compile(r"\b(министерства|минздрава|минздравсоцразвития|минобрнауки|федерального медико|федерального агентства|"
                 r"федеральной службы|департамента здравоохранения|комитета здравоохранения)\b.*$")


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def key(name):
    k = CUT.sub("", core(name))
    k = GENERIC.sub(" ", NMIC.sub(" ", k))
    return re.sub(r"\s+", " ", k).strip()


def main():
    d = pd.read_parquet(ROOT / "data" / "processed" / "holder_ownership" / "domestic_patents.parquet")
    d = d[d.holder_type.isin(["university", "research"]) & (d.own == "state") & d.year.between(2012, 2024)].copy()
    d["key"] = d.holder1.map(key)
    check((d.key == "").mean() < 0.001, "empty holder keys")
    low = d.holder1.str.lower().str.replace("ё", "е")
    d["is_moh"] = low.str.contains(MOH)
    d["is_med"] = low.str.contains(MED)
    k = d.groupby("key").agg(moh=("is_moh", "mean"), med=("is_med", "mean"),
                             holder_type=("holder_type", lambda s: s.mode().iloc[0]))
    k["group"] = "other"
    k.loc[k.med >= 0.5, "group"] = "med_other"
    k.loc[k.moh >= 0.5, "group"] = "moh"
    print(f"keys with a minority of Ministry of Health names (0 < share < 0.5): {((k.moh > 0) & (k.moh < 0.5)).sum()}")
    d = d.merge(k[["group"]], left_on="key", right_index=True)
    d = d.drop(columns="holder_type").merge(k[["holder_type"]], left_on="key", right_index=True)
    d["health"] = d.fields.map(lambda f: sum(int(x) in HEALTH for x in f) / len(f) if len(f) else 0.0)

    active = d[d.year.between(2015, 2021)].key.unique()
    d = d[d.key.isin(active)]
    y = d.groupby(["key", "year"]).agg(patents=("reg_no", "size"), health=("health", "sum"))
    full = pd.MultiIndex.from_product([sorted(d.key.unique()), range(2012, 2025)], names=["key", "year"])
    y = y.reindex(full, fill_value=0).reset_index()
    y["nonhealth"] = y.patents - y.health
    y = y.merge(k[["group", "holder_type"]], left_on="key", right_index=True)
    y = y[["key", "group", "holder_type", "year", "patents", "health", "nonhealth"]]
    check(abs(y.patents.sum() - len(d)) < 1e-6, "panel total differs from patent count")
    y.to_csv(TAB / "ministry_holder_year.csv", index=False)

    nm = d.groupby(["key", "holder1"]).size().rename("n").reset_index().sort_values("n").drop_duplicates("key", keep="last")
    h = (k.loc[d.key.unique(), ["group", "holder_type"]]
         .join(nm.set_index("key").holder1.rename("name"))
         .join(d[d.year.between(2015, 2021)].groupby("key").size().rename("patents_2015_21"))
         .join(d[d.year.between(2022, 2024)].groupby("key").size().rename("patents_2022_24")).fillna({"patents_2022_24": 0}))
    h.reset_index().sort_values(["group", "patents_2015_21"], ascending=[True, False]).to_csv(TAB / "ministry_holders.csv", index=False)

    g = y.groupby(["group", "year"]).agg(holders=("key", "nunique"), patents=("patents", "sum"), health=("health", "sum"),
                                         nonhealth=("nonhealth", "sum")).reset_index()
    g.to_csv(TAB / "ministry_group_year.csv", index=False)
    print(h.groupby(["group", "holder_type"]).agg(holders=("name", "size"), p15_21=("patents_2015_21", "sum"),
                                                 p22_24=("patents_2022_24", "sum")).to_string())
    print(g.pivot(index="year", columns="group", values="patents").to_string())
    print(g.pivot(index="year", columns="group", values="health").round(0).to_string())


if __name__ == "__main__":
    main()
