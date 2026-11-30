"""Prior-art citations in Rospatent search reports, one row per citing document x cited item (Q1, 28 Nov 2026;
user request: invention measures that account for citations and other quality metrics).

Each granted Russian invention (C1/C2, raw weeks/) and utility model (U1, raw weeks_U/) lists the documents the
examiner cited in the search report (field biblio.ru.citations_parsed). A parsed item with a document identity is a
patent citation; an item without one is non-patent literature (articles, books, standards). Kind codes are
normalised to Latin letters (the source mixes Cyrillic С/А/Т into them).

Input : data/raw/rospatent_api/weeks/*.json.gz, weeks_U/*.json.gz
Output: data/clean/rospatent_api/rospatent_citations.parquet
  citing_no (str, document number), citing_type ('inv' / 'um'), citing_kind, citing_filing (YYYY-MM-DD),
  citing_pub (YYYY-MM-DD), npl (bool), src ("parsed" by the platform or "regex", see rows()), cited_office, cited_no (str, leading zeros stripped), cited_kind,
  cited_pub (YYYY-MM-DD or None)
Checks printed: citing documents, items, NPL share, office shares, duplicates dropped.
"""
import gzip
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "rospatent_api"
OUT = ROOT / "data" / "clean" / "rospatent_api" / "rospatent_citations.parquet"
LAT = str.maketrans("АВСЕНКМОРТХУ", "ABCEHKMOPTXY")


def iso(d):
    d = (d or "").replace(".", "-")
    return d if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) else None


OFFICES = ("RU SU EA EP WO US JP CN KR DE GB FR CA AU CH AT IT ES NL SE FI DK NO BE PL CZ UA BY KZ IN BR TW IL HU "
           "SG NZ MX ZA DD BG RO PT IE GR TR SK SI LT LV EE HK AR CL").split()
PAT = re.compile(r"\b(" + "|".join(OFFICES) + r")\s?(\d[\d/\-]{2,}\d)\s?([A-ZА-Я]\d?)?(?![\w])")
DATE = re.compile(r"(\d{1,2})\.\s?(\d{2})\.\s?(\d{4})")
LETTERS = re.compile(r"[A-Za-zА-Яа-яЁё]")


def rows(h, typ):
    """Parsed items with a document identity are taken as they are. The platform's parser leaves many patent
    references without one (WO 2012/083359, missing commas, several references run together in one item), so
    items without an identity are re-parsed: every office-number(-kind) match is a patent reference (src='regex');
    the item also counts as non-patent literature if, after removing those matches and dates, at least 20 letters
    remain; an item with neither (e.g. '.') is dropped."""
    c, b = h.get("common", {}), h.get("biblio", {}).get("ru", {})
    base = {"citing_no": str(int(c.get("document_number", "0"))), "citing_type": typ,
            "citing_kind": (c.get("kind") or "").translate(LAT),
            "citing_filing": iso(c.get("application", {}).get("filing_date")), "citing_pub": iso(c.get("publication_date"))}
    for x in b.get("citations_parsed", []) or []:
        doc = (x.get("doc") or {}) if isinstance(x, dict) else {}
        num = re.sub(r"\D", "", doc.get("document_number") or "")
        if doc.get("publishing_office") and num:
            yield {**base, "npl": False, "src": "parsed", "cited_office": doc["publishing_office"].translate(LAT),
                   "cited_no": str(int(num)), "cited_kind": (doc.get("kind") or "").translate(LAT),
                   "cited_pub": iso(doc.get("publication_date"))}
            continue
        text = (x.get("text") if isinstance(x, dict) else str(x)) or ""
        for m in PAT.finditer(text):
            dm = DATE.search(text, m.end(), m.end() + 20)
            yield {**base, "npl": False, "src": "regex", "cited_office": m.group(1),
                   "cited_no": str(int(re.sub(r"\D", "", m.group(2)))), "cited_kind": (m.group(3) or "").translate(LAT),
                   "cited_pub": f"{dm.group(3)}-{dm.group(2)}-{int(dm.group(1)):02d}" if dm else None}
        rest = DATE.sub(" ", PAT.sub(" ", text))
        if len(LETTERS.findall(rest)) >= 20:
            yield {**base, "npl": True, "src": "regex", "cited_office": None, "cited_no": None, "cited_kind": None,
                   "cited_pub": None}


def main():
    out, ndoc = [], {"inv": set(), "um": set()}
    for folder, typ in [("weeks", "inv"), ("weeks_U", "um")]:
        for f in sorted((RAW / folder).glob("*.json.gz")):
            with gzip.open(f, "rt", encoding="utf-8") as g:
                for h in json.load(g):
                    ndoc[typ].add(str(int(h.get("common", {}).get("document_number", "0"))))
                    out += list(rows(h, typ))
    d = pd.DataFrame(out)
    n0 = len(d)
    d = d.drop_duplicates()  # a document re-published in two weekly files appears twice
    d.to_parquet(OUT, index=False)
    print(f"citing documents: inventions {len(ndoc['inv'])}, utility models {len(ndoc['um'])}")
    print(f"items {len(d)} (exact duplicates dropped {n0 - len(d)}); NPL share {d.npl.mean():.3f}")
    print("cited offices (patent items):", (d[~d.npl].cited_office.value_counts(normalize=True).head(12).round(3)).to_dict())
    docs = d.groupby(["citing_type", "citing_no"]).size()
    print("citing documents with any item:", docs.groupby(level=0).size().to_dict())


if __name__ == "__main__":
    main()
