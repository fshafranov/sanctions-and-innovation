"""Full texts (abstract, claims, description, drawings list, cited and citing documents) of Russian domestic invention
patents from the Rospatent search platform's document endpoint (FT1, 28 Nov 2026; user request: claims and text
measures; first scope domestic inventions filed 2021-2022 "to see whether there is any change and what the metrics are").

Endpoint: GET https://searchplatform.rospatent.gov.ru/patsearch/v0.2/docs/<document id>, one document per request
(the search endpoint cannot return claims or descriptions; its "highlight" option returns snippets only). Same key as
acquire_rospatent_api.py (env ROSPATENT_TOKEN). The documentation states no rate limit; our rule A3 was one request at
a time with a 1 s pause. For this endpoint the user chose 4 parallel requests (28 Nov 2026), each worker waiting at least
PAUSE between its own requests; on HTTP 429/5xx or timeouts a worker backs off (30 s, 60 s, ... max 30 min) and the run
stops after MAX_FAIL consecutive failures in any worker; 400/401/403 stop at once. Response times are logged so a
slowdown is visible.

Population: domestic invention patents, mass filers dropped (as the main panels), filing years given by --years, from
data/processed/patent_quality/ru_domestic_patent_quality.parquet (so this collection step needs process_patent_quality.py
to have run once; in run_all it is a collection step, off by default); document id = RU<number><kind>_<publication date> of
the grant (C1/C2) in the API extract.
Raw output (unmodified responses): data/raw/rospatent_api/docs/<filing year>/part_<k>.jsonl.gz, 500 documents per part,
written only when a part is complete; manifest.json (documents, parts, sha256). A rerun skips documents already saved.
Usage: zsh -ic 'uv run python -I data/scripts/collection/acquire_rospatent_api_docs.py --years 2021 2022 [--max N]'
       (years are fetched in the order given; 28 Nov 2026 run: 2021 2022 2023 2024 2025 2020 2019 2018 2017 2016 2015)
"""
import argparse
import gzip
import hashlib
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "rospatent_api" / "docs"
URL = "https://searchplatform.rospatent.gov.ru/patsearch/v0.2/docs/"
WORKERS, PAUSE, MAX_FAIL, PART = 4, 1.0, 10, 500
_local = threading.local()


def session():
    if not hasattr(_local, "s"):
        s = requests.Session()
        s.headers.update({"Authorization": "Bearer " + os.environ["ROSPATENT_TOKEN"]})
        _local.s, _local.last = s, 0.0
    return _local.s


def fetch(doc_id):
    s, fails = session(), 0
    while True:
        wait = PAUSE - (time.monotonic() - _local.last)
        if wait > 0:
            time.sleep(wait)
        _local.last = time.monotonic()
        try:
            r = s.get(URL + doc_id, timeout=120)
            if r.status_code == 200:
                return doc_id, r.json(), time.monotonic() - _local.last
            if r.status_code == 404:
                return doc_id, None, time.monotonic() - _local.last
            msg = f"http {r.status_code}: {r.text[:120]!r}"
            if r.status_code in (400, 401, 403):
                raise SystemExit(f"stopping: {msg}")
        except requests.RequestException as e:
            msg = repr(e)[:120]
        fails += 1
        if fails >= MAX_FAIL:
            raise SystemExit(f"stopping: {MAX_FAIL} consecutive failures ({msg})")
        w = min(30 * 2 ** (fails - 1), 1800)
        print(f"  {doc_id}: fail {fails}: {msg}; waiting {w}s", flush=True)
        time.sleep(w)


def ids(years):
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet", columns=["reg_no", "app_year"])
    q = q[q.app_year.isin(years)]
    a = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet", columns=["reg_no", "kind", "pub_date"])
    d = q.merge(a, on="reg_no", how="left")
    assert d.kind.notna().all(), "patents without an API record"
    d["doc_id"] = "RU" + d.reg_no + d.kind + "_" + d.pub_date.str.replace(".", "", regex=False)
    return d.sort_values(["app_year", "reg_no"])[["app_year", "doc_id"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", type=int, nargs="+", default=[2021, 2022, 2023, 2024, 2025, 2020, 2019, 2018, 2017, 2016, 2015],
                    help="filing years, fetched in this order (default: the 28 Nov 2026 run)")
    ap.add_argument("--max", type=int, default=0, help="stop after N new documents (0 = all); for a test run")
    a = ap.parse_args()
    man_path = OUT / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"source": URL, "parts": {}}
    done = {x for p in man["parts"].values() for x in p["doc_ids"]}
    todo = ids(a.years)
    todo = todo[~todo.doc_id.isin(done)]
    if a.max:
        todo = todo.head(a.max)
    print(f"{len(done)} documents already saved; {len(todo)} to fetch with {WORKERS} workers", flush=True)
    t0, n, times, missing = time.time(), 0, [], []
    for y in a.years:  # in the order given, so the years needed first come first
        grp = todo[todo.app_year == y]
        (OUT / str(y)).mkdir(parents=True, exist_ok=True)
        k = sum(1 for p in man["parts"] if p.startswith(f"{y}/")) + 1
        batch = grp.doc_id.tolist()
        for i in range(0, len(batch), PART):
            chunk = batch[i:i + PART]
            with ThreadPoolExecutor(WORKERS) as ex:
                res = list(ex.map(fetch, chunk))
            got = [(d, j) for d, j, _ in res if j is not None]
            missing += [d for d, j, _ in res if j is None]
            times += [t for _, _, t in res]
            name = f"{y}/part_{k:04d}.jsonl.gz"
            tmp = OUT / (name + ".tmp")
            with gzip.open(tmp, "wt", encoding="utf-8") as g:
                for _, j in got:
                    g.write(json.dumps(j, ensure_ascii=False) + "\n")
            tmp.rename(OUT / name)
            man["parts"][name] = {"doc_ids": [d for d, _ in got], "missing_404": [d for d, j, _ in res if j is None],
                                  "sha256": hashlib.sha256((OUT / name).read_bytes()).hexdigest(),
                                  "downloaded_utc": datetime.now(timezone.utc).isoformat()}
            man_path.write_text(json.dumps(man, indent=1))
            n += len(chunk)
            k += 1
            rate = n / (time.time() - t0)
            print(f"{time.strftime('%H:%M')} {y} {name}: {len(got)} saved, {n}/{len(todo)} done, {rate:.2f} docs/s, "
                  f"median response {pd.Series(times[-len(chunk):]).median():.2f}s, ETA {(len(todo) - n) / rate / 3600:.1f} h", flush=True)
    print(f"done: {n} documents in {(time.time() - t0) / 60:.0f} min; 404 (not available): {len(missing)}", flush=True)


if __name__ == "__main__":
    main()
