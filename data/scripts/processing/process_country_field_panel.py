"""Country x WIPO field x filing year panel of resident patent applications (QC1, 9 Dec 2026; counterfactual for the
least-covered fields: did health-field patenting rise in other countries too?).

Input : data/raw/bigquery/fields_by_office_group.parquet, fields_by_office_totals.parquet (acquire_bigquery_fields.py)
        data/raw/bigquery/intl_by_country_group.parquet, intl_by_country_totals.parquet (acquire_bigquery_intl.py)
        WIPO IPC -> 35 fields concordance (process_ru_patents_google.py, rule D1: main group entry, else subclass)
Mapping: each office x year x IPC main group weight (fractional applications over groups) goes to the group's WIPO
field; groups without a field are dropped (share printed). A field's count = sum of its groups' weights, so an
application spread over two fields is split by its groups, not equally by fields (differs slightly from the Russian
panels' n_frac).
Output: data/processed/country_field_panel/country_field_year.csv   office, field, year, n
        data/processed/country_field_panel/country_year_totals.csv  office, year, applications, with_ipc, n_mapped
        data/processed/country_field_panel/pct_field_year.csv       country, field, year, n   (PCT applications, office WO,
                                                                     by applicant country; one source for Russia and all others)
        data/processed/country_field_panel/pct_country_totals.csv   country, year, applications
Check : the mapped share by office and year is printed; offices whose yearly totals collapse (coverage breaks in
        Google Patents) are flagged in the totals file (column break = a year from 2020 with applications < 50% of the office's 2015-19 mean).
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "bigquery"
OUT = ROOT / "data" / "processed" / "country_field_panel"
OUT.mkdir(parents=True, exist_ok=True)
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
BY_GROUP, BY_SUB, _ = s10.concordance()


def field_of(g):
    m = re.match(r"([A-H]\d\d[A-Z])(\d+)$", g)
    return (BY_GROUP.get((m.group(1), m.group(2))) or BY_SUB.get(m.group(1))) if m else None


g = pd.read_parquet(RAW / "fields_by_office_group.parquet")
tot = pd.read_parquet(RAW / "fields_by_office_totals.parquet")
fmap = pd.Series({x: field_of(x) for x in g.ipc_group.unique()})
g["field"] = g.ipc_group.map(fmap)
print(f"IPC groups without a WIPO field: {g.field.isna().mean():.3%} of rows, "
      f"{g.loc[g.field.isna(), 'w'].sum() / g.w.sum():.3%} of weight")
p = g.dropna(subset=["field"]).groupby(["office", "field", "year"], as_index=False).w.sum().rename(columns={"w": "n"})
p["field"] = p.field.astype(int)
p.to_csv(OUT / "country_field_year.csv", index=False)

tot = tot.merge(p.groupby(["office", "year"]).n.sum().rename("n_mapped").reset_index(), on=["office", "year"], how="left")
base = tot[tot.year.between(2015, 2019)].groupby("office").applications.mean()
tot["break"] = (tot.year >= 2020) & (tot.applications < 0.5 * tot.office.map(base))  # collapses after 2019 only
tot.to_csv(OUT / "country_year_totals.csv", index=False)
print(tot.pivot_table(index="year", columns="office", values="applications").loc[2015:].astype("Int64").to_string())
print("offices with a coverage break in any year 2015-2024:",
      sorted(tot[tot.year.between(2015, 2024) & tot["break"]].office.unique()))

# ---- PCT (office WO) by applicant country: same mapping ----
gi = pd.read_parquet(RAW / "intl_by_country_group.parquet")
gi = gi[gi.office == "WO"].copy()
gi["field"] = gi.ipc_group.map(pd.Series({x: field_of(x) for x in gi.ipc_group.unique()}))
pi = gi.dropna(subset=["field"]).groupby(["country", "field", "year"], as_index=False).w.sum().rename(columns={"w": "n"})
pi["field"] = pi.field.astype(int)
pi.to_csv(OUT / "pct_field_year.csv", index=False)
ti = pd.read_parquet(RAW / "intl_by_country_totals.parquet")
ti[ti.office == "WO"].drop(columns="office").to_csv(OUT / "pct_country_totals.csv", index=False)
print("PCT: countries", pi.country.nunique(), "| Russia per year:",
      ti[(ti.office == "WO") & (ti.country == "RU") & ti.year.between(2015, 2025)].set_index("year").applications.to_dict())
