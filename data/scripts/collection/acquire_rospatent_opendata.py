"""Russian registries of computer programs, databases and integrated-circuit topologies from Rospatent open data
(27 Nov 2026; user request: the registered IP types the patent search API does not serve).

These objects are registered, not patented. The Rospatent search platform API (acquire_rospatent_api*.py) has no dataset
for them (its dataset tree, checked 27 Nov 2026: ru_till_1994, ru_since_1994, cis, dsgn_ru and foreign offices); FIPS
pages are blocked (DDoS-Guard; not worked around). Rospatent publishes each full registry as one CSV, refreshed monthly:
  https://rospatent.gov.ru/opendata/7730176088-evm   computer programs (программы для ЭВМ)
  https://rospatent.gov.ru/opendata/7730176088-bd    databases (базы данных)
  https://rospatent.gov.ru/opendata/7730176088-tims  IC topologies (топологии интегральных микросхем)
  https://rospatent.gov.ru/opendata/7730176088-po    industrial designs (промышленные образцы); added because the search
                                                     API's dsgn_ru index stops at publications of 5 Dec 2023
Each dataset page lists every published version; the latest data-YYYYMMDD-structure-*.csv is taken, plus meta.csv.
Public, no key. TLS: the server omits GlobalSign's intermediate certificate, so Python's certifi bundle cannot verify it;
requests go through the system curl, which verifies the chain against the macOS trust store (verification stays on).
Columns include registration/application numbers and dates, authors and right holders with country
codes, the object's name and creation year.

Raw output: data/raw/rospatent_opendata/<set>/<file as published> (unmodified), manifest.json
Usage: uv run python -I data/scripts/collection/acquire_rospatent_opendata.py [--sets evm bd tims po]
"""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "rospatent_opendata"
BASE = "https://rospatent.gov.ru/opendata/7730176088-"


UA = "academic-research-client"


def curl(*args):
    return subprocess.run(["curl", "-sS", "-f", "-L", "-A", UA, "--retry", "5", "--retry-delay", "30", *args],
                          check=True, capture_output=True).stdout


def download(url, dest):
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    head = curl("-I", url).decode("latin-1")
    n = int(next((l.split(":")[1] for l in reversed(head.splitlines()) if l.lower().startswith("content-length")), 0))
    for k in range(6):  # the server resets long transfers (curl exit 56); resume the partial file
        try:
            curl("--retry-all-errors", "--max-time", "1800", "-C", "-", "-o", str(tmp), url)
            break
        except subprocess.CalledProcessError as e:
            print(f"  {url}: curl exit {e.returncode} at {tmp.stat().st_size if tmp.exists() else 0} bytes; resuming")
    else:
        raise RuntimeError(f"{url}: gave up after 6 attempts")
    assert not n or tmp.stat().st_size == n, f"{url}: got {tmp.stat().st_size} of {n} bytes"
    tmp.rename(dest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", nargs="+", default=["evm", "bd", "tims", "po"])
    a = ap.parse_args()
    man_path = OUT / "manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {"source": BASE + "<set>", "files": {}}
    for name in a.sets:
        page = curl("--max-time", "60", BASE + name).decode("utf-8", "replace")
        files = sorted(set(re.findall(rf"7730176088-{name}/(data-(\d{{8}})-structure-\d{{8}}\.csv)", page)),
                       key=lambda x: x[1])
        assert files, f"{name}: no data files listed on the page"
        latest = files[-1][0]
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        for fn in ["meta.csv", latest]:
            dest = d / fn
            if dest.exists() and fn != "meta.csv":
                print(f"{name}/{fn}: already here")
                continue
            download(f"{BASE}{name}/{fn}", dest)
            sha = hashlib.sha256(dest.read_bytes()).hexdigest()
            rows = sum(1 for _ in open(dest, encoding="utf-8-sig", errors="replace")) - 1 if fn != "meta.csv" else None
            man["files"][f"{name}/{fn}"] = {"bytes": dest.stat().st_size, "sha256": sha, "text_lines_minus_header": rows,
                                            "downloaded_utc": datetime.now(timezone.utc).isoformat()}
            print(f"{name}/{fn}: {dest.stat().st_size / 1e6:.1f} MB")
        man_path.write_text(json.dumps(man, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
