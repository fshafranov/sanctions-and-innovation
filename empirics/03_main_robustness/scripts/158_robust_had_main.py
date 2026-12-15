"""Heterogeneous adoption design (de Chaisemartin, Ciccia, D'Haultfoeuille and Knau, arXiv 2405.04465) for the main field
design with the Python package diff-diff 4.1.0 (HeterogeneousAdoptionDiD; 15 Dec 2026, user request: "python did using
HAD on our data, for the main design"). Script 109 ran the R package DIDHAD on the old dose.

Panel: domestic invention patents, official IPC, fractional counts, 35 WIPO fields x filing years 2015-2025 (as 145).
Outcome: log(n) (the estimator is linear; no field-year has zero patents). Dose: Total supplier export-ban coverage,
three maps; D_ft = 0 before 2022 and Cov_f from 2022 (one adoption date, no untreated field), two versions:
  "2023Q1 (main)"        coverage in 2023Q1 (DOSE2, field_sanctioner_coverage_2023q1.csv);
  "post-war mean 2022-25" (robustness, 15 Dec 2026, user request) mean of the 16 quarter-end values 2022-03-31 ...
                          2025-12-31 (field_sanctioner_coverage.csv): the average coverage in force over the post
                          period, so the two-period estimate is the effect per unit of average post-war coverage (own
                          choice of the averaging: quarter ends, equal weights).
                          Two-period estimate and pre-tests only, no event study: the average includes coverage that
                          arrived only in 2024-25, so yearly effects scaled by it would mix the timing.

Target (paper): WAS = E[Y_2(D_2) - Y_2(0)] / E[D_2], identified when doses reach zero (Design 1', quasi-untreated
units) as  WAS = (E[dY] - lim_{d->0} E[dY | D_2 <= d]) / E[D_2]  (local-linear intercept at 0, bias-corrected CI).
When the lowest dose d_lower > 0 (Design 1), the package estimates
    WAS_{d_lower} = (E[dY] - lim_{d->d_lower} E[dY | D_2 <= d]) / E[D_2 - d_lower]
= the effect relative to the least-covered field, per unit of coverage above it. Under parallel trends for the least
treated (paper Assumption 2) it identifies E[Y(D) - Y(d_lower)] / E[D - d_lower] only under restriction (7) of the
paper's Section 3.7 (the least-covered units' effect of their own dose equals the population's), which cannot be
tested; restriction (6) identifies only the sign of WAS. (The package's warning calls these "Assumption 5/6"; in the
paper, v8, Assumption 6 is the regularity conditions for inference.)
Runs, per map:
  (1) pre-tests (did_had_pretest_workflow on the yearly panel): QUG test of a support infimum of 0 (H0: quasi-
      untreated units exist), joint Stute test of pre-trends (2015-2020 vs 2021, mean independence of dY from the
      dose), joint Stute test of linearity of the post-period dose response (H0 linear: TWFE's form not rejected);
  (2) two periods (pre = 2015-21 mean, post = 2022-25 mean of log n): design "continuous_near_d_lower" (WAS_d_lower,
      local linear at d_lower). Design "mass_point" (2SLS with instrument 1{D > d_lower}) is not run: with one field at
      d_lower it would compare all fields with that one field, and the package refuses it for a continuous sample;
  (3) event study on the yearly panel (anchor 2021), design "continuous_near_d_lower"; main dose only.
Not run: design "continuous_at_zero" (WAS itself). diff-diff refuses it here: it treats a sample minimum held by more
than 2% of units as a mass point (local_linear.py, hard-coded), and one field is 1/35 = 2.9%.
Own choice, flagged: for the continuous_near_d_lower runs the package's module threshold for the same rule
(diff_diff.had._MASS_POINT_THRESHOLD, 0.02) is raised to 0.03, so that a single field at the minimum is not treated as
a mass point; asserted below that exactly one field holds the minimum dose on each map.
Not run: de Chaisemartin-D'Haultfoeuille DID_l (diff-diff ChaisemartinDHaultfoeuille, did_multiplegt_dyn) on the
yearly time-varying coverage (tried 15 Dec 2026, user request): with drop_larger_lower=True every field is dropped (the
dose changes every year: "multi-switch"); with drop_larger_lower=False it stops with "no switching groups at horizon
1": every field leaves dose 0 in 2022, so no field with the same baseline dose stays unchanged to serve as control.
The HAD event study also refuses the yearly dose (it needs a constant dose after adoption).
Inference: continuous designs use the package's bias-corrected robust SEs (Calonico-Cattaneo-Farrell); the package
offers no cluster bootstrap for them (its practitioner guide recommends a bootstrap below 50 clusters; 35 here).
Output: empirics/03_main_robustness/tables/had_main.csv (pre-tests and two-period estimates),
        had_main_es.csv (event study)
"""
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import diff_diff as dd
import diff_diff.had as had_mod

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
TAB = Path(__file__).resolve().parents[1] / "tables"
MAPS = ["industry", "text", "alp"]
SEED = 20261215
had_mod._MASS_POINT_THRESHOLD = 0.03  # see header: one field (1/35) at the minimum is not a mass point

pat = pd.read_csv(PROC / "official_ipc_panels" / "ru_domestic_field_year_official.csv")
pat = pat[pat.year.between(2015, 2025)][["field", "year", "n_frac"]]
assert len(pat) == 35 * 11 and (pat.n_frac > 0).all()
SEL = "sample == 'manuf' and flow == 'export' and weighting == 'supplier' and sanctioner == 'Total'"
q1 = pd.read_csv(PROC / "sanction_lists" / "field_sanctioner_coverage_2023q1.csv").query(SEL)[["map", "field", "coverage"]]
qt = pd.read_csv(PROC / "sanction_lists" / "field_sanctioner_coverage.csv").query(SEL)
qt = qt[(qt.date >= "2022-03-31") & (qt.date <= "2025-12-31")]
assert qt.date.nunique() == 16
avg = qt.groupby(["map", "field"], as_index=False).coverage.mean()
DOSES = {"2023Q1 (main)": q1, "post-war mean 2022-25": avg}
for v in DOSES.values():
    assert len(v) == 3 * 35

rows, es = [], []
for dname, cov in DOSES.items():
    for m in MAPS:
        c = cov[cov["map"] == m]
        assert (np.isclose(c.coverage, c.coverage.min())).sum() == 1
        d = pat.merge(c, on="field")
        d["dose"] = np.where(d.year >= 2022, d.coverage, 0.0)
        d["ly"] = np.log(d.n_frac)
        two = (d.assign(per=np.where(d.year >= 2022, 2, 1)).groupby(["field", "per"], as_index=False)
               .agg(ly=("ly", "mean"), dose=("dose", "mean")))
        base = {"dose": dname, "map": m, "n_fields": 35, "d_lower": c.coverage.min(), "dose_mean": c.coverage.mean(), "dose_sd": c.coverage.std()}

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pre = dd.did_had_pretest_workflow(d, outcome="ly", dose="dose", time="year", unit="field", seed=SEED)
        rows.append({**base, "row": "pre-tests", "qug_p": pre.qug.p_value, "pretrends_joint_p": pre.pretrends_joint.p_value,
                     "linearity_joint_p": pre.homogeneity_joint.p_value, "verdict": pre.verdict})

        for design in ["continuous_near_d_lower"]:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = dd.HeterogeneousAdoptionDiD(design=design, seed=SEED).fit(two, outcome="ly", dose="dose", time="per", unit="field")
            rows.append({**base, "row": f"two periods, {design}", "target": r.target_parameter, "estimate": r.att, "se": r.se,
                         "p": r.p_value, "ci_low": r.conf_int[0], "ci_high": r.conf_int[1],
                         "per_sd": r.att * base["dose_sd"], "per_sd_se": r.se * base["dose_sd"],
                         "bandwidth": getattr(r.bandwidth_diagnostics, "h_mse", np.nan) if r.bandwidth_diagnostics is not None else np.nan})

        if dname != "2023Q1 (main)":
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            e = dd.HeterogeneousAdoptionDiD(design="continuous_near_d_lower", seed=SEED).fit(
                d, outcome="ly", dose="dose", time="year", unit="field")
        t = e.to_dataframe()
        t["map"] = m
        t["dose"] = dname
        t["year"] = 2022 + t.event_time
        es.append(t)

res = pd.DataFrame(rows)
es = pd.concat(es)
res.to_csv(TAB / "had_main.csv", index=False)
es.to_csv(TAB / "had_main_es.csv", index=False)
pd.set_option("display.width", 220)
print(res.drop(columns=["verdict"]).round(3).to_string())
print(res[res.row == "pre-tests"][["dose", "map", "verdict"]].to_string())
print(es[["dose", "map", "year", "event_time", "att", "se"]].round(3).to_string())
