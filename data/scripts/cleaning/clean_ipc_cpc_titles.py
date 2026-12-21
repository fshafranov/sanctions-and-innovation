"""IPC (Russian + English) and CPC (English) titles in one table each, with the hierarchy spelled out (IPC3, 21 Dec 2026;
user request: titles of full IPC/CPC codes for an IPC/CPC group -> HS map below ALP's subclass level).

Input : data/raw/fips_ipc_ru/pages/<subclass>.html.gz          Russian IPC 2026.01, one page per subclass (FIPS)
        data/raw/wipo_ipc_scheme/EN_ipc_title_list_20260101.zip  English IPC 2026.01 (WIPO)
        data/raw/cpc_scheme/CPCTitleList202608.zip               English CPC 2026.08
Output: data/clean/classifications/ipc_titles.parquet
          symbol (as in the patent data, e.g. A61K31/50), subclass, kind (subclass / main_group / subgroup),
          dots (0 = main group, n = subgroup depth; from the FIPS page), parent (symbol one level up; the subclass for
          main groups), title_ru, title_en (own title, dots and edition marks such as [2,7] removed),
          heading_en (WIPO guidance heading above the group, if any, e.g. "Surgery"),
          path_ru, path_en (titles from the main group down to the symbol, joined with " > ": subgroup titles read as
          continuations of their parents), subclass_title_ru, subclass_title_en
        data/raw/... unchanged; data/clean/classifications/cpc_titles.parquet
          symbol, subclass, kind, level (CPC title-list level: 0 = main group), parent, title_en, path_en,
          in_ipc (symbol also exists in IPC 2026.01)
Rules: T1 the hierarchy comes from the dots / levels in scheme order: a row's parent is the nearest earlier row in the
       same main group with one dot (level) less. T2 symbols are written without spaces and with the main group number
       unpadded, as in the Rospatent API data (A61K31/50, A61K8/00).
Checks printed: FIPS vs WIPO symbol sets per subclass; share of the 2015-2025 patents' IPC and CPC codes with titles.
"""
import gzip
import html
import re
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "clean" / "classifications"
ROW = re.compile(r'data-symbol="([^"]+)">.*?<div class="mpk_section_note">(.*?)</div>', re.S)
EDITION = re.compile(r"(\s*\[[0-9,.\s]+\])+\s*$")  # one or more edition marks at the end, e.g. [2006.01, 2025.01]


def norm(sym):
    """'A61K 31/50' or 'A61K0031500000' -> 'A61K31/50' (T2)."""
    s = sym.replace(" ", "")
    if re.fullmatch(r"[A-H]\d\d[A-Z]\d{4}\d{6}", s):
        return f"{s[:4]}{int(s[4:8])}/{s[8:].rstrip('0').ljust(2, '0')}"
    m = re.fullmatch(r"([A-H]\d\d[A-Z])(\d+)/(\d+)", s)
    return f"{m.group(1)}{int(m.group(2))}/{m.group(3)}" if m else s


def clean_title(t):
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t))).strip()
    return EDITION.sub("", t.lstrip(".").strip())


def hierarchy(df, depth_col):
    """T1: parent and path within each main group, in scheme order."""
    parents, paths = [], {"ru": [], "en": []}
    stack = []  # (depth, symbol, {lang: path})
    langs = [c[-2:] for c in df.columns if c in ("title_ru", "title_en")]
    for r in df.itertuples():
        if r.kind == "subclass":
            stack = []
            parents.append(None)
            for lg in langs:
                paths[lg].append(None)
            continue
        d = getattr(r, depth_col)
        while stack and stack[-1][0] >= d:
            stack.pop()
        parent = stack[-1][1] if stack else r.subclass
        own = {lg: getattr(r, f"title_{lg}") for lg in langs}
        path = {lg: (f"{stack[-1][2][lg]} > {own[lg]}" if stack and stack[-1][2][lg] and own[lg] else own[lg])
                for lg in langs}
        parents.append(parent)
        for lg in langs:
            paths[lg].append(path[lg])
        stack.append((d, r.symbol, path))
    df["parent"] = parents
    for lg in langs:
        df[f"path_{lg}"] = paths[lg]
    return df


def ipc(cpc_level):
    rows = []
    for f in sorted((RAW / "fips_ipc_ru" / "pages").glob("*.html.gz")):
        page = gzip.decompress(f.read_bytes()).decode("utf-8", "replace")
        for m in ROW.finditer(page):
            raw = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
            rows.append({"symbol": norm(m.group(1).strip()), "dots": len(raw) - len(raw.lstrip(".")),
                         "title_ru": clean_title(m.group(2))})
        # subclass title: the text after "<subclass> " that follows the "(На уровень вверх)" link, up to the subclass
        # index ("Содержание подкласса") or the first group row
        sc = f.name[:4]
        head = page[:page.find('data-symbol="')]
        txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "|", head)))
        a = txt.find(f"|{sc} ", txt.find("На уровень вверх"))
        if a >= 0:
            b = txt.find("Содержание подкласса", a)
            title = txt[a + len(sc) + 2: b if b > 0 else len(txt)]
            title = re.sub(r"\s*\|\s*", " ", title)
            title = re.sub(r"\s+([,;)])", r"\1", re.sub(r"\(\s+", "(", re.sub(r"\s+", " ", title))).strip(" |")
            title = re.split(r"\s*Примечани", title)[0]  # drop the subclass notes
            title = EDITION.sub("", re.sub(r"\s*\[\d{4}\.\d{2}\]", "", title)).strip()  # edition marks such as [2023.01]
            rows.append({"symbol": sc, "dots": 0, "title_ru": title})
    ru = pd.DataFrame(rows).drop_duplicates("symbol")
    with zipfile.ZipFile(RAW / "wipo_ipc_scheme" / "EN_ipc_title_list_20260101.zip") as z:
        en = pd.concat([pd.read_csv(z.open(n), sep="\t", header=None, names=["sym", "title_en"], dtype=str, quoting=3)
                        for n in sorted(z.namelist())])
    en = en[en.sym.str.len().isin([4, 14])].copy()  # subclasses and groups (scheme order)
    en["symbol"] = en.sym.map(norm)
    en["title_en"] = en.title_en.map(lambda t: EDITION.sub("", str(t)).strip())
    # WIPO lists guidance headings (e.g. "Surgery") under the symbol of the first group they introduce: keep the group's
    # own title (last row) and store the heading separately
    dup = en.symbol.duplicated(keep="last")
    heading = en[dup].groupby("symbol").title_en.agg(" / ".join)
    en = en[~dup].copy()
    en["heading_en"] = en.symbol.map(heading)
    d = en[["symbol", "title_en", "heading_en"]].merge(ru, on="symbol", how="left")
    d["subclass"] = d.symbol.str[:4]
    d["kind"] = d.symbol.map(lambda s: "subclass" if len(s) == 4 else ("main_group" if s.endswith("/00") else "subgroup"))
    d.loc[d.kind == "subclass", "dots"] = 0
    d.loc[d.kind == "main_group", "dots"] = 0
    # dots for symbols without a FIPS row (pages not fetched): the CPC level of the same symbol (equal to the IPC dots
    # for shared symbols; checked below)
    both = d.dots.notna() & d.symbol.isin(cpc_level.index) & d.kind.eq("subgroup")
    print(f"IPC dots = CPC level for shared subgroups: {(d.dots[both] == d.symbol[both].map(cpc_level)).mean():.4f}")
    d["dots"] = d.dots.fillna(d.symbol.map(cpc_level)).fillna(0)
    have = set(ru.symbol)
    pages = {f.name[:4] for f in (RAW / "fips_ipc_ru" / "pages").glob("*.html.gz")}
    miss = d[~d.symbol.isin(have) & d.subclass.isin(pages) & d.kind.ne("subclass")]
    extra = sorted(set(ru.symbol) - set(d.symbol))
    print("FIPS symbols not in WIPO 2026.01:", extra)
    print(f"IPC: {len(d):,} symbols (WIPO); FIPS pages {len(pages)} of {d.subclass.nunique()} subclasses; "
          f"symbols in fetched subclasses without a Russian title: {len(miss)}; FIPS symbols not in WIPO: "
          f"{len(set(ru.symbol) - set(d.symbol))}")
    d["dots"] = d.dots.astype("Int64")
    d = hierarchy(d, "dots")
    sub = d[d.kind == "subclass"].set_index("subclass")
    d["subclass_title_ru"] = d.subclass.map(sub.title_ru)
    d["subclass_title_en"] = d.subclass.map(sub.title_en)
    assert d.symbol.is_unique
    return d[["symbol", "subclass", "kind", "dots", "parent", "title_ru", "title_en", "heading_en", "path_ru", "path_en",
              "subclass_title_ru", "subclass_title_en"]]


def cpc_raw():
    with zipfile.ZipFile(RAW / "cpc_scheme" / "CPCTitleList202608.zip") as z:
        c = pd.concat([pd.read_csv(z.open(n), sep="\t", header=None, names=["symbol", "level", "title_en"], dtype=str,
                                   quoting=3, keep_default_na=False) for n in sorted(z.namelist())])
    c = c[c.symbol.str.len().eq(4) | c.symbol.str.contains("/")].copy()
    c["subclass"] = c.symbol.str[:4]
    c["kind"] = c.symbol.map(lambda s: "subclass" if len(s) == 4 else ("main_group" if s.endswith("/00") else "subgroup"))
    c["level"] = pd.to_numeric(c.level, errors="coerce").fillna(0).astype(int)
    return c


def cpc(c, ipc_symbols):
    c = hierarchy(c, "level")
    c["in_ipc"] = c.symbol.isin(ipc_symbols)
    print(f"CPC: {len(c):,} symbols; also in IPC: {c.in_ipc.mean():.3f}")
    return c[["symbol", "subclass", "kind", "level", "parent", "title_en", "path_en", "in_ipc"]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    craw = cpc_raw()
    i = ipc(craw.set_index("symbol").level)
    c = cpc(craw, set(i.symbol))
    i.to_parquet(OUT / "ipc_titles.parquet", index=False)
    c.to_parquet(OUT / "cpc_titles.parquet", index=False)
    b = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet",
                        columns=["app_year", "ipc", "cpc"])
    b = b[b.app_year.between(2015, 2025)]
    for col, t, lab in [("ipc", i, "title_ru"), ("ipc", i, "title_en"), ("cpc", c, "title_en")]:
        e = b[col].explode().dropna()
        ok = e.isin(set(t.symbol[t[lab].notna()]))
        print(f"2015-2025 patents' {col.upper()} code mentions with {lab}: {ok.mean():.3f}")
    print(i[i.symbol.isin(["A61K8/00", "A61K31/50"])][["symbol", "dots", "path_ru"]].to_string(index=False))


if __name__ == "__main__":
    main()
