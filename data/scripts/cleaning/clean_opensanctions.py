"""Russian organisations on Western sanctions and export-control lists, with official listing dates (EL1, 9 Dec 2026;
user request: firm-level check of entity listings, after Zhang, Liu and Liu 2026).

Input : data/raw/opensanctions/sanctions/targets.simple.csv  (consolidated collection, all lists)
        data/raw/opensanctions/{eu_fsf, us_ofac_sdn, gb_fcdo_sanctions}/entities.ftm.json  (Sanction entities with dates;
            us_ofac_sdn also links each organisation to its OFAC profile id, referent "ofac-<id>")
        data/raw/ofac_sdn/sdn_advanced.xml  (OFAC, dated 8 Dec 2026: date each SDN entry was created)
        data/clean/eu_sanctions/eu_annex4_entities.csv  (clean_eu_annex4.py: EU Annex IV with dates of listing)
Output: data/clean/opensanctions/ru_listed_orgs.csv     id, name, on_us_el, on_us_sdn, on_eu, on_eu_annex4, on_uk,
                                                         on_other_west, year_us_el, year_us_sdn, year_eu, year_eu_annex4,
                                                         year_uk, list_year, undated
        data/clean/opensanctions/ru_listed_aliases.csv  id, alias, core   (Cyrillic names only, rule HN1 core)

Rules
  L1 organisations: schema Company, Organization, LegalEntity or PublicBody with country "ru".
  L2 lists: US Entity List (BIS; "Entity List (EL)" in the sanctions text of the consolidated file), US SDN (OFAC),
     EU financial sanctions (Council Official Journal or Financial Sanctions Files), EU Annex IV of Reg. 833/2014
     (military end users, an export measure), UK (FCDO); "other Western" = Japan, Canada, Switzerland, Australia,
     New Zealand, Taiwan (no usable dates). Ukraine-only listings are not used.
  L3 dates: EU and UK from the Sanction entities of the per-list files (earliest listingDate or startDate); SDN from
     OFAC's advanced XML (EntryEvent "Created" of the organisation's OFAC profile; OpenSanctions has dates for only
     27 SDN entries); Entity List from the date after its entry in the consolidated sanctions text; Annex IV from its
     "date of listing" column. list_year = earliest of these. "undated" = on some Western list, but no year.
  L4 Annex IV entries are linked to OpenSanctions organisations by INN (identifiers column), else by equal name core
     of the Russian local name (HN1); Russian entries that link to none are added as organisations "EU4-<number>".
  L5 aliases: name, aliases and Annex IV local names written in Cyrillic, core >= 5 characters; a core shared by two
     different organisations is dropped as ambiguous.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "data" / "scripts" / "processing"))
from holder_names import core  # noqa: E402

RAW = ROOT / "data" / "raw" / "opensanctions"
OUT = ROOT / "data" / "clean" / "opensanctions"
OUT.mkdir(parents=True, exist_ok=True)


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


t = pd.read_csv(RAW / "sanctions" / "targets.simple.csv", low_memory=False, dtype={"identifiers": str})
t = t[t.countries.fillna("").str.contains(r"\bru\b") & t.schema.isin(["Company", "Organization", "LegalEntity", "PublicBody"])].copy()
check(t.id.is_unique, "duplicate ids")
ds, sa = t.dataset.fillna(""), t.sanctions.fillna("")
t["on_us_el"] = sa.str.contains(r"Entity List \(EL\)")
t["on_us_sdn"] = ds.str.contains("OFAC Specially Designated")
t["on_eu"] = ds.str.contains("EU Council Official Journal|EU Financial Sanctions")
t["on_uk"] = ds.str.contains("UK FCDO")
t["on_other_west"] = ds.str.contains("Japan|Canadian|Switzerland|Australian|New Zealand|Taiwan")

# ---- dates from the per-list files (EU, UK; SDN where present) ----
rows = []
for ds_, lab in [("eu_fsf", "eu"), ("us_ofac_sdn", "us_sdn"), ("gb_fcdo_sanctions", "uk")]:
    for line in open(RAW / ds_ / "entities.ftm.json", encoding="utf-8"):
        e = json.loads(line)
        if e["schema"] != "Sanction":
            continue
        p = e["properties"]
        ys = [int(d[:4]) for k in ("listingDate", "startDate") for d in p.get(k, []) if re.match(r"(19|20)\d\d", d)]
        for ent in p.get("entity", []):
            rows += [(ent, lab, y) for y in ys]
# ---- SDN: OFAC creation dates, linked through the OFAC profile id ----
ns = "{https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML}"
created = {}
for _, el in ET.iterparse(ROOT / "data" / "raw" / "ofac_sdn" / "sdn_advanced.xml"):
    if el.tag == ns + "SanctionsEntry":
        for ev in el.findall(ns + "EntryEvent"):
            if ev.get("EntryEventTypeID") == "1":
                y = ev.find(f"{ns}Date/{ns}Year")
                if y is not None:
                    created[el.get("ProfileID")] = int(y.text)
        el.clear()
print(f"OFAC entries with a creation date: {len(created)}")
link = []
for line in open(RAW / "us_ofac_sdn" / "entities.ftm.json", encoding="utf-8"):
    e = json.loads(line)
    if e["schema"] in ("Organization", "Company", "LegalEntity", "PublicBody"):
        for r in e.get("referents", []) + [e["id"]]:
            m = re.match(r"ofac-(\d+)$", r)
            if m and m.group(1) in created:
                link.append((e["id"], "us_sdn", created[m.group(1)]))
rows += link
dates = pd.DataFrame(rows, columns=["id", "list", "year"])
el_year = pd.to_numeric(sa.str.extract(r"Entity List \(EL\).*?- (\d{4})-\d{2}-\d{2}")[0])
dates = pd.concat([dates, pd.DataFrame({"id": t.id, "list": "us_el", "year": el_year}).dropna()])

# ---- EU Annex IV: link by INN, else by local-name core; unlinked Russian entries become organisations ----
a4 = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_annex4_entities.csv", dtype={"inn": str}, parse_dates=["listing_date"])
a4 = a4[a4.russia].copy()
inn = t[["id", "identifiers"]].dropna().assign(inn=lambda x: x.identifiers.str.split(";")).explode("inn")
inn = inn[inn.inn.str.fullmatch(r"\d{10}|\d{12}")].drop_duplicates("inn").set_index("inn").id
a4["id"] = a4.inn.map(inn)
al_os = []
for _, e in t.iterrows():
    for n in [e["name"]] + (str(e["aliases"]).split(";") if pd.notna(e["aliases"]) else []):
        if re.search("[а-яА-Я]", n):
            al_os.append((e["id"], core(n)))
al_os = pd.DataFrame(al_os, columns=["id", "core"]).drop_duplicates()
al_os = al_os[al_os.groupby("core").id.transform("nunique") == 1].set_index("core").id
a4["core"] = a4.local_name.fillna("").map(core)
a4.loc[a4.id.isna(), "id"] = a4.loc[a4.id.isna(), "core"].map(al_os)
print(f"Annex IV Russian entries {len(a4)}: linked by INN {a4.inn.map(inn).notna().sum()}, by name "
      f"{(a4.id.notna() & a4.inn.map(inn).isna()).sum()}, unlinked (added) {a4.id.isna().sum()}")
a4.loc[a4.id.isna(), "id"] = "EU4-" + a4.loc[a4.id.isna(), "number"].astype(str)
new = a4[a4.id.str.startswith("EU4-")][["id", "name", "local_name"]].assign(aliases=lambda x: x.local_name)
t = pd.concat([t, new.drop(columns="local_name")], ignore_index=True)
for c in ["on_us_el", "on_us_sdn", "on_eu", "on_uk", "on_other_west"]:
    t[c] = t[c].fillna(False).astype(bool)
t["on_eu_annex4"] = t.id.isin(a4.id)
dates = pd.concat([dates, a4[["id"]].assign(list="eu_annex4", year=a4.listing_date.dt.year)])
# Annex IV local names as extra aliases of the linked organisations
extra = a4[~a4.id.str.startswith("EU4-")][["id", "local_name"]].dropna()

dates = dates[dates.id.isin(t.id)]
yr = dates.pivot_table(index="id", columns="list", values="year", aggfunc="min").add_prefix("year_")
t = t.join(yr, on="id")
ycols = [c for c in t.columns if c.startswith("year_")]
t["list_year"] = t[ycols].min(axis=1)
t["undated"] = t.list_year.isna()
t = t[t[["on_us_el", "on_us_sdn", "on_eu", "on_eu_annex4", "on_uk", "on_other_west"]].any(axis=1)]
print(f"Russian organisations on a Western list: {len(t)}, undated {t.undated.sum()}")
for lab in ["us_el", "us_sdn", "eu", "eu_annex4", "uk"]:
    has = t[f"on_{lab}"]
    print(f"  {lab}: listed {has.sum()}, with a date {t.loc[has, f'year_{lab}'].notna().sum()}")
cols = ["id", "name", "on_us_el", "on_us_sdn", "on_eu", "on_eu_annex4", "on_uk", "on_other_west",
        "year_us_el", "year_us_sdn", "year_eu", "year_eu_annex4", "year_uk", "list_year", "undated"]
t[cols].sort_values("id").to_csv(OUT / "ru_listed_orgs.csv", index=False)
print("list_year:\n" + t.list_year.value_counts().sort_index().to_string())

al = []
for _, e in t.iterrows():
    for n in [e["name"]] + (str(e["aliases"]).split(";") if pd.notna(e["aliases"]) else []):
        al.append((e["id"], n.strip()))
al += list(extra.itertuples(index=False, name=None))
al = pd.DataFrame(al, columns=["id", "alias"])
al = al[al.alias.str.contains("[а-яА-Я]", regex=True)]
al["core"] = al.alias.map(core)
al = al[al.core.str.len() >= 5].drop_duplicates(["id", "core"])
amb = al.groupby("core").id.transform("nunique") > 1
print(f"aliases {len(al)}, dropped as ambiguous {amb.sum()}, organisations with a usable alias {al[~amb].id.nunique()}")
al[~amb].sort_values(["id", "core"]).to_csv(OUT / "ru_listed_aliases.csv", index=False)
