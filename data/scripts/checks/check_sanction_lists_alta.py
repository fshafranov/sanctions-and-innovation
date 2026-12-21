"""Cross-check (not part of the measure): our parsed ban lists vs the alta.ru list of restrictions on trade with Russia,
country by country and by direction, each at the "as of" date alta states for that country (user request 21 Dec 2026:
"compare where we have differences with alta"). The pipeline does not read the alta data.

Input : data/raw/alta_forbidden_codes/html/forbidden_codes_all_countries_all_flows.html  (alta.ru, downloaded 2 Dec 2026)
        data/clean/sanctions_lists/{eu,us,uk,jp,kr}_ban_codes.csv  (our parses of the official texts)
        data/processed/sanction_lists/ban_hs07.csv                  (process_sanction_lists_hs07.py)
        data/processed/ru_trade/ru_trade_partner_hs6.parquet        (weights)
        data/clean/concordances/concord_hsvintage_hs07.csv
Output: data/processed/sanction_lists/check_alta.csv           country, flow, alta block group (ours / theirs scope),
          products and coalition-trade shares banned in ours, alta, both, only ours, only alta
        data/processed/sanction_lists/check_alta_products.csv  product-level differences (HS07, trade weight, our
          sources, alta blocks and descriptions)

Rules
  A1 alta codes are read as in the ban-coverage notebook: every 2-10 digit code in a cell with its "ex" flag, text
     after "за искл." (except) ignored. A code covers the HS 2022 six-digit products starting with its first min(len, 6)
     digits; share of an HS07 product = covered HS 2022 source codes / all its source codes (as rule L1 of the pipeline),
     so differences come from the lists, not from the conversion.
  A2 dates: alta's "as of" date per country (README: EU 23.04.2026, USA and KOR 09.04.2024, JPN 23.01.2025, UK
     07.11.2022); ours = the latest version on or before that date.
  A3 alta blocks are classified by their header into: in our scope (the measure's annexes/lists) or outside it (EU
     dual-use Art. 2a/2b, Japan's dual-use list, occupied regions Reg. 2022/263; UK 35% import duty). Both are
     reported; the headline comparison uses alta blocks in our scope.
  A4 weights: Russia's 2019-21 imports from the coalition (export bans) or exports to it (import bans), HS 28-97.
"""
import html
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
ALTA = ROOT / "data" / "raw" / "alta_forbidden_codes" / "html" / "forbidden_codes_all_countries_all_flows.html"
PAIRS = {"EU": ("EU", "eu", "20260423"), "USA": ("US", "us", "20240409"), "UK": ("UK", "uk", "20221107"),
         "JPN": ("JP", "jp", "20250123"), "KOR": ("KR", "kr", "20240409")}
FLOWS = {"Экспорт в РФ": "export", "Импорт из РФ": "import"}


def cell(td):
    td = re.sub(r"<br\s*/?>", " | ", td)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", td))).strip()


def read_alta():
    t = ALTA.read_text(encoding="utf-8", errors="replace")
    rows, group = [], None
    for tr in re.findall(r"<tr\b.*?</tr>", t, re.S):
        if "jSortableGroupHeader" in tr:
            group = cell(tr)
            continue
        tds = [cell(td) for td in re.findall(r"<td\b.*?</td>", tr, re.S)]
        if len(tds) >= 5:
            rows.append({"group": group, "code_raw": tds[0], "desc_en": tds[1], "desc_ru": tds[2], "country": tds[3],
                         "flow_raw": tds[4]})
    return pd.DataFrame(rows)


def split_codes(s):  # A1
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.split(r"(?i)за\s*искл", s)[0]
    out = []
    for part in re.split(r"[,;|]|(?=\bex\b)", s, flags=re.I):
        p = part.strip()
        ex = bool(re.match(r"(?i)^ex\b", p))
        p = re.sub(r"(?i)^ex\s*|^(группа|глава)\s*", "", p)
        d = re.sub(r"[\s. ]", "", p)
        if re.fullmatch(r"\d{2,10}", d):
            out.append((d, ex))
    return out


def scope(country, flow, g):  # A3
    h = g.lower()
    if country == "JPN" and "двойного назначения" in h:
        return "outside: Japan dual-use list"
    if country == "EU":
        if "двойного назначения" in h:
            return "outside: EU dual-use (Art. 2a/2b)"
        if "отдельных тер" in h or "днр" in h:
            return "outside: occupied regions (Reg. 2022/263)"
    if country == "UK" and "35%" in h:
        return "outside: UK 35% import duty (not a ban)"
    return "in scope"


def main():
    a = read_alta()
    a = a[a.country.isin(PAIRS)].copy()
    a["flows"] = a.flow_raw.map(lambda f: [FLOWS[k] for k in FLOWS if k in f])
    a = a.explode("flows").dropna(subset=["flows"]).rename(columns={"flows": "flow"})
    a["scope"] = [scope(c, f, g) for c, f, g in zip(a.country, a.flow, a.group)]
    a["parsed"] = a.code_raw.map(split_codes)
    no_code = a[a.parsed.str.len() == 0]
    a = a.explode("parsed").dropna(subset=["parsed"])
    a["code"], a["ex"] = a.parsed.str[0], a.parsed.str[1]

    conc = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_hsvintage_hs07.csv", dtype=str)
    conc = conc[conc.vintage == "HS2022"].copy()
    conc["n_src"] = conc.groupby("hs07").src.transform("size")

    def to_hs07(codes):
        """codes: DataFrame with code and a label column -> hs07, share, labels"""
        pre = codes.assign(pre=codes.code.str[:6])
        hits = [conc[conc.src.str.startswith(p)][["src", "hs07", "n_src"]].assign(lab=lab)
                for p, lab in zip(pre.pre, pre.lab)]
        if not hits:
            return pd.DataFrame(columns=["share", "labs"])
        h = pd.concat(hits)
        s = h.drop_duplicates("src").groupby("hs07").agg(n=("src", "size"), n_src=("n_src", "first"))
        labs = h.groupby("hs07").lab.agg(lambda x: " / ".join(sorted(set(x))))
        return pd.DataFrame({"share": s.n / s.n_src, "labs": labs})

    trade = pd.read_parquet(PROC / "ru_trade" / "ru_trade_partner_hs6.parquet")
    trade = trade[trade.year.between(2019, 2021) & ~trade.partner.isin(["CN", "XX"])]
    manuf = lambda s: s[(s.index.str[:2].astype(int) >= 28) & (s.index.str[:2].astype(int) <= 97)]
    W = {"export": manuf(trade[trade.flow == "ru_imports"].groupby("hs6").v.sum() / 3),
         "import": manuf(trade[trade.flow == "ru_exports"].groupby("hs6").v.sum() / 3)}

    ban = pd.read_csv(PROC / "sanction_lists" / "ban_hs07.csv", dtype={"version": str, "hs07": str})
    rows, prods = [], []
    for ac, (oc, file, date) in PAIRS.items():
        clean = pd.read_csv(ROOT / "data" / "clean" / "sanctions_lists" / f"{file}_ban_codes.csv",
                            dtype={"version": str, "code": str})
        for flow in ["export", "import"]:
            w = W[flow]
            g = ban[(ban.country == oc) & (ban.flow == flow) & (ban.version <= date)]
            o = g[g.version == g.version.max()].set_index("hs07").share if not g.empty else pd.Series(dtype=float)
            o = o.reindex(w.index, fill_value=0)
            c = clean[(clean.flow == flow) & (clean.version <= date)]
            c = c[c.version == c.version.max()] if not c.empty else c
            osrc = to_hs07(c.assign(lab=c.source)).labs if len(c) else pd.Series(dtype=str)
            x = a[(a.country == ac) & (a.flow == flow)]
            for sc in ["in scope", "all alta blocks"]:
                xs = x if sc == "all alta blocks" else x[x.scope == "in scope"]
                t = to_hs07(xs.assign(lab=xs.group.str[:80])) if len(xs) else pd.DataFrame(columns=["share", "labs"])
                tt = t.share.reindex(w.index, fill_value=0) if len(t) else pd.Series(0.0, index=w.index)
                rows.append({"country": oc, "flow": flow, "date": date, "alta_blocks": sc,
                             "alta_rows": len(xs), "alta_rows_without_code": int(((no_code.country == ac) &
                                                                                   (no_code.flow == flow)).sum()),
                             "products_ours": int((o > 0).sum()), "products_alta": int((tt > 0).sum()),
                             "products_only_ours": int(((o > 0) & (tt == 0)).sum()),
                             "products_only_alta": int(((tt > 0) & (o == 0)).sum()),
                             "share_ours": (w * o).sum() / w.sum(), "share_alta": (w * tt).sum() / w.sum(),
                             "share_both": (w * pd.concat([o, tt], axis=1).min(axis=1)).sum() / w.sum(),
                             "share_only_ours": (w * (o - tt).clip(lower=0)).sum() / w.sum(),
                             "share_only_alta": (w * (tt - o).clip(lower=0)).sum() / w.sum()})
                if sc == "all alta blocks":
                    d = pd.DataFrame({"ours": o, "alta": tt, "w": w})
                    d = d[(d.ours > 0) != (d.alta > 0)].copy()
                    d["side"] = d.ours.gt(0).map({True: "only ours", False: "only alta"})
                    d["our_sources"] = d.index.map(osrc) if len(osrc) else None
                    d["alta_blocks"] = d.index.map(t.labs) if len(t) else None
                    d["alta_scope"] = d.alta_blocks.map(lambda s: None if not isinstance(s, str) else
                                                        "; ".join(sorted({x2.scope.iloc[0] for x2 in [
                                                            xs[xs.group.str[:80] == b] for b in s.split(" / ")]
                                                            if len(x2)})))
                    prods.append(d.assign(country=oc, flow=flow, date=date).reset_index(names="hs07"))
    r = pd.DataFrame(rows)
    num = r.select_dtypes("float").columns
    r[num] = r[num].round(3)
    r.to_csv(PROC / "sanction_lists" / "check_alta.csv", index=False)
    p = pd.concat(prods).sort_values(["country", "flow", "w"], ascending=[True, True, False])
    p["w_share"] = p.w / p.groupby(["country", "flow"]).w.transform("sum")
    p.to_csv(PROC / "sanction_lists" / "check_alta_products.csv", index=False)
    pd.set_option("display.width", 250)
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
