"""Field x year panels of domestic inventions by holder type and ownership (OW1, 9 Dec 2026; user request: does the
main result differ between state-owned and other holders, and between firms and universities?).

Population and counting exactly as process_official_ipc_panels.py (domestic, mass filers dropped, official IPC from
the Rospatent API else Google Patents, WIPO fields, n_frac fractional over a patent's distinct fields, n_first
whole count in the field of the first IPC code). New: the first holder's ownership from the legal form in its name
(rule HN2 in holder_names.py): state / jsc / private / unknown; individuals keep own = "individual".

Input : data/clean/rospatent/rospatent_inventions.parquet, data/clean/rospatent_api/rospatent_api_biblio.parquet,
        data/raw/bigquery/ru_publications.parquet (codes as process_official_ipc_panels.py)
Output: data/processed/holder_ownership/ru_domestic_field_year_ownership.csv  field, year, holder_type, own, n_frac, n_first
        data/processed/holder_ownership/holder_forms.csv  holder1, holder_type, own, n_2008_2025 (organisations only)
        data/processed/holder_ownership/domestic_patents.parquet  reg_no, year, holder1, holder_type, own, fields (list of
                                                       WIPO fields), f_first; all domestic inventions 2000-2025 in the panel
        data/processed/holder_ownership/org_patents.parquet  reg_no, year, holder1, holder_type, own, f_first
                                                       (organisations' domestic inventions 2008-2025, one row per patent)
Check : totals by year equal ru_domestic_field_year_official.csv (assertion).
"""
import importlib.util
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from holder_names import legal_form  # noqa: E402

sp = importlib.util.spec_from_file_location("op", ROOT / "data" / "scripts" / "processing" / "process_official_ipc_panels.py")
op = importlib.util.module_from_spec(sp)
sp.loader.exec_module(op)
OUT = ROOT / "data" / "processed" / "holder_ownership"
OUT.mkdir(parents=True, exist_ok=True)


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


reg = pd.read_parquet(ROOT / "data/clean/rospatent/rospatent_inventions.parquet",
                      columns=["reg_no", "app_year", "domestic", "mass_filer", "holder_type", "holder1"])
reg["reg_no"] = reg.reg_no.astype(str)
api = pd.read_parquet(ROOT / "data/clean/rospatent_api/rospatent_api_biblio.parquet", columns=["reg_no", "ipc"])
g = pd.read_parquet(ROOT / "data/raw/bigquery/ru_publications.parquet", columns=["publication_number", "ipc"])
g = g[g.publication_number.str.match(r"RU-\d+-C")].copy()
g["reg_no"] = g.publication_number.str.split("-").str[1].astype(int).astype(str)
g["ipc"] = g.ipc.apply(lambda x: [c.replace(" ", "") for c in x] if x is not None else [])
g = g[g.ipc.str.len() > 0].drop_duplicates("reg_no")[["reg_no", "ipc"]]
codes = pd.concat([api, g[~g.reg_no.isin(api.reg_no)]])
d = reg[reg.domestic & ~reg.mass_filer & (reg.app_year >= 2000)].merge(codes, on="reg_no", how="left")
d = d[d.ipc.notna()].copy()
d["year"] = d.app_year.astype(int)
d["own"] = d.holder1.map(legal_form)
d.loc[d.holder_type == "individual", "own"] = "individual"
d["fields"] = d.ipc.apply(lambda cs: sorted({f for f in map(op.field_of, cs) if f}))
d["f_first"] = d.ipc.apply(lambda cs: next((f for f in map(op.field_of, cs) if f), None))

x = d[["year", "holder_type", "own", "fields"]].explode("fields").dropna(subset=["fields"])
x["w"] = 1 / d.fields.str.len().reindex(x.index)
keys = ["year", "holder_type", "own"]
frac = x.groupby(["fields"] + keys).w.sum().rename("n_frac")
first = d.dropna(subset=["f_first"]).groupby(["f_first"] + keys).size().rename("n_first")
frac.index.names = first.index.names = ["field"] + keys
out = pd.concat([frac, first], axis=1).fillna(0).reset_index().sort_values(["field"] + keys)
out.to_csv(OUT / "ru_domestic_field_year_ownership.csv", index=False)

off = pd.read_csv(ROOT / "data/processed/official_ipc_panels/ru_domestic_field_year_official.csv")
diff = (out.groupby("year")[["n_frac", "n_first"]].sum() - off.groupby("year")[["n_frac", "n_first"]].sum()).abs().max().max()
check(diff < 1e-6, f"ownership panel does not add up to the official panel (max diff {diff})")
print("adds up to the official field panel: yes")
print(pd.crosstab(d[d.year.between(2015, 2025)].own, d[d.year.between(2015, 2025)].holder_type, margins=True).to_string())

d[["reg_no", "year", "holder1", "holder_type", "own", "fields", "f_first"]].to_parquet(OUT / "domestic_patents.parquet", index=False)
h = d[d.holder_type.isin(["firm", "research", "university"]) & d.year.between(2008, 2025)]
h[["reg_no", "year", "holder1", "holder_type", "own", "f_first"]].to_parquet(OUT / "org_patents.parquet", index=False)
h.groupby(["holder1", "holder_type", "own"]).size().rename("n_2008_2025").reset_index() \
    .sort_values("n_2008_2025", ascending=False).to_csv(OUT / "holder_forms.csv", index=False)
