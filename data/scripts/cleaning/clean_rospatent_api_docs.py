"""Parse the Rospatent full-text documents (acquire_rospatent_api_docs.py) into one row per patent (FT1, 28 Nov 2026).

Input : data/raw/rospatent_api/docs/<year>/part_*.jsonl.gz (full /docs responses; ST96 XML in claims, abstract, description)
Output: data/clean/rospatent_api/rospatent_api_docs.parquet
  doc_id, reg_no, kind,
  claims_text (plain text, claims separated by newlines), n_claims (numbered "1.", "2.", ... claims; 1 if unnumbered), n_indep
  (claims that do not refer to another claim: no "по п.", "по пп.", "по пункту", "по любому из", "according to claim"),
  first_claim_words, claim1_type (method: "способ"; use: "применение"; product: anything else),
  abstract_text (ru), abstract_words, description_words, n_drawings, n_prototype (documents cited in the search report),
  n_referred_from (documents citing the patent so far, as of the download; not windowed)
Checks printed: share with claims, descriptions; distribution of n_claims and claim1_type.
"""
import gzip
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "rospatent_api" / "docs"
OUT = ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_docs.parquet"
TAG = re.compile(r"<[^>]+>")
BLOCK = re.compile(r'<div[^>]*com:pNumber="(\d+)"[^>]*>(.*?)</div>', re.S)
DEP = re.compile(r"\bпо\s+(?:п\.|пп\.|пункт|любому\s+из|одному\s+из)|\bсогласно\s+п|\baccording\s+to\s+claim", re.I)


def plain(x):
    return re.sub(r"\s+", " ", TAG.sub(" ", x or "")).strip()


START = re.compile(r"^\s*(\d{1,3})\s*\.\s*\S")


def claim_blocks(xml):
    """Claims from the XML paragraph blocks (com:pNumber numbers paragraphs, not claims). A claim set with several
    claims numbers them "1.", "2.", ...: a block starting with the next expected number opens a new claim, every
    other block (tables, formulas, continuations) belongs to the current one. Without a leading "1." the whole text
    is one claim."""
    blocks = [plain(b) for _, b in BLOCK.findall(xml or "")] or [plain(xml)]
    blocks = [b for b in blocks if b]
    out, nxt = [], 1
    for b in blocks:
        m = START.match(b)
        if m and int(m.group(1)) == nxt:
            out.append(b)
            nxt += 1
        elif out:
            out[-1] += "\n" + b
        else:
            out.append(b)
    return out if (out and START.match(out[0])) else (["\n".join(blocks)] if blocks else [])


def row(d):
    c = d.get("common", {})
    cl = claim_blocks((d.get("claims") or {}).get("ru"))
    first = re.sub(r"^\s*1\s*\.\s*", "", cl[0]) if cl else ""
    w0 = first.split()[0].lower().replace("c", "с") if first else ""  # Latin c typed for Cyrillic с
    ab = plain((d.get("abstract") or {}).get("ru"))
    de = plain((d.get("description") or {}).get("ru"))
    return {
        "doc_id": d.get("id"), "reg_no": str(int(c.get("document_number", "0"))), "kind": c.get("kind"),
        "claims_text": "\n".join(cl), "n_claims": len(cl) if cl else None,
        "n_indep": sum(1 for x in cl if not DEP.search(x[:200])) if cl else None,
        "first_claim_words": len(first.split()) if first else None,
        "claim1_type": None if not first else ("method" if w0.startswith("способ") else "use" if w0.startswith("применение") else "product"),
        "abstract_text": ab, "abstract_words": len(ab.split()) if ab else None,
        "description_words": len(de.split()) if de else None, "n_drawings": len(d.get("drawings") or []),
        "n_prototype": len(d.get("prototype_docs") or []), "n_referred_from": len(d.get("referred_from") or []),
    }


def main():
    files = sorted(RAW.glob("*/part_*.jsonl.gz"))
    rows = [row(json.loads(line)) for f in files for line in gzip.open(f, "rt", encoding="utf-8")]
    d = pd.DataFrame(rows).drop_duplicates("doc_id")
    assert d.doc_id.notna().all(), "documents without an id"
    d.to_parquet(OUT, index=False)
    print(f"{len(d)} documents from {len(files)} parts")
    print("share with claims", round(d.n_claims.notna().mean(), 3), "| with description", round(d.description_words.notna().mean(), 3))
    print(d[["n_claims", "n_indep", "first_claim_words", "abstract_words", "description_words", "n_drawings", "n_prototype",
             "n_referred_from"]].describe().round(1).to_string())
    print(d.claim1_type.value_counts(normalize=True).round(3).to_string())


if __name__ == "__main__":
    main()
