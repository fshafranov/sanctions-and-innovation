"""Parse the Rospatent API utility-model weeks (acquire_rospatent_api_um.py) into one row per utility model
(26 Nov 2026). Same parser as clean_rospatent_api.py (its row() is reused), so the columns match the invention file.

Input : data/raw/rospatent_api/weeks_U/*.json.gz
Output: data/clean/rospatent_api/rospatent_api_um.parquet
  reg_no, kind, filing_date, app_year, pub_date, legal_status, dataset, ipc, ipc_sub, ipc_first, cpc, holders,
  holder_cc, inventor_cc, prio_cc, n_cit, cit_cc, title_ru, address
Unit: utility model. Duplicate documents (the same reg_no in two weekly files) are dropped and counted.
"""
import gzip
import importlib.util
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
WEEKS = ROOT / "data" / "raw" / "rospatent_api" / "weeks_U"
sp = importlib.util.spec_from_file_location("cra", Path(__file__).resolve().parent / "clean_rospatent_api.py")
cra = importlib.util.module_from_spec(sp)
sp.loader.exec_module(cra)


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def main():
    files = sorted(WEEKS.glob("*.json.gz"))
    check(len(files) >= 1140, f"expected all 1,140 weeks 2005-2026 (run the collector to completion); found {len(files)}")
    rows = []
    for f in files:
        with gzip.open(f, "rt", encoding="utf-8") as g:
            rows += [cra.row(h) for h in json.load(g)]
    d = pd.DataFrame(rows)
    n0 = len(d)
    check(d.kind.eq("U1").all(), f"unexpected kind codes: {d.kind.value_counts().to_dict()}")
    d = d.drop_duplicates("reg_no")
    print(f"{n0} documents from {len(files)} weeks; duplicates dropped: {n0 - len(d)}")
    check(n0 - len(d) <= 0.001 * n0, "more than 0.1% duplicates: inspect the weekly files")
    d = d.sort_values("reg_no").reset_index(drop=True)
    d.to_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_um.parquet", index=False)
    print(d.groupby("app_year").agg(n=("reg_no", "size"), with_ipc=("ipc_first", lambda s: s.notna().mean()),
                                    with_holder_cc=("holder_cc", lambda s: (s.str.len() > 0).mean()),
                                    ru_holder=("holder_cc", lambda s: s.apply(lambda c: "RU" in c).mean())).round(3).to_string())


if __name__ == "__main__":
    main()
