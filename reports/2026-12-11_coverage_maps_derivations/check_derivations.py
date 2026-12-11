"""Numbers for the note coverage_maps_derivations_2026-12-11.tex (run from the project root):
    uv run python reports/2026-12-11_coverage_maps_derivations/check_derivations.py
Rebuilds the six product maps (industry, product-name, ALP x field, subclass) from their raw inputs with the formulas
of the note, compares them with the pipeline's map files, checks the nesting of field and subclass coverage, the
linearity of the 2023Q1 dose in b, and computes every worked example (aeroplanes 880240 and others).
Reads project files only; writes check_derivations_output.txt next to this script.
"""
import __main__
import contextlib
import importlib.util
import io
import os
import re
import sys
import zipfile
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path.cwd()
OUT = Path(__file__).resolve().parent / "check_derivations_output.txt"
RAW, CLEAN, PROC = ROOT / "data/raw", ROOT / "data/clean", ROOT / "data/processed"
DH = RAW / "concordances/iab_dorner_harhoff/vertical tables"
ALPZ = RAW / "alp_crosswalk/ALP_IPC_Patent_v2209_Excl_Service.zip"


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(open(os.devnull, "w")):
        s.loader.exec_module(m)
    return m


isic_nace = load("isic_nace", ROOT / "data/scripts/processing/isic_nace.py")
s10 = load("s10", ROOT / "data/scripts/processing/process_ru_patents_google.py")
alpmod = load("alp", ROOT / "data/scripts/processing/process_alp_map.py")
FIELDS = pd.read_csv(PROC / "ban_coverage/field_ban_coverage.csv").drop_duplicates("field").set_index("field").field_en
lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    lines.append(s)


def maxdiff(a, b, keys):
    m = a.merge(b, on=keys, how="outer", suffixes=("_here", "_file")).fillna(0)
    return float((m.w_here - m.w_file).abs().max()), len(a), len(b)


# ---------- common inputs ----------
imp = pd.read_parquet(PROC / "ru_imports/ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
W = (imp[(imp.group == "west") & imp.year.between(2019, 2021) & imp.hs07.str[:2].astype(int).isin(range(28, 98))]
     .groupby("hs07").v.mean().rename("W"))
ban = pd.read_csv(CLEAN / "eu_sanctions/eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
ban = ban[ban.list == "eu2022"]
b_end23 = ban[ban.version == "20231219"].set_index("hs07").share
b_feb23 = ban[ban.version == "20230226"].set_index("hs07").share
say(f"W: {len(W)} products, {W.sum() / 1e6:.1f} bn US$/yr (2019-21 mean, West, HS 28-97)")

# ---------- industry chain: HS07 -> ISIC4 (k) -> NACE3 (UNSD shares) ----------
hc = pd.read_csv(CLEAN / "concordances/concord_hs_isic4.csv", dtype=str).rename(columns={"HS_6d": "hs07", "ISIC4_4d": "isic4"})
hc = hc[hc.isic4.str.fullmatch(r"\d{4}", na=False)].drop_duplicates()
hc["k"] = 1 / hc.groupby("hs07").isic4.transform("size")
with contextlib.redirect_stdout(open(os.devnull, "w")):
    chain = isic_nace.to_nace3(hc.copy(), "k").rename(columns={"nace3": "nace"})


def dh_table(fname, col_to_unit):
    v = pd.read_stata(DH / fname)
    key = v.columns[0]
    v["nace"] = v[key].astype(str).str.extract(r"^(\d+)")[0].astype(int)
    v = v.drop(columns=key).melt(id_vars="nace", var_name="col", value_name="D")
    v["unit"] = v.col.map(col_to_unit)
    return v[v.D > 0][["nace", "unit", "D"]]


def industry_map(tab3, tab2):
    c = chain.copy()
    has3 = c.nace.isin(set(tab3.nace))
    c.loc[~has3, "nace"] = c.loc[~has3, "nace"] // 10
    x = pd.concat([c[has3].merge(tab3, on="nace"), c[~has3].merge(tab2, on="nace")])
    x["w"] = x.k * x.D
    raw = x.groupby(["hs07", "unit"]).w.sum().reset_index()
    r = raw.groupby("hs07").w.sum().rename("r")                       # r_p: kept mass before renormalising
    raw["w"] /= raw.hs07.map(r)
    return raw, r


fcol = lambda c: int(c.split("_")[1])
f3, f2 = dh_table("corrtab_w08_3_area35_ano.dta", fcol), dh_table("corrtab_w08_2_area35_ano.dta", fcol)
scol = lambda c: c.replace("ipc4_", "")
c3, c2 = dh_table("corrtab_w08_3_ipc4_frac_ano.dta", scol), dh_table("corrtab_w08_2_ipc4_frac_ano.dta", scol)
for nm, t in [("DH area35 3-digit", f3), ("DH ipc4 3-digit", c3)]:
    s = t.groupby("nace").D.sum()
    say(f"{nm}: row sums min {s.min():.4f} max {s.max():.4f} ({len(s)} industries)")
ind_f, r_if = industry_map(f3, f2)
ind_s, r_is = industry_map(c3, c2)
file_if = pd.read_csv(PROC / "hs_field_maps/hs07_field_industry.csv", dtype={"hs07": str}).rename(columns={"field": "unit"})
file_is = pd.read_csv(PROC / "subclass_ban_coverage/hs07_subclass_industry.csv", dtype={"hs07": str}).rename(columns={"subclass": "unit"})
say("industry field map rebuilt vs file: max|diff|, rows here, rows file =", maxdiff(ind_f, file_if, ["hs07", "unit"]))
say("industry subclass map rebuilt vs file:", maxdiff(ind_s, file_is, ["hs07", "unit"]))
for nm, r in [("field", r_if), ("subclass", r_is)]:
    lost = (1 - r).clip(lower=0)
    say(f"industry {nm}: products with kept mass r_p < 0.999: {(r < 0.999).sum()}, "
        f"import-weighted lost mass {(W.reindex(r.index).fillna(0) * lost).sum() / W.sum():.4f}")

# ---------- product names: classifier on TN VED names (HS22) -> HS07 ----------
t = pd.read_excel(RAW / "tnved/tnved_tws.xlsx", sheet_name="ТНВЭД", dtype=str)
t.columns = ["code", "name", "tariff", "more"]
t = t[t.code.str.fullmatch(r"\d{10}", na=False)].copy()
t["hs22"] = t.code.str[:6]


def joined(ps):
    seen = []
    for p in ps:
        for x in p:
            x = re.sub(r"[:;]\s*$", "", x.strip()).strip()
            if x and x.lower() not in ("прочие", "прочий", "прочая", "прочее") and x not in seen:
                seen.append(x)
    return " ".join(seen)


desc = t.assign(parts=t.name.str.split("🠺")).groupby("hs22").parts.apply(joined).str.lower().str.replace("ё", "е")
c22 = pd.read_csv(CLEAN / "concordances/concord_hs22_hs07.csv", dtype=str).rename(columns={"HS6_6d": "hs22", "HS3_6d": "hs07"})
c22["k"] = 1 / c22.groupby("hs22").hs07.transform("size")


def text_map(model_path, module_path, top=None):
    mod = load("m_" + Path(module_path).stem, module_path)
    __main__.Model = mod.Model
    m = joblib.load(model_path)
    P = m.proba(desc.values)
    cls = m.clf.classes_
    p = pd.DataFrame(P, index=desc.index, columns=cls)
    long = p.stack().rename("p").reset_index()
    long.columns = ["hs22", "unit", "p"]
    if top:  # keep the `top` most likely units per HS22 code (subclass map)
        long = long.sort_values(["hs22", "p"], ascending=[True, False]).groupby("hs22").head(top)
    x = long.merge(c22, on="hs22")
    x["w"] = x.p * x.k
    x = x.groupby(["hs07", "unit"]).w.sum().reset_index()
    x["w"] /= x.groupby("hs07").w.transform("sum")
    return x, p


txt_f, P_f = text_map(PROC / "title_fields/title_field_model.joblib", ROOT / "data/scripts/processing/process_title_fields.py")
txt_f["unit"] = txt_f.unit.astype(int)
txt_s, P_s = text_map(PROC / "title_subclasses/title_subclass_model.joblib",
                      ROOT / "data/scripts/processing/process_title_subclasses.py", top=10)
file_tf = pd.read_csv(PROC / "hs_field_maps/hs07_field_text.csv", dtype={"hs07": str}).rename(columns={"field": "unit"})
file_ts = pd.read_csv(PROC / "subclass_ban_coverage/hs07_subclass_text.csv", dtype={"hs07": str}).rename(columns={"subclass": "unit"})
say("text field map rebuilt vs file:", maxdiff(txt_f, file_tf, ["hs07", "unit"]))
say("text subclass map rebuilt vs file:", maxdiff(txt_s, file_ts, ["hs07", "unit"]))
srt = np.sort(P_s.values, axis=1)[:, ::-1]
say(f"text subclass: {P_s.shape[1]} classes; mass in top-10 per HS22 code: median {np.median(srt[:, :10].sum(1)):.3f}, "
    f"min {srt[:, :10].sum(1).min():.3f}")
say(f"text field: {P_f.shape[1]} classes; probability of the top field per HS22 code: median {np.median(P_f.max(1)):.3f}")

# ---------- ALP ----------
with zipfile.ZipFile(ALPZ) as z:
    a = pd.read_csv(io.BytesIO(z.read("ALP_IPC_excl_service/HS2007/hs2007_6_to_ipc4.txt")), dtype=str)
a.columns = ["hs07", "unit", "a"]
a["hs07"], a["a"] = a.hs07.str.zfill(6), a.a.astype(float)
a = a.groupby(["hs07", "unit"], as_index=False).a.sum()
s = a.groupby("hs07").a.sum()
say(f"ALP: {a.hs07.nunique()} products; sum_c a_pc min {s.min():.6f} max {s.max():.6f}")
with contextlib.redirect_stdout(open(os.devnull, "w")):
    sig = alpmod.sub_to_field()
S = pd.DataFrame([(c, f, v) for c, d in sig.items() for f, v in d.items()], columns=["unit", "field", "sigma"])
say("ALP subclasses split across fields (sigma < 1):",
    {c: {int(f): round(v, 3) for f, v in d.items()} for c, d in sig.items() if len(d) > 1})
say("ALP subclasses without a WIPO field:", sorted(set(a.unit) - set(S.unit)))
alp_s = a.rename(columns={"a": "w"})
alp_f = a.merge(S, on="unit").assign(w=lambda d: d.a * d.sigma).groupby(["hs07", "field"]).w.sum().reset_index()
alp_f = alp_f.rename(columns={"field": "unit"})
file_af = pd.read_csv(PROC / "hs_field_maps/hs07_field_alp.csv", dtype={"hs07": str}).rename(columns={"field": "unit"})
say("ALP field map rebuilt (no renormalisation) vs file:", maxdiff(alp_f, file_af, ["hs07", "unit"]))
say("ALP sum_f w_pf: min", round(alp_f.groupby("hs07").w.sum().min(), 6), "max", round(alp_f.groupby("hs07").w.sum().max(), 6))


# ---------- coverage, nesting, linearity ----------
def cov(mp, b):
    x = mp.merge(W.reset_index(), on="hs07")
    x["b"] = x.hs07.map(b).fillna(0)
    g = x.assign(D=x.w * x.W, N=x.w * x.W * x.b).groupby("unit")[["N", "D"]].sum()
    return g.assign(C=g.N / g.D)


# subclass -> field (sigma) for aggregating subclass coverage into fields
by_group, by_sub, _ = s10.concordance()
for nm, fm, sm in [("industry", ind_f, ind_s), ("text", txt_f, txt_s), ("alp", alp_f, alp_s)]:
    Cf = cov(fm, b_end23).C
    sub = cov(sm, b_end23).reset_index().merge(S, on="unit")
    agg = sub.assign(n=sub.sigma * sub.N, d=sub.sigma * sub.D).groupby("field")[["n", "d"]].sum()
    Ct = (agg.n / agg.d).reindex(Cf.index)
    say(f"nesting {nm}: field coverage vs import-weighted average of subclass coverage: "
        f"max|diff| {float((Cf - Ct).abs().max()):.2e}, corr {Cf.corr(Ct):.3f}")

per = pd.read_csv(PROC / "ban_coverage/field_ban_coverage_periods.csv")
ref = per[(per.scheme == "quarter") & (per.period == "2023Q1")].pivot(index="field", columns="map", values="cov22")
vers = sorted(ban.version.unique())
days = pd.date_range("2023-01-01", "2023-03-31")
vd = pd.to_datetime(pd.Series(vers), format="%Y%m%d")
inforce = pd.Series([vers[k] for k in vd.searchsorted(days, side="right") - 1]).value_counts()
bbar = sum(ban[ban.version == v].set_index("hs07").share.reindex(W.index).fillna(0) * n for v, n in inforce.items()) / inforce.sum()
say("2023Q1 versions in force (days):", inforce.sort_index().to_dict())
for nm, fm in [("industry", file_if.rename(columns={"unit": "unit"})), ("text", file_tf), ("alp", file_af)]:
    d = (cov(fm, bbar).C - ref[nm]).abs().max()
    say(f"linearity {nm}: coverage with day-averaged b vs 2023Q1 cov22 in the pipeline: max|diff| {d:.1e}")

# ---------- worked examples ----------
say("\n=== EXAMPLES ===")
say(f"Aeroplanes 880240: W = {W['880240'] / 1e3:.0f} $m/yr; b end-2023 = {b_end23.get('880240', 0):.2f}; "
    f"b 26 Feb 2023 = {b_feb23.get('880240', 0):.2f}")
e = chain[chain.hs07 == "880240"]
say("  industry chain HS->ISIC (k) ->NACE3:", e[["isic4", "nace", "k"]].values.tolist())
for n in sorted(e.nace.unique()):
    row = f3[f3.nace == n].sort_values("D", ascending=False).head(4)
    say(f"  DH row NACE {n}:", [(FIELDS[u][:28], round(d, 3)) for u, d in zip(row.unit, row.D)],
        "| textile+paper machines (28):", round(f3[(f3.nace == n) & (f3.unit == 28)].D.sum(), 3))
for nm, mp in [("industry", ind_f), ("text", txt_f), ("alp", alp_f)]:
    g = mp[mp.hs07 == "880240"].sort_values("w", ascending=False)
    say(f"  {nm} w_pf: fields>0 {len(g)}, >=0.05 {(g.w >= 0.05).sum()}:",
        [(FIELDS[u][:26], round(w, 3)) for u, w in zip(g.unit.head(8), g.w.head(8))],
        "| pharma", round(g[g.unit == 16].w.sum(), 3), "med", round(g[g.unit == 13].w.sum(), 3),
        "textile", round(g[g.unit == 28].w.sum(), 3))
say("  HS22 children of HS07 880240:", c22[c22.hs07 == "880240"].hs22.tolist())
for h in c22[c22.hs07 == "880240"].hs22:
    if h in P_f.index:
        pr = P_f.loc[h]
        say(f"   text P(field|{h}): transport {pr[32]:.3f}, pharma {pr[16]:.3f}, med {pr[13]:.3f}; desc: {desc[h][:70]}")
ga = a[a.hs07 == "880240"].sort_values("a", ascending=False)
say("  ALP a_pc:", [(u, round(v, 3)) for u, v in zip(ga.unit, ga.a)])
for f in [16, 13, 26]:
    for nm, mp in [("industry", ind_f), ("text", txt_f), ("alp", alp_f)]:
        x = mp[mp.unit == f].merge(W.reset_index(), on="hs07")
        x["b"] = x.hs07.map(b_feb23).fillna(0)
        x["d"] = x.w * x.W
        C = (x.d * x.b).sum() / x.d.sum()
        pl = x[x.hs07 == "880240"]
        rank = int((x.d > pl.d.sum()).sum()) + 1 if len(pl) else None
        say(f"  field {FIELDS[f]} ({nm}, 26 Feb 2023): C {C:.3f}; aeroplanes ${pl.d.sum() / 1e3:.0f}m of "
            f"${x.d.sum() / 1e3:.0f}m basket (s = {pl.d.sum() / x.d.sum():.3f}, rank {rank}); without aeroplanes "
            f"{(x[x.hs07 != '880240'].d * x[x.hs07 != '880240'].b).sum() / x[x.hs07 != '880240'].d.sum():.3f}")

for hs in ["300490", "901890", "854231", "847989"]:
    for nm, mp in [("industry", ind_f), ("text", txt_f), ("alp", alp_f)]:
        g = mp[mp.hs07 == hs].sort_values("w", ascending=False)
        say(f"  {hs} {nm}: n>0 {len(g)}:", [(FIELDS[u][:24], round(w, 2)) for u, w in zip(g.unit.head(4), g.w.head(4))])
ga = a[a.hs07 == "902780"]
say("ALP 902780 a_pc:", [(u, round(v, 3)) for u, v in zip(ga.unit, ga.a)], "| sigma G01N:", sig.get("G01N"),
    "| w_pf:", [(int(u), round(w, 3)) for u, w in zip(alp_f[alp_f.hs07 == '902780'].unit, alp_f[alp_f.hs07 == '902780'].w)])
x = ind_f[ind_f.unit == 13].merge(W.reset_index(), on="hs07")
x["b"] = x.hs07.map(b_feb23).fillna(0)
x["s"] = x.w * x.W / (x.w * x.W).sum()
say("medical technology basket (industry, 26 Feb 2023):",
    [(h, round(s, 3), round(b, 1)) for h, s, b in x.sort_values("s", ascending=False)[["hs07", "s", "b"]].head(5).values],
    "C =", round((x.s * x.b).sum(), 3), "basket $bn", round((x.w * x.W).sum() / 1e6, 1))
for hs in ["841919", "842139"]:
    say(f"split product {hs}: HS22 children", ban[(ban.version == '20230226') & (ban.hs07 == hs)][["share"]].values.ravel(),
        pd.read_csv(CLEAN / "concordances/concord_hsvintage_hs07.csv", dtype=str).query("vintage == 'HS2022' and hs07 == @hs").src.tolist())
s = b_feb23.reindex(W.index).fillna(0)
p = (s > 0) & (s < 1)
say(f"fractional b on 26 Feb 2023: {p.sum()} of {len(s)} products, {W[p].sum() / W.sum():.3f} of W; banned part {(W[p] * s[p]).sum() / W.sum():.3f}")
OUT.write_text("\n".join(lines) + "\n")
