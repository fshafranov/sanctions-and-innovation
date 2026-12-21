"""Download the Cooperative Patent Classification (CPC), edition 2026.08, in English: titles of all CPC symbols, the
symbol list, the scheme XML and the validity file (CPC1, 21 Dec 2026; user request: CPC next to the IPC for the
IPC/CPC group -> HS map; CPC is the EPO/USPTO extension of the IPC, ~250k symbols).

Source: CPC bulk download page, https://www.cooperativepatentclassification.org/cpcSchemeAndDefinitions/bulk
(edition 202608, the latest listed on 21 Dec 2026). Not downloaded: FullCPCDefinitionXML202608.zip (844 MB).
Output: data/raw/cpc_scheme/<files, unmodified>, manifest.json (sha256, bytes, url, date per file)
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "cpc_scheme"
BASE = "https://www.cooperativepatentclassification.org/sites/default/files/cpc/bulk"
FILES = ["CPCTitleList202608.zip", "CPCSymbolList202608.zip", "CPCSchemeXML202608.zip", "CPCValidityFile202608.zip"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for f in FILES:
        url = f"{BASE}/{f}"
        dest = OUT / f
        if not dest.exists():
            subprocess.run(["curl", "-sSL", "--fail", "-m", "900", "-A", "Mozilla/5.0", "-o", str(dest), url], check=True)
        b = dest.read_bytes()
        assert b[:2] == b"PK", f"{f} is not a zip file"
        rows.append({"file": f, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "url": url,
                     "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        print(f"{f}: {len(b):,} bytes")
    (OUT / "manifest.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
