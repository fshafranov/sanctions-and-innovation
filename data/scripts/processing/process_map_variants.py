"""Mapping appendix and rule MAP1 (26 Nov 2026): diagnostics of the product -> technology maps and a robustness
variant of the industry maps WITHOUT links to ISIC 33xx (repair and installation).

The main industry maps (process_hs_field_maps.py for fields, process_subclass_ban_coverage.py for subclasses) split
each HS07 product equally over all its ISIC4 links in the `concordance` package table, including repair/installation
(33xx). They stay the main maps. Here they are first REBUILT with the same code path and checked against the stored
files (identical), then rebuilt with 33xx links dropped (equal split over the remaining links; products whose only
links are 33xx drop out), as IND1 already does for the industry design. Coverage is recomputed as C1 (manufactured
HS 28-97, 2019-21 Western imports, eu2022 list at end-2023).

Input : data/clean/concordances/concord_hs_isic4.csv, Dorner-Harhoff vertical tables (area35, ipc4_frac),
        data/processed/hs_field_maps/*, subclass_ban_coverage/*, ru_imports/ru_imports_hs6.parquet,
        data/clean/eu_sanctions/eu_ban_hs07.csv
Output: data/processed/map_variants/
          hs07_field_industry_norepair.csv, hs07_subclass_industry_norepair.csv   hs07, field|subclass, w
          field_coverage_maps.csv      field, map (industry | industry_norepair | text), coverage
          subclass_coverage_maps.csv   subclass, field, map, coverage
          map_diagnostics.csv          map, level, statistic, value
          map_examples.csv             hs07, product, west_imports, ban_share, map, rank, field, w
          ipc_field_diagnostics.csv    statistic, value (patent side: IPC codes and WIPO fields per patent, 2015-2025)
          ipc_field_examples.csv       reg_no, app_year, title_ru, order, ipc, field, field_name
          isic_nace_examples.csv       hs07, isic4, group_first3 (old rule), nace4, nace3, w (rule M4, official table)
"""
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW, PROC = ROOT / "data" / "raw", ROOT / "data" / "processed"
_isn = importlib.util.spec_from_file_location("isic_nace", Path(__file__).resolve().parent / "isic_nace.py")
isic_nace = importlib.util.module_from_spec(_isn)
_isn.loader.exec_module(isic_nace)   # rule M4: official ISIC4 -> NACE2 correspondence
DH = RAW / "concordances" / "iab_dorner_harhoff"
OUT = PROC / "map_variants"
EXAMPLES = {"870323": "Cars, petrol 1.5-3 l", "854231": "Processors and controllers", "847130": "Laptops",
            "300490": "Medicaments, packaged", "901890": "Medical instruments n.e.s.", "940360": "Wooden furniture"}


def dh_vertical(level, kind):
    """Dorner-Harhoff vertical table: share of each NACE industry's patents in each field (area35) or subclass."""
    name = f"corrtab_w08_{level}_area35_ano.dta" if kind == "field" else f"corrtab_w08_{level}_ipc4_frac_ano.dta"
    v = pd.read_stata(DH / "vertical tables" / name)
    key = v.columns[0]
    v["nace"] = v[key].astype(str).str.extract(r"^(\d+)")[0].astype(int)
    v = v.copy().drop(columns=key).melt(id_vars="nace", var_name="f", value_name="w_nf")
    v["unit"] = v.f.str.split("_").str[1].astype(int) if kind == "field" else v.f.str.replace("ipc4_", "", regex=False)
    return v[v.w_nf > 0][["nace", "unit", "w_nf"]]


def links(drop_repair):
    c = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_hs_isic4.csv", dtype=str).rename(
        columns={"HS_6d": "hs07", "ISIC4_4d": "isic4"})
    c = c[c.isic4.str.fullmatch(r"\d{4}", na=False)].drop_duplicates()
    if drop_repair:
        c = c[c.isic4.str[:2] != "33"]
    c["k"] = 1 / c.groupby("hs07").isic4.transform("size")
    return c


def industry_map(kind, drop_repair):
    """Same steps as the main maps (M1, M3, M4): HS07 -> ISIC4 equal split -> NACE 3-digit (2-digit where the group is
    missing from the 3-digit table) -> field/subclass by the vertical table; weights renormalised per HS07."""
    v3, v2 = dh_vertical(3, kind), dh_vertical(2, kind)
    c = links(drop_repair)
    c = isic_nace.to_nace3(c, "k").rename(columns={"nace3": "nace"})   # M4, as the main maps
    has3 = c.nace.isin(set(v3.nace))
    c.loc[~has3, "nace"] = c.loc[~has3, "nace"] // 10
    x = pd.concat([c[has3].merge(v3, on="nace"), c[~has3].merge(v2, on="nace")])
    x["w"] = x.k * x.w_nf
    x = x.groupby(["hs07", "unit"]).w.sum().reset_index()
    x["w"] /= x.groupby("hs07").w.transform("sum")
    return x.rename(columns={"unit": kind})


def check_same(rebuilt, stored, unit):
    m = rebuilt.merge(stored, on=["hs07", unit], how="outer", suffixes=("_r", "_s")).fillna(0)
    diff = (m.w_r - m.w_s).abs().max()
    assert diff < 1e-9, f"rebuilt {unit} industry map differs from the stored one (max |diff| {diff})"
    print(f"rebuilt {unit} industry map = stored map (max |diff| {diff:.1e})")


def coverage(mp, unit, W, b):
    x = W.merge(mp, on="hs07").merge(b, on="hs07", how="left").fillna({"share": 0})
    x["den"] = x.w * x.W
    g = x.assign(num=x.den * x.share).groupby(unit)[["num", "den"]].sum()
    return (g.num / g.den).rename("coverage").reset_index()


PATENT_EXAMPLES = ["2821468", "2811704", "2820322", "2816024", "2839431", "2824771"]


def patent_side():
    """IPC code -> WIPO field (Schmoch 2008, as process_official_ipc_panels.py): how many codes and distinct fields a
    domestic invention patent has (API codes, mass filers dropped, filed 2015-2025), plus the example patents."""
    sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
    s10 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(s10)
    by_group, by_sub, names = s10.concordance()

    def field_of(code):
        m = re.match(r"([A-H]\d\d[A-Z])\s*(\d+)/", code)
        return (by_group.get((m.group(1), m.group(2))) or by_sub.get(m.group(1))) if m else None

    reg = pd.read_parquet(ROOT / "data" / "clean" / "rospatent" / "rospatent_inventions.parquet",
                          columns=["reg_no", "app_year", "domestic", "mass_filer"])
    reg["reg_no"] = reg.reg_no.astype(str)
    api = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet", columns=["reg_no", "ipc", "title_ru"])
    d = reg[reg.domestic & ~reg.mass_filer & reg.app_year.between(2015, 2025)].merge(api, on="reg_no")
    d["ipc"] = d.ipc.apply(list)
    d["fields"] = d.ipc.apply(lambda cs: {f for f in map(field_of, cs) if f})
    nf = d.fields.str.len()
    rows = [("patents (domestic, API codes, 2015-2025)", len(d)), ("IPC codes per patent (mean)", d.ipc.str.len().mean()),
            ("share with one code", (d.ipc.str.len() == 1).mean()),
            ("share with several codes, all in one field", ((d.ipc.str.len() > 1) & (nf == 1)).mean())]
    rows += [(f"share with {k} distinct field{'s' if k > 1 else ''}", (nf == k).mean()) for k in (1, 2)]
    rows += [("share with 3 or more distinct fields", (nf >= 3).mean()), ("share with no mappable code", (nf == 0).mean())]
    pd.DataFrame(rows, columns=["statistic", "value"]).to_csv(OUT / "ipc_field_diagnostics.csv", index=False)
    ex = d[d.reg_no.isin(PATENT_EXAMPLES)]
    out = [{"reg_no": r.reg_no, "app_year": int(r.app_year), "title_ru": r.title_ru, "order": i + 1, "ipc": c,
            "field": field_of(c), "field_name": names.get(field_of(c))} for r in ex.itertuples() for i, c in enumerate(r.ipc)]
    pd.DataFrame(out).to_csv(OUT / "ipc_field_examples.csv", index=False)
    print(pd.DataFrame(rows, columns=["statistic", "value"]).round(3).to_string(index=False))


ISIC_EXAMPLES = ["930690", "540233", "740311", "843280", "330499", "847130", "854231", "870323"]


def isic_nace_examples():
    """Rule M4: for example products, each ISIC link with the NACE group of the old rule (first 3 ISIC digits) and the
    NACE classes of the official correspondence."""
    c = links(True)
    cn = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_isic4_nace2.csv", dtype={"isic4": str, "nace4": str})
    x = c[c.hs07.isin(ISIC_EXAMPLES)].merge(cn, on="isic4", how="left")
    x["group_first3"] = x.isic4.str[:3]
    x[["hs07", "isic4", "group_first3", "nace4", "nace3", "w"]].to_csv(OUT / "isic_nace_examples.csv", index=False)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    patent_side()
    isic_nace_examples()
    fld_main = pd.read_csv(PROC / "hs_field_maps" / "hs07_field_industry.csv", dtype={"hs07": str})
    fld_text = pd.read_csv(PROC / "hs_field_maps" / "hs07_field_text.csv", dtype={"hs07": str})
    sub_main = pd.read_csv(PROC / "subclass_ban_coverage" / "hs07_subclass_industry.csv", dtype={"hs07": str})
    sub_text = pd.read_csv(PROC / "subclass_ban_coverage" / "hs07_subclass_text.csv", dtype={"hs07": str})
    check_same(industry_map("field", False), fld_main, "field")
    check_same(industry_map("subclass", False), sub_main, "subclass")
    fld_nr, sub_nr = industry_map("field", True), industry_map("subclass", True)
    fld_nr.to_csv(OUT / "hs07_field_industry_norepair.csv", index=False)
    sub_nr.to_csv(OUT / "hs07_subclass_industry_norepair.csv", index=False)

    imp = pd.read_parquet(PROC / "ru_imports" / "ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
    imp = imp[imp.hs07.str[:2].astype(int).between(28, 97)]
    W = imp[(imp.group == "west") & imp.year.between(2019, 2021)].groupby("hs07").v.mean().rename("W").reset_index()
    ban = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
    ban = ban[ban.list == "eu2022"]
    b = ban[ban.version == ban.version[ban.version <= "20231231"].max()][["hs07", "share"]]

    fmaps = {"industry": fld_main, "industry_norepair": fld_nr, "text": fld_text}
    smaps = {"industry": sub_main, "industry_norepair": sub_nr, "text": sub_text}
    fc = pd.concat([coverage(m, "field", W, b).assign(map=k) for k, m in fmaps.items()])
    # check: the main field coverage equals the stored C1 coverage
    stored = pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage.csv")
    stored = stored[(stored["map"] == "industry") & (stored["sample"] == "manuf") & (stored.event == "eu2022") & (stored.year == 2023)]
    chk = fc[fc["map"] == "industry"].merge(stored[["field", "coverage"]], on="field", suffixes=("", "_s"))
    assert (chk.coverage - chk.coverage_s).abs().max() < 1e-9, "field coverage does not reproduce the stored C1"
    fc.to_csv(OUT / "field_coverage_maps.csv", index=False)
    sub_field = pd.read_csv(PROC / "subclass_ban_coverage" / "subclass_ban_coverage.csv")[["subclass", "field"]].drop_duplicates()
    sc = pd.concat([coverage(m, "subclass", W, b).assign(map=k) for k, m in smaps.items()]).merge(sub_field, on="subclass", how="left")
    sc.to_csv(OUT / "subclass_coverage_maps.csv", index=False)

    # diagnostics --------------------------------------------------------------------------------------------
    c = links(False)
    c = c[c.hs07.str[:2].astype(int).between(28, 97)].merge(W, on="hs07", how="left").fillna({"W": 0})
    rep = c.isic4.str[:2] == "33"
    only_rep = c.assign(r=rep).groupby("hs07").r.all()
    rows = [("industry", "HS->ISIC", "manufactured HS products in the concordance", c.hs07.nunique()),
            ("industry", "HS->ISIC", "ISIC links per HS product (mean)", c.groupby("hs07").size().mean()),
            ("industry", "HS->ISIC", "share of HS products with a repair (33xx) link", c[rep].hs07.nunique() / c.hs07.nunique()),
            ("industry", "HS->ISIC", "import-weighted share of mapping weight on repair links", (c.k * c.W)[rep].sum() / (c.k * c.W).sum()),
            ("industry_norepair", "HS->ISIC", "HS products dropped (repair links only)", int(only_rep.sum())),
            ("industry_norepair", "HS->ISIC", "import share of dropped products", W[W.hs07.isin(only_rep[only_rep].index)].W.sum() / W.W.sum())]
    for k, m in fmaps.items():
        z = m[m.hs07.str[:2].astype(int).between(28, 97)]
        top = z.loc[z.groupby("hs07").w.idxmax()].set_index("hs07").field
        rows += [(k, "field", "HS products mapped", z.hs07.nunique()),
                 (k, "field", "fields with positive weight per product (mean)", z.groupby("hs07").size().mean()),
                 (k, "field", "weight of the top field (mean)", z.groupby("hs07").w.max().mean())]
        if k != "text":
            tt = fld_text.loc[fld_text.groupby("hs07").w.idxmax()].set_index("hs07").field
            common = top.index.intersection(tt.index)
            rows.append((k, "field", "same top field as the product-name map (share of products)", (top[common] == tt[common]).mean()))
    piv = fc.pivot(index="field", columns="map", values="coverage")
    for a, bb in [("industry", "text"), ("industry", "industry_norepair"), ("industry_norepair", "text")]:
        rows.append((f"{a} vs {bb}", "field", "correlation of field coverage (35 fields)", piv[a].corr(piv[bb])))
    sp = sc.pivot(index="subclass", columns="map", values="coverage").dropna()
    for a, bb in [("industry", "text"), ("industry", "industry_norepair")]:
        rows.append((f"{a} vs {bb}", "subclass", "correlation of subclass coverage", sp[a].corr(sp[bb])))
    pd.DataFrame(rows, columns=["map", "level", "statistic", "value"]).to_csv(OUT / "map_diagnostics.csv", index=False)

    ex = []
    for hs, name in EXAMPLES.items():
        for k, m in fmaps.items():
            t = m[m.hs07 == hs].nlargest(3, "w").reset_index(drop=True)
            for r, row in t.iterrows():
                ex.append({"hs07": hs, "product": name, "west_imports": W.set_index("hs07").W.get(hs, 0),
                           "ban_share": b.set_index("hs07").share.get(hs, 0), "map": k, "rank": r + 1,
                           "field": int(row.field), "w": row.w})
    pd.DataFrame(ex).to_csv(OUT / "map_examples.csv", index=False)
    print(pd.DataFrame(rows, columns=["map", "level", "statistic", "value"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
