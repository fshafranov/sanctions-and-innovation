"""UK export and import bans on Russia by product and date, from every revised version of the Russia (Sanctions) (EU
Exit) Regulations 2019 (SI 2019/855) on legislation.gov.uk.

Input : data/raw/uk_sanctions/uksi_2019_855_YYYY-MM-DD_data.xml  (47 point-in-time versions from 2021-03-11, plus
        the latest; file date = date from which that revised text is valid)
Output: data/clean/sanctions_lists/uk_ban_codes.csv  country, flow, version, source, code, ex  (format S1-S3)

Rules (K1-K3)
  K1 export-ban schedules (goods the regulations call "restricted goods", "relevant restricted goods" and
     energy-related goods): 2A critical-industry, 2B consumer communication devices, 2C aviation and space, 2D oil
     refining, 2E quantum and advanced materials, 3 energy-related, 3A luxury, 3C defence and security, 3E G7
     dependency and further goods, 3I Russia's vulnerable goods.
     Import-ban schedules (Part 5 import and acquisition prohibitions): 3B iron and steel, 3BA metals, 3D and 3DA
     revenue-generating goods, 3F oil and oil products, 3G gold, 3GA diamonds, 3H coal, 3HA uranium. LNG (defined in
     the regulation text, not in a schedule) is not covered.
  K2 code = first cell of a table row in the schedule, 4- to 10-digit UK commodity codes, optionally "ex"; a code
     covers every 6-digit product starting with its first min(length, 6) digits (as rule B2).
  K3 versions valid before 24 Feb 2022 are dropped (the 2019 regime's energy goods were an end-use licence list, as
     the EU's Annex II, rule B4). The "latest" file is dated by its valid-from date in the README (2026-05-20).
"""
import html
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "uk_sanctions"
OUT = ROOT / "data" / "clean" / "sanctions_lists" / "uk_ban_codes.csv"
EXPORT = {"2A", "2B", "2C", "2D", "2E", "3", "3A", "3C", "3E", "3I"}
IMPORT = {"3B", "3BA", "3D", "3DA", "3F", "3G", "3GA", "3H", "3HA"}
CODE = re.compile(r"^(ex\s*)?(\d{4}(?:\s?\d{2}){0,3})$", re.I)
LATEST = "20260520"


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def parse(path):
    t = path.read_text(encoding="utf-8")
    starts = []
    for m in re.finditer(r"<Schedule\b", t):
        n = re.search(r"<Number>(.*?)</Number>", t[m.start():m.start() + 800], re.S)
        if n:
            starts.append((m.start(), re.sub(r"(?i)schedule|\s", "", clean(n.group(1))).upper()))
    rows = []
    for k, (pos, num) in enumerate(starts):
        flow = "export" if num in EXPORT else "import" if num in IMPORT else None
        if flow is None:
            continue
        seg = t[pos:starts[k + 1][0] if k + 1 < len(starts) else len(t)]
        for tr in re.finditer(r"<xhtml:tr\b.*?</xhtml:tr>", seg, re.S):
            tds = re.findall(r"<xhtml:td\b.*?</xhtml:td>", tr.group(0), re.S)
            if not tds:
                continue
            cm = CODE.match(clean(tds[0]).replace(" ", " ").replace(".", ""))
            if cm:
                rows.append({"flow": flow, "source": f"Schedule {num}", "code": cm.group(2).replace(" ", ""),
                             "ex": bool(cm.group(1))})
    return rows


def main():
    out = []
    for p in sorted(RAW.glob("uksi_2019_855_*_data.xml")):
        d = p.stem.split("_")[3]
        ver = LATEST if d == "latest" else d.replace("-", "")
        if ver < "20220224":
            continue  # K3
        r = pd.DataFrame(parse(p))
        if not r.empty:
            out.append(r.assign(version=ver))
    r = pd.concat(out).assign(country="UK")
    cols = ["country", "flow", "version", "source", "code", "ex"]
    r = r[cols].drop_duplicates()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r.to_csv(OUT, index=False)
    print(r.groupby(["version", "flow"]).code.nunique().unstack(fill_value=0).to_string())
    print(r[r.version == r.version.max()].groupby(["flow", "source"]).agg(n=("code", "nunique"), ex=("ex", "mean"))
          .round(2).to_string())


if __name__ == "__main__":
    main()
