"""Download OFAC's SDN list in the advanced XML format, which records when each entry was created (designation
date), unlike the OpenSanctions export (EL1, 9 Dec 2026).

Source: U.S. Treasury, Office of Foreign Assets Control, Sanctions List Service (public, no login):
        https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ADVANCED.XML
Output: data/raw/ofac_sdn/sdn_advanced.xml (as delivered), data/raw/ofac_sdn/manifest.json (url, date, bytes, sha256)
The file is the current list only: organisations removed before the download date are not in it.
"""
import hashlib
import json
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "ofac_sdn"
URL = "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ADVANCED.XML"
OUT.mkdir(parents=True, exist_ok=True)

r = requests.get(URL, timeout=600, headers={"User-Agent": "research-client"})
r.raise_for_status()
assert r.content.lstrip().startswith(b"<?xml"), "not an XML file"
(OUT / "sdn_advanced.xml").write_bytes(r.content)
meta = {"url": URL, "date_retrieved": date.today().isoformat(), "bytes": len(r.content),
        "sha256": hashlib.sha256(r.content).hexdigest()}
(OUT / "manifest.json").write_text(json.dumps(meta, indent=2))
print(meta)
