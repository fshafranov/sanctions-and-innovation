"""Parse the UKRNOI open-data records (acquire_ua_patents.py) into one row per application (26 Nov 2026).

Input : data/raw/ua_sis/obj{1,2}_{YYYY}_{MM}.jsonl.gz (one full API record per line; files are monthly windows of the
        API's app_date, which for PCT national-phase entries is the entry date, not the filing date I_22)
Output: data/clean/ua_sis/ua_sis_records.parquet, one row per record (obj_type_id x app_number):
  obj_type_id (1 invention, 2 utility model), obj_state (1 application, 2 protection document), app_number,
  app_date (API), filing_date (I_22), filing_year, reg_no (I_11), reg_date (I_24), kind (I_13), ipc (list of full codes,
  spaces removed), applicants (I_71 names, Ukrainian spelling), applicant_cc (I_71 countries), owner_cc (I_73),
  inventor_cc (I_72, Ukrainian-spelling entries), prio_cc (I_30 countries), pct_no (I_86), attorney (I_74 present),
  title_uk, title_en (I_54), has_biblio (record carries I_22 and IPC; unpublished applications do not), last_update
        data/clean/ua_sis/discrepancies.csv (older duplicate versions of an application, set aside)
Unit: application. Only older duplicate versions are dropped; records without bibliographic data (not yet published) are kept with
has_biblio = False and their share per year is printed. No derived variables (domestic flags etc. are processing).
"""
import gzip
import json
import logging
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "ua_sis"
OUT = ROOT / "data" / "clean" / "ua_sis"
log = logging.getLogger("clean_ua_sis")


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def lst(d, key, field):
    return [x.get(field) for x in (d.get(key) or []) if isinstance(x, dict) and x.get(field)]


def row(r):
    d = r.get("data") or {}
    titles = d.get("I_54") or []
    return {
        "obj_type_id": r["obj_type_id"], "obj_state": r["obj_state"], "app_number": r["app_number"],
        "last_update": r.get("last_update"),
        "app_date": (r.get("app_date") or "")[:10] or None,
        "filing_date": d.get("I_22"), "reg_no": d.get("I_11") or r.get("registration_number"),
        "reg_date": d.get("I_24"), "kind": d.get("I_13"),
        "ipc": [c.replace(" ", "") for c in (d.get("IPC") or [])],
        "applicants": lst(d, "I_71", "I_71.N.U"),
        "applicant_cc": lst(d, "I_71", "I_71.C.U"),
        "owner_cc": lst(d, "I_73", "I_73.C"),
        "inventor_cc": lst(d, "I_72", "I_72.C.U"),
        "prio_cc": lst(d, "I_30", "I_33") or lst(d, "I_30", "I_30.C"),
        "pct_no": (lst(d, "I_86", "I_86.N") or [None])[0],
        "attorney": bool(d.get("I_74")),
        "title_uk": next((t.get("I_54.U") for t in titles if t.get("I_54.U")), None),
        "title_en": next((t.get("I_54.E") for t in titles if t.get("I_54.E")), None),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(ROOT / "data" / "logs" / "clean_ua_sis.log", "w")])
    # ---- load + profile ----
    files = sorted(RAW.glob("obj[12]_*.jsonl.gz"))
    man = json.loads((RAW / "manifest.json").read_text())["months"]
    check(len(files) == len(man) == 336, f"expected 336 monthly files (2 types x 14 years x 12), found {len(files)} / manifest {len(man)}")
    rows, n_lines = [], 0
    for f in files:
        k = 0
        for line in gzip.open(f, "rt", encoding="utf-8"):
            rows.append(row(json.loads(line)))
            k += 1
        check(k == man[f.name]["rows"], f"{f.name}: {k} lines, manifest says {man[f.name]['rows']}")
        n_lines += k
    d = pd.DataFrame(rows)
    log.info("records read: %d from %d files", n_lines, len(files))
    # ---- pre-assertions ----
    check(d.obj_type_id.isin([1, 2]).all() and d.obj_state.isin([1, 2]).all(), "unexpected obj_type_id / obj_state codes")
    # the API occasionally returns two versions of one application (different last_update): keep the newest and
    # record the others in discrepancies.csv
    d = d.sort_values(["obj_type_id", "app_number", "last_update"])
    dup = d.duplicated(["obj_type_id", "app_number"], keep="last")
    log.info("older duplicate versions set aside: %d", dup.sum())
    check(dup.sum() <= 10, f"{dup.sum()} duplicate versions: more than expected, inspect the raw files")
    d[dup][["obj_type_id", "app_number", "last_update"]].assign(reason="older version of the same application; newest kept") \
        .to_csv(OUT / "discrepancies.csv", index=False)
    d = d[~dup].copy()
    # ---- transformations ----
    d["app_date"] = pd.to_datetime(d.app_date, errors="raise")
    d["filing_date"] = pd.to_datetime(d.filing_date, errors="coerce")
    d["reg_date"] = pd.to_datetime(d.reg_date, errors="coerce")
    d["filing_year"] = d.filing_date.dt.year.astype("Int64")
    d["has_biblio"] = d.filing_date.notna() & (d.ipc.str.len() > 0)
    # ---- post-assertions ----
    check(len(d) == n_lines - dup.sum(), "row count changed beyond the set-aside duplicates")
    bad = d[d.filing_date.notna() & ((d.filing_date.dt.year < 1990) | (d.filing_date > pd.Timestamp("2026-12-31")))]
    check(bad.empty, f"{len(bad)} filing dates out of range")
    # ---- profile + write ----
    prof = d.assign(y=d.filing_year.fillna(d.app_date.dt.year)).groupby(["obj_type_id", "y"]).agg(
        n=("app_number", "size"), share_biblio=("has_biblio", "mean"), share_grant=("obj_state", lambda s: (s == 2).mean()))
    log.info("records by type and filing year (API app_date year if I_22 missing):\n%s", prof.round(3).to_string())
    d = d.sort_values(["obj_type_id", "app_number"]).reset_index(drop=True)
    d.to_parquet(OUT / "ua_sis_records.parquet", index=False)
    log.info("written: %s (%d rows)", OUT / "ua_sis_records.parquet", len(d))


if __name__ == "__main__":
    main()
