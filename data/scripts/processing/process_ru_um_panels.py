"""Russian domestic utility models by WIPO field, IPC subclass and NACE industry (26 Nov 2026; built like the
invention panels and the Ukrainian panels, process_ua_panels.py).

Input : data/clean/rospatent_api/rospatent_api_um.parquet (clean_rospatent_api_um.py); WIPO 35-field concordance
        (process_ru_patents_google.concordance); Dorner-Harhoff horizontal table (as process_industry_panel)
Output: data/processed/ru_um_panels/ru_um_field_year.csv     field, year, holder_type, n_frac
        data/processed/ru_um_panels/ru_um_subclass_year.csv  subclass, year, holder_type, n_frac
        data/processed/ru_um_panels/ru_um_industry_year.csv  nace3, year, n
        data/processed/ru_um_panels/ru_um_dropped.csv        attrition by step
        data/processed/ru_um_panels/ru_um_field_quarter.csv, ru_um_industry_quarter.csv  (UA5, 28 Nov 2026) the same
            population by filing quarter 2015Q1-2025Q2: field / nace3, quarter, n
Rules (decision UM1):
  - filing years 2005-2025 (2026 partial); utility models are granted after a formal check and a search, so
    recent filing years are less truncated than inventions;
  - domestic: any holder with country RU in the name's "(RU)" suffix; holders without a country code are kept as
    domestic only if no holder has a foreign code and the record's address is Russian (no code = individual holders
    in the API, which do not carry one) -> see the printed shares;
  - mass filers: individual holders with >= 1,000 utility models filed 2005-2025 are dropped (the invention rule P6
    uses >= 1,000 grants by an individual; for utility models the window is the whole period because the largest
    filer appears only in 2023-25: 3,846 capsule-holder utility models, a quarter of all in 2024);
  - counts fractional over distinct fields / subclasses; industries via Dorner-Harhoff manufacturing weights;
  - holder type of the first holder from its name (Russian keywords): university, research, firm, individual.
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "ru_um_panels"
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
BY_GROUP, BY_SUB, NAMES = s10.concordance()
UNI = re.compile(r"УНИВЕРСИТЕТ|ВЫСШЕГО ОБРАЗОВАНИЯ|ВЫСШЕГО ПРОФЕССИОНАЛЬНОГО|АКАДЕМИЯ(?! НАУК)|ИНСТИТУТ.*ОБРАЗОВАН")
RES = re.compile(r"ИНСТИТУТ|НАУЧНО-ИССЛЕДОВАТЕЛЬСК|НАУЧН[А-Я]* ЦЕНТР|ИССЛЕДОВАТЕЛЬСКИЙ ЦЕНТР|АКАДЕМИИ НАУК|РАН\b|ЛАБОРАТОР")
FIRM = re.compile(r"ОБЩЕСТВО|\bООО\b|\bАО\b|\bПАО\b|\bЗАО\b|\bОАО\b|ПРЕДПРИЯТИЕ|КОМПАНИЯ|КОРПОРАЦИЯ|КОНЦЕРН|ЗАВОД|"
                  r"ФИРМА|КОМБИНАТ|ХОЛДИНГ|ГРУППА|ТОВАРИЩЕСТВО|КООПЕРАТИВ|\bИП\b|LLC|LTD|GMBH|INC\b")


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def field_of(code):
    m = re.match(r"([A-H]\d\d[A-Z])\s*(\d+)/", code)
    return (BY_GROUP.get((m.group(1), m.group(2))) or BY_SUB.get(m.group(1))) if m else None


def holder_type(names):
    if names is None or len(names) == 0:
        return "unknown"
    n = re.sub(r"\s*\([A-Z]{2}\)\s*$", "", names[0]).upper()
    if UNI.search(n):
        return "university"
    if RES.search(n):
        return "research"
    if FIRM.search(n) or '"' in n or "«" in n:
        return "firm"
    return "individual" if 2 <= len(n.split()) <= 4 else "firm"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_um.parquet")
    drops = [("all utility models", len(d))]
    d = d[d.app_year.between(2005, 2025)]; drops.append(("filing year 2005-2025", len(d)))
    d = d[d.ipc.str.len() > 0]; drops.append(("with IPC", len(d)))
    has_ru = d.holder_cc.apply(lambda c: "RU" in c)
    no_cc = d.holder_cc.str.len().eq(0)
    print(f"holders: with RU code {has_ru.mean():.3f}, without any country code {no_cc.mean():.3f}")
    d = d[has_ru | no_cc].copy(); drops.append(("domestic (an RU holder, or no country code)", len(d)))
    pd.DataFrame(drops, columns=["step", "rows"]).to_csv(OUT / "ru_um_dropped.csv", index=False)
    print(pd.DataFrame(drops, columns=["step", "rows"]).to_string(index=False))
    d["year"] = d.app_year.astype(int)
    d["holder_type"] = d.holders.apply(holder_type)
    first = d.holders.apply(lambda h: re.sub(r"\s*\([A-Z]{2}\)\s*$", "", h[0]).strip() if len(h) else None)
    big = first[d.holder_type.eq("individual")].value_counts()
    mass = set(big[big >= 1000].index)
    print("mass filers (individuals with >= 1,000 utility models 2005-2025):", {m: int(big[m]) for m in mass})
    check(len(mass) <= 5, "unexpectedly many mass filers: inspect")
    d = d[~first.isin(mass)].copy(); drops.append(("without individual mass filers", len(d)))
    pd.DataFrame(drops, columns=["step", "rows"]).to_csv(OUT / "ru_um_dropped.csv", index=False)
    d["fields"] = d.ipc.apply(lambda cs: sorted({f for f in map(field_of, cs) if f}))
    d["subs"] = d.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
    print("holder types:\n", d.holder_type.value_counts(normalize=True).round(3).to_string())
    top = d.explode("holders").groupby("holders").size().sort_values(ascending=False)
    print("top 10 holders:\n", top.head(10).to_string(), "\nshare of the largest:", round(top.iloc[0] / len(d), 4))

    def panel(col, name):
        x = d[["year", "holder_type", col]].explode(col).dropna(subset=[col])
        x["w"] = 1 / d[col].str.len().reindex(x.index)
        p = x.groupby([col, "year", "holder_type"]).w.sum().rename("n_frac").reset_index().rename(columns={col: name})
        p.sort_values([name, "year", "holder_type"]).to_csv(OUT / f"ru_um_{name}_year.csv", index=False)
        return p

    pf = panel("fields", "field")
    ps = panel("subs", "subclass")
    check(pf.field.nunique() == 35, f"expected 35 fields, found {pf.field.nunique()}")
    t = pd.read_stata(ROOT / "data" / "raw" / "concordances" / "iab_dorner_harhoff" / "horizontal tables" / "corrtab_ipc4_frac_w08_3_ano.dta")
    t = t.melt(id_vars="ipc4", var_name="col", value_name="w")
    t["nace3"] = t.col.str.split("_").str[-1].astype(int)
    t = t[(t.nace3 // 10).between(10, 32) & (t.w > 0)]
    t["w"] = t.w / t.groupby("ipc4").w.transform("sum")
    s = ps.groupby(["subclass", "year"]).n_frac.sum().reset_index()
    print(f"share covered by the Dorner-Harhoff table: {s[s.subclass.isin(t.ipc4)].n_frac.sum() / s.n_frac.sum():.3f}")
    pi = s.merge(t[["ipc4", "nace3", "w"]], left_on="subclass", right_on="ipc4")
    pi["n"] = pi.n_frac * pi.w
    pi.groupby(["nace3", "year"]).n.sum().reset_index().sort_values(["nace3", "year"]).to_csv(OUT / "ru_um_industry_year.csv", index=False)
    # UA5 (28 Nov 2026): the same panels by filing quarter, 2015Q1-2025Q2, for the quarterly Ukraine comparison
    d["quarter"] = pd.to_datetime(d.filing_date.str.replace(".", "-"), errors="coerce").dt.to_period("Q").astype(str)
    check(d.quarter.ne("NaT").mean() > 0.99, "filing dates missing")
    q = d[(d.quarter >= "2015Q1") & (d.quarter <= "2025Q2")]
    x = q[["quarter", "fields"]].explode("fields").dropna(subset=["fields"])
    x["w"] = 1 / q.fields.str.len().reindex(x.index)
    x.groupby(["fields", "quarter"]).w.sum().rename("n").reset_index().rename(columns={"fields": "field"}) \
        .to_csv(OUT / "ru_um_field_quarter.csv", index=False)
    y = q[["quarter", "subs"]].explode("subs").dropna(subset=["subs"])
    y["w"] = 1 / q.subs.str.len().reindex(y.index)
    y = y.groupby(["subs", "quarter"]).w.sum().reset_index().merge(t[["ipc4", "nace3", "w"]].rename(columns={"w": "dh"}),
                                                                      left_on="subs", right_on="ipc4")
    y["n"] = y.w * y.dh
    y.groupby(["nace3", "quarter"]).n.sum().reset_index().to_csv(OUT / "ru_um_industry_quarter.csv", index=False)
    print("\ndomestic utility models by year and holder type:\n",
          d.groupby(["year", "holder_type"]).size().unstack(fill_value=0).loc[2012:].to_string())


if __name__ == "__main__":
    main()
