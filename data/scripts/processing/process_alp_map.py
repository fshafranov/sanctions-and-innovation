"""A third map from traded products to the 35 WIPO technology fields: the Lybbert-Zolas ALP crosswalk (MAP3, 30 Nov 2026;
user request: a published map independent of the industry-chain map (Dorner-Harhoff) and the product-name map (title
classifier), whose rankings of the heavily banned fields barely agree).

ALP (Lybbert and Zolas 2014, Research Policy 43(3)): probability weights linking HS 2007 6-digit products to IPC
subclasses, from text mining of patent abstracts against product descriptions (version 2209, excluding services).
Input : data/raw/alp_crosswalk/ALP_IPC_Patent_v2209_Excl_Service.zip, member ALP_IPC_excl_service/HS2007/hs2007_6_to_ipc4.txt
        (hs2007_6, ipc4, probability_weight; weights sum to 1 per product)
        WIPO IPC-technology concordance (process_ru_patents_google.concordance): IPC subclass -> field. Subclasses that
        WIPO splits by group across fields (G01N, A61K, H04N, C13B, B01D, E01F; field 11 exists only as G01N 33/) are
        divided across fields by the share of their codes in Russian patents filed 2015-2021 that fall in each field
        (data/clean/rospatent_api/rospatent_api_biblio.parquet; shares listed in the log).
        Imports, ban list and coverage formula exactly as process_ban_coverage.py (rule C1-C3).
Output: data/processed/hs_field_maps/hs07_field_alp.csv          hs07, field, w (w sums to 1 per hs07)
        data/processed/ban_coverage/field_ban_coverage_alp.csv   same columns as field_ban_coverage.csv, map = "alp"
Kept apart from field_ban_coverage.csv so that existing scripts, which read two maps, are unchanged.
"""
import importlib.util
import io
import zipfile
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
ZIP = ROOT / "data" / "raw" / "alp_crosswalk" / "ALP_IPC_Patent_v2209_Excl_Service.zip"
MEMBER = "ALP_IPC_excl_service/HS2007/hs2007_6_to_ipc4.txt"
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
bc_spec = importlib.util.spec_from_file_location("bc", ROOT / "data" / "scripts" / "processing" / "process_ban_coverage.py")
bc = importlib.util.module_from_spec(bc_spec)
bc_spec.loader.exec_module(bc)


def sub_to_field():
    """IPC subclass -> {field: share}. Subclass-level WIPO assignments get share 1. Subclasses that WIPO splits by
    group (field 11 exists only as G01N 33/) are divided across their fields by the share of their IPC codes in
    Russian patents filed 2015-2021 (all codes of all documents in the Rospatent API extract) that fall in each field."""
    by_group, by_sub, _ = s10.concordance()
    out = {sub: {f: 1.0} for sub, f in by_sub.items()}
    split = {sub for (sub, _g) in by_group if sub not in by_sub}
    b = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet", columns=["app_year", "ipc"])
    codes = b[b.app_year.between(2015, 2021)].ipc.explode().dropna().astype(str)
    codes = codes[codes.str[:4].isin(split)]
    grp = codes.str.extract(r"^([A-H]\d\d[A-Z])\s*(\d+)/")
    for sub in sorted(split):
        g = grp[grp[0] == sub][1]
        groups = {gg: f for (ss, gg), f in by_group.items() if ss == sub}
        default = Counter(groups.values()).most_common(1)[0][0]   # groups not listed by WIPO: the subclass's main field
        cnt = Counter(groups.get(x, default) for x in g)
        tot = sum(cnt.values())
        out[sub] = {f: c / tot for f, c in cnt.items()} if tot else {default: 1.0}
        print(f"  {sub}: split by Russian patent codes ({tot}) -> " + ", ".join(f"field {f} {v:.2f}" for f, v in sorted(out[sub].items())))
    return out


def main():
    with zipfile.ZipFile(ZIP) as z:
        a = pd.read_csv(io.BytesIO(z.read(MEMBER)), dtype={"hs2007_6": str, "ipc4": str})
    a.columns = ["hs07", "ipc4", "p"]
    a["hs07"] = a.hs07.str.zfill(6)
    s = a.groupby("hs07").p.sum()
    print(f"ALP HS2007->IPC4: {len(a)} links, {a.hs07.nunique()} products; weight sums per product: "
          f"min {s.min():.3f}, median {s.median():.3f}, max {s.max():.3f}")
    m = sub_to_field()
    lost = a[~a.ipc4.isin(m)]
    print(f"IPC subclasses without a WIPO field: {lost.ipc4.nunique()} ({lost.p.sum() / a.p.sum():.3%} of weight): "
          f"{sorted(lost.ipc4.unique())[:15]}")
    sh = pd.DataFrame([(sub, f, v) for sub, d in m.items() for f, v in d.items()], columns=["ipc4", "field", "share"])
    a = a.merge(sh, on="ipc4")
    a["p"] = a.p * a.share
    x = a.groupby(["hs07", "field"]).p.sum().rename("w").reset_index()
    x["w"] /= x.groupby("hs07").w.transform("sum")
    x.to_csv(ROOT / "data" / "processed" / "hs_field_maps" / "hs07_field_alp.csv", index=False)
    print(f"alp map: {x.hs07.nunique()} HS07 codes, {x.field.nunique()} fields")

    # coverage: the formula of process_ban_coverage.py, for the ALP map
    ban = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
    imp = pd.read_parquet(ROOT / "data" / "processed" / "ru_imports" / "ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
    imp = imp[imp.group == "west"]
    imp["chapter"] = imp.hs07.str[:2].astype(int)
    out = []
    for lst, (pre, years) in bc.EVENTS.items():
        W = imp[imp.year.isin(pre)].groupby(["hs07", "chapter"]).v.mean().rename("W").reset_index()
        b = ban[ban.list == lst]
        for y in years:
            vers = b.version[b.version <= f"{y}1231"]
            if vers.empty:
                continue
            bv = b[b.version == vers.max()][["hs07", "share", "ex_only"]]
            for sname, keep in [("manuf", W.chapter.between(28, 97)), ("all", W.chapter > 0)]:
                d = W[keep].merge(x, on="hs07").merge(bv, on="hs07", how="left")
                d["share"] = d.share.fillna(0)
                d["share_noex"] = d.share.where(~d.ex_only.fillna(False).astype(bool), 0)
                d["den"] = d.w * d.W
                g = d.assign(num=d.den * d.share, num2=d.den * d.share_noex).groupby("field")[["num", "num2", "den"]].sum()
                out.append(pd.DataFrame({"map": "alp", "sample": sname, "event": lst, "year": y, "version": vers.max(),
                                         "field": g.index, "coverage": (g.num / g.den).values, "coverage_noex": (g.num2 / g.den).values}))
            share_matched = W[W.chapter.between(28, 97)].merge(x[["hs07"]].drop_duplicates(), on="hs07").W.sum() / W[W.chapter.between(28, 97)].W.sum()
            if y == years[0]:
                print(f"{lst}: {share_matched:.3f} of pre-period Western manufactured imports are on products in the ALP map")
    c = pd.concat(out)
    old = pd.read_csv(ROOT / "data" / "processed" / "ban_coverage" / "field_ban_coverage.csv")
    c["field_en"] = c.field.map(old.drop_duplicates("field").set_index("field").field_en)
    assert c[(c["sample"] == "manuf") & (c.event == "eu2022") & (c.year == 2023)].field.nunique() == 35
    c.to_csv(ROOT / "data" / "processed" / "ban_coverage" / "field_ban_coverage_alp.csv", index=False)
    s = pd.concat([old, c]).query("sample == 'manuf' and event == 'eu2022' and year == 2023").pivot(
        index="field_en", columns="map", values="coverage").sort_values("alp")
    print(s.round(2).to_string())
    print("correlations (Pearson):\n", s.corr().round(2).to_string())
    print("rank correlations:\n", s.corr(method="spearman").round(2).to_string())


if __name__ == "__main__":
    main()
