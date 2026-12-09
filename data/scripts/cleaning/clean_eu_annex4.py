"""EU Annex IV of Reg. 833/2014: organisations under the EU's export restrictions for military end users, with their
Russian names, tax IDs and dates of listing (EL1, 9 Dec 2026). These listings are trade measures and are not in the
EU's financial-sanctions file, so OpenSanctions gives no EU date for them.

Input : data/raw/eu_sanctions/02014R0833-20260724.xhtml (latest consolidated version; its Annex IV keeps the date of
        listing of every entry back to 12.9.2014). Entries removed before that version are not covered; the number of
        English names in earlier versions that are missing from it is printed.
Output: data/clean/eu_sanctions/eu_annex4_entities.csv  number, name, local_name, aka, inn, listing_date, russia

Rules (A4-1 to A4-3)
  A4-1 Annex IV = text from the heading "ANNEX IV" to "ANNEX V"; entries start at a line "<n>." with n = 1, 2, ...
  A4-2 per entry: name = first line; local_name = text after "Local name:" up to the next field; aka = after "A.k.a:";
       inn = digits before "(Tax ID/INN)" (or after "INN"); listing_date = last d.m.yyyy date in the entry.
  A4-3 russia = the entry has an INN or its address names the Russian Federation.
"""
import html
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "eu_sanctions"
LATEST = RAW / "02014R0833-20260724.xhtml"
OUT = ROOT / "data" / "clean" / "eu_sanctions" / "eu_annex4_entities.csv"
FIELDS = r"(Local name|A\.k\.a|Address\(es\)|Address|Telephone|Website|Email|E-mail|Registration number|Tax|Date of registration|Other)"


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def annex4_text(path):
    t = html.unescape(re.sub(r"<[^>]+>", " \n", path.read_text(encoding="utf-8")))
    t = re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", t))
    st = [m.end() for m in re.finditer(r"\nANNEX IV \n", t)]
    check(len(st) >= 1, f"{path.name}: no Annex IV")
    s = st[-1]
    en = [m.start() for m in re.finditer(r"\nANNEX V \n", t) if m.start() > s]
    return t[s:(en[0] if en else len(t))]


def field(block, label):
    m = re.search(label + r"\s*:?\s*(.+?)(?=\n\s*" + FIELDS + r"\b|\n\d{1,2}\.\d{1,2}\.\d{4}\s*\n|$)", block, re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip(" ;") if m else None


txt = annex4_text(LATEST)
starts = [(int(m.group(1)), m.start(), m.end()) for m in re.finditer(r"\n(\d{1,4})\. \n", txt)]
ents, expect = [], 1
for i, (n, s, e) in enumerate(starts):   # keep the running sequence 1, 2, 3 ... (numbers inside entries are skipped)
    if n != expect:
        continue
    nxt = next((st for (m, st, _) in starts[i + 1:] if m == expect + 1), len(txt))
    ents.append((n, txt[e:nxt]))
    expect += 1
rows = []
for n, b in ents:
    lines = [x.strip() for x in b.split("\n") if x.strip()]
    dates = re.findall(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", b)
    inn = re.search(r"(\d{10,12})\s*\(Tax ID/INN\)|INN:?\s*(\d{10,12})", b)
    rows.append(dict(number=n, name=lines[0] if lines else None, local_name=field(b, "Local name"), aka=field(b, r"A\.k\.a"),
                     inn=(inn.group(1) or inn.group(2)) if inn else None,
                     listing_date=pd.Timestamp(int(dates[-1][2]), int(dates[-1][1]), int(dates[-1][0])) if dates else pd.NaT,
                     russia=bool(inn) or "Russian Federation" in b))
d = pd.DataFrame(rows)
check(len(d) > 900, f"only {len(d)} entries parsed")
check(d.number.is_unique, "duplicate entry numbers")
print(f"entries {len(d)}, Russian {d.russia.sum()}, with local name {d.local_name.notna().sum()}, INN {d.inn.notna().sum()}, "
      f"listing date {d.listing_date.notna().sum()}")
print(d.listing_date.dt.year.value_counts().sort_index().to_string())

# entries of earlier versions missing from the latest (delisted): English names only, as a count
latest_names = set(d.name.str.lower())
gone = set()
for f in sorted(RAW.glob("02014R0833-2*.xhtml")):
    if f == LATEST:
        continue
    try:
        a = annex4_text(f)
    except ValueError:
        continue
    for ln in a.split("\n")[2:]:
        ln = re.sub(r"\s*\(.*\)$", "", ln.strip()).lower()
        if 3 < len(ln) < 120 and not re.match(r"^\d+\.?$|^(local name|a\.k\.a|address|telephone|website|email|registration|tax|number|name|identifying|date of listing|list of|this annex)", ln):
            if ln not in latest_names and ln[:1].isalpha() and not re.search(r"\d{1,2}\.\d{1,2}\.\d{4}", ln):
                gone.add(ln)
print(f"lines of earlier Annex IV versions not found as entry names in the latest version (upper bound on delisted): {len(gone)}")
OUT.parent.mkdir(parents=True, exist_ok=True)
d.to_csv(OUT, index=False)
