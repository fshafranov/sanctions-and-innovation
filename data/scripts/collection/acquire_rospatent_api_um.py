"""Russian utility models (kind U1) from the Rospatent search platform API (26 Nov 2026; user request: Russian
counterpart of the Ukrainian utility models, Russia's utility models are devices only).

Same API, key handling, politeness and retry rules as acquire_rospatent_api.py (A1-A3), whose post() is reused;
only the kind filter and the output folder differ.
  U1 query: q="*", filter country=RU, kind in {U1}, application.filing_date in one calendar week (Mon-Sun),
     sort filing_date:asc, limit 500 with offset paging. Test (26 Nov 2026): filings 6-12 Mar 2023 -> 116 documents
     (U1 alone and U1+U2+U9 give the same total).
  U2 order: weeks of 2022-01-03 .. 2026-11-15 first, then 2021 back to 2005 (the start of the long-run panels).
Raw output: data/raw/rospatent_api/weeks_U/<monday YYYYMMDD>.json.gz (list of full hit records, as returned)
Usage: zsh -ic 'uv run python -I data/scripts/collection/acquire_rospatent_api_um.py [--weeks N]'
"""
import argparse
import gzip
import importlib.util
import json
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
sp = importlib.util.spec_from_file_location("acq", Path(__file__).resolve().parent / "acquire_rospatent_api.py")
acq = importlib.util.module_from_spec(sp)
sp.loader.exec_module(acq)
OUT = ROOT / "data" / "raw" / "rospatent_api" / "weeks_U"


def weeks():
    def span(a, b):
        d = a - timedelta(days=a.weekday())
        while d <= b:
            yield d
            d += timedelta(days=7)
    first = list(span(date(2022, 1, 3), date(2026, 11, 15)))
    later = list(span(date(2005, 1, 1), date(2021, 12, 31)))[::-1]
    seen, out = set(), []
    for d in first + later:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weeks", type=int, default=0, help="fetch at most N new weeks (0 = all)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers.update({"Authorization": "Bearer " + os.environ["ROSPATENT_TOKEN"], "Content-Type": "application/json"})
    todo = [w for w in weeks() if not (OUT / f"{w:%Y%m%d}.json.gz").exists()]
    if a.weeks:
        todo = todo[:a.weeks]
    print(f"{len(todo)} weeks to fetch", flush=True)
    t0, ndocs, short = time.time(), 0, 0
    for k, w in enumerate(todo, 1):
        flt = {"application.filing_date": {"range": {"gte": f"{w:%Y%m%d}", "lte": f"{w + timedelta(days=6):%Y%m%d}"}},
               "country": {"values": ["RU"]}, "kind": {"values": ["U1"]}}
        hits, off, total = [], 0, None
        while True:
            j = acq.post(s, {"q": "*", "limit": acq.LIMIT, "offset": off, "filter": flt, "sort": "filing_date:asc"})
            total = j.get("total", 0) if total is None else total
            hits += j.get("hits", [])
            off += acq.LIMIT
            time.sleep(acq.PAUSE)
            if off >= total or not j.get("hits"):
                break
        if len(hits) != total:
            short += 1
            print(f"  week {w}: got {len(hits)} of {total}; not saved, will be retried on the next run", flush=True)
            continue
        tmp = OUT / f"{w:%Y%m%d}.json.gz.tmp"
        with gzip.open(tmp, "wt", encoding="utf-8") as f:
            json.dump(hits, f, ensure_ascii=False)
        tmp.rename(OUT / f"{w:%Y%m%d}.json.gz")
        ndocs += len(hits)
        if k % 25 == 0 or k == len(todo):
            print(f"{time.strftime('%H:%M')} {k}/{len(todo)} weeks, {ndocs} documents, last week {w}, "
                  f"{(time.time() - t0) / k:.1f} s/week", flush=True)
    print(f"done: {ndocs} documents in {time.time() - t0:.0f}s; incomplete weeks skipped: {short}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
