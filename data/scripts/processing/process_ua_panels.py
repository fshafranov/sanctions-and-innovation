"""Ukrainian domestic patent panels, built like the Russian official-IPC panels (26 Nov 2026; Ukraine as a
comparison / placebo country for the Russian ban design).

Input : data/clean/ua_sis/ua_sis_records.parquet (clean_ua_sis.py)
        WIPO 35-field concordance (process_ru_patents_google.concordance, as for Russia)
        data/raw/concordances/iab_dorner_harhoff/horizontal tables/corrtab_ipc4_frac_w08_3_ano.dta (as process_industry_panel)
Output: data/processed/ua_panels/ua_field_year.csv     obj_type, field, year, holder_type, n_frac
        data/processed/ua_panels/ua_subclass_year.csv  obj_type, subclass, year, holder_type, n_frac
        data/processed/ua_panels/ua_industry_year.csv  obj_type, nace3, year, n
        data/processed/ua_panels/ua_domestic_records.parquet  patent-level (for title and holder analysis)
        data/processed/ua_panels/ua_domestic_dropped.csv     attrition by step
Rules (decision UA1, ANALYSIS_PLAN.md):
  - population: records with bibliographic data (published), filing year (I_22) 2012-2024; 2025 filings are mostly
    unpublished (35% with data) and are dropped; 2024 has 88% (inventions);
  - domestic: any applicant (I_71) with country UA; if no applicant is listed, any owner (I_73) with country UA;
  - both inventions (obj_type "invention", the counterpart of the Russian panel) and utility models ("utility_model");
    applications and protection documents together (filings), since recent grants are truncated;
  - counts fractional over a record's distinct WIPO fields / IPC subclasses (n_frac), as for Russia;
  - industries: subclass counts x Dorner-Harhoff manufacturing weights, renormalised within manufacturing (as Russia);
  - holder type of the first applicant from its name (keyword rules below; Ukrainian spellings): university,
    research, firm, individual, unknown (no name).
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "ua_panels"
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
BY_GROUP, BY_SUB, NAMES = s10.concordance()
YEARS = range(2012, 2025)
TYPES = {1: "invention", 2: "utility_model"}
UNI = re.compile(r"УНІВЕРСИТЕТ|КОЛЕДЖ|ЗАКЛАД ВИЩОЇ ОСВІТИ|ВИЩИЙ НАВЧАЛЬНИЙ|АКАДЕМІЯ(?! НАУК)(?!.*АКАДЕМІЇ НАУК)")
RES = re.compile(r"ІНСТИТУТ|НАУКОВО-ДОСЛІДН|НАУКОВИЙ ЦЕНТР|НАУКОВО-ПРАКТИЧН|АКАДЕМІЇ НАУК|АКАДЕМІЯ НАУК|НАН УКРАЇНИ|НААН|ЛАБОРАТОР|ОБСЕРВАТОР")
FIRM = re.compile(r"ТОВАРИСТВО|\bТОВ\b|ПІДПРИЄМСТВО|\bДП\b|КОМПАНІЯ|КОРПОРАЦІЯ|АКЦІОНЕРНЕ|\bП?Р?АТ\b|КОНЦЕРН|ФІРМА|ЗАВОД|"
                  r"КОМБІНАТ|ОБ'ЄДНАННЯ|ОБ’ЄДНАННЯ|КООПЕРАТИВ|LLC|LTD|GMBH|INC\b|\bS\.?A\.?\b|ГРУПА|ХОЛДИНГ")


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def field_of(code):
    m = re.match(r"([A-H]\d\d[A-Z])\s*(\d+)/", code)
    return (BY_GROUP.get((m.group(1), m.group(2))) or BY_SUB.get(m.group(1))) if m else None


def holder_type(names):
    if names is None or len(names) == 0:  # parquet lists load as numpy arrays
        return "unknown"
    n = names[0].upper()
    if UNI.search(n):
        return "university"
    if RES.search(n):
        return "research"
    if FIRM.search(n) or '"' in n or "«" in n:
        return "firm"
    return "individual" if 2 <= len(n.split()) <= 4 else "firm"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = pd.read_parquet(ROOT / "data" / "clean" / "ua_sis" / "ua_sis_records.parquet")
    drops = [("all records", len(d))]
    # ---- sample selection ----
    d = d[d.has_biblio]; drops.append(("published (I_22 and IPC present)", len(d)))
    d = d[d.filing_year.isin(YEARS)]; drops.append(("filing year 2012-2024", len(d)))
    dom = d.applicant_cc.apply(lambda c: "UA" in c) | (d.applicant_cc.str.len().eq(0) & d.owner_cc.apply(lambda c: "UA" in c))
    print("applicant country known:", round((d.applicant_cc.str.len() > 0).mean(), 3),
          "| owner fallback used:", int((d.applicant_cc.str.len().eq(0) & d.owner_cc.str.len().gt(0)).sum()))
    d = d[dom].copy(); drops.append(("domestic (UA applicant, else UA owner)", len(d)))
    pd.DataFrame(drops, columns=["step", "rows"]).to_csv(OUT / "ua_domestic_dropped.csv", index=False)
    print(pd.DataFrame(drops, columns=["step", "rows"]).to_string(index=False))
    # ---- construction ----
    d["obj_type"] = d.obj_type_id.map(TYPES)
    d["year"] = d.filing_year.astype(int)
    d["holder_type"] = d.applicants.apply(holder_type)
    d["fields"] = d.ipc.apply(lambda cs: sorted({f for f in map(field_of, cs) if f}))
    d["subs"] = d.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
    print("share with a WIPO field:", round((d.fields.str.len() > 0).mean(), 4))
    print("holder types by object type:\n", pd.crosstab(d.obj_type, d.holder_type, normalize="index").round(3).to_string())
    top = d[d.obj_type == "invention"].explode("applicants").groupby("applicants").size().sort_values(ascending=False)
    print("top 10 domestic invention applicants (2012-24):\n", top.head(10).to_string(),
          "\nshare of the largest applicant:", round(top.iloc[0] / (d.obj_type == "invention").sum(), 3))

    def panel(col, name):
        x = d[["obj_type", "year", "holder_type", col]].explode(col).dropna(subset=[col])
        x["w"] = 1 / d[col].str.len().reindex(x.index)
        p = x.groupby(["obj_type", col, "year", "holder_type"]).w.sum().rename("n_frac").reset_index()
        tot = x.groupby(x.index).w.sum()
        check(((tot - 1).abs() < 1e-9).all(), f"{name}: fractional weights do not sum to one per record")
        p.rename(columns={col: name}).sort_values(["obj_type", name, "year", "holder_type"]).to_csv(OUT / f"ua_{name}_year.csv", index=False)
        return p.rename(columns={col: name})

    pf = panel("fields", "field")
    ps = panel("subs", "subclass")
    check(pf.field.nunique() == 35, f"expected 35 fields, found {pf.field.nunique()}")
    t = pd.read_stata(ROOT / "data" / "raw" / "concordances" / "iab_dorner_harhoff" / "horizontal tables" / "corrtab_ipc4_frac_w08_3_ano.dta")
    t = t.melt(id_vars="ipc4", var_name="col", value_name="w")
    t["nace3"] = t.col.str.split("_").str[-1].astype(int)
    t = t[(t.nace3 // 10).between(10, 32) & (t.w > 0)]
    t["w"] = t.w / t.groupby("ipc4").w.transform("sum")
    s = ps.groupby(["obj_type", "subclass", "year"]).n_frac.sum().reset_index()
    share = s[s.subclass.isin(t.ipc4)].n_frac.sum() / s.n_frac.sum()
    print(f"share of fractional subclass counts covered by the Dorner-Harhoff table: {share:.3f}")
    pi = s.merge(t[["ipc4", "nace3", "w"]], left_on="subclass", right_on="ipc4")
    pi["n"] = pi.n_frac * pi.w
    pi = pi.groupby(["obj_type", "nace3", "year"]).n.sum().reset_index().sort_values(["obj_type", "nace3", "year"])
    pi.to_csv(OUT / "ua_industry_year.csv", index=False)
    keep = ["obj_type", "app_number", "obj_state", "year", "holder_type", "applicants", "ipc", "fields", "subs", "title_uk", "title_en"]
    d[keep].sort_values(["obj_type", "app_number"]).to_parquet(OUT / "ua_domestic_records.parquet", index=False)
    print("\ndomestic records per year:\n", d.groupby(["year", "obj_type"]).size().unstack().to_string())
    print("\ninventions by holder type and year:\n", d[d.obj_type == "invention"].groupby(["year", "holder_type"]).size().unstack(fill_value=0).to_string())


if __name__ == "__main__":
    main()
