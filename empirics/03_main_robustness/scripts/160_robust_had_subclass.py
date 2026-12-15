"""Heterogeneous adoption design (de Chaisemartin, Ciccia, D'Haultfoeuille and Knau, arXiv 2405.04465; diff-diff 4.1.0
HeterogeneousAdoptionDiD) at IPC subclass level (15 Dec 2026; user request: "do HAD on subclasses").

Panel as 156: domestic invention patents, official IPC, fractional counts, subclass x filing year 2015-2025, all
subclasses with at least one patent in 2015-21 and a coverage value on the map.
Dose: Total supplier export-ban coverage in 2023Q1 by subclass (rule V9, subclass_sanctioner_coverage_2023q1.csv),
D_st = 0 before 2022 and Cov_s from 2022.
Outcome: log(1 + n) (own choice, flagged: the estimator is linear and 10% of subclass-years have zero patents).
Design, chosen by the package's auto-detection (diff_diff.had._detect_design):
  product-name and ALP maps: about 5% of subclasses have exactly zero coverage -> "continuous_at_zero" (Design 1'),
    target WAS = E[Y(D) - Y(0)] / E[D], identified as (E[dY] - lim_{d->0} E[dY | D <= d]) / E[D] under parallel
    trends for the least treated (paper Assumption 2); the zero-coverage subclasses are the comparison;
  industry map: lowest coverage 0.019, no zeros -> "continuous_near_d_lower", target relative to the least-covered
    subclasses, (E[dY] - lim_{d->d_lower} E[dY | D <= d]) / E[D - d_lower] (equals the effect relative to d_lower only
    under the paper's restriction (7), Section 3.7).
Runs, per map and sample (all subclasses; without health = WIPO fields 13-16 dropped):
  (1) pre-tests (did_had_pretest_workflow, yearly panel): QUG test (H0: doses reach zero), joint Stute pre-trends test
      (2015-2020 placebos), joint Stute linearity test;
  (2) two periods (pre = 2015-21 mean, post = 2022-25 mean of the outcome): unweighted (main: the paper's estimator,
      each subclass counts once) and weighted by the subclass's pre-war patents (2015-21 mean, passed as pweights via
      SurveyDesign; own choice, flagged: closer to the size weighting implicit in the PPML designs);
  (3) event study on the yearly panel (anchor 2021), unweighted.
Inference: the package's bias-corrected robust SEs (unit = subclass); not clustered by field.
Output: empirics/03_main_robustness/tables/had_subclass.csv, had_subclass_es.csv
"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import diff_diff as dd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
TAB = Path(__file__).resolve().parents[1] / "tables"
MAPS = ["industry", "text", "alp"]
HEALTH = [13, 14, 15, 16]
SEED = 20261215

pat = pd.read_csv(PROC / "official_ipc_panels" / "ru_domestic_subclass_year_official.csv")
pat = pat[pat.year.between(2015, 2025)][["subclass", "year", "n_frac"]]
pat = pat.set_index(["subclass", "year"]).n_frac.unstack(fill_value=0).stack().rename("n").reset_index()
pre = pat[pat.year <= 2021].groupby("subclass").n.mean()
keep = pre[pre > 0].index
cov = pd.read_csv(PROC / "sanction_lists" / "subclass_sanctioner_coverage_2023q1.csv").query("sanctioner == 'Total'")
cov = cov[cov.subclass.isin(keep) & cov.field.notna()]
SAMPLES = {"all subclasses": lambda c: c, "without health (fields 13-16)": lambda c: c[~c.field.isin(HEALTH)]}


def fit(data, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return dd.HeterogeneousAdoptionDiD(seed=SEED).fit(data, outcome="ly", dose="dose", time=kw.pop("time"),
                                                          unit="subclass", **kw)


rows, es = [], []
for smp, sel in SAMPLES.items():
    for m in MAPS:
        c = sel(cov[cov["map"] == m])
        d = pat.merge(c[["subclass", "coverage"]], on="subclass")
        d["dose"] = np.where(d.year >= 2022, d.coverage, 0.0)
        d["ly"] = np.log1p(d.n)
        two = (d.assign(per=np.where(d.year >= 2022, 2, 1)).groupby(["subclass", "per"], as_index=False)
               .agg(ly=("ly", "mean"), dose=("dose", "mean")))
        two["w"] = two.subclass.map(pre)
        base = {"sample": smp, "map": m, "n_subclasses": len(c), "d_lower": c.coverage.min(),
                "share_zero_dose": (c.coverage == 0).mean(), "dose_mean": c.coverage.mean(), "dose_sd": c.coverage.std()}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pt = dd.did_had_pretest_workflow(d, outcome="ly", dose="dose", time="year", unit="subclass", seed=SEED)
        rows.append({**base, "row": "pre-tests", "qug_p": pt.qug.p_value, "pretrends_joint_p": pt.pretrends_joint.p_value,
                     "linearity_joint_p": pt.homogeneity_joint.p_value, "verdict": pt.verdict})
        for wname, kw in [("unweighted", {}), ("weighted by pre-war patents", {"survey_design": dd.SurveyDesign(weights="w")})]:
            r = fit(two, time="per", **kw)
            rows.append({**base, "row": f"two periods, {wname}", "design": r.design, "target": r.target_parameter,
                         "estimate": r.att, "se": r.se, "p": r.p_value, "ci_low": r.conf_int[0], "ci_high": r.conf_int[1],
                         "per_sd": r.att * base["dose_sd"], "per_sd_se": r.se * base["dose_sd"]})
        e = fit(d, time="year").to_dataframe()
        e["sample"], e["map"], e["year"] = smp, m, 2022 + e.event_time
        es.append(e)

res = pd.DataFrame(rows)
es = pd.concat(es)
res.to_csv(TAB / "had_subclass.csv", index=False)
es.to_csv(TAB / "had_subclass_es.csv", index=False)
pd.set_option("display.width", 250)
cols = ["sample", "map", "row", "n_subclasses", "share_zero_dose", "target", "estimate", "se", "p", "per_sd", "qug_p",
        "pretrends_joint_p", "linearity_joint_p"]
print(res[cols].round(3).to_string())
print(es[["sample", "map", "year", "att", "se"]].round(3).to_string())
