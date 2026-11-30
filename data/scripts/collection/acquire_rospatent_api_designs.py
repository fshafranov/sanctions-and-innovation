"""Russian industrial designs (dataset dsgn_ru, kind S) from the Rospatent search platform API (27 Nov 2026; user
request: patent types not yet collected).

Same API, key handling, politeness and retry rules as acquire_rospatent_api.py (A1-A3), whose post() is reused.
  Query: q="*", datasets=["dsgn_ru"], application.filing_date in one calendar month, sort filing_date:asc, limit 500 with
  offset paging. Probe (27 Nov 2026): dsgn_ru holds 100,978 documents, all kind S, classified by Locarno class.
  Months: 1992-01 .. 2026-11, newest first. A final check compares the dataset total with the documents saved; if some
  are missing, those filed before 1992 are fetched into pre1992.json.gz and any remaining gap is printed.
Raw output: data/raw/rospatent_api/months_S/<YYYYMM>.json.gz (list of full hit records, as returned)
Usage: zsh -ic 'uv run python -I data/scripts/collection/acquire_rospatent_api_designs.py'
"""
import calendar
import gzip
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
sp = importlib.util.spec_from_file_location("acq", Path(__file__).resolve().parent / "acquire_rospatent_api.py")
acq = importlib.util.module_from_spec(sp)
sp.loader.exec_module(acq)
OUT = ROOT / "data" / "raw" / "rospatent_api" / "months_S"


def fetch(s, flt):
    hits, off, total = [], 0, None
    while True:
        j = acq.post(s, {"q": "*", "datasets": ["dsgn_ru"], "limit": acq.LIMIT, "offset": off, "filter": flt,
                         "sort": "filing_date:asc"})
        total = j.get("total", 0) if total is None else total
        hits += j.get("hits", [])
        off += acq.LIMIT
        time.sleep(acq.PAUSE)
        if off >= total or not j.get("hits"):
            return hits, total


def save(hits, dest):
    tmp = dest.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(hits, f, ensure_ascii=False)
    tmp.rename(dest)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update({"Authorization": "Bearer " + os.environ["ROSPATENT_TOKEN"], "Content-Type": "application/json"})
    months = [(y, m) for y in range(2026, 1991, -1) for m in range(12, 0, -1) if (y, m) <= (2026, 11)]
    t0, ndocs, short = time.time(), 0, 0
    for k, (y, m) in enumerate(months, 1):
        dest = OUT / f"{y}{m:02d}.json.gz"
        if dest.exists():
            continue
        flt = {"application.filing_date": {"range": {"gte": f"{y}{m:02d}01",
                                                     "lte": f"{y}{m:02d}{calendar.monthrange(y, m)[1]:02d}"}}}
        hits, total = fetch(s, flt)
        if len(hits) != total:
            short += 1
            print(f"  {y}-{m:02d}: got {len(hits)} of {total}; not saved, retried next run", flush=True)
            continue
        save(hits, dest)
        ndocs += len(hits)
        if k % 24 == 0:
            print(f"{time.strftime('%H:%M')} {k}/{len(months)} months, {ndocs} documents, last {y}-{m:02d}", flush=True)
    all_total = acq.post(s, {"q": "*", "datasets": ["dsgn_ru"], "limit": 0})["total"]
    got = sum(len(json.load(gzip.open(f, "rt"))) for f in OUT.glob("[0-9]*.json.gz"))
    print(f"done: {ndocs} new documents in {time.time() - t0:.0f}s; incomplete months {short}; "
          f"dataset total {all_total}, in monthly files {got}, gap {all_total - got}", flush=True)
    if all_total > got:
        hits, total = fetch(s, {"application.filing_date": {"range": {"lte": "19911231"}}})
        print(f"  filed before 1992: {total}", flush=True)
        if hits:
            save(hits, OUT / "pre1992.json.gz")


if __name__ == "__main__":
    sys.exit(main())
