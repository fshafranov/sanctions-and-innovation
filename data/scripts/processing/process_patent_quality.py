"""Quality-adjusted invention measures for domestic Russian invention patents (Q1, 28 Nov 2026; user request:
measures that account for citations and other metrics used in the literature). Definitions and sources:
reports/patent_quality_measures_2026-11-28.tex; decision Q1 in ANALYSIS_PLAN.md.

Population: as the official-IPC panels (process_official_ipc_panels.py): domestic, mass filers dropped, invention
patents, filing years 2000-2025, official IPC codes. Citing documents: every granted Russian invention and utility
model (all applicants) in the Rospatent API extract (clean_rospatent_citations.py).

Patent-level measures (Q1a-Q1k):
  Q1a fwd3   forward citations received from RU inventions/utility models published within 3 years of the cited
             patent's filing date (window complete for filings to 2023; NaN after). A citation matches when office is
             RU and the number equals the patent's number with kind A/C1/C2 (applications and grants share numbers).
  Q1b fwd3_x the same without self-citations (citing and cited documents share a normalised holder name).
  Q1c fwd5   5-year window (complete for filings to 2021).
  Q1d top10  fwd3 > 0 and at or above the 90th percentile of fwd3 in the same filing year x first field.
  Q1e bwd_pat, bwd_npl, npl_any: patent and non-patent (science) references in the search report.
  Q1f bwd_foreign: share of patent references to offices other than RU/SU/EA; bwd_west: share to 2022-coalition
             offices plus EP.
  Q1g bwd_age: median (filing year - cited publication year) over patent references.
  Q1h orig   originality, 1 - sum of squared subclass shares of the cited RU inventions found in the extract (all
             their distinct subclasses, fractional), bias-corrected by N/(N-1), N cited patents >= 2.
  Q1i scope  number of distinct IPC subclasses; team = number of inventors (registry authors).
  Q1j newcomb 1 if the patent contains a pair of subclasses that no RU invention (any applicant, filed from 1994)
             had combined in an earlier filing year, counting only subclasses already used in RU inventions filed
             before 2010 (Q1j', 28 Nov 2026: subclasses created by later IPC versions, e.g. B64U drones or H10B-H10H
             semiconductors, made every pair with them "new" and drove most of the post-2022 rise).
             newcomb_all keeps the first definition, for comparison only.
  Q1k composite index: equal-weight mean of z-scores (within filing year) of log(1+fwd3), npl_any, log(scope) and
             newcomb, in the spirit of the OECD composite quality index (Squicciarini, Dernis & Criscuolo 2013), which
             averages normalised indicators; qindex_nofwd drops log(1+fwd3) and is defined for every filing year.
             (A first principal component was tried first and dropped: the components are nearly uncorrelated and
             PC1 only picked up the substitution between patent and non-patent references; loadings in pca_loadings.csv.)
  inforce (registry "actual"), reported only descriptively. bwd_cn: share of patent references to CN (descriptive).
  Holder-adjusted versions (Q1l, 28 Nov 2026): x_adj = x - (2015-19 mean of x in the patent's holder type) + 2015-19
             mean of x, so that unit-year means of x_adj do not move when the mix of universities, research institutes,
             firms and individuals changes; for npl_any, orig, scope, team, bwd_pat, newcomb, qindex_nofwd.

Output (data/processed/patent_quality/):
  ru_domestic_patent_quality.parquet    one row per patent
  field_year_quality.csv, subclass_year_quality.csv, industry_year_quality.csv
     unit, year, n (fractional count, = official n_frac), quality-weighted counts (q_cit3 = sum fwd3, q_cit3x,
     q_cited = patents with fwd3 > 0, q_top10, q_npl, q_newcomb), and means (m_*), fractional weights as in O2;
     industries via the Dorner-Harhoff horizontal table exactly as IND1 (process_industry_panel.py).
  pca_loadings.csv, validation.csv (measure means by holder type and by Western co-invention)
  diagnostics_by_year.csv (Q1m): yearly means 2010-2025 of each measure in five versions: all domestic patents;
     holder-adjusted; within first-subclass x holder-type cells (mean of within-cell deviations + overall mean);
     domestic patents granted within 1.5 years of filing (constant grant lag; filings to 2024); patents of foreign
     holders (same office and examiners; small and selected after 2021 because of the PCT national-phase delay);
     and (28 Nov 2026, user request) domestic patents in health fields (WIPO 13 medical technology, 14 organic fine
     chemistry, 15 biotechnology, 16 pharmaceuticals, 18 food chemistry; any of a patent's fields) and in the other
     fields, with the health share of patents in column health_share.
"""
import importlib.util
import re
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW, CLEAN, PROC = ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "data" / "processed"
OUT = PROC / "patent_quality"


def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


off = load("off", ROOT / "data" / "scripts" / "processing" / "process_official_ipc_panels.py")
COALITION = load("cr", ROOT / "data" / "scripts" / "cleaning" / "clean_rospatent.py").COALITION
WEST_OFF = COALITION | {"EP"}
DOMESTIC_OFF = {"RU", "SU", "EA"}
END = pd.Timestamp("2026-11-09")
HEALTH = {13, 14, 15, 16, 18}  # WIPO fields as in 63_explore_growth_subclasses.py  # last weekly file of the extract


def norm(name):
    return re.sub(r"\s+", " ", re.sub(r"\([A-Z]{2}\)\s*$", "", name or "")).strip().lower().replace("ё", "е")


def forward(api, um, cit, pop):
    """fwd3, fwd3_x, fwd5 for the patents in pop (reg_no, filing)."""
    c = cit[~cit.npl & (cit.cited_office == "RU") & cit.cited_kind.isin(["A", "A1", "A2", "C1", "C2"])]
    c = c[c.cited_no.isin(pop.reg_no)].drop_duplicates(["citing_type", "citing_no", "cited_no"])
    c = c[~((c.citing_type == "inv") & (c.citing_no == c.cited_no))]
    c = c.merge(pop[["reg_no", "filing"]], left_on="cited_no", right_on="reg_no")
    lag = (pd.to_datetime(c.citing_pub, errors="coerce") - c.filing).dt.days / 365.25
    c["w3"], c["w5"] = lag.le(3), lag.le(5)
    hold = pd.concat([api[["reg_no", "holders"]].assign(t="inv"), um[["reg_no", "holders"]].assign(t="um")])
    hold["h"] = hold.holders.apply(lambda l: frozenset(norm(x) for x in (l if l is not None else []) if x))
    hk = dict(zip(zip(hold.t, hold.reg_no), hold.h))
    own = dict(zip(api.reg_no, api.holders.apply(lambda l: frozenset(norm(x) for x in (l if l is not None else []) if x))))
    c["self"] = [bool(hk.get((t, n), frozenset()) & own.get(m, frozenset())) for t, n, m in zip(c.citing_type, c.citing_no, c.cited_no)]
    g = c.groupby("cited_no").agg(fwd3=("w3", "sum"), fwd5=("w5", "sum"),
                                  fwd3_x=("w3", lambda s: (s & ~c.loc[s.index, "self"]).sum()))
    print(f"forward citations matched to domestic patents: {len(c)}; within 3 years {c.w3.sum()}; self share (3y) "
          f"{c[c.w3].self.mean():.3f}; citing utility models share {(c.citing_type == 'um').mean():.3f}")
    return g


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    reg = pd.read_parquet(CLEAN / "rospatent" / "rospatent_inventions.parquet",
                          columns=["reg_no", "app_year", "app_date", "domestic", "mass_filer", "holder_type",
                                   "n_auth_ru", "n_auth_west", "west_coinvent", "actual", "reg_date"])
    reg["reg_no"] = reg.reg_no.astype(str).str.replace("\ufeff", "")  # a few register rows carry a byte-order mark
    api = pd.read_parquet(CLEAN / "rospatent_api" / "rospatent_api_biblio.parquet",
                          columns=["reg_no", "filing_date", "app_year", "ipc", "holders"])
    um = pd.read_parquet(CLEAN / "rospatent_api" / "rospatent_api_um.parquet", columns=["reg_no", "holders"])
    um["reg_no"] = um.reg_no.astype(str)
    cit = pd.read_parquet(CLEAN / "rospatent_api" / "rospatent_citations.parquet")

    d = reg[reg.domestic & ~reg.mass_filer & reg.app_year.between(2000, 2025)].merge(
        api[["reg_no", "filing_date", "ipc"]], on="reg_no", how="inner")
    print(f"domestic non-mass inventions 2000-2025 with API record: {len(d)} of "
          f"{(reg.domestic & ~reg.mass_filer & reg.app_year.between(2000, 2025)).sum()}")
    d = d[d.ipc.str.len() > 0].copy()
    d["app_year"] = d.app_year.astype(int)
    d["filing"] = pd.to_datetime(d.filing_date.str.replace(".", "-"), errors="coerce")
    d["subs"] = d.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
    d["fields"] = d.ipc.apply(lambda cs: sorted({f for f in map(off.field_of, cs) if f}))
    d["f_first"] = d.ipc.apply(lambda cs: next((f for f in map(off.field_of, cs) if f), None))

    # Q1a-Q1c forward citations
    g = forward(api, um, cit, d)
    d = d.merge(g, left_on="reg_no", right_index=True, how="left").fillna({"fwd3": 0, "fwd5": 0, "fwd3_x": 0})
    for k, yrs in [("fwd3", 3), ("fwd3_x", 3), ("fwd5", 5)]:
        d.loc[d.filing + pd.DateOffset(years=yrs) > END, k] = np.nan
    p90 = d.groupby(["app_year", "f_first"]).fwd3.transform(lambda s: s.quantile(0.9))
    d["top10"] = np.where(d.fwd3.notna(), ((d.fwd3 > 0) & (d.fwd3 >= p90)).astype(float), np.nan)  # Q1d

    # Q1e-Q1h backward references
    b = cit[cit.citing_type == "inv"]
    b = b[b.citing_no.isin(d.reg_no)]
    pat = b[~b.npl].copy()
    pat["foreign"] = ~pat.cited_office.isin(DOMESTIC_OFF)
    pat["west"] = pat.cited_office.isin(WEST_OFF)
    pat["age"] = pd.to_numeric(pat.citing_filing.str[:4], errors="coerce") - pd.to_numeric(pat.cited_pub.str[:4], errors="coerce")
    pat.loc[pat.age < 0, "age"] = np.nan
    pat["cn"] = pat.cited_office.eq("CN")
    bk = pat.groupby("citing_no").agg(bwd_pat=("foreign", "size"), bwd_foreign=("foreign", "mean"),
                                      bwd_west=("west", "mean"), bwd_cn=("cn", "mean"), bwd_age=("age", "median"))
    bk = bk.join(b[b.npl].groupby("citing_no").size().rename("bwd_npl"), how="outer")
    d = d.merge(bk, left_on="reg_no", right_index=True, how="left").fillna({"bwd_pat": 0, "bwd_npl": 0})
    d["npl_any"] = (d.bwd_npl > 0).astype(float)
    subs_all = dict(zip(api.reg_no, api.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))))
    ru = pat[(pat.cited_office == "RU") & pat.cited_kind.isin(["A", "A1", "A2", "C1", "C2"])]
    ru = ru[ru.cited_no.isin(subs_all.keys())]
    rows = []
    for no, grp in ru.groupby("citing_no").cited_no:
        lists = [subs_all[x] for x in grp if subs_all.get(x)]
        if len(lists) >= 2:
            sh = pd.Series([1 / len(l) for l in lists for _ in l], index=[s for l in lists for s in l]).groupby(level=0).sum() / len(lists)
            rows.append((no, (1 - (sh ** 2).sum()) * len(lists) / (len(lists) - 1)))
    d = d.merge(pd.DataFrame(rows, columns=["reg_no", "orig"]), on="reg_no", how="left")

    # Q1i scope and team
    d["scope"] = d.subs.str.len()
    d["team"] = (d.n_auth_ru.fillna(0) + d.n_auth_west.fillna(0)).clip(lower=1)

    # Q1j new subclass combinations, against all RU inventions from 1994 by filing year
    a = api[api.app_year.notna()].copy()
    a["subs"] = a.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
    first = {}
    for y, ss in zip(a.app_year.astype(int), a.subs):
        for pr in combinations(ss, 2):
            if first.get(pr, 9999) > y:
                first[pr] = y
    first_sub = {}
    for y, ss in zip(a.app_year.astype(int), a.subs):
        for x in ss:
            first_sub[x] = min(first_sub.get(x, 9999), y)
    old = {x for x, y in first_sub.items() if y < 2010}
    print("subclasses first used in RU inventions from 2010:", sorted((y, x) for x, y in first_sub.items() if y >= 2010))
    d["newcomb_all"] = [float(any(first.get(pr) == y for pr in combinations(ss, 2))) for y, ss in zip(d.app_year, d.subs)]
    d["newcomb"] = [float(any(first.get(pr) == y for pr in combinations([x for x in ss if x in old], 2)))
                    for y, ss in zip(d.app_year, d.subs)]

    # Q1k composite index (equal weights); PC1 kept only as a diagnostic
    comp = pd.DataFrame({"l_fwd3": np.log1p(d.fwd3), "npl_any": d.npl_any, "l_scope": np.log(d.scope), "newcomb": d.newcomb})
    z = comp.groupby(d.app_year).transform(lambda s: (s - s.mean()) / s.std())
    d["qindex"] = z.mean(axis=1, skipna=False)
    d["qindex_nofwd"] = z.drop(columns="l_fwd3").mean(axis=1, skipna=False)
    pc = pd.concat([z, pd.DataFrame({"l_bwd": np.log1p(d.bwd_pat), "l_team": np.log(d.team)}).groupby(d.app_year)
                    .transform(lambda s: (s - s.mean()) / s.std())], axis=1)
    base = pc[d.app_year.between(2015, 2019)].dropna()
    vals, vecs = np.linalg.eigh(np.corrcoef(base.T.values))
    v = vecs[:, -1] * np.sign(vecs[:, -1].sum())
    pd.DataFrame({"component": pc.columns, "loading": v, "share_var_pc1": vals[-1] / vals.sum()}).to_csv(OUT / "pca_loadings.csv", index=False)
    print("diagnostic PC1 loadings:", dict(zip(pc.columns, v.round(3))), f"variance share {vals[-1] / vals.sum():.3f}")
    d["inforce"] = d.actual.astype(str).str.lower().eq("true").astype(float)

    # Q1l holder-adjusted versions
    ADJ = ["npl_any", "orig", "scope", "team", "bwd_pat", "newcomb", "qindex_nofwd"]
    base = d[d.app_year.between(2015, 2019)]
    for m in ADJ:
        d[m + "_adj"] = d[m] - d.holder_type.map(base.groupby("holder_type")[m].mean()) + base[m].mean()
    d["grant_lag"] = (pd.to_datetime(d.reg_date, errors="coerce") - d.filing).dt.days / 365.25

    keep = ["reg_no", "app_year", "filing", "holder_type", "west_coinvent", "f_first", "fields", "subs", "fwd3",
            "fwd3_x", "fwd5", "top10", "bwd_pat", "bwd_npl", "npl_any", "bwd_foreign", "bwd_west", "bwd_age", "orig",
            "scope", "team", "newcomb", "newcomb_all", "bwd_cn", "qindex", "qindex_nofwd", "inforce", "grant_lag"] + [m + "_adj" for m in ADJ]
    d[keep].to_parquet(OUT / "ru_domestic_patent_quality.parquet", index=False)

    # panels (fractional weights as O2)
    sums = {"q_cit3": "fwd3", "q_cit3x": "fwd3_x", "q_cited": "cited", "q_top10": "top10", "q_npl": "npl_any",
            "q_newcomb": "newcomb"}
    means = ["fwd3", "top10", "bwd_pat", "npl_any", "bwd_foreign", "bwd_west", "bwd_age", "orig", "scope", "team",
             "newcomb", "qindex", "qindex_nofwd"] + [m + "_adj" for m in ADJ if m + "_adj" not in ("qindex_nofwd_adj",)] + ["qindex_nofwd_adj"]
    d["cited"] = np.where(d.fwd3.notna(), (d.fwd3 > 0).astype(float), np.nan)

    def panel(col, name):
        x = d[["app_year", col] + list(set(sums.values()) | set(means))].explode(col).dropna(subset=[col])
        x["w"] = 1 / d[col].str.len().reindex(x.index)
        rows = []
        for (u, y), grp in x.groupby([col, "app_year"]):
            r = {"unit": u, "year": y, "n": grp.w.sum()}
            for k, v_ in sums.items():
                r[k] = (grp.w * grp[v_]).sum() if grp[v_].notna().any() else np.nan
            for m in means:
                ok = grp[m].notna()
                r["m_" + m] = np.average(grp.loc[ok, m], weights=grp.loc[ok, "w"]) if ok.any() else np.nan
            rows.append(r)
        p = pd.DataFrame(rows)
        p.to_csv(OUT / name, index=False)
        return p

    f = panel("fields", "field_year_quality.csv")
    s = panel("subs", "subclass_year_quality.csv")
    chk = pd.read_csv(PROC / "official_ipc_panels" / "ru_domestic_field_year_official.csv")
    m = f.merge(chk, left_on=["unit", "year"], right_on=["field", "year"])
    print(f"check: fractional field counts vs official panel, max abs diff {np.abs(m.n - m.n_frac).max():.4f} "
          f"(differences come from patents without an API record)")

    # industries: Dorner-Harhoff horizontal table as IND1
    t = pd.read_stata(RAW / "concordances" / "iab_dorner_harhoff" / "horizontal tables" / "corrtab_ipc4_frac_w08_3_ano.dta")
    t = t.melt(id_vars="ipc4", var_name="col", value_name="w")
    t["nace3"] = t.col.str.split("_").str[-1].astype(int)
    t = t[(t.nace3 // 10).between(10, 32) & (t.w > 0)]
    t["w"] = t.w / t.groupby("ipc4").w.transform("sum")
    si = s.merge(t[["ipc4", "nace3", "w"]], left_on="unit", right_on="ipc4")
    agg = {"n": si.n * si.w}
    for k in sums:
        agg[k] = si[k] * si.w
    ind = pd.DataFrame(agg).assign(nace3=si.nace3, year=si.year).groupby(["nace3", "year"]).sum(min_count=1)
    for mcol in ["m_" + x for x in means]:
        ok = si[mcol].notna()
        ww = si.n * si.w
        ind[mcol] = (si[mcol].where(ok) * ww).groupby([si.nace3, si.year]).sum() / ww.where(ok).groupby([si.nace3, si.year]).sum()
    ind.reset_index().rename(columns={"nace3": "unit"}).to_csv(OUT / "industry_year_quality.csv", index=False)

    # validation: do the measures separate groups the literature expects to differ?
    vcols = ["fwd3", "top10", "bwd_pat", "npl_any", "bwd_foreign", "bwd_west", "bwd_age", "orig", "scope", "team", "newcomb", "qindex", "inforce"]
    w = d[d.app_year.between(2010, 2019)]
    val = pd.concat([w.groupby("holder_type")[vcols].mean().assign(group="holder_type"),
                     w.groupby("west_coinvent")[vcols].mean().rename(index=lambda x: f"west_coinvent={x}").assign(group="west_coinvent")])
    val.to_csv(OUT / "validation.csv")
    print(val.round(3).to_string())
    yr = d.groupby("app_year")[vcols + ["fwd3_x", "fwd5", "qindex_nofwd"]].mean()
    yr.to_csv(OUT / "year_means.csv")
    print(yr.loc[2010:].round(3).to_string())
    diagnostics(d, reg, api, cit)
    corr = pc.assign(orig=d.orig, bwd_foreign=d.bwd_foreign)[d.app_year.between(2010, 2021)].corr(method="spearman")
    corr.to_csv(OUT / "correlations.csv")
    print(corr.round(2).to_string())
    c = cit[~cit.npl & (cit.cited_office == "RU") & cit.cited_no.isin(d.reg_no)].merge(d[["reg_no", "app_year", "filing"]], left_on="cited_no", right_on="reg_no")
    c["lag"] = (pd.to_datetime(c.citing_pub, errors="coerce") - c.filing).dt.days / 365.25
    lag = c[c.app_year.between(2005, 2021)].groupby("app_year").lag.describe(percentiles=[.1, .25, .5])
    lag.to_csv(OUT / "forward_lag_by_cohort.csv")
    print(lag.round(2).to_string())


def diagnostics(d, reg, api, cit):
    """Q1m: is a post-2022 rise real, or composition, grant selection or examiner practice?"""
    M = ["bwd_pat", "npl_any", "bwd_foreign", "bwd_cn", "orig", "scope", "team", "newcomb", "newcomb_all"]
    yrs = d.app_year.between(2010, 2025)
    out = [d[yrs].groupby("app_year")[M].mean().assign(version="all domestic")]
    adj = {m: m + "_adj" for m in M if m + "_adj" in d}
    out.append(d[yrs].groupby("app_year")[list(adj.values())].mean().rename(columns={v: k for k, v in adj.items()})
               .assign(version="holder-adjusted"))
    x = d[yrs].assign(cell=d.subs.str[0] + "|" + d.holder_type.astype(str))
    cell = {m: x.assign(v=x[m] - x.groupby("cell")[m].transform("mean")).groupby("app_year").v.mean() + x[m].mean() for m in M}
    out.append(pd.DataFrame(cell).assign(version="within subclass x holder type"))
    health = d.fields.apply(lambda fs: any(int(f) in HEALTH for f in fs))
    for lab, sel in [("health fields", health), ("non-health fields", ~health)]:
        out.append(d[yrs & sel].groupby("app_year")[M].mean().assign(version=lab))
    out[0]["health_share"] = health[yrs].groupby(d.app_year[yrs]).mean()
    out.append(d[yrs & (d.grant_lag <= 1.5) & (d.app_year <= 2024)].groupby("app_year")[M].mean().assign(version="granted within 1.5 years"))
    # foreign holders' patents, same examiners
    f = reg[~reg.domestic & reg.app_year.between(2010, 2025)].merge(api[["reg_no", "ipc"]], on="reg_no")
    b = cit[(cit.citing_type == "inv") & cit.citing_no.isin(f.reg_no)]
    pat = b[~b.npl].assign(fo=lambda z: ~z.cited_office.isin(DOMESTIC_OFF), cn=lambda z: z.cited_office.eq("CN"))
    g = pat.groupby("citing_no").agg(bwd_pat=("fo", "size"), bwd_foreign=("fo", "mean"), bwd_cn=("cn", "mean"))
    f = f.merge(g, left_on="reg_no", right_index=True, how="left").fillna({"bwd_pat": 0})
    f["npl_any"] = f.reg_no.isin(b[b.npl].citing_no).astype(float)
    f["scope"] = f.ipc.apply(lambda cs: len({c[:4] for c in cs if len(c) >= 4}))
    f["team"] = (f.n_auth_ru.fillna(0) + f.n_auth_west.fillna(0)).clip(lower=1)
    f["app_year"] = f.app_year.astype(int)
    out.append(f.groupby("app_year")[["bwd_pat", "npl_any", "bwd_foreign", "bwd_cn", "scope", "team"]].mean()
               .assign(version="foreign holders", n=f.groupby("app_year").size()))
    res = pd.concat(out).reset_index().rename(columns={"index": "app_year"})
    res.to_csv(OUT / "diagnostics_by_year.csv", index=False)
    print(res[res.app_year >= 2018].round(3).to_string())


if __name__ == "__main__":
    main()
