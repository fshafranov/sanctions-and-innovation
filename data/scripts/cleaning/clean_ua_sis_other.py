"""Clean the Ukrainian SIS records other than inventions and utility models: industrial designs, IC topographies and
copyright registrations (IP1, 30 Nov 2026; user request: how much each type of protection takes from the total, Russia
and Ukraine). Inventions and utility models stay in clean_ua_sis.py.

Input : data/raw/ua_sis/obj{3,6,10,13}_<year>_<month>.jsonl.gz (acquire_ua_patents.py; full API records)
Output: data/clean/ua_sis/ua_sis_other.parquet
  obj_type_id (3 IC topography, 6 industrial design, 10 copyright in a work, 13 copyright in a work made for hire),
  obj_type (chip_layout, design, copyright), app_number, app_date, reg_date (registration, NaT if not registered),
  obj_state (1 application, 2 registered), holder_cc / applicant_cc (country codes found in the holder and applicant
  address books, in order; copyright records usually carry none), kind_names (copyright object kinds, "; "-joined),
  software (a copyright kind names a computer program), database (a kind names a database or data compilation)
Software / database rules: kind names are free text with several spellings over time ("Комп'ютерна програма",
"16. Комп’ютерні програми", ...): software = "комп" + "програм" in a kind name; database = "баз" + "даних" or
"компіляц" + "даних". A record can be both. Checks printed: rows by type, kinds most often flagged, yearly counts.
"""
import gzip
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "ua_sis"
OUT = ROOT / "data" / "clean" / "ua_sis" / "ua_sis_other.parquet"
TYPES = {3: "chip_layout", 6: "design", 10: "copyright", 13: "copyright"}
CCS = re.compile(r'"(?:AddressCountryCode|FormattedAddressCountryCode|CountryCode)": "([A-Z]{2})"')
SOFT = re.compile(r"комп\S*\s+програм", re.I)
DB = re.compile(r"баз\S*\s+даних|компіляц\S*\s+даних", re.I)


def ccs(block):
    """country codes in an address book block, one per party (first found), in order"""
    out = []
    for party in block or []:
        m = CCS.search(json.dumps(party, ensure_ascii=False))
        if m:
            out.append(m.group(1))
    return out


def row(r):
    d = r.get("data") or {}
    kinds = [k.get("CopyrightObjectKindName") or "" for k in (d.get("CopyrightObjectKindDetails") or {}).get("CopyrightObjectKind", [])]
    kn = "; ".join(k.strip() for k in kinds if k.strip())
    return {
        "obj_type_id": r.get("obj_type_id"), "app_number": r.get("app_number"), "app_date": r.get("app_date"),
        "reg_date": r.get("registration_date"), "obj_state": r.get("obj_state"),
        "holder_cc": ccs((d.get("HolderDetails") or {}).get("Holder")),
        "applicant_cc": ccs((d.get("ApplicantDetails") or {}).get("Applicant")),
        "kind_names": kn, "software": bool(SOFT.search(kn)), "database": bool(DB.search(kn)),
    }


def main():
    rows = []
    for o in TYPES:
        files = sorted(RAW.glob(f"obj{o}_*.jsonl.gz"))
        assert files, o
        for f in files:
            with gzip.open(f, "rt", encoding="utf-8") as fh:
                rows += [row(json.loads(line)) for line in fh if line.strip()]
    d = pd.DataFrame(rows)
    d["obj_type"] = d.obj_type_id.map(TYPES)
    for c in ["app_date", "reg_date"]:
        d[c] = pd.to_datetime(d[c].str[:10], errors="coerce")
    n0 = len(d)
    d = d.drop_duplicates(["obj_type_id", "app_number"])
    print(f"records {n0}, duplicates dropped {n0 - len(d)}")
    assert d.app_number.notna().all()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_parquet(OUT, index=False)
    print(d.groupby("obj_type_id").agg(n=("app_number", "size"), registered=("reg_date", lambda s: s.notna().mean()),
                                       any_cc=("holder_cc", lambda s: s.str.len().gt(0).mean()),
                                       software=("software", "mean"), database=("database", "mean")).round(3).to_string())
    c = d[d.obj_type == "copyright"]
    print("kind names flagged software, most frequent:\n", c[c.software].kind_names.value_counts().head(8).to_string())
    print("kind names flagged database, most frequent:\n", c[c.database].kind_names.value_counts().head(8).to_string())
    y = d.assign(y=d.reg_date.dt.year, t=d.obj_type.where(~d.software, "software"))
    print(y.query("y >= 2012").pivot_table(index="y", columns="t", values="app_number", aggfunc="size").fillna(0).astype(int).to_string())


if __name__ == "__main__":
    main()
