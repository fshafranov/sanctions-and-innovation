"""Domestic protection documents by type and year, Russia and Ukraine (IP1, 30 Nov 2026; user request: how much each type
of protection takes from the total, before thinking about comparisons beyond inventions and utility models).

Input : data/clean/rospatent/rospatent_inventions.parquet (Russian invention grants; domestic, mass_filer flags)
        data/clean/rospatent_api/rospatent_api_um.parquet (Russian utility models)
        data/clean/rospatent_opendata/rospatent_opendata.parquet (Russian software, databases, chip layouts, designs)
        data/clean/ua_sis/ua_sis_records.parquet (Ukrainian inventions, utility models)
        data/clean/ua_sis/ua_sis_other.parquet (Ukrainian designs, chip layouts, copyright: software, databases)
Output: data/processed/ip_types/ip_type_counts.csv  country, type, basis (registration | filing), year, n
Types: invention, utility_model, design, software, database, chip_layout. Copyright registrations of other works
(texts, art, music) are left out: they are not technology.
Rules:
  - counts are documents that were granted or registered (Russian registries hold registrations only; Ukrainian
    unregistered applications are dropped), so both countries count the same thing;
  - basis "registration": year of grant / registration (Russian utility models: year of the grant publication, which
    follows registration by weeks). Complete up to 2025 for every type. basis "filing": filing (application) year of
    the same documents; recent years are truncated by examination lags that differ by type (inventions most);
  - domestic, Russia: inventions by the cleaned "domestic" flag; other types: any holder with country RU, or no
    country code on any holder (individuals often carry none), as in process_ru_um_panels.py;
  - domestic, Ukraine: inventions, utility models, designs: any applicant with country UA, else any holder with UA,
    else no code at all; copyright registrations carry no country codes and are all kept (Ukrainian registrations);
  - mass filers: dropped for Russian inventions (rule P6, cleaned flag) and Russian utility models (individuals with
    >= 1,000 utility models filed 2005-2025, rule UM1). Not applied to registries without such a rule: the largest
    holders per type are printed for inspection.
Coverage: Russian registry counts before 2015 fall far below Rospatent's published totals (software 3,605 registered
in 2014), so the figure starts in 2015; the table keeps 2005-2026 for both bases.
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "data" / "processed" / "ip_types"
sp = importlib.util.spec_from_file_location("um", ROOT / "data" / "scripts" / "processing" / "process_ru_um_panels.py")
um_mod = importlib.util.module_from_spec(sp)
sp.loader.exec_module(um_mod)


def counts(country, typ, reg, app):
    rows = []
    for basis, s in (("registration", reg), ("filing", app)):
        y = pd.Series(s).dropna().astype(int)
        y = y[y.between(2005, 2026)]
        rows.append(y.value_counts().rename("n").rename_axis("year").reset_index().assign(country=country, type=typ, basis=basis))
    return pd.concat(rows)


def domestic_cc(lists, home):
    """any code == home, or no code on any party"""
    return lists.apply(lambda c: home in c or len(c) == 0)


def main():
    out, notes = [], []
    # Russia: inventions
    inv = pd.read_parquet(CLEAN / "rospatent" / "rospatent_inventions.parquet", columns=["reg_year", "app_year", "domestic", "mass_filer"])
    k = inv.domestic & ~inv.mass_filer
    notes.append(("RU", "invention", len(inv), int(k.sum())))
    out.append(counts("Russia", "invention", inv.reg_year[k], inv.app_year[k]))
    # Russia: utility models (rule UM1)
    um = pd.read_parquet(CLEAN / "rospatent_api" / "rospatent_api_um.parquet", columns=["pub_date", "app_year", "holders", "holder_cc"])
    um = um[domestic_cc(um.holder_cc, "RU")].copy()
    um["holder_type"] = um.holders.apply(um_mod.holder_type)
    first = um.holders.apply(lambda h: re.sub(r"\s*\([A-Z]{2}\)\s*$", "", h[0]).strip() if len(h) else None)
    big = first[um.holder_type.eq("individual") & um.app_year.between(2005, 2025)].value_counts()
    mass = set(big[big >= 1000].index)
    print("RU utility-model mass filers dropped:", {m: int(big[m]) for m in mass})
    um = um[~first.isin(mass)]
    notes.append(("RU", "utility_model", None, len(um)))
    out.append(counts("Russia", "utility_model", um.pub_date.str[:4].astype(float), um.app_year))
    # Russia: registries
    od = pd.read_parquet(CLEAN / "rospatent_opendata" / "rospatent_opendata.parquet")
    for typ, g in od.groupby("registry"):
        k = domestic_cc(g.holder_cc, "RU")
        notes.append(("RU", typ, len(g), int(k.sum())))
        out.append(counts("Russia", typ, g.reg_date.dt.year[k], g.app_date.dt.year[k]))
        print(f"RU {typ}: largest holders 2015-2025 (registrations):\n",
              g[k & g.reg_date.dt.year.between(2015, 2025)].holder1.value_counts().head(3).to_string())
    # Ukraine: inventions, utility models
    ua = pd.read_parquet(CLEAN / "ua_sis" / "ua_sis_records.parquet",
                         columns=["obj_type_id", "reg_date", "filing_year", "applicant_cc", "owner_cc"])
    ua["cc"] = [list(a) if len(a) else list(o) for a, o in zip(ua.applicant_cc, ua.owner_cc)]
    for oid, typ in ((1, "invention"), (2, "utility_model")):
        g = ua[(ua.obj_type_id == oid) & ua.reg_date.notna()]
        k = domestic_cc(g.cc, "UA")
        notes.append(("UA", typ, len(g), int(k.sum())))
        out.append(counts("Ukraine", typ, g.reg_date.dt.year[k], g.filing_year[k].astype("float")))
    # Ukraine: designs, chip layouts, software, databases
    uo = pd.read_parquet(CLEAN / "ua_sis" / "ua_sis_other.parquet")
    uo = uo[uo.reg_date.notna()].copy()
    uo["cc"] = [list(a) if len(a) else list(h) for a, h in zip(uo.applicant_cc, uo.holder_cc)]
    uo["type"] = uo.obj_type.mask(uo.software, "software").mask(uo.database & ~uo.software, "database")
    uo = uo[uo.type != "copyright"]
    for typ, g in uo.groupby("type"):
        k = domestic_cc(g.cc, "UA")
        notes.append(("UA", typ, len(g), int(k.sum())))
        out.append(counts("Ukraine", typ, g.reg_date.dt.year[k], g.app_date.dt.year[k]))
    d = pd.concat(out)[["country", "type", "basis", "year", "n"]].sort_values(["country", "type", "basis", "year"])
    OUT.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT / "ip_type_counts.csv", index=False)
    print(pd.DataFrame(notes, columns=["country", "type", "registered", "domestic kept"]).to_string(index=False))
    for c in ["Russia", "Ukraine"]:
        print(f"\n{c}, registrations by year:")
        print(d[(d.country == c) & (d.basis == "registration") & d.year.between(2015, 2025)]
              .pivot(index="year", columns="type", values="n").fillna(0).astype(int).to_string())


if __name__ == "__main__":
    main()
