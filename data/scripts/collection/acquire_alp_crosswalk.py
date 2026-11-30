"""Download the Lybbert-Zolas "Algorithmic Links with Probabilities" (ALP) IPC crosswalk, version 2209, excluding
service industries (the version the authors recommend) (MAP3, 30 Nov 2026; user request: a third, published map from
traded products to technology fields, independent of the industry-chain and product-name maps).

Source: Nikolas Zolas's crosswalk page (https://sites.google.com/site/nikolaszolas/PatentCrosswalk), linked from
Travis Lybbert's UC Davis page and the WIPO publication page of Lybbert and Zolas (2014). File on Google Drive,
id 1wsIflv45zCyLNvB1mcSWGS6vhfNC_qxv, "ALP_IPC_Patent_v2209_Excl_Service.zip" (4,926,289 bytes on 30 Nov 2026).
No licence stated; the authors ask users to cite Lybbert and Zolas (2014), Research Policy 43(3), 530-542.
Output: data/raw/alp_crosswalk/ALP_IPC_Patent_v2209_Excl_Service.zip (unmodified), manifest.json (sha256, size, date)
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "alp_crosswalk"
FILE_ID = "1wsIflv45zCyLNvB1mcSWGS6vhfNC_qxv"
NAME = "ALP_IPC_Patent_v2209_Excl_Service.zip"
URL = f"https://drive.usercontent.google.com/download?id={FILE_ID}&export=download&confirm=t"
EXPECTED_BYTES = 4926289


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / NAME
    if not dest.exists():
        subprocess.run(["curl", "-sSL", "--fail", "-m", "300", "-o", str(dest), URL], check=True)
    size = dest.stat().st_size
    assert size == EXPECTED_BYTES, f"unexpected size {size} (expected {EXPECTED_BYTES}); the file may have changed"
    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    (OUT / "manifest.json").write_text(json.dumps({
        "file": NAME, "bytes": size, "sha256": sha, "source": URL,
        "page": "https://sites.google.com/site/nikolaszolas/PatentCrosswalk",
        "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=2))
    print(f"{NAME}: {size} bytes, sha256 {sha}")


if __name__ == "__main__":
    main()
