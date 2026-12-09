"""Download the Federal Tax Service (FNS) open dataset "average number of employees of organisations" (7707329152-sshr2019),
which lists every reporting legal entity with its full name and INN: the name -> INN register needed to link Rospatent
holders (names only) to RFSD (INN only) (OW2, 9 Dec 2026; user approval to download).

Source: https://www.nalog.gov.ru/opendata/7707329152-sshr2019/ (public, no login); the page lists one zip of XML files
per release. The latest release is taken (organisations reporting for the last year; organisations dissolved earlier
are not in it).
Output: data/raw/fns_sshr/<zip as delivered>, data/raw/fns_sshr/manifest.json (url, date, bytes, sha256)
"""
import hashlib
import json
import re
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "fns_sshr"
PAGE = "https://www.nalog.gov.ru/opendata/7707329152-sshr2019/"
UA = {"User-Agent": "Mozilla/5.0 (research-client)"}
OUT.mkdir(parents=True, exist_ok=True)

html = requests.get(PAGE, headers=UA, timeout=120).text
links = sorted(set(re.findall(r'https://file\.nalog\.ru/opendata/7707329152-sshr2019/data-\d{8}-structure-\d{8}\.zip', html)))
assert links, "no data link on the page"
url = max(links, key=lambda u: re.search(r"data-(\d{8})", u).group(1))
dest = OUT / url.rsplit("/", 1)[1]
h = hashlib.sha256()
with requests.get(url, headers=UA, stream=True, timeout=600) as r:
    r.raise_for_status()
    with open(dest, "wb") as f:
        for chunk in r.iter_content(1 << 20):
            f.write(chunk)
            h.update(chunk)
meta = {"page": PAGE, "url": url, "date_retrieved": date.today().isoformat(), "bytes": dest.stat().st_size,
        "sha256": h.hexdigest()}
(OUT / "manifest.json").write_text(json.dumps(meta, indent=2))
print(meta)
