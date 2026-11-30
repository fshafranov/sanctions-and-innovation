# 01_cross_country

Do Western sanctions change innovation outcomes at the country level? The project's first design: local projections, staggered DiD and synthetic DiD for single cases (Russia 2014 and 2022, Iran 2012), with simulation, covariate and diagnostic checks. Superseded as the main design by the field-level test (02).

Run: `uv run python empirics/01_cross_country/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `01_explore_descriptives.R` | raw series for the main sanctioned countries, with Western sanction timing. |
| `02_analyze_cross_country_lp.R` | country-year responses of innovation outcomes to sanctions, three event codings. |
| `03_robust_cross_country_leave_one_out.R` | base onset LP (Western economic, and the placebo measure), dropping one event country at a time. |
| `04_explore_cross_country_figures.R` | figures from empirics/01_cross_country/tables/lp_results.csv and leave_one_out.csv (Healy style: facets, intervals, zero line, full labels). |
| `05_robust_lp_diagnostics.R` | why the placebo (arms/travel-only) responses are as large as, or larger than, the economic ones. |
| `07_analyze_staggered_did.R` | cross-country event studies with staggered adoption (main method from 12 Nov 2026; the local projections in 02/03 are kept as a robustness check). |
| `08_analyze_synthetic_did.R` | synthetic difference-in-differences for single sanction cases (Russia 2014, Russia 2022, Iran 2012), with synthetic control and plain DiD on the same data for comparison. |
| `09_robust_sdid_simulation.R` | checks the hand-written synthetic DiD in 12_synthetic_did.R on simulated data (factor model, treated unit with an unusual loading, true effect 0.5; 300 replications). |
| `10_robust_synthdid_python.py` | Synthetic DiD with the Python `synthdid` package (d2cml-ai, port of the R reference package by Arkhangelsky et al.) on exactly the case panels used in 12_synthetic_did.R, to compare with the hand-written R estimator. |
| `11_robust_sdid_covariates.R` | synthetic DiD with country-level covariates (robustness to 12_synthetic_did.R). |

## Figures

| Figure | Made by |
|---|---|
| [`fig0a_patents_key_countries`](figures/fig0a_patents_key_countries.png) | `01_explore_descriptives.R` |
| [`fig0b_publications_key_countries`](figures/fig0b_publications_key_countries.png) | `01_explore_descriptives.R` |
| [`fig0c_tfp_key_countries`](figures/fig0c_tfp_key_countries.png) | `01_explore_descriptives.R` |
| [`fig1_onset_lp`](figures/fig1_onset_lp.png) | `04_explore_cross_country_figures.R` |
| [`fig2_episode_lpdid`](figures/fig2_episode_lpdid.png) | `04_explore_cross_country_figures.R` |
| [`fig3_intensity_lp`](figures/fig3_intensity_lp.png) | `04_explore_cross_country_figures.R` |
| [`fig4_specifications_h4`](figures/fig4_specifications_h4.png) | `04_explore_cross_country_figures.R` |
| [`fig5_leave_one_out`](figures/fig5_leave_one_out.png) | `04_explore_cross_country_figures.R` |
| [`fig17_staggered_did_estimators`](figures/fig17_staggered_did_estimators.png) | `07_analyze_staggered_did.R` |
| [`fig18_staggered_did_samples`](figures/fig18_staggered_did_samples.png) | `07_analyze_staggered_did.R` |
| [`fig19_staggered_did_measures`](figures/fig19_staggered_did_measures.png) | `07_analyze_staggered_did.R` |
| [`fig20_sdid_paths`](figures/fig20_sdid_paths.png) | `08_analyze_synthetic_did.R` |
| [`fig21_sdid_estimates`](figures/fig21_sdid_estimates.png) | `08_analyze_synthetic_did.R` |
| [`fig22_sdid_yearly_ci`](figures/fig22_sdid_yearly_ci.png) | `08_analyze_synthetic_did.R` |
| [`fig23_sdid_covariates`](figures/fig23_sdid_covariates.png) | `11_robust_sdid_covariates.R` |
| [`fig24_sdid_balance`](figures/fig24_sdid_balance.png) | `11_robust_sdid_covariates.R` |
