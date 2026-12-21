"""Patent types of Russian domestic inventions, all 35 WIPO fields: clinical methods (treatment and diagnosis of
patients) vs everything else (rule PT1, 21 Dec 2026; user request: rerun the main design without clinical methods).

Why: about half of the post-2022 rise in the health fields is clinical methods (treatment, surgery, diagnosis), patented
by medical universities, research centres and doctors (HT1, 128_explore_health_patent_types.py). Russia grants such
patents; the EPC excludes methods of treatment by surgery or therapy and diagnostic methods practised on the body
(Art. 53(c)). They need no imported product to be invented, so they lie outside the import-cut mechanism.

Population: exactly the main field panel (process_official_ipc_panels.py): domestic inventions, mass filers dropped,
official IPC (Rospatent API, else Google Patents), fractional over a patent's distinct WIPO fields.
Type from the Russian title (Rospatent API biblio) with the HT1 classifier (128_explore_health_patent_types.classify,
imported unchanged), then:
  clinical treatment  HT1 "treatment method: drug/procedure" AND a medical IPC context
  clinical diagnosis  HT1 "diagnosis method" AND a medical IPC context
  other               everything else (products, devices, substances, production processes, other methods, uses,
                      and patents without a title, i.e. Google-only codes)
  medical IPC context = any IPC subclass A61B, A61C, A61D, A61F, A61G, A61H, A61J, A61K, A61L, A61M, A61N, A61P, or
                        any group G01N33/48-98 (analysis of biological material) or C12Q1/68-70 (nucleic acid and
                        microbial assays). Without it, HT1's stems (e.g. "removal", "measurement", "control") would
                        call engineering methods clinical.
Second pass (from the development labels): extra surgical/clinical stems for HT1 "other method" titles in a medical
context; animal-model and in-vitro research titles are never clinical.
Broad variant (upper bound on clinical, since title stems miss ~28% of clinical titles among medical-context methods
in the test labels): every method title with a medical context that HT1 does not call a production process, except
animal-model / in-vitro research titles.
Outcomes (fractional counts, field x filing year): n_all (= main panel n_frac, asserted), n_input = n_all - clinical
(main: input-relevant inventions), n_input_strict = n_all - clinical treatment (diagnosis kept), n_input_broad =
n_all - broad clinical, n_clinical, n_clinical_treatment, n_clinical_diagnosis, n_clinical_broad.
Accuracy against hand labels: data/scripts/checks/check_patent_type_labels.py.

Output: data/processed/patent_types/ru_domestic_patent_types.parquet (reg_no, app_year, holder_type, fields, title_ru,
        ht1_type, medical_ctx, ptype)
        data/processed/patent_types/ru_domestic_field_year_types.csv (field, year, n_all, n_input, n_input_strict,
        n_input_broad, n_clinical, n_clinical_treatment, n_clinical_diagnosis, n_clinical_broad)
        data/processed/patent_types/patent_type_label_sample.csv (test sample for hand labelling, seed 20261222;
        labels kept in data/raw/patent_type_labels/test_labels.csv)
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW, CLEAN, OUT = ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "data" / "processed" / "patent_types"


def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


s10 = load("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
ht1 = load("ht1", ROOT / "empirics" / "08_what_grew_and_why" / "scripts" / "128_explore_health_patent_types.py")
BY_GROUP, BY_SUB, NAMES = s10.concordance()
MED_SUB = {"A61B", "A61C", "A61D", "A61F", "A61G", "A61H", "A61J", "A61K", "A61L", "A61M", "A61N", "A61P"}


def field_of(code):  # as process_official_ipc_panels.py
    m = re.match(r"([A-H]\d\d[A-Z])\s*(\d+)/", code)
    if not m:
        return None
    return BY_GROUP.get((m.group(1), m.group(2))) or BY_SUB.get(m.group(1))


def medical_ctx(codes):
    """IPC subgroups are written without the decimal point (G01N33/4833 = 33/48.33), so compare the first two digits"""
    for c in codes:
        c = c.replace(" ", "")
        if c[:4] in MED_SUB:
            return True
        m = re.match(r"G01N33/(\d\d)", c)
        if m and 48 <= int(m.group(1)) <= 98:
            return True
        m = re.match(r"C12Q1/(\d\d)", c)
        if m and 68 <= int(m.group(1)) <= 70:
            return True
    return False


# Second pass (PT1, from the development labels, data/raw/patent_type_labels/dev_labels.csv): HT1 misses many surgical
# and clinical procedures named by their operation. Applied only to HT1 "other method" titles with a medical context.
EXTRA_TREAT = (r"ЭКТОМИ|ТОМИ[ИЯЮ]|СТОМ|ПЕКСИ|СТАБИЛИЗАЦ|КРЕПЛЕН|РЕСТАВРАЦ|ПИТАНИЯ|УСТАНОВКИ|ЭМБОЛИЗАЦ|ДЕКОМПРЕСС|"
               r"ГЕРМЕТИЗАЦ|ПРЕДОТВРАЩ|РЕГЕНЕРАЦ|ОЧИЩЕНИЯ КРОВИ|АРТЕРИАЛИЗ|ЛИФТИНГ|\bШВА|НАЛОЖЕНИЯ|ЗАЩИТЫ|"
               r"ПОЗИЦИОНИР|СНИЖЕНИЯ РИСКА|РЕВАСКУЛЯР|БЛОКИРОВАН|СТЕНТИР|ШУНТИР|ПУНКЦ|КАТЕТЕРИЗ|ИНТУБАЦ|ДИАЛИЗ|"
               r"ТАМПОНАД|РЕПОЗИЦ|ВПРАВЛЕН|ИММОБИЛИЗАЦ|ДОСТУПА|ЗАНЯТИЙ|МАНУАЛЬН")
EXTRA_DIAG = r"РЕГИСТРАЦ|ПРЕДИКЦ|ВЕРИФИКАЦ|СПИРОГРАФ|ОБСЛЕДОВАН|ОСМОТР|КАРТИРОВ"
# research on animal models or in vitro experiments is not a clinical method on a patient
NOT_CLINICAL = r"НА КРЫСАХ|У КРЫС|НА МЫШАХ|У МЫШЕЙ|ЭКСПЕРИМЕНТ|МОДЕЛИРОВАН|IN VITRO"


def ptype_of(title, ht1_type, med):
    if not med or not isinstance(title, str):
        return "other"
    t = re.sub(r"\s+", " ", title.upper().replace("Ё", "Е"))
    if re.search(NOT_CLINICAL, t):
        return "other"
    if ht1_type.startswith("treatment method"):
        return "clinical treatment"
    if ht1_type == "diagnosis method":
        return "clinical diagnosis"
    if ht1_type == "other method":
        rest = t[6:]
        mt, md = re.search(EXTRA_TREAT, rest), re.search(EXTRA_DIAG, rest)
        if mt and (not md or mt.start() < md.start()):
            return "clinical treatment"
        if md:
            return "clinical diagnosis"
    return "other"


def main():
    # population and codes exactly as process_official_ipc_panels.py
    reg = pd.read_parquet(CLEAN / "rospatent" / "rospatent_inventions.parquet",
                          columns=["reg_no", "app_year", "domestic", "mass_filer", "holder_type"])
    reg["reg_no"] = reg.reg_no.astype(str)
    api = pd.read_parquet(CLEAN / "rospatent_api" / "rospatent_api_biblio.parquet", columns=["reg_no", "ipc", "title_ru"])
    api["reg_no"] = api.reg_no.astype(str)
    g = pd.read_parquet(RAW / "bigquery" / "ru_publications.parquet", columns=["publication_number", "ipc"])
    g = g[g.publication_number.str.match(r"RU-\d+-C")].copy()
    g["reg_no"] = g.publication_number.str.split("-").str[1].astype(int).astype(str)
    g["ipc"] = g.ipc.apply(lambda x: [c.replace(" ", "") for c in x] if x is not None else [])
    g = g[g.ipc.str.len() > 0].drop_duplicates("reg_no")[["reg_no", "ipc"]]
    codes = pd.concat([api[["reg_no", "ipc"]].assign(src="api"), g[~g.reg_no.isin(api.reg_no)].assign(src="google")])
    d = reg[reg.domestic & ~reg.mass_filer & (reg.app_year >= 2000)].merge(codes, on="reg_no", how="left")
    d = d[d.ipc.notna()].copy()
    d["app_year"] = d.app_year.astype(int)
    d["fields"] = d.ipc.apply(lambda cs: sorted({f for f in map(field_of, cs) if f}))
    d = d[d.fields.str.len() > 0].merge(api[["reg_no", "title_ru"]], on="reg_no", how="left", validate="1:1")

    subs = d.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
    d["ht1_type"] = [ht1.classify(t, s) if isinstance(t, str) else "no title" for t, s in zip(d.title_ru, subs)]
    d["medical_ctx"] = d.ipc.apply(medical_ctx)
    d["ptype"] = [ptype_of(t, h, m) for t, h, m in zip(d.title_ru, d.ht1_type, d.medical_ctx)]
    up = d.title_ru.fillna("").str.upper().str.replace("Ё", "Е").str.replace(r"\s+", " ", regex=True)
    d["clinical_broad"] = (d.ptype != "other") | (d.medical_ctx & up.str.strip().str.startswith("СПОСОБ")
                                                   & ~d.ht1_type.str.startswith("production")
                                                   & ~up.str.contains(NOT_CLINICAL))
    s = d[d.app_year.between(2015, 2025)]
    print(f"2015-25: {len(s)} patents; no title {(s.ht1_type == 'no title').mean():.4f}; "
          f"clinical {(s.ptype != 'other').mean():.4f}")
    print(pd.crosstab(s.ht1_type, s.medical_ctx).to_string())

    OUT.mkdir(parents=True, exist_ok=True)
    d[["reg_no", "app_year", "holder_type", "fields", "title_ru", "ht1_type", "medical_ctx", "ptype", "clinical_broad"]].to_parquet(
        OUT / "ru_domestic_patent_types.parquet", index=False)

    x = d[["app_year", "ptype", "clinical_broad", "fields"]].explode("fields")
    x["w"] = 1 / d.fields.str.len().reindex(x.index)
    p = (x.pivot_table(index=["fields", "app_year"], columns="ptype", values="w", aggfunc="sum").fillna(0)
         .reindex(columns=["clinical diagnosis", "clinical treatment", "other"], fill_value=0))
    out = pd.DataFrame({"n_all": p.sum(axis=1), "n_input": p["other"],
                        "n_input_strict": p["other"] + p["clinical diagnosis"],
                        "n_clinical": p["clinical treatment"] + p["clinical diagnosis"],
                        "n_clinical_treatment": p["clinical treatment"], "n_clinical_diagnosis": p["clinical diagnosis"]})
    cb = x[x.clinical_broad].groupby(["fields", "app_year"]).w.sum()
    out["n_clinical_broad"] = cb.reindex(out.index).fillna(0)
    out["n_input_broad"] = out.n_all - out.n_clinical_broad
    out = out.reset_index().rename(columns={"fields": "field", "app_year": "year"})
    out["field"] = out.field.astype(int)
    main_pan = pd.read_csv(ROOT / "data" / "processed" / "official_ipc_panels" / "ru_domestic_field_year_official.csv")
    chk = main_pan.merge(out, on=["field", "year"], how="outer").fillna(0)
    assert (chk.n_frac - chk.n_all).abs().max() < 1e-6, "type panel does not add up to the main field panel"
    out.to_csv(OUT / "ru_domestic_field_year_types.csv", index=False)
    yr = out[out.year.between(2015, 2025)].groupby("year")[["n_all", "n_input", "n_clinical", "n_clinical_broad"]].sum().round(0)
    print(yr.to_string())

    # TEST sample for hand labelling, drawn after the rules were revised on the development labels (seed 20261221,
    # data/raw/patent_type_labels/dev_labels.csv); excludes the development patents. Strata:
    #   A predicted clinical (precision); B predicted other, method title with a medical IPC context (misses);
    #   C HT1 treatment/diagnosis stems without a medical IPC context (misses through the IPC guard)
    t = s[s.title_ru.notna()]
    dev = pd.read_csv(RAW / "patent_type_labels" / "dev_labels.csv", dtype={"reg_no": str}).reg_no
    t = t[~t.reg_no.isin(dev)]
    meth = t.title_ru.str.upper().str.strip().str.startswith("СПОСОБ")
    strata = {"A: predicted clinical": t.ptype != "other",
              "B: predicted other, method title with medical IPC": (t.ptype == "other") & t.medical_ctx & meth,
              "C: clinical HT1 stem, no medical IPC": (t.ptype == "other") & ~t.medical_ctx
              & (t.ht1_type.str.startswith("treatment method") | (t.ht1_type == "diagnosis method"))}
    size = {"A": 100, "B": 100, "C": 60}
    smp = pd.concat([t[m].sample(size[k[0]], random_state=20261222).assign(stratum=k, stratum_size=int(m.sum()))
                     for k, m in strata.items()])
    smp[["stratum", "stratum_size", "reg_no", "app_year", "ht1_type", "ptype", "title_ru"]].to_csv(
        OUT / "patent_type_label_sample.csv", index=False)
    print(pd.Series({k: int(m.sum()) for k, m in strata.items()}).to_string())


if __name__ == "__main__":
    main()
