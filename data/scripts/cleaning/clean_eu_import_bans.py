"""EU import bans on Russian goods by product and date, from every consolidated version of Council Regulation (EU)
No 833/2014 (the export side is clean_eu_sanctions.py, unchanged).

Input : data/raw/eu_sanctions/02014R0833-YYYYMMDD.xhtml  (same 35 consolidated versions as clean_eu_sanctions.py)
        data/clean/eu_sanctions/eu_ban_codes.csv          (export codes, list eu2022, re-labelled into the common format)
Output: data/clean/sanctions_lists/eu_ban_codes.csv  country, flow, version, source, code, ex
          flow = "export" (bans on selling to Russia) or "import" (bans on buying from Russia); one row per code as
          printed in that consolidated version; version = date of the consolidated version (YYYYMMDD).

Rules (S1-S3; the common format is shared by clean_{us,uk,jp,kr,tw}_sanctions.py)
  S1 import-ban annexes, identified by the article their title refers to: Art. 3g (Annex XVII, iron and steel),
     3i (XXI, "goods which generate significant revenues"), 3j (XXII, coal; merged into XXI later), 3m (XXV, crude oil
     and petroleum products; titles "3m and 3n"), 3o (XXVI gold, XXVII gold jewellery), 3p (XXXVIIIA diamonds).
     Not import bans and excluded: Annexes XXXI/XXXII ("3m paragraph 7/8", exemptions and quotas), XXIV (port access),
     XXVIII/XXIX (price cap), XXXVI/LI (partner-country lists, no codes). The 2025-26 LNG phase-out rests on a
     separate regulation and is not covered.
  S2 codes read as in rule B2 (clean_eu_sanctions.py): first cell of a table row, 2- to 8-digit CN codes, optionally
     "ex" (partial ban). Codes of 4+ digits only, so that numbered headings are never read as chapters.
  S3 dates are consolidated-version dates, as for the export side; phase-ins written into the articles (e.g. crude
     oil 5 Dec 2022, petroleum products 5 Feb 2023, steel processed in third countries) are not modelled.
"""
import html
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "eu_sanctions"
OUT = ROOT / "data" / "clean" / "sanctions_lists" / "eu_ban_codes.csv"

ART = re.compile(r"referred to in (?:[Aa]rticles? )(3g|3i|3j|3m|3o|3p)\b(?!\s*paragraph)")
CODE = re.compile(r"^(ex\s*)?(\d{2}(?:\s?\d{2}){0,3})$", re.I)


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def parse(path):
    t = path.read_text(encoding="utf-8")
    heads = [(m.start(), m.group(1).strip()) for m in
             re.finditer(r'<p class="title-annex-1"[^>]*>\s*ANNEX\s*([IVXL]+[A-Z]?)\s*</p>', t)]
    rows = []
    for k, (pos, annex) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(t)
        seg = t[pos:end]
        m = ART.search(clean(seg[:4000])[:300])
        if not m:
            continue
        for tr in re.finditer(r"<tr\b.*?</tr>", seg, re.S):
            tds = re.findall(r"<td\b.*?</td>", tr.group(0), re.S)
            if not tds:
                continue
            cell = clean(tds[0])
            if cell.lower() in ("", "ex") and len(tds) > 1:
                cell = (cell + " " + clean(tds[1])).strip()
            cm = CODE.match(cell.replace(" ", " ").replace(".", ""))
            if cm and len(cm.group(2).replace(" ", "")) >= 4:
                rows.append({"source": f"Annex {annex} (Art. {m.group(1)})",
                             "code": cm.group(2).replace(" ", ""), "ex": bool(cm.group(1))})
    return rows


def main():
    out = []
    for p in sorted(RAW.glob("02014R0833-*.xhtml")):
        r = pd.DataFrame(parse(p))
        if not r.empty:
            out.append(r.assign(version=p.stem.split("-")[1]))
    imp = pd.concat(out).assign(country="EU", flow="import")
    exp = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_ban_codes.csv", dtype={"version": str, "code": str})
    exp = exp[exp.list == "eu2022"].assign(country="EU", flow="export",
                                           source=lambda d: "Annex " + d.annex + " (Art. " + d.article.astype(str) + ")")
    cols = ["country", "flow", "version", "source", "code", "ex"]
    r = pd.concat([exp[cols], imp[cols]]).drop_duplicates()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r.to_csv(OUT, index=False)
    print(r.groupby(["version", "flow"]).size().unstack(fill_value=0).to_string())
    last = r[(r.flow == "import") & (r.version == r.version.max())]
    print(last.groupby("source").agg(n=("code", "size"), ex=("ex", "mean")).round(2).to_string())


if __name__ == "__main__":
    main()
