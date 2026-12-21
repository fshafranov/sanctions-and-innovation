"""Download WIPO's International Patent Classification (IPC) scheme, edition 2026.01, with the title of every class,
subclass, main group and subgroup (IPC1, 21 Dec 2026; user request: the full IPC texts, to build a map from IPC
main groups / subgroups to HS products one level below the Lybbert-Zolas subclass crosswalk).

Source: WIPO IT support and download area, https://www.wipo.int/classifications/data/ipc/ITSupport_and_download_area/
(edition 20260101, the one in force on the download date; 20270101 is listed but not yet in force). Files:
  IPC_scheme_title_list/EN_ipc_title_list_20260101.zip  flat list: symbol, title (English)
  MasterFiles/ipc_scheme_20260101.zip                    full scheme XML (hierarchy, dot levels, notes, references; EN + FR)
  MasterFiles/ipc_definitions_20260101.zip               definitions (longer explanatory texts, for part of the scheme)
  MasterFiles/ipc_catchwordindex_20260101.zip            catchword index (keywords -> symbols)
  MasterFiles/ipc_concordancelist_20260101.zip           old -> new symbols for this edition's changes
  valid_symbol_list/ipc_valid_symbols_20260101.zip       valid symbols with introduction dates
Only English and French are published by WIPO; the Russian edition (Rospatent/FIPS) is not part of this download.
Output: data/raw/wipo_ipc_scheme/<files, unmodified>, manifest.json (sha256, bytes, url, date per file)
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "wipo_ipc_scheme"
BASE = "https://www.wipo.int/classifications/data/ipc/ITSupport_and_download_area/20260101"
FILES = ["IPC_scheme_title_list/EN_ipc_title_list_20260101.zip",
         "MasterFiles/ipc_scheme_20260101.zip",
         "MasterFiles/ipc_definitions_20260101.zip",
         "MasterFiles/ipc_catchwordindex_20260101.zip",
         "MasterFiles/ipc_concordancelist_20260101.zip",
         "valid_symbol_list/ipc_valid_symbols_20260101.zip"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for f in FILES:
        url = f"{BASE}/{f}"
        dest = OUT / Path(f).name
        if not dest.exists():
            subprocess.run(["curl", "-sSL", "--fail", "-m", "600", "-A", "Mozilla/5.0", "-o", str(dest), url], check=True)
        b = dest.read_bytes()
        assert b[:2] == b"PK", f"{dest.name} is not a zip file"
        rows.append({"file": dest.name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "url": url,
                     "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        print(f"{dest.name}: {len(b):,} bytes")
    (OUT / "manifest.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
