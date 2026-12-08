"""Korean and Taiwanese export bans on Russia by product and date (neither country bans imports from Russia by
product: none found in the downloaded sources).

Input : data/raw/kr_sanctions/lawgokr_YYYYMMDD_notice*_annex2-2_*.pdf  (Annex 2-2 of the Public Notice on Trade of
        Strategic Items, PDF versions 2023-04-24 to 2026-09-01; file date = date in force)
        data/raw/tw_sanctions/trade_PageFile784625_list_ZH_20240530_*.pdf, ..._20241105_*.pdf  (Taiwan's high-tech
        list for Russia and Belarus, in force 14 Jun 2024 and 4 Dec 2024)
        Text is read with poppler's pdftotext (system tool, `pdftotext -layout`).
Output: data/clean/sanctions_lists/kr_ban_codes.csv, tw_ban_codes.csv  country, flow, version, source, code, ex
        (format S1-S3)

Rules (R1-R3)
  R1 Korea: every HS code written "dddd.dd" in Annex 2-2. The Russia/Belarus items carry the codes; the few items
     for other destinations (Syria, Iran) are chemicals by CAS number and carry none. Korea switched to HS codes on
     24 Feb 2024; the 57 (Mar 2022) and 798 (Apr 2023) earlier items are descriptions without codes and are not
     counted, so Korean coverage is zero before 2024 except for the few codes written in the 2023 text. The HWP-only
     versions (2022-03-26, 2023-03-24, 2023-04-28) have no HS codes (README) and are not read.
  R2 Taiwan: codes "dddd.dd" in Parts 2 and 3 of the list body (Part 1 is by ECCN, no codes). Before 2024 the list
     was ECCN-only: zero coverage. The first two HS lists (25 Jan and 8 Mar 2024) were not downloaded, so codes of
     the 14 Jun 2024 list are dated from the announcements: Part 2 (Common High Priority List electronics) 25 Jan
     2024, Part 3 machine tools (8456-8466) 8 Mar 2024, nitrocellulose (3912.20) 14 Jun 2024; codes new in the 4 Dec
     2024 list from that date.
  R3 versions are cumulative lists: the list in force at a date is the latest version dated on or before it.
"""
import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUTDIR = ROOT / "data" / "clean" / "sanctions_lists"
COLS = ["country", "flow", "version", "source", "code", "ex"]
HS = re.compile(r"\b(\d{4})\.(\d{2})\b")


def pdftext(p):
    return subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout


def korea():
    out = []
    for p in sorted((ROOT / "data" / "raw" / "kr_sanctions").glob("lawgokr_*_annex2-2_*.pdf")):
        ver = p.name.split("_")[1]
        codes = sorted({a + b for a, b in HS.findall(pdftext(p))})
        out += [{"version": ver, "source": "Annex 2-2", "code": c, "ex": False} for c in codes]
    r = pd.DataFrame(out).assign(country="KR", flow="export")[COLS]
    r.to_csv(OUTDIR / "kr_ban_codes.csv", index=False)
    print("Korea:", r.groupby("version").code.nunique().to_dict())


def taiwan_codes(p):
    t = pdftext(p)
    body = t[t.rfind("第二部分：電子零件"):]  # list body, after the table of contents
    p3 = body.find("第三部分")
    return ({a + b for a, b in HS.findall(body[:p3])}, {a + b for a, b in HS.findall(body[p3:])})


def taiwan():
    raw = ROOT / "data" / "raw" / "tw_sanctions"
    p2a, p3a = taiwan_codes(next(raw.glob("trade_PageFile784625_list_ZH_20240530_*.pdf")))
    p2b, p3b = taiwan_codes(next(raw.glob("trade_PageFile784625_list_ZH_20241105_*.pdf")))
    first = {}
    for c in p2a:
        first[c] = "20240125"
    for c in p3a:
        first[c] = "20240614" if c.startswith("3912") else "20240308"
    for c in (p2b | p3b) - (p2a | p3a):
        first[c] = "20241204"
    dropped = (p2a | p3a) - (p2b | p3b)
    print("Taiwan: Part 2", len(p2a), "Part 3", len(p3a), "new in Dec 2024", sorted((p2b | p3b) - (p2a | p3a)),
          "dropped", sorted(dropped))
    vers = sorted(set(first.values()))
    r = pd.DataFrame([{"version": v, "source": "High-tech list Part 2/3", "code": c, "ex": False}
                      for v in vers for c, d in first.items() if d <= v and not (v >= "20241204" and c in dropped)])
    r = r.assign(country="TW", flow="export")[COLS]
    r.to_csv(OUTDIR / "tw_ban_codes.csv", index=False)
    print("Taiwan:", r.groupby("version").code.nunique().to_dict())


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    korea()
    taiwan()


if __name__ == "__main__":
    main()
