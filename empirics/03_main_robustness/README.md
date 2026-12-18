# 03_main_robustness

How robust is the main field result? Pre-trends (sector x year FE, pre-war controls, HonestDiD, small-cluster bootstrap), estimators (PPML, OLS, logs; weights), product-to-technology maps and their measurement error (ORIV), leave-one-out, IPC subclasses, a staggered dose over 2014 and 2022, the 2022 dual-use bans, and the title-classifier check.

Run: `uv run python empirics/03_main_robustness/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `100_explore_dose_bins_figure.R` | fig111, event studies by coverage quartile relative to the least-covered quartile (CD1, 30 Nov 2026), from the tables of 99_robust_dose_bins.R. |
| `101_explore_dose_raw_weights.py` | what drives the main coefficient (CD1, 30 Nov 2026), from the tables of 99_robust_dose_bins.R; descriptive, shared matplotlib style. |
| `102_robust_firm_channel.R` | the main field-level test by holder group (FC1, 30 Nov 2026; user request: the firm channel). |
| `103_explore_firm_channel_figure.R` | fig114, event studies of the main design by holder group (FC1, 30 Nov 2026), from the tables of 102_robust_firm_channel.R. |
| `104_robust_three_maps.R` | the key field-level estimates with a third, published product-to-field map (MAP3, 30 Nov 2026; user request after the industry and product-name maps diverged among heavily banned fields). |
| `105_explore_three_maps_figure.R` | fig115, the main estimates on three product-to-field maps (MAP3, 30 Nov 2026), from the tables of 104_robust_three_maps.R. |
| `106_robust_three_maps_es.R` | event studies of the main field-level designs on three product-to-field maps (MAP3, 1 Dec 2026; user request). |
| `107_explore_three_maps_es_figures.R` | event-study figures on three product-to-field maps (MAP3, 1 Dec 2026), from the tables of 106_robust_three_maps_es.R. |
| `108_explore_map_comparison_figure.py` | EU ban coverage of each WIPO field on the three product-to-field maps (MAP3, 1 Dec 2026); descriptive, shared matplotlib style. |
| `109_robust_time_varying_ban.R` | the main field-level test with ban coverage that changes over time with the sanctions packages instead of being fixed at its end-2023 value (TV1, 2 Dec 2026; user request). |
| `110_explore_time_varying_ban_figure.R` | figure for the time-varying ban coverage (TV1, 2 Dec 2026), from the tables of 109_robust_time_varying_ban.R. |
| `113_robust_contdid.R` | continuous-treatment DiD (Callaway, Goodman-Bacon and Sant'Anna) with Callaway's R package contdid (alpha, 0.1.3): dose-response curves ATT(d) and ACRT(d) for fields and IPC subclasses on the ALP map (CD1, 8 Dec 2026; user request: curves at field and subclass |
| `114_explore_contdid_figure.R` | figures for the continuous-treatment DiD (CD1, 8 Dec 2026), from the tables and estimate objects of 113_robust_contdid.R. |
| `116_robust_ownership.R` | the main field result by holder type and by ownership read from the holder's legal form (OW1, 9 Dec 2026; user request: state-owned vs other holders, firms and universities separately). |
| `117_explore_ownership_figure.R` | event studies of the main field design by holder type and ownership (OW1, 9 Dec 2026), |
| `135_robust_shift_share_products.R` | the shift-share reading of ban coverage at the level of the shocks, i.e. |
| `136_robust_shift_share_recentered.R` | main design with recentered ban coverage (SS1, 9 Dec 2026; user request: Borusyak-Hull recentering of the shift-share coverage measure on the three maps, at field and subclass level). |
| `137_explore_shift_share_figure.R` | event-study figures for the shift-share reading of ban coverage (SS1, 9 Dec 2026), |
| `138_explore_shift_share_tables.R` | LaTeX tables of the pooled shift-share results (SS1, 9 Dec 2026; user request: the pooled results as a LaTeX table), from the tables of 135_robust_shift_share_products.R and 136_robust_shift_share_recentered.R. |
| `139_robust_contdid_sanctioners.R` | continuous-treatment DiD (Callaway, Goodman-Bacon and Sant'Anna; R package contdid) with ban coverage by sanctioner (CD2, 9 Dec 2026; user request: contdid specifications for the coverage of the different sanctioning countries). |
| `140_explore_contdid_sanctioners_figure.R` | figures for the continuous-treatment DiD by sanctioner (CD2, 9 Dec 2026), from the tables of 139_robust_contdid_sanctioners.R, in the style of fig123 (Callaway, Goodman-Bacon and Sant'Anna, Figures 5 and 8): curve, 95% pointwise interval (dark), 95% uniform ba |
| `141_robust_sanctioners_main.R` | the main field design with ban coverage by sanctioner on the three maps (SC2, 9 Dec 2026; user request: the coverage of the different sanctioning countries in the main specification, three maps). |
| `142_explore_sanctioners_main_figure.R` | event studies and a LaTeX table for the main field design with ban coverage by sanctioner on three maps (SC2, 9 Dec 2026), from the tables of 141_robust_sanctioners_main.R. |
| `143_robust_subclass_three_maps.R` | the main design at the IPC subclass level on the three maps, and own vs rest-of-field exposure (SUB3, 11 Dec 2026; user request: subclass-level figures with the main method on three maps, then own vs rest of field). |
| `144_explore_subclass_three_maps_figure.R` | figures for the subclass-level main design and own vs rest of field on the three maps (SUB3, 11 Dec 2026), from the tables of 143_robust_subclass_three_maps.R. |
| `149_robust_contdid_overall_total_q1.R` | one-number summaries of the continuous-treatment DiD (Callaway, Goodman-Bacon and Sant'Anna; R package contdid) with the main dose (14 Dec 2026; user request: "the one number", then "save the results"). |
| `150_robust_sdid_fields.R` | synthetic difference-in-differences for each Russian technology field, with the same field in other countries as donors (14 Dec 2026; user request: a synthetic control group per field from other countries' patents, instead of the least-covered Russian fields a |
| `151_explore_sdid_fields_figure.R` | yearly dose slope of the per-field synthetic DiD gaps (14 Dec 2026), from the tables of 150_robust_sdid_fields.R. |
| `152_explore_sdid_fields_paths_figure.py` | Per-field synthetic DiD figures (14 Dec 2026), from the tables of 150_robust_sdid_fields.R (donor pool: the same field abroad, main). |
| `153_robust_selection_bounds.R` | bounds on the causal effect of more ban coverage without strong parallel trends, from assumptions on the sign of selection (Callaway, Goodman-Bacon and Sant'Anna, Section 5.1) and on monotone treatment response (14 Dec 2026; user request: bounds for the main r |
| `156_robust_subclass_total_no_health.R` | the main design at IPC subclass level with the main dose, on all subclasses and without the health subclasses (14 Dec 2026; user request: after the field-level result vanished without fields 13-16, check the subclass level). |
| `157_explore_subclass_total_no_health_figure.R` | event studies of the subclass-level main design with Total supplier coverage in 2023Q1, all subclasses and without the health subclasses (14 Dec 2026), from 156_robust_subclass_total_no_health.R. |
| `158_robust_had_main.py` | Heterogeneous adoption design (de Chaisemartin, Ciccia, D'Haultfoeuille and Knau, arXiv 2405.04465) for the main field design with the Python package diff-diff 4.1.0 (HeterogeneousAdoptionDiD; 15 Dec 2026, user request: "python did using HAD on our data, for t |
| `159_explore_had_main_figure.R` | event study of the heterogeneous adoption design (diff-diff, design continuous_near_d_lower) for the main field design, from 158_robust_had_main.py (15 Dec 2026). |
| `15_explore_title_classifier_check.R` | does the title-based field imputation (data/scripts/processing/process_title_fields.py) reproduce IPC-based field counts? |
| `160_robust_had_subclass.py` | Heterogeneous adoption design (de Chaisemartin, Ciccia, D'Haultfoeuille and Knau, arXiv 2405.04465; diff-diff 4.1.0 HeterogeneousAdoptionDiD) at IPC subclass level (15 Dec 2026; user request: "do HAD on subclasses"). |
| `161_explore_had_subclass_figure.R` | event studies of the heterogeneous adoption design at subclass level (diff-diff), all subclasses and without health, from 160_robust_had_subclass.py (15 Dec 2026). |
| `162_robust_contdid_subclass_zero.R` | continuous-treatment DiD (Callaway, Goodman-Bacon and Sant'Anna; R package contdid) at IPC subclass level against subclasses with exactly zero coverage (15 Dec 2026; user request: run contdid on subclasses against the true zero-coverage group, the paper's sett |
| `163_explore_contdid_subclass_zero_figure.R` | figures for the subclass contdid against zero-coverage subclasses (162), in the style of Callaway, Goodman-Bacon and Sant'Anna (Figures 5, 6 and 8) and with the package's own plots, as 114. |
| `19_robust_patents_ban_trends.R` | EXPLORATORY trend checks for the main test (not pre-registered; notes/11 §Exploratory). |
| `21_robust_patents_staggered.R` | EXPLORATORY (notes/11 §Staggered). Domestic invention patents (n_top) by field x year. |
| `22_robust_patents_sector_fe.R` | EXPLORATORY (not pre-registered; next step 1 in AI_CONTEXT, session 5). |
| `24_analyze_patents_subclass.R` | EXPLORATORY (session 5; note 13). The main test at the IPC subclass level. |
| `27_robust_subclass_twfe.R` | simple TWFE variants at the IPC subclass level with OFFICIAL IPC (session 5; note 14). |
| `29_robust_pretrend_tests.R` | pre-trend checks for the continuous-treatment design (session 5). |
| `31_robust_leave_one_out.R` | influence of single fields on the main estimate (session 5). |
| `33_robust_oriv.R` | obviously related instrumental variables (ORIV; Gillen, Snowberg & Yariv 2019, JPE) for the two noisy measures of ban coverage (industry map, product-name map), session 5. |
| `36_robust_honestdid.R` | sensitivity of the main event study to pre-trend violations (Rambachan & Roth 2023, REStud; R package HonestDiD 0.2.8, CRAN). |
| `37_robust_prewar_controls.R` | pre-war field characteristics x year as controls, and small-cluster-robust joint pre-tests (session 5; note 14). |
| `38_robust_bootstrap_es.R` | the main field event study (fig38a) with small-cluster-robust inference (session 5; note 14). |
| `53_robust_maps_no_repair.R` | rule MAP1 (ANALYSIS_PLAN.md, fixed 26 Nov 2026 before estimation), RB18. |
| `54_robust_estimators.R` | the main field test (both product -> field maps) and the industry design (IND1) with three estimators (RB19, user request 26 Nov 2026): PPML on counts (main), OLS on the count level, OLS on log(n) (no zeros in either main sample). |
| `55_robust_estimators_fine.R` | the estimator comparison of 54 (RB19) at finer levels (RB20, user request 26 Nov 2026): IPC subclasses (>= 10 patents/yr on average in 2015-21, as script 27), coverage from the industry map (blue) and the product-name map (orange), subclass + year FE; and the |
| `56_explore_estimators_fine_figure.R` | fig70 from the tables of 55_robust_estimators_fine.R (RB20). |
| `60_explore_estimator_weights.R` | how PPML, OLS on counts and OLS on log(n) weight industries (appendix reports/estimator_weights_2026-11-26.tex). |
| `71_robust_dualuse_2022.R` | the main tests with the 2022 dual-use ban added to ban coverage (rule DU2, RB21; not pre-specified). |
| `72_explore_dualuse_2022_figure.R` | fig87 from the tables of 71_robust_dualuse_2022.R (kept separate so that figure edits do not re-run the bootstrap). |
| `99_robust_dose_bins.R` | the main field-level test read through Callaway, Goodman-Bacon and Sant'Anna (CGS, "Difference- in-Differences with a Continuous Treatment", arXiv 2107.02637v8, Dec 2025) (CD1, 30 Nov 2026; user request). |

## Figures

| Figure | Made by |
|---|---|
| [`fig25_title_classifier_fields`](figures/fig25_title_classifier_fields.png) | `15_explore_title_classifier_check.R` |
| [`fig33_patents_staggered`](figures/fig33_patents_staggered.png) | `21_robust_patents_staggered.R` |
| [`fig34_patents_sector_fe_es`](figures/fig34_patents_sector_fe_es.png) | `22_robust_patents_sector_fe.R` |
| [`fig37_patents_subclass_es`](figures/fig37_patents_subclass_es.png) | `24_analyze_patents_subclass.R` |
| [`fig38b_fields_official_es_boot`](figures/fig38b_fields_official_es_boot.png) | `38_robust_bootstrap_es.R` |
| [`fig40_subclass_twfe_es`](figures/fig40_subclass_twfe_es.png) | `27_robust_subclass_twfe.R` |
| [`fig43_placebo_scatter`](figures/fig43_placebo_scatter.png) | `29_robust_pretrend_tests.R` |
| [`fig44_dose_bins_es`](figures/fig44_dose_bins_es.png) | `29_robust_pretrend_tests.R` |
| [`fig47_leave_one_out`](figures/fig47_leave_one_out.png) | `31_robust_leave_one_out.R` |
| [`fig49_oriv_es`](figures/fig49_oriv_es.png) | `33_robust_oriv.R` |
| [`fig53_honestdid`](figures/fig53_honestdid.png) | `36_robust_honestdid.R` |
| [`fig54_prewar_controls_es`](figures/fig54_prewar_controls_es.png) | `37_robust_prewar_controls.R` |
| [`fig67_maps_field_es`](figures/fig67_maps_field_es.png) | `53_robust_maps_no_repair.R` |
| [`fig68_maps_subclass_es`](figures/fig68_maps_subclass_es.png) | `53_robust_maps_no_repair.R` |
| [`fig69_estimators_es`](figures/fig69_estimators_es.png) | `54_robust_estimators.R` |
| [`fig70_estimators_fine_es`](figures/fig70_estimators_fine_es.png) | `56_explore_estimators_fine_figure.R` |
| [`fig87_dualuse_2022`](figures/fig87_dualuse_2022.png) | `72_explore_dualuse_2022_figure.R` |
| [`fig111_dose_bins_es`](figures/fig111_dose_bins_es.png) | `100_explore_dose_bins_figure.R` |
| [`fig112_dose_bins_raw`](figures/fig112_dose_bins_raw.png) | `101_explore_dose_raw_weights.py` |
| [`fig113_twfe_weights`](figures/fig113_twfe_weights.png) | `101_explore_dose_raw_weights.py` |
| [`fig114_firm_channel_es`](figures/fig114_firm_channel_es.png) | `103_explore_firm_channel_figure.R` |
| [`fig115_three_maps`](figures/fig115_three_maps.png) | `105_explore_three_maps_figure.R` |
| [`fig116_three_maps_main`](figures/fig116_three_maps_main.png) | `107_explore_three_maps_es_figures.R` |
| [`fig117_three_maps_quartiles`](figures/fig117_three_maps_quartiles.png) | `107_explore_three_maps_es_figures.R` |
| [`fig118_three_maps_holders`](figures/fig118_three_maps_holders.png) | `107_explore_three_maps_es_figures.R` |
| [`fig119_three_maps_firms`](figures/fig119_three_maps_firms.png) | `107_explore_three_maps_es_figures.R` |
| [`fig120_map_comparison`](figures/fig120_map_comparison.png) | `108_explore_map_comparison_figure.py` |
| [`fig121_time_varying_ban`](figures/fig121_time_varying_ban.png) | `110_explore_time_varying_ban_figure.R` |
| [`fig123_contdid_curves_2023Q1`](figures/fig123_contdid_curves_2023Q1.png) | `114_explore_contdid_figure.R` |
| [`fig123_contdid_curves_end2023`](figures/fig123_contdid_curves_end2023.png) | `114_explore_contdid_figure.R` |
| [`fig124_contdid_weights`](figures/fig124_contdid_weights.png) | `114_explore_contdid_figure.R` |
| [`fig125_contdid_event_study`](figures/fig125_contdid_event_study.png) | `114_explore_contdid_figure.R` |
| [`fig126_contdid_package_2023Q1`](figures/fig126_contdid_package_2023Q1.png) | `114_explore_contdid_figure.R` |
| [`fig126_contdid_package_end2023`](figures/fig126_contdid_package_end2023.png) | `114_explore_contdid_figure.R` |
| [`fig130_ownership_by_type`](figures/fig130_ownership_by_type.png) | `117_explore_ownership_figure.R` |
| [`fig131_ownership_by_owner`](figures/fig131_ownership_by_owner.png) | `117_explore_ownership_figure.R` |
| [`fig153_shift_share_es`](figures/fig153_shift_share_es.png) | `137_explore_shift_share_figure.R` |
| [`fig154_shift_share_imports`](figures/fig154_shift_share_imports.png) | `137_explore_shift_share_figure.R` |
| [`fig155_contdid_sanctioners_curves`](figures/fig155_contdid_sanctioners_curves.png) | `140_explore_contdid_sanctioners_figure.R` |
| [`fig156_contdid_sanctioners_es`](figures/fig156_contdid_sanctioners_es.png) | `140_explore_contdid_sanctioners_figure.R` |
| [`fig157_sanctioners_main_es`](figures/fig157_sanctioners_main_es.png) | `142_explore_sanctioners_main_figure.R` |
| [`fig158_subclass_three_maps_es`](figures/fig158_subclass_three_maps_es.png) | `144_explore_subclass_three_maps_figure.R` |
| [`fig159_subclass_own_rest_es`](figures/fig159_subclass_own_rest_es.png) | `144_explore_subclass_three_maps_figure.R` |
| [`fig162_sdid_fields_es`](figures/fig162_sdid_fields_es.png) | `` |
| [`fig163_sdid_fields_dose`](figures/fig163_sdid_fields_dose.png) | `` |
| [`fig164_sdid_fields_paths`](figures/fig164_sdid_fields_paths.png) | `` |
| [`fig167_subclass_total_no_health_es`](figures/fig167_subclass_total_no_health_es.png) | `` |
| [`fig168_had_main_es`](figures/fig168_had_main_es.png) | `` |
| [`fig169_had_subclass_es`](figures/fig169_had_subclass_es.png) | `` |
| [`fig170_contdid_subclass_zero_curves_all`](figures/fig170_contdid_subclass_zero_curves_all.png) | `` |
| [`fig170_contdid_subclass_zero_curves_nohealth`](figures/fig170_contdid_subclass_zero_curves_nohealth.png) | `` |
| [`fig171_contdid_subclass_zero_weights`](figures/fig171_contdid_subclass_zero_weights.png) | `` |
| [`fig172_contdid_subclass_zero_es_all`](figures/fig172_contdid_subclass_zero_es_all.png) | `` |
| [`fig172_contdid_subclass_zero_es_nohealth`](figures/fig172_contdid_subclass_zero_es_nohealth.png) | `` |
| [`fig173_contdid_subclass_zero_package`](figures/fig173_contdid_subclass_zero_package.png) | `` |

## Reads from other topics

- `patents_official.csv` from `02_main_design/tables/`
- `industry_high_low.csv` from `04_industry_inputs/tables/`
