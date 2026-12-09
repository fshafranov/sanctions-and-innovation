"""130_explore_treatment_areas.py: which medical areas do the new treatment and diagnosis method patents come from,
and is war medicine visible (HT2, 9 Dec 2026; user question: what kind of treatments are those?). Descriptive.

Sample and types as 128_explore_health_patent_types.py (its classify() is reused): granted domestic inventions in
the health fields (WIPO 13-16, 18), fractional health weight, filings 2012-2024; kept are treatment methods (with a
drug or procedural) and diagnosis methods.

Medical area from the Russian title: keyword stems per area, the earliest match in the title wins; short stems carry
a word boundary so that they do not match inside other words (e.g. "НОС" inside "ДИАГНОСТИКА", "РАНЕН" inside
"УСТРАНЕНИЕ"). No match -> unclassified (~20% of treatment, ~24% of diagnosis titles in 2023-24).
War-related terms (a title can count under several): gunshot or blast injury, amputation or stump, burn, other
wound, rehabilitation, post-traumatic stress.

Output: empirics/08_what_grew_and_why/tables/treat_area_year.csv (app_year, group treatment/diagnosis, area,
        holder_type, patents)
        empirics/08_what_grew_and_why/tables/treat_war_terms_year.csv (app_year, term, patents; treatment and diagnosis
        methods together)
        empirics/08_what_grew_and_why/tables/treat_top_holders.csv (first holder, treatment methods per year 2018-21
        and 2023-24, change; the 30 largest increases)
"""
import importlib.util
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
TAB = HERE.parent / "tables"
sys.dont_write_bytecode = True  # no __pycache__ in scripts/ (make_topic_readmes.py reads every file there)
sp = importlib.util.spec_from_file_location("ht", HERE / "128_explore_health_patent_types.py")
ht = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ht)

AREAS = {  # earliest match in the title wins
    "veterinary": r"КОРОВ|ТЕЛЯТ|ТЕЛОК|СВИН|ПОРОСЯТ|ПТИЦ|ЦЫПЛЯТ|КУР[- ]|СОБАК|КОШЕК|ЖИВОТН|ЛОШАД|ОВЕЦ|КРС|ПЧЕЛ|РЫБ",
    "dentistry, jaw": r"ЗУБ|ПАРОДОНТ|ЧЕЛЮСТ|СТОМАТОЛ|ДЕСН|ЭНДОДОНТ|КОРНЕВ|ПУЛЬП|КАРИЕС|ОККЛЮЗ|ПОЛОСТИ РТА|ДЕНТАЛ",
    "eye": r"ГЛАЗ|РЕТИН|СЕТЧАТК|КАТАРАКТ|ГЛАУКОМ|РОГОВИЦ|ХРУСТАЛИК|МИОП|КЕРАТ|ОФТАЛЬМ|СТЕКЛОВИД|ВЕК |ВЕКА|ЗРИТ|МАКУЛ|"
           r"ИНТРАОКУЛЯР|ЭПИРЕТИН|КОСОГЛАЗ|АМБЛИОП",
    "cancer": r"\bРАК|ОПУХОЛ|ОНКОЛ|КАРЦИНОМ|САРКОМ|МЕТАСТАЗ|ЛИМФОМ|ЛЕЙКОЗ|МЕЛАНОМ|НОВООБРАЗ|ГЛИОМ|МИЕЛОМ|ЛУЧЕВ|ХИМИОТЕРАП",
    "heart, vessels": r"СЕРДЦ|КОРОНАР|АОРТ|ИНФАРКТ|АРИТМ|ФИБРИЛЛЯЦ|КЛАПАН|АРТЕРИ|\bВЕН[ЫОЕ ]|СОСУД|АНЕВРИЗМ|ГИПЕРТЕНЗ|"
                      r"ИШЕМИ|ТРОМБ|АТЕРОСКЛЕР|ВАРИКОЗ",
    "bones, joints, spine": r"ПЕРЕЛОМ|СУСТАВ|\bКОСТ|ПОЗВОНО|ПОЗВОНК|ОСТЕО|АРТРОЗ|АРТРИТ|СКОЛИОЗ|СУХОЖИЛ|СВЯЗОК|МЕНИСК|"
                            r"ЭНДОПРОТЕЗ|БЕДР|ГОЛЕН|СТОП|КИСТ[ИЬ] |ПЛЕЧ|КОЛЕН|\bТАЗ",
    "pregnancy, gynaecology": r"БЕРЕМЕН|МАТК|\bРОДО|\bРОДОВ|ПЛОД|ЯИЧНИК|ЭНДОМЕТРИ|ГИНЕКОЛ|ПЛАЦЕНТ|БЕСПЛОД|\bЭКО\b|"
                              r"ПРЕЭКЛАМП|НОВОРОЖД|МОЛОЧН[ОЙ]{2} ЖЕЛЕЗ|ВЛАГАЛИЩ|ШЕЙКИ",
    "brain, nerves, mind": r"ИНСУЛЬТ|МОЗГ|НЕРВ|НЕВРОЛОГ|ЭПИЛЕП|ДЕПРЕС|ПСИХИ|ДЕМЕНЦ|ПАРКИНСОН|КОГНИТИВ|ЧЕРЕПН|ТРЕВОЖ|ШИЗОФР|"
                           r"НЕЙРО|АЛКОГОЛ|НАРКОТ|ВЫГОРАН|ЦЕРЕБРАЛ",
    "lungs, infections": r"ЛЕГК|ПНЕВМОН|COVID|КОРОНАВИРУС|ТУБЕРКУЛ|БРОНХ|АСТМ|ПЛЕВР|СЕПСИС|ИНФЕКЦ|ВИРУС|БАКТЕР|ГРИПП|ВИЧ|"
                         r"ГЕПАТИТ",
    "abdomen, digestive": r"ЖЕЛУД|КИШ|ПЕЧЕН|ЖЕЛЧ|ПОДЖЕЛУД|ПАНКРЕАТ|ГРЫЖ|ПИЩЕВОД|ТОЛСТ|ПРЯМ|АППЕНД|ПЕРИТОН|БРЮШ|ХОЛЕЦИСТ|"
                          r"ГЕМОРР|АНАЛ|ДУОДЕН",
    "kidney, urology": r"ПОЧК|МОЧЕВ|ПРОСТАТ|ПРЕДСТАТЕЛЬН|УРОЛОГ|УРЕТР|МОЧЕТОЧ|НЕФР|ЭРЕКТ",
    "ear, nose, throat": r"\bУХ[АО]|\bНОС|ГОРТАН|ГЛОТК|ТРАХЕ|МИНДАЛ|СИНУС|ГАЙМОР|ОТИТ|СЛУХ|\bЛОР\b|ТИМПАН",
    "skin, wounds, plastic": r"КОЖ|\bРАН[ЫЕ ]|РАНЕВ|ОЖОГ|РУБЦ|ДЕРМАТ|ПСОРИАЗ|ЯЗВ|\bЛИЦ|МЯГКИХ ТКАН|ДЕФЕКТ|ТРОФИЧ|ПРОЛЕЖ|"
                             r"ВОЛОС",
    "metabolism, endocrine": r"ДИАБЕТ|ОЖИРЕН|ЩИТОВИД|ИНСУЛИН|МЕТАБОЛ|ГЛИКЕМ",
}
WAR = {"gunshot or blast injury": r"ОГНЕСТРЕЛ|МИННО-ВЗРЫВ|ВЗРЫВН|БОЕВ[ОЫА]|\bРАНЕН|ОСКОЛОЧН",
       "amputation or stump": r"АМПУТАЦ|КУЛЬТ[ИЯЬ]|КУЛЬТЕЙ|ЭКЗОПРОТЕЗ",
       "burn": r"ОЖОГ",
       "other wound": r"\bРАН[ЫЕАУ ]|РАНЕВ",
       "rehabilitation": r"РЕАБИЛИТ",
       "post-traumatic stress": r"ПОСТТРАВМ|СТРЕСС"}


def area(title):
    t = re.sub(r"\s+", " ", str(title).upper().replace("Ё", "Е"))
    best, pos = "unclassified", len(t) + 1
    for a, p in AREAS.items():
        m = re.search(p, t)
        if m and m.start() < pos:
            best, pos = a, m.start()
    return best


def main():
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["reg_no", "app_year", "fields", "holder_type"])
    q["reg_no"] = q.reg_no.str.lstrip("﻿")
    b = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet",
                        columns=["reg_no", "title_ru", "ipc_sub", "holders"])
    m = q.merge(b, on="reg_no", how="left", validate="1:1")
    m = m[m.app_year.between(2012, 2024) & (m.fields.map(len) > 0)].copy()
    m["w"] = m.fields.map(lambda f: sum(int(x) in ht.HEALTH for x in f) / len(f))
    m = m[m.w > 0].copy()
    m["type"] = [ht.classify(t, s) for t, s in zip(m.title_ru, m.ipc_sub)]
    m = m[m.type.str.startswith("treatment") | (m.type == "diagnosis method")].copy()
    m["group"] = m.type.where(m.type == "diagnosis method", "treatment method").str.replace(" method", "")
    m["area"] = m.title_ru.map(area)
    T = m.title_ru.str.upper().str.replace("Ё", "Е")

    a = m.groupby(["app_year", "group", "area", "holder_type"], as_index=False).w.sum().rename(columns={"w": "patents"})
    a.to_csv(TAB / "treat_area_year.csv", index=False)
    recent = a[a.app_year >= 2023]
    for g in ["treatment", "diagnosis"]:
        r = recent[recent.group == g]
        u = r.patents[r.area == "unclassified"].sum() / r.patents.sum()
        print(f"{g}: unclassified share 2023-24 {u:.2f}")
        assert u < 0.3, "too many unclassified titles"

    w = pd.concat([m[T.str.contains(p, regex=True)].groupby("app_year").w.sum().rename("patents").reset_index()
                   .assign(term=k) for k, p in WAR.items()])
    w = (w.set_index(["term", "app_year"]).patents
         .reindex(pd.MultiIndex.from_product([list(WAR), range(2012, 2025)], names=["term", "app_year"]), fill_value=0)
         .reset_index())
    w.to_csv(TAB / "treat_war_terms_year.csv", index=False)
    print(w.pivot(index="app_year", columns="term", values="patents").round(0).to_string())

    tr = m[m.group == "treatment"].assign(holder=lambda d: d.holders.map(lambda l: l[0] if len(l) else ""))
    h = pd.DataFrame({"per_year_2018_21": tr[tr.app_year.between(2018, 2021)].groupby("holder").w.sum() / 4,
                      "per_year_2023_24": tr[tr.app_year.between(2023, 2024)].groupby("holder").w.sum() / 2}).fillna(0)
    h["change"] = h.per_year_2023_24 - h.per_year_2018_21
    h = h.sort_values("change", ascending=False).head(30).reset_index().rename(columns={"index": "holder"})
    h.to_csv(TAB / "treat_top_holders.csv", index=False)


if __name__ == "__main__":
    main()
