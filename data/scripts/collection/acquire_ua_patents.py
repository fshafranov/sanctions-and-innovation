"""Ukrainian inventions and utility models from the UKRNOI open-data API (СІС, sis.nipo.gov.ua).

Purpose: a comparison/placebo country for the Russian sanctions design. Each record carries the filing date (I_22),
IPC codes, applicant and inventor names with country codes (I_71, I_72), the applicant's address (I_98), kind code
(I_13), and for grants the registration number and date. Applications and granted patents are both returned (obj_state
1 = application, 2 = protection document); filter later.

Source: https://sis.nipo.gov.ua/api/v1/open-data/ (documented at /uk/services/api-description/). Public, no login.
Limit: 1 request per second, 10 records per page. Queried in monthly filing-date windows so a run can resume.

Usage:
  uv run python data/scripts/collection/acquire_ua_patents.py --types 1 --from-year 2012 --to-year 2025
  uv run python data/scripts/collection/acquire_ua_patents.py --types 1 2   # inventions + utility models
Output: data/raw/ua_sis/obj{type}_{YYYY}_{MM}.jsonl.gz (one full API record per line, unmodified), manifest.json
A month's file is written only once every page of that month has been fetched, so reruns skip finished months.
"""
import argparse
import gzip
import json
import logging
import time
from calendar import monthrange
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "ua_sis"
API = "https://sis.nipo.gov.ua/api/v1/open-data/"
PAUSE = 1.05  # minimum seconds between request starts (API limit: 1/s); response time counts toward it
log = logging.getLogger("acquire_ua_patents")
_last = [0.0]


def get(session, url, params=None, tries=6):
    for k in range(tries):
        wait = PAUSE - (time.monotonic() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.monotonic()
        try:
            r = session.get(url, params=params, timeout=120)
            if r.status_code == 200:
                return r.json()
            log.warning("HTTP %s on %s (try %d)", r.status_code, r.url, k + 1)
        except (requests.RequestException, ValueError) as e:
            log.warning("%s on %s (try %d)", type(e).__name__, url, k + 1)
        time.sleep(min(300, 10 * 2 ** k))
    raise RuntimeError(f"giving up on {url} {params}")


def fetch_month(session, obj_type, y, m):
    params = {"obj_type": obj_type, "app_date_from": f"01.{m:02d}.{y}", "app_date_to": f"{monthrange(y, m)[1]:02d}.{m:02d}.{y}"}
    d = get(session, API, params)
    count, rows = d["count"], list(d["results"])
    nxt = d["next"]
    while nxt:
        d = get(session, nxt.replace("http://", "https://", 1))
        rows += d["results"]
        nxt = d["next"]
    assert len(rows) == count, f"obj{obj_type} {y}-{m:02d}: got {len(rows)} of {count}"
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--types", type=int, nargs="+", default=[1], help="1 = inventions, 2 = utility models")
    ap.add_argument("--from-year", type=int, default=2012)
    ap.add_argument("--to-year", type=int, default=2025)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                        handlers=[logging.StreamHandler(), logging.FileHandler(OUT / "acquire.log")])
    s = requests.Session()
    s.headers["User-Agent"] = "academic-research-client"
    man_path = OUT / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"source": API, "months": {}}
    for t in a.types:
        for y in range(a.from_year, a.to_year + 1):
            for m in range(1, 13):
                f = OUT / f"obj{t}_{y}_{m:02d}.jsonl.gz"
                if f.exists():
                    continue
                rows = fetch_month(s, t, y, m)
                tmp = f.with_suffix(".tmp")
                with gzip.open(tmp, "wt", encoding="utf-8") as g:
                    for r in rows:
                        g.write(json.dumps(r, ensure_ascii=False) + "\n")
                tmp.rename(f)
                man["months"][f.name] = {"rows": len(rows), "downloaded_utc": datetime.now(timezone.utc).isoformat()}
                man_path.write_text(json.dumps(man, indent=1))
                log.info("obj%d %d-%02d: %d records", t, y, m, len(rows))


if __name__ == "__main__":
    main()
