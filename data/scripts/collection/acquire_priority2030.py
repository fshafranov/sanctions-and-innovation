"""Participants of the Russian university programme "Priority 2030" (Приоритет 2030; government decree no. 729 of
13 May 2021; first selection announced 27 Sep / 5 Oct 2021) (P1, 28 Nov 2026; user request: test whether the
university patent growth comes from patent targets of the programme).

Source: the public JSON behind https://priority2030.ru/participants/ (data-participants-api-urls on that page):
GET https://api.socio.center/public/priority/list -> data.participants (id, inn, full name, short name, city, region,
founder ministry, state, group = track: 1 main track, 2 creative universities, 3 candidates, 4 reorganisation, 5 Far
East track). The list is the CURRENT one (as of the download), with no entry or exit year.
Raw output: data/raw/priority2030/participants_<YYYYMMDD>.json (unmodified response), manifest.json (sha256).
Usage: uv run python -I data/scripts/collection/acquire_priority2030.py
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "priority2030"
URL = "https://api.socio.center/public/priority/list"


def main():
    r = requests.get(URL, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    n = len(r.json()["data"]["participants"])
    assert n > 100, f"only {n} participants"
    now = datetime.now(timezone.utc)
    f = OUT / f"participants_{now:%Y%m%d}.json"
    OUT.mkdir(parents=True, exist_ok=True)
    f.write_bytes(r.content)
    man_p = OUT / "manifest.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {"source": URL, "files": {}}
    man["files"][f.name] = {"participants": n, "sha256": hashlib.sha256(r.content).hexdigest(), "downloaded_utc": now.isoformat()}
    man_p.write_text(json.dumps(man, indent=1))
    print(f"{n} participants -> {f.name}")


if __name__ == "__main__":
    main()
