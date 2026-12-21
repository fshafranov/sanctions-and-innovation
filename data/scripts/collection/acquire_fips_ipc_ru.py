"""Download the Russian edition of the IPC (МПК), edition 2026.01, from the FIPS website: one page per subclass, each
listing every main group and subgroup with its Russian title and dot level (IPC2, 21 Dec 2026; user request: Russian
IPC titles for the IPC group -> HS map, to match Russian patent and TN VED texts).

Source: https://new.fips.ru/publication-web/classification/mpk?view=detail&edition=2026&symbol=<subclass>
Subclass list: the 655 subclasses of WIPO's 2026.01 title list (data/raw/wipo_ipc_scheme, acquire_wipo_ipc_scheme.py).
Note: the site's robots.txt disallows /publication-web/ for automated access. The user authorised this collection
explicitly (21 Dec 2026, "I give you permission to scrape"); it is done slowly: one request at a time, 2 s pause,
about 655 requests in all, existing pages are not fetched again.
Output: data/raw/fips_ipc_ru/pages/<subclass>.html.gz (unmodified responses), manifest.json (url, bytes, sha256, date)
"""
import gzip
import hashlib
import json
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "fips_ipc_ru"
WIPO = ROOT / "data" / "raw" / "wipo_ipc_scheme" / "EN_ipc_title_list_20260101.zip"
URL = "https://new.fips.ru/publication-web/classification/mpk?view=detail&edition=2026&symbol={}"
PAUSE = 2.0


def subclasses():
    out = []
    with zipfile.ZipFile(WIPO) as z:
        for n in z.namelist():
            for line in z.read(n).decode("utf-8").splitlines():
                sym = line.split("\t")[0]
                if len(sym) == 4:
                    out.append(sym)
    return sorted(out)


def main(limit=None):
    (OUT / "pages").mkdir(parents=True, exist_ok=True)
    subs = subclasses()[:limit] if limit else subclasses()
    man_path = OUT / "manifest.json"
    man = {r["subclass"]: r for r in json.loads(man_path.read_text())} if man_path.exists() else {}
    for i, s in enumerate(subs):
        dest = OUT / "pages" / f"{s}.html.gz"
        if dest.exists():
            continue
        url = URL.format(s)
        for attempt in range(3):
            r = subprocess.run(["curl", "-sS", "--fail", "-m", "120", "-A", "Mozilla/5.0", url], capture_output=True)
            if r.returncode == 0 and r.stdout.count(b"data-symbol=") >= 2:  # page lists its codes (no </html> at the end)
                break
            time.sleep(10 * (attempt + 1))
        else:
            print(f"FAILED {s}", flush=True)
            continue
        dest.write_bytes(gzip.compress(r.stdout))
        man[s] = {"subclass": s, "url": url, "bytes": len(r.stdout), "sha256": hashlib.sha256(r.stdout).hexdigest(),
                  "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        man_path.write_text(json.dumps(sorted(man.values(), key=lambda x: x["subclass"]), indent=1))
        print(f"{i + 1}/{len(subs)} {s} {len(r.stdout):,} bytes", flush=True)
        time.sleep(PAUSE)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
