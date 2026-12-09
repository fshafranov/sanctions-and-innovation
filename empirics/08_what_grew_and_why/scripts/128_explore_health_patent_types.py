"""128_explore_health_patent_types.py: what kind of health patents grew after 2022? Drugs, devices, treatment or
diagnosis methods, production processes, biological material or food (HT1, 9 Dec 2026; user question: are the new
health patents new drugs, devices or something else?). Descriptive.

Health = WIPO fields 13 medical technology, 14 organic fine chemistry, 15 biotechnology, 16 pharmaceuticals, 18 food
chemistry (as 75_explore_health_growth_sources.py). Fractional: a patent's weight is split equally over its distinct
fields and only the health part counts. Sample: granted domestic invention patents (patent-quality file, as
88_explore_method_patents.py), filing years 2012-2025 (2025 truncated by the grant lag).

Type from the Russian title (Rospatent API biblio), IPC as fallback for products:
  method titles ("Способ ..."): the first keyword after "Способ" decides
    treatment      treatment, surgery, prevention, correction, rehabilitation, reconstruction, anaesthesia ...
    diagnosis      diagnosis, prognosis, assessment, determination, detection, genotyping, choice of treatment ...
    production     obtaining, production, manufacture, preparation, isolation, cultivation, synthesis ...
    other method   none of these (e.g. raising animal productivity, disease models in animals)
  "Применение ..." (use of a substance) counts as drug
  product titles: the first keyword decides
    device         device, apparatus, instrument, implant, prosthesis, catheter, test system ...
    drug           agent, composition, preparation, vaccine, compound, derivative, inhibitor ...
    biological     strain, cell line, primer, antibody, plasmid, culture medium ...
    food or feed   food product, drink, feed additive ...
  IPC decides whether a product is medical: a device title needs a device IPC (A61B/C/F/G/H/J/L/M/N), a drug title
  needs A61K, A61P or C07 (else food if a food IPC A21/A22/A23/C12C/G/H, else other product); titles without a
  keyword go by IPC in the same order (device, drug or compound, food, other).
Treatment methods are split into those with a drug IPC (A61K or A61P) and procedural ones (the rest); production
processes into food (food IPC, no drug IPC) and drug, bio or chemical (the rest).

Output: empirics/08_what_grew_and_why/tables/health_type_year.csv (app_year, field, holder_type, type, patents)
        empirics/08_what_grew_and_why/tables/health_type_change.csv (episode, type, pre and post patents per year, change,
        share of the total change)
        empirics/08_what_grew_and_why/tables/health_type_examples.csv (8 random titles per type, filings 2023-24, seed 1,
        for checking the classification by eye)
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables
HEALTH = {13, 14, 15, 16, 18}
EPISODES = {"war: 2019-21 -> 2023-24": ([2019, 2020, 2021], [2023, 2024]),
            "benchmark: 2015-17 -> 2019-20": ([2015, 2016, 2017], [2019, 2020])}

METHOD = {  # stems searched after "СПОСОБ"; the earliest match in the title wins
    "treatment method": r"ЛЕЧЕН|ХИРУРГ|ОПЕРАЦ|ОПЕРАТИВН|ПРОФИЛАКТ|КОРРЕКЦ|РЕАБИЛИТ|ВОССТАНОВЛ|УСТРАНЕН|ПЛАСТИК|"
                        r"РЕКОНСТРУК|РЕЗЕКЦ|АНЕСТЕЗ|ОБЕЗБОЛ|ТЕРАПИ|КУПИРОВ|СТИМУЛЯЦ|ФИКСАЦ|ОСТЕОСИНТЕЗ|ЭНДОПРОТЕЗИР|"
                        r"ТРАНСПЛАНТ|ИМПЛАНТАЦ|УДАЛЕН|ЗАКРЫТ|УШИВАН|ДРЕНИР|САНАЦ|ЗАМЕЩЕН|ПРОТЕЗИРОВ|ИНТРАОПЕРАЦ|"
                        r"ВЕДЕНИЯ|ПЛЕВРОДЕЗ|ПОДШИВ|ЛЕЧЕБН|ОБРАБОТКИ КОРНЕВ|УВЕЛИЧЕНИЯ ПОДВИЖН|РОДОРАЗРЕШ|КОАГУЛЯЦ|ПРЕДУПРЕЖДЕН|ЛИКВИДАЦ|ОСТАНОВК|ГЕМОСТАЗ|ВВЕДЕНИЯ|ПРИМЕНЕНИЯ|"
                        r"ФОРМИРОВАНИЯ|ВЫПОЛНЕНИЯ|ПРОВЕДЕНИЯ",
    "diagnosis method": r"ДИАГНОСТ|ПРОГНОЗ|ОЦЕНК|ОПРЕДЕЛЕН|ВЫЯВЛЕН|СКРИНИНГ|МОНИТОРИНГ|ИССЛЕДОВАН|ИДЕНТИФИК|ГЕНОТИПИР|"
                        r"ДИФФЕРЕНЦ|ИЗМЕРЕН|КОНТРОЛ|ВЫБОР|ДЕТЕКЦ|ВИЗУАЛИЗ|ПРЕДСКАЗ|РАСЧЕТ|РАСЧЁТ|ТЕСТИРОВ|ИНДИКАЦ",
    "production process": r"ПОЛУЧЕН|ПРОИЗВОДСТВ|ИЗГОТОВЛЕН|ПРИГОТОВЛЕН|ВЫДЕЛЕН|КУЛЬТИВИР|СИНТЕЗ|ОЧИСТК|ПЕРЕРАБОТК|"
                          r"КОНСЕРВИР|СТЕРИЛИЗ|ЭКСТРАГ|ЛИОФИЛИЗ|СОЗДАНИЯ|ПОДГОТОВКИ",
}
PRODUCT = {  # stems searched in product titles; the earliest match wins
    "biological material": r"НАБОР (?:ОЛИГОНУКЛЕОТИДНЫХ )?ПРАЙМЕР|НАБОР ОЛИГОНУКЛЕОТИД|ШТАММ|КЛЕТОЧН|ЛИНИЯ КЛЕТОК|ПРАЙМЕР|ОЛИГОНУКЛЕОТИД|АНТИТЕЛ|ПЛАЗМИД|РЕКОМБИНАНТ|ПИТАТЕЛЬНАЯ СРЕДА|"
                           r"ЗОНД ДЛЯ|ВЕКТОР|БАКТЕРИОФАГ|КОНСОРЦИУМ",
    "device": r"УСТРОЙСТВ|АППАРАТ|ИНСТРУМЕНТ|ИМПЛАНТ|ЭНДОПРОТЕЗ|ПРОТЕЗ|КАТЕТЕР|ЗОНД|СИСТЕМ|ТРЕНАЖ|ИГЛ|ШИНА|СТЕНТ|ФИКСАТОР|"
              r"НАБОР|ДАТЧИК|ЭЛЕКТРОД|ПРИБОР|КРЕСЛ|КРОВАТ|ОРТЕЗ|БАНДАЖ|МАСК|ШПРИЦ|КАНЮЛ|ТРОАКАР|ЗАЖИМ|РЕТРАКТОР|"
              r"ПИНЦЕТ|СКАЛЬПЕЛ|ДЕРЖАТЕЛ|ФАНТОМ|СИМУЛЯТОР|МАНЕКЕН|КОНТЕЙНЕР|ДИЛАТАТОР|РАСШИРИТЕЛ|ОБЛУЧАТЕЛ|"
              r"ИНЪЕКТОР|ИНГАЛЯТОР|ДОЗАТОР|ПОВЯЗК|ПЛАСТИН|ВИНТ|СТЕРЖ|СПИЦ|КОНСТРУКЦ|МАНИПУЛЯТОР|ЛАЗЕР|ТОМОГРАФ|"
              r"ЭНДОСКОП|ОКСИГЕНАТОР|ДЕФИБРИЛЛ|НАСОС|ФИЛЬТР|МОДЕЛЬ",
    "drug": r"СРЕДСТВ|КОМПОЗИЦ|ПРЕПАРАТ|СОСТАВ|ЛЕКАРСТВ|ФАРМАЦЕВТ|ВАКЦИН|МАЗЬ|ГЕЛЬ|ТАБЛЕТ|КАПСУЛ|РАСТВОР|СУППОЗИТ|"
            r"КРЕМ|СОЕДИНЕН|ПРОИЗВОДН|ИНГИБИТОР|СЫВОРОТК|АНТИСЕПТИК|ЭМУЛЬСИ|СУСПЕНЗ|ПЛАСТЫР|КОНЪЮГАТ|ПЕПТИД|"
            r"СОЛЬ |СОЛИ |КОМПЛЕКС|ЛИГАНД|АГОНИСТ|АНТАГОНИСТ|МОДУЛЯТОР|РАДИОФАРМ|КАПЛИ|СПРЕЙ|АЭРОЗОЛ|ПОРОШОК|ГРАНУЛ",
    "food or feed": r"ПРОДУКТ|НАПИТ|КОРМ|ДОБАВК|ХЛЕБ|КОНДИТЕР|\bМЯС|МОЛОЧ|КИСЛОМОЛ|\bСЫР|СОУС|КОНЦЕНТРАТ|ПИЩЕВ|КОНСЕРВ|"
                    r"\bПАСТА|ДЕСЕРТ|ПЕЧЕНЬЕ|ИЗДЕЛИЕ|СМЕСЬ|\bЧАЙ|\bКОФЕ|\bСОК|\bМАСЛО|\bПИВ|\bВИН[ОАЕ]",
}
DEVICE_IPC = {"A61B", "A61C", "A61F", "A61G", "A61H", "A61J", "A61M", "A61N"}
FOOD_IPC = ("A23", "A21", "C12C", "C12G", "C12H", "A22")  # food, feed, bakery, beer, wine, meat


def earliest(text, pats):
    """category whose pattern matches earliest in text, or None"""
    best, pos = None, len(text) + 1
    for cat, p in pats.items():
        m = re.search(p, text)
        if m and m.start() < pos:
            best, pos = cat, m.start()
    return best


def classify(title, subs):
    t = re.sub(r"\s+", " ", str(title).upper().replace("Ё", "Е")).strip()
    subs = set(subs) if subs is not None else set()
    med_drug = bool(subs & {"A61K", "A61P"})
    med_dev = bool(subs & (DEVICE_IPC | {"A61L"}))
    chem = any(s.startswith("C07") for s in subs)
    food = any(s.startswith(FOOD_IPC) for s in subs)
    if t.startswith("СПОСОБ"):
        c = earliest(t[6:], METHOD) or "other method"
        if c == "treatment method":
            c = "treatment method: drug" if med_drug else "treatment method: procedure"
        elif c == "production process":
            c = "production: food" if food and not med_drug else "production: drug, bio, chemical"
        return c
    if t.startswith("ПРИМЕНЕНИЕ"):
        return "drug or compound"
    c = earliest(t, PRODUCT)
    if c == "biological material":
        return c
    if c == "device":
        return "medical device" if med_dev else ("drug or compound" if med_drug else "other product")
    if c == "drug":
        return "drug or compound" if (med_drug or chem) else ("food or feed" if food else "other product")
    if c == "food or feed":
        return "drug or compound" if med_drug else "food or feed"
    if med_dev:
        return "medical device"
    if med_drug or chem:
        return "drug or compound"
    return "food or feed" if food else "other product"


def main():
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["reg_no", "app_year", "fields", "holder_type"])
    q["reg_no"] = q.reg_no.str.lstrip("﻿")
    b = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet",
                        columns=["reg_no", "title_ru", "ipc_sub"])
    m = q.merge(b, on="reg_no", how="left", validate="1:1")
    m = m[m.app_year.between(2012, 2025) & (m.fields.map(len) > 0)].copy()
    assert m.title_ru.notna().mean() > 0.999, "titles missing"
    m["w"] = 1 / m.fields.map(len)
    f = m.explode("fields").assign(field=lambda d: d.fields.astype(int))
    f = f[f.field.isin(HEALTH)].copy()
    f["type"] = [classify(t, s) for t, s in zip(f.title_ru, f.ipc_sub)]
    print("health patents (fractional) by type, all years:")
    print(f.groupby("type").w.sum().sort_values(ascending=False).round(0).to_string())
    other = f.type.isin(["other method", "other product"])
    print(f"share in 'other method' or 'other product': {f.w[other].sum() / f.w.sum():.3f}")
    assert f.w[other].sum() / f.w.sum() < 0.2, "too many unclassified titles"

    y = f.groupby(["app_year", "field", "holder_type", "type"], as_index=False).w.sum().rename(columns={"w": "patents"})
    y.to_csv(TAB / "health_type_year.csv", index=False)

    rows = []
    for ep, (pre, post) in EPISODES.items():
        a = f[f.app_year.isin(pre)].groupby("type").w.sum() / len(pre)
        z = f[f.app_year.isin(post)].groupby("type").w.sum() / len(post)
        d = pd.DataFrame({"pre": a, "post": z}).fillna(0)
        d["change"] = d.post - d.pre
        d["share_of_change"] = d.change / d.change.sum()
        rows.append(d.reset_index().assign(episode=ep))
    ch = pd.concat(rows)[["episode", "type", "pre", "post", "change", "share_of_change"]]
    ch.to_csv(TAB / "health_type_change.csv", index=False)
    print(ch.round(2).to_string(index=False))

    ex = (f[f.app_year.between(2023, 2024)].drop_duplicates("reg_no").sample(frac=1, random_state=1)
          .groupby("type").head(8).sort_values("type")[["type", "reg_no", "app_year", "title_ru"]])
    ex.to_csv(TAB / "health_type_examples.csv", index=False)


if __name__ == "__main__":
    main()
