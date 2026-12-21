"""
run_all.py
Stage:      master script (G3): rebuild every output from data/raw/ with one command.
Usage:      uv run python run_all.py                     # cleaning -> processing -> empirics
            uv run python run_all.py --with-collection   # also re-acquire raw data first
            uv run python run_all.py --stage empirics    # one stage only
            uv run python run_all.py --only clean_cbp    # one step only (name or substring)
            uv run python run_all.py --topic 11_ukraine  # the analysis scripts of one topic folder (empirics/<topic>/),
                                                         # also: uv run python empirics/<topic>/run.py
            uv run python run_all.py --list              # show steps and dependencies, run nothing
            uv run python run_all.py --check             # afterwards, compare outputs with archive/baseline
            uv run python run_all.py --set-baseline      # afterwards, freeze outputs as the new baseline
Writes:     data/logs/run_all.log, data/logs/session_info.log, one log per step (data/logs/{stem}.log,
            empirics/logs/{stem}.log), one appended row in
            attempts-log.csv (the only append-only file: it is a register, not an output),
            plus everything the steps write.

Each step runs in a fresh process with the project root as working directory and stops the
run on failure. Python steps use this interpreter (the uv .venv), R steps Rscript (renv
activates via .Rprofile), Stata steps batch mode. Every script must appear in STEPS, in run
order; `needs` lists steps whose outputs it reads, and is checked before running.
"""
import argparse
import csv
import logging
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RSCRIPT = os.environ.get("RSCRIPT", "Rscript")
CHECK_SCRIPT = "data/scripts/checks/check_baseline.py"

# (stage, script path, [names of steps it needs]); name = file stem.
# Collection needs network access and credentials (env ROSPATENT_TOKEN for the Rospatent API, GCP_PROJECT and a
# cached Google login for BigQuery); it is off by default. Raw files that cannot be scripted are listed in README.md.
# Not in STEPS: empirics/01_cross_country/scripts/10_robust_synthdid_python.py (optional cross-check in a separate Python env with the
# synthdid package; see its header).
STEPS = [
    ("collection", "data/scripts/collection/acquire_wb.py", []),
    ("collection", "data/scripts/collection/acquire_openalex.py", ["acquire_wb"]),
    ("collection", "data/scripts/collection/acquire_pwt.py", ["acquire_wb"]),
    ("collection", "data/scripts/collection/acquire_oecd.py", []),
    ("collection", "data/scripts/collection/acquire_bigquery_ru.py", []),
    ("collection", "data/scripts/collection/acquire_openalex_regions.py", []),
    ("collection", "data/scripts/collection/acquire_rospatent_api.py", []),
    ("collection", "data/scripts/collection/acquire_rospatent_api_apps.py", []),
    ("collection", "data/scripts/collection/acquire_rospatent_api_um.py", []),
    ("collection", "data/scripts/collection/acquire_rospatent_api_designs.py", []),
    ("collection", "data/scripts/collection/acquire_rospatent_api_docs.py", []),
    ("collection", "data/scripts/collection/acquire_rospatent_opendata.py", []),
    ("collection", "data/scripts/collection/acquire_alp_crosswalk.py", []),
    ("collection", "data/scripts/collection/acquire_wipo_ipc_scheme.py", []),
    ("collection", "data/scripts/collection/acquire_fips_ipc_ru.py", ["acquire_wipo_ipc_scheme"]),
    ("collection", "data/scripts/collection/acquire_cpc_scheme.py", []),
    ("collection", "data/scripts/collection/acquire_ua_patents.py", []),
    ("collection", "data/scripts/collection/acquire_rfsd.py", []),
    ("collection", "data/scripts/collection/acquire_ofac_sdn.py", []),
    ("collection", "data/scripts/collection/acquire_fns_sshr.py", []),
    ("collection", "data/scripts/collection/acquire_bigquery_fields.py", []),
    ("collection", "data/scripts/collection/acquire_bigquery_intl.py", []),
    ("collection", "data/scripts/collection/acquire_bigquery_movers.py", []),
    ("collection", "data/scripts/collection/acquire_openalex_authors.py", []),
    ("cleaning", "data/scripts/cleaning/clean_gsdb.py", []),
    ("cleaning", "data/scripts/cleaning/clean_rospatent.py", []),
    ("cleaning", "data/scripts/cleaning/clean_wb_covariates.py", []),
    ("cleaning", "data/scripts/cleaning/clean_concordances.R", []),
    ("cleaning", "data/scripts/cleaning/clean_eu_sanctions.py", ["clean_concordances"]),
    ("cleaning", "data/scripts/cleaning/clean_eu_import_bans.py", ["clean_eu_sanctions"]),
    ("cleaning", "data/scripts/cleaning/clean_us_sanctions.py", []),
    ("cleaning", "data/scripts/cleaning/clean_uk_sanctions.py", []),
    ("cleaning", "data/scripts/cleaning/clean_jp_sanctions.py", []),
    ("cleaning", "data/scripts/cleaning/clean_kr_tw_sanctions.py", []),
    ("cleaning", "data/scripts/cleaning/clean_eu_annex4.py", []),
    ("cleaning", "data/scripts/cleaning/clean_opensanctions.py", ["clean_eu_annex4"]),
    ("cleaning", "data/scripts/cleaning/clean_rospatent_api.py", []),
    ("cleaning", "data/scripts/cleaning/clean_rospatent_api_apps.py", []),
    ("cleaning", "data/scripts/cleaning/clean_bea.py", []),
    ("cleaning", "data/scripts/cleaning/clean_isic4_nace2.py", []),
    ("cleaning", "data/scripts/cleaning/clean_ua_sis.py", []),
    ("cleaning", "data/scripts/cleaning/clean_rospatent_api_um.py", []),
    ("cleaning", "data/scripts/cleaning/clean_rospatent_opendata.py", []),
    ("cleaning", "data/scripts/cleaning/clean_ua_sis_other.py", []),
    ("cleaning", "data/scripts/cleaning/clean_rospatent_citations.py", []),
    ("cleaning", "data/scripts/cleaning/clean_rospatent_api_docs.py", []),
    ("cleaning", "data/scripts/cleaning/clean_ipc_cpc_titles.py", ["clean_rospatent_api"]),
    ("processing", "data/scripts/processing/process_country_panel.py", ["clean_gsdb"]),
    ("processing", "data/scripts/processing/process_field_panel_2014.py", []),
    ("processing", "data/scripts/processing/process_ru_patents_google.py", []),
    ("processing", "data/scripts/processing/process_region_panel.py", ["process_country_panel", "clean_rospatent"]),
    ("processing", "data/scripts/processing/process_title_fields.py", ["clean_rospatent"]),
    ("processing", "data/scripts/processing/process_ru_imports.py", []),
    ("processing", "data/scripts/processing/process_hs_field_maps.py", ["process_title_fields", "clean_concordances"]),
    ("processing", "data/scripts/processing/process_field_exposure.py",
     ["process_ru_imports", "process_hs_field_maps", "process_title_fields"]),
    ("processing", "data/scripts/processing/process_ban_coverage.py",
     ["clean_eu_sanctions", "process_ru_imports", "process_hs_field_maps", "process_title_fields"]),
    ("processing", "data/scripts/processing/process_alp_map.py", ["process_ban_coverage", "clean_rospatent_api"]),
    ("processing", "data/scripts/processing/process_ru_trade_partners.py", []),
    ("processing", "data/scripts/processing/process_sanction_lists_hs07.py",
     ["clean_eu_import_bans", "clean_us_sanctions", "clean_uk_sanctions", "clean_jp_sanctions", "clean_kr_tw_sanctions",
      "clean_concordances"]),
    ("processing", "data/scripts/processing/process_field_holder_panel.py", ["process_title_fields"]),
    ("processing", "data/scripts/processing/process_title_subclasses.py", ["clean_rospatent"]),
    ("processing", "data/scripts/processing/process_subclass_ban_coverage.py",
     ["process_title_subclasses", "clean_eu_sanctions", "process_ru_imports"]),
    ("processing", "data/scripts/processing/process_subclass_coverage_points.py",
     ["process_subclass_ban_coverage", "clean_eu_sanctions", "process_ru_imports"]),
    ("processing", "data/scripts/processing/process_sanctioner_coverage.py",
     ["process_sanction_lists_hs07", "process_ru_trade_partners", "process_hs_field_maps", "process_alp_map",
      "process_title_fields", "process_subclass_coverage_points"]),
    ("processing", "data/scripts/processing/process_expected_coverage.py",
     ["process_subclass_coverage_points", "process_ban_coverage", "process_alp_map", "clean_eu_sanctions",
      "process_ru_imports"]),
    ("processing", "data/scripts/processing/process_official_ipc_panels.py", ["clean_rospatent", "clean_rospatent_api"]),
    ("processing", "data/scripts/processing/process_filings_panel.py",
     ["clean_rospatent_api_apps", "process_official_ipc_panels"]),
    ("processing", "data/scripts/processing/process_tech_proximity.py", ["clean_rospatent_api"]),
    ("processing", "data/scripts/processing/process_prewar_characteristics.py",
     ["process_official_ipc_panels", "process_ru_imports", "process_hs_field_maps"]),
    ("processing", "data/scripts/processing/process_dualuse_2014.py",
     ["process_title_fields", "process_ru_imports", "process_hs_field_maps"]),
    ("processing", "data/scripts/processing/process_industry_panel.py",
     ["process_official_ipc_panels", "clean_eu_sanctions", "process_ru_imports"]),
    ("processing", "data/scripts/processing/process_naics_isic_concord.R", ["clean_bea"]),
    ("processing", "data/scripts/processing/process_input_exposure.py",
     ["process_naics_isic_concord", "process_industry_panel"]),
    ("processing", "data/scripts/processing/process_input_exposure_ru.py", ["process_industry_panel"]),
    ("processing", "data/scripts/processing/process_final_panels.py", ["process_official_ipc_panels", "process_ban_coverage", "process_industry_panel"]),
    ("processing", "data/scripts/processing/process_map_variants.py", ["process_hs_field_maps", "process_subclass_ban_coverage", "clean_isic4_nace2"]),
    ("processing", "data/scripts/processing/process_ua_panels.py", ["clean_ua_sis"]),
    ("processing", "data/scripts/processing/process_ua_patent_quality.py", ["process_ua_panels", "clean_ua_sis"]),
    ("processing", "data/scripts/processing/process_ru_um_panels.py", ["clean_rospatent_api_um"]),
    ("processing", "data/scripts/processing/process_ip_type_counts.py",
     ["clean_rospatent", "clean_rospatent_api_um", "clean_rospatent_opendata", "clean_ua_sis", "clean_ua_sis_other"]),
    ("processing", "data/scripts/processing/process_dualuse_2022.py", ["process_ban_coverage", "process_hs_field_maps", "process_industry_panel"]),
    ("processing", "data/scripts/processing/process_patent_quality.py",
     ["clean_rospatent", "clean_rospatent_api", "clean_rospatent_api_um", "clean_rospatent_citations", "process_official_ipc_panels"]),
    ("processing", "data/scripts/processing/process_ru_quarterly_panels.py", ["process_patent_quality"]),
    ("processing", "data/scripts/processing/process_ban_timing_panels.py",
     ["clean_eu_sanctions", "process_ru_imports", "process_hs_field_maps", "process_ban_coverage", "process_alp_map",
      "process_patent_quality", "process_ru_quarterly_panels"]),
    ("processing", "data/scripts/processing/process_isic4_panel.py",
     ["clean_concordances", "clean_eu_sanctions", "process_ru_imports", "process_official_ipc_panels"]),
    ("processing", "data/scripts/processing/process_ru_ua_monthly.py",
     ["process_patent_quality", "clean_rospatent_api_um", "process_ru_um_panels", "process_ru_quarterly_panels", "process_ua_panels"]),
    ("processing", "data/scripts/processing/process_ru_ua_comparable.py",
     ["process_patent_quality", "clean_rospatent_api_um", "process_ru_um_panels", "process_ru_quarterly_panels", "process_ua_panels"]),
    ("processing", "data/scripts/processing/process_firm_panels.py", ["process_patent_quality", "clean_rospatent"]),
    ("processing", "data/scripts/processing/process_holder_ownership.py", ["clean_rospatent", "clean_rospatent_api", "process_official_ipc_panels"]),
    ("processing", "data/scripts/processing/process_listed_holders.py", ["clean_opensanctions", "process_holder_ownership"]),
    ("processing", "data/scripts/processing/process_country_field_panel.py", []),
    ("processing", "data/scripts/processing/process_claims_text.py", ["clean_rospatent_api_docs", "process_patent_quality"]),
    ("processing", "data/scripts/processing/process_priority2030_match.py", ["process_patent_quality"]),
    ("processing", "data/scripts/processing/process_patent_types.py",
     ["clean_rospatent", "clean_rospatent_api", "process_ru_patents_google", "process_official_ipc_panels"]),
    ("processing", "data/scripts/checks/check_patent_type_labels.py", ["process_patent_types"]),
    ("processing", "data/scripts/processing/process_inventor_panel.py",
     ["clean_rospatent_api", "clean_rospatent_api_apps"]),
    ("empirics", "empirics/01_cross_country/scripts/01_explore_descriptives.R", ["process_country_panel"]),
    ("empirics", "empirics/01_cross_country/scripts/02_analyze_cross_country_lp.R", ["process_country_panel"]),
    ("empirics", "empirics/01_cross_country/scripts/03_robust_cross_country_leave_one_out.R", ["process_country_panel"]),
    ("empirics", "empirics/01_cross_country/scripts/04_explore_cross_country_figures.R", ["02_analyze_cross_country_lp"]),
    ("empirics", "empirics/01_cross_country/scripts/05_robust_lp_diagnostics.R", ["process_country_panel"]),
    ("empirics", "empirics/05_episode_2014/scripts/06_analyze_field_triple_diff_2014.R", ["process_field_panel_2014"]),
    ("empirics", "empirics/01_cross_country/scripts/07_analyze_staggered_did.R", ["process_country_panel"]),
    ("empirics", "empirics/01_cross_country/scripts/08_analyze_synthetic_did.R", ["process_country_panel"]),
    ("empirics", "empirics/01_cross_country/scripts/09_robust_sdid_simulation.R", []),
    ("empirics", "empirics/01_cross_country/scripts/11_robust_sdid_covariates.R", ["08_analyze_synthetic_did", "clean_wb_covariates"]),
    ("empirics", "empirics/12_regions/scripts/12_explore_regions_openalex.R", []),
    ("empirics", "empirics/05_episode_2014/scripts/13_explore_ru_patents_types.R", ["process_ru_patents_google", "process_field_panel_2014"]),
    ("empirics", "empirics/12_regions/scripts/14_explore_region_maps.R", ["process_region_panel"]),
    ("empirics", "empirics/03_main_robustness/scripts/15_explore_title_classifier_check.R", ["process_title_fields"]),
    ("empirics", "empirics/02_main_design/scripts/16_analyze_import_exposure_first_stage.R", ["process_field_exposure"]),
    ("empirics", "empirics/02_main_design/scripts/17_analyze_ban_first_stage.R", ["process_ban_coverage", "process_field_exposure"]),
    ("empirics", "empirics/02_main_design/scripts/18_analyze_patents_ban_test.R", ["process_ban_coverage", "process_field_holder_panel"]),
    ("empirics", "empirics/03_main_robustness/scripts/19_robust_patents_ban_trends.R", ["process_ban_coverage"]),
    ("empirics", "empirics/05_episode_2014/scripts/20_analyze_patents_2014.R", ["process_ban_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/21_robust_patents_staggered.R", ["process_ban_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/22_robust_patents_sector_fe.R", ["process_ban_coverage"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/23_analyze_patents_holder_region.R", ["process_ban_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/24_analyze_patents_subclass.R", ["process_subclass_ban_coverage"]),
    ("empirics", "empirics/02_main_design/scripts/25_analyze_patents_official.R", ["process_official_ipc_panels", "process_ban_coverage"]),
    ("empirics", "empirics/02_main_design/scripts/26_explore_official_raw_series.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/27_robust_subclass_twfe.R", ["process_official_ipc_panels", "process_subclass_ban_coverage"]),
    ("empirics", "empirics/02_main_design/scripts/28_explore_pitch_figures.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/29_robust_pretrend_tests.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/02_main_design/scripts/30_explore_raw_lines.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/31_robust_leave_one_out.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/02_main_design/scripts/32_explore_summary_figure.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/33_robust_oriv.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/07_spillovers/scripts/34_analyze_spillovers.R", ["process_tech_proximity"]),
    ("empirics", "empirics/07_spillovers/scripts/35_robust_oriv_spillovers.R", ["process_tech_proximity"]),
    ("empirics", "empirics/03_main_robustness/scripts/36_robust_honestdid.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/37_robust_prewar_controls.R", ["process_prewar_characteristics"]),
    ("empirics", "empirics/03_main_robustness/scripts/38_robust_bootstrap_es.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/05_episode_2014/scripts/39_analyze_2014_official.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/05_episode_2014/scripts/40_analyze_dualuse_2014.R", ["process_dualuse_2014"]),
    ("empirics", "empirics/04_industry_inputs/scripts/41_analyze_industry_design.R", ["process_industry_panel"]),
    ("empirics", "empirics/04_industry_inputs/scripts/42_analyze_input_exposure.R", ["process_input_exposure"]),
    ("empirics", "empirics/04_industry_inputs/scripts/43_analyze_rosstat_input_exposure.R", ["process_input_exposure_ru"]),
    ("empirics", "empirics/04_industry_inputs/scripts/44_robust_unbanned_western_inputs.R", ["process_input_exposure_ru"]),
    ("empirics", "empirics/06_filings_and_types/scripts/45_analyze_filings_by_origin.R", ["process_filings_panel"]),
    ("empirics", "empirics/05_episode_2014/scripts/46_analyze_filings_2014.R", ["process_filings_panel"]),
    ("empirics", "empirics/09_inventors_mobility/scripts/47_analyze_inventor_exit.R", ["process_inventor_panel"]),
    ("empirics", "empirics/09_inventors_mobility/scripts/48_explore_movers_bigquery.R", []),
    ("empirics", "empirics/09_inventors_mobility/scripts/49_explore_openalex_movers.py", []),
    ("empirics", "empirics/04_industry_inputs/scripts/50_robust_industry_pretrends.R", ["process_industry_panel"]),
    ("empirics", "empirics/02_main_design/scripts/51_explore_field_ban_measures.R", ["process_ban_coverage"]),
    ("empirics", "empirics/02_main_design/scripts/52_check_final_panels.R", ["process_final_panels", "25_analyze_patents_official", "41_analyze_industry_design"]),
    ("empirics", "empirics/03_main_robustness/scripts/53_robust_maps_no_repair.R", ["process_map_variants", "25_analyze_patents_official", "27_robust_subclass_twfe"]),
    ("empirics", "empirics/03_main_robustness/scripts/54_robust_estimators.R", ["process_final_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/55_robust_estimators_fine.R", ["process_official_ipc_panels", "process_map_variants", "process_final_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/56_explore_estimators_fine_figure.R", ["55_robust_estimators_fine"]),
    ("empirics", "empirics/04_industry_inputs/scripts/57_explore_industry_ban_measures.R", ["process_industry_panel", "process_final_panels"]),
    ("empirics", "empirics/04_industry_inputs/scripts/58_robust_industry_high_low.R", ["process_industry_panel"]),
    ("empirics", "empirics/04_industry_inputs/scripts/59_explore_industry_high_low_figure.R", ["58_robust_industry_high_low"]),
    ("empirics", "empirics/03_main_robustness/scripts/60_explore_estimator_weights.R", ["58_robust_industry_high_low", "54_robust_estimators"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/61_explore_patent_totals.R", ["process_official_ipc_panels"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/62_explore_growth_by_unit.R", ["process_official_ipc_panels", "process_ban_coverage", "process_industry_panel"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/63_explore_growth_subclasses.py", ["process_official_ipc_panels"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/64_explore_growth_subclasses_figure.R", ["63_explore_growth_subclasses", "process_ban_coverage"]),
    ("empirics", "empirics/11_ukraine/scripts/65_robust_ukraine_placebo.R", ["process_ua_panels", "process_filings_panel", "process_ban_coverage", "process_industry_panel", "process_ru_um_panels"]),
    ("empirics", "empirics/11_ukraine/scripts/66_explore_ukraine_placebo_figure.R", ["65_robust_ukraine_placebo"]),
    ("empirics", "empirics/11_ukraine/scripts/67_explore_ua_growth.R", ["process_ua_panels", "process_ban_coverage", "process_industry_panel", "63_explore_growth_subclasses"]),
    ("empirics", "empirics/11_ukraine/scripts/68_explore_ua_totals.R", ["process_ua_panels", "process_ban_coverage"]),
    ("empirics", "empirics/06_filings_and_types/scripts/69_robust_inventions_plus_um.R", ["process_official_ipc_panels", "process_ru_um_panels", "process_ban_coverage", "process_industry_panel"]),
    ("empirics", "empirics/06_filings_and_types/scripts/70_explore_inventions_plus_um_figure.R", ["69_robust_inventions_plus_um"]),
    ("empirics", "empirics/03_main_robustness/scripts/71_robust_dualuse_2022.R", ["process_dualuse_2022", "process_official_ipc_panels", "process_industry_panel"]),
    ("empirics", "empirics/03_main_robustness/scripts/72_explore_dualuse_2022_figure.R", ["71_robust_dualuse_2022"]),
    ("empirics", "empirics/10_patent_quality/scripts/73_explore_patent_quality.R", ["process_patent_quality"]),
    ("empirics", "empirics/10_patent_quality/scripts/74_explore_quality_artefacts.R", ["process_patent_quality"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/75_explore_health_growth_sources.py", ["process_patent_quality", "process_inventor_panel"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/76_explore_health_growth_figure.R", ["75_explore_health_growth_sources"]),
    ("empirics", "empirics/10_patent_quality/scripts/77_explore_citation_concentration.py", ["process_patent_quality", "clean_rospatent_citations"]),
    ("empirics", "empirics/11_ukraine/scripts/78_explore_ua_fee_break.py", ["clean_ua_sis"]),
    ("empirics", "empirics/11_ukraine/scripts/79_explore_ua_fee_break_figure.R", ["78_explore_ua_fee_break"]),
    ("empirics", "empirics/11_ukraine/scripts/80_explore_ua_war_changes.py", ["process_ua_patent_quality", "process_official_ipc_panels"]),
    ("empirics", "empirics/11_ukraine/scripts/81_explore_ua_war_figures.R", ["80_explore_ua_war_changes", "process_ua_panels", "process_ua_patent_quality"]),
    ("empirics", "empirics/11_ukraine/scripts/82_robust_ukraine_placebo_quarterly.R", ["process_ua_panels", "process_ru_quarterly_panels", "process_ru_um_panels", "process_ban_coverage", "process_industry_panel"]),
    ("empirics", "empirics/11_ukraine/scripts/83_explore_ukraine_placebo_q_figure.R", ["82_robust_ukraine_placebo_quarterly"]),
    ("empirics", "empirics/11_ukraine/scripts/84_robust_ru_ua_total_patents.R", ["process_ua_panels", "process_ru_quarterly_panels", "process_ru_um_panels", "process_ban_coverage", "process_industry_panel"]),
    ("empirics", "empirics/11_ukraine/scripts/85_explore_ru_ua_total_figure.R", ["84_robust_ru_ua_total_patents"]),
    ("empirics", "empirics/10_patent_quality/scripts/86_explore_claims_text.R", ["process_claims_text", "process_ban_coverage"]),
    ("empirics", "empirics/10_patent_quality/scripts/87_explore_claims_text_figure.R", ["86_explore_claims_text"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/88_explore_method_patents.py", ["process_claims_text", "process_patent_quality", "process_ban_coverage"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/89_explore_method_patents_figure.R", ["88_explore_method_patents"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/90_explore_method_health_figure.R", ["88_explore_method_patents"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/91_explore_priority2030.R", ["process_priority2030_match", "process_ban_coverage"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/92_explore_priority2030_figure.R", ["91_explore_priority2030"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/93_explore_inventor_moves.py", ["process_inventor_panel", "process_ban_coverage"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/94_explore_inventor_moves_figure.R", ["93_explore_inventor_moves"]),
    ("empirics", "empirics/11_ukraine/scripts/95_explore_ip_type_composition.py", ["process_ip_type_counts"]),
    ("empirics", "empirics/11_ukraine/scripts/96_explore_ukraine_figures_mpl.py", ["process_ru_ua_monthly"]),
    ("empirics", "empirics/11_ukraine/scripts/97_robust_ru_ua_comparable.R", ["process_ru_ua_comparable", "process_ban_coverage", "process_industry_panel"]),
    ("empirics", "empirics/11_ukraine/scripts/98_explore_ru_ua_comparable_figure.R", ["97_robust_ru_ua_comparable"]),
    ("empirics", "empirics/03_main_robustness/scripts/99_robust_dose_bins.R", ["process_official_ipc_panels", "process_ban_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/100_explore_dose_bins_figure.R", ["99_robust_dose_bins"]),
    ("empirics", "empirics/03_main_robustness/scripts/101_explore_dose_raw_weights.py", ["99_robust_dose_bins"]),
    ("empirics", "empirics/03_main_robustness/scripts/102_robust_firm_channel.R", ["process_firm_panels", "process_ban_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/103_explore_firm_channel_figure.R", ["102_robust_firm_channel"]),
    ("empirics", "empirics/03_main_robustness/scripts/104_robust_three_maps.R", ["process_alp_map", "process_firm_panels", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/105_explore_three_maps_figure.R", ["104_robust_three_maps"]),
    ("empirics", "empirics/03_main_robustness/scripts/106_robust_three_maps_es.R", ["process_alp_map", "process_firm_panels", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/107_explore_three_maps_es_figures.R", ["106_robust_three_maps_es"]),
    ("empirics", "empirics/03_main_robustness/scripts/108_explore_map_comparison_figure.py", ["process_alp_map", "process_ban_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/109_robust_time_varying_ban.R",
     ["process_ban_timing_panels", "process_alp_map", "process_official_ipc_panels", "25_analyze_patents_official"]),
    ("empirics", "empirics/03_main_robustness/scripts/110_explore_time_varying_ban_figure.R", ["109_robust_time_varying_ban"]),
    ("empirics", "empirics/02_main_design/scripts/111_explore_patents_by_field_figure.py", ["process_final_panels"]),
    ("empirics", "empirics/07_spillovers/scripts/112_robust_isic4_spillovers.R", ["process_isic4_panel"]),
    ("empirics", "empirics/03_main_robustness/scripts/113_robust_contdid.R",
     ["process_subclass_coverage_points", "process_ban_timing_panels", "process_alp_map", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/114_explore_contdid_figure.R", ["113_robust_contdid"]),
    ("empirics", "empirics/02_main_design/scripts/115_explore_sanctioner_coverage.py", ["process_sanctioner_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/116_robust_ownership.R", ["process_holder_ownership", "process_ban_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/117_explore_ownership_figure.R", ["116_robust_ownership"]),
    ("empirics", "empirics/13_entity_listings/scripts/118_analyze_listing_event_study.R", ["process_listed_holders"]),
    ("empirics", "empirics/13_entity_listings/scripts/119_explore_listing_figures.R", ["118_analyze_listing_event_study"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/120_explore_q1_drivers.py", ["process_holder_ownership", "process_ban_coverage", "process_alp_map"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/121_robust_q1_drivers.R", ["120_explore_q1_drivers"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/122_explore_q1_drivers_figure.py", ["120_explore_q1_drivers", "121_robust_q1_drivers"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/123_analyze_q1_other_countries.R",
     ["process_country_field_panel", "process_official_ipc_panels", "process_ban_coverage", "process_alp_map"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/124_explore_q1_countries_figure.R", ["123_analyze_q1_other_countries"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/125_robust_placebo_countries.R",
     ["process_country_field_panel", "process_official_ipc_panels", "process_ban_coverage", "process_alp_map"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/126_explore_placebo_countries_figure.R", ["125_robust_placebo_countries"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/127_explore_country_field_growth.py",
     ["process_country_field_panel", "process_official_ipc_panels", "process_ban_coverage"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/128_explore_health_patent_types.py", ["process_patent_quality"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/129_explore_health_patent_types_figure.py", ["128_explore_health_patent_types"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/130_explore_treatment_areas.py", ["128_explore_health_patent_types"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/131_explore_treatment_areas_figure.py", ["130_explore_treatment_areas"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/132_explore_ministry_holders.py", ["process_holder_ownership"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/133_analyze_ministry_es.R", ["132_explore_ministry_holders"]),
    ("empirics", "empirics/08_what_grew_and_why/scripts/134_explore_ministry_es_figure.R", ["133_analyze_ministry_es"]),
    ("empirics", "empirics/03_main_robustness/scripts/135_robust_shift_share_products.R",
     ["process_expected_coverage", "process_ru_imports", "process_official_ipc_panels", "process_hs_field_maps", "process_alp_map"]),
    ("empirics", "empirics/03_main_robustness/scripts/136_robust_shift_share_recentered.R",
     ["process_expected_coverage", "process_official_ipc_panels", "process_subclass_coverage_points"]),
    ("empirics", "empirics/03_main_robustness/scripts/137_explore_shift_share_figure.R",
     ["135_robust_shift_share_products", "136_robust_shift_share_recentered"]),
    ("empirics", "empirics/03_main_robustness/scripts/138_explore_shift_share_tables.R",
     ["135_robust_shift_share_products", "136_robust_shift_share_recentered"]),
    ("empirics", "empirics/03_main_robustness/scripts/139_robust_contdid_sanctioners.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/140_explore_contdid_sanctioners_figure.R", ["139_robust_contdid_sanctioners"]),
    ("empirics", "empirics/03_main_robustness/scripts/141_robust_sanctioners_main.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/142_explore_sanctioners_main_figure.R", ["141_robust_sanctioners_main"]),
    ("empirics", "empirics/03_main_robustness/scripts/143_robust_subclass_three_maps.R",
     ["process_subclass_coverage_points", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/144_explore_subclass_three_maps_figure.R", ["143_robust_subclass_three_maps"]),
    ("empirics", "empirics/02_main_design/scripts/145_analyze_main_total_supplier.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/02_main_design/scripts/146_explore_main_total_supplier_figure.R", ["145_analyze_main_total_supplier"]),
    ("empirics", "empirics/02_main_design/scripts/147_analyze_export_import_bans.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/02_main_design/scripts/148_explore_export_import_bans_figure.R", ["147_analyze_export_import_bans"]),
    ("empirics", "empirics/03_main_robustness/scripts/149_robust_contdid_overall_total_q1.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/150_robust_sdid_fields.R",
     ["process_country_field_panel", "process_official_ipc_panels", "process_sanctioner_coverage", "process_ua_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/151_explore_sdid_fields_figure.R", ["150_robust_sdid_fields"]),
    ("empirics", "empirics/03_main_robustness/scripts/152_explore_sdid_fields_paths_figure.py", ["150_robust_sdid_fields"]),
    ("empirics", "empirics/03_main_robustness/scripts/153_robust_selection_bounds.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels", "150_robust_sdid_fields"]),
    ("empirics", "empirics/02_main_design/scripts/154_explore_west_trade_base_figure.py", ["process_sanctioner_coverage"]),
    ("empirics", "empirics/02_main_design/scripts/155_explore_west_trade_latest_figure.py",
     ["process_ru_trade_partners", "process_hs_field_maps", "process_alp_map", "process_sanctioner_coverage"]),
    ("empirics", "empirics/03_main_robustness/scripts/156_robust_subclass_total_no_health.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/157_explore_subclass_total_no_health_figure.R", ["156_robust_subclass_total_no_health"]),
    ("empirics", "empirics/03_main_robustness/scripts/158_robust_had_main.py",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/159_explore_had_main_figure.R", ["158_robust_had_main"]),
    ("empirics", "empirics/03_main_robustness/scripts/160_robust_had_subclass.py",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/161_explore_had_subclass_figure.R", ["160_robust_had_subclass"]),
    ("empirics", "empirics/03_main_robustness/scripts/162_robust_contdid_subclass_zero.R",
     ["process_sanctioner_coverage", "process_official_ipc_panels"]),
    ("empirics", "empirics/03_main_robustness/scripts/163_explore_contdid_subclass_zero_figure.R", ["162_robust_contdid_subclass_zero"]),
    ("empirics", "empirics/10_patent_quality/scripts/164_analyze_quality_outcomes.R",
     ["process_sanctioner_coverage", "process_patent_quality"]),
    ("empirics", "empirics/10_patent_quality/scripts/165_explore_quality_outcomes_figure.R", ["164_analyze_quality_outcomes"]),
    ("empirics", "empirics/02_main_design/scripts/166_analyze_input_relevant_patents.R",
     ["process_patent_types", "process_sanctioner_coverage", "145_analyze_main_total_supplier"]),
    ("empirics", "empirics/02_main_design/scripts/167_explore_input_relevant_figure.R", ["166_analyze_input_relevant_patents"]),
]
STAGES = ["collection", "cleaning", "processing", "empirics"]
# data/ is not in git, so its output folders are created before a run
DATA_DIRS = ["data/logs", "empirics/logs",
             *(f"data/clean/{d}" for d in ("gsdb", "rospatent", "rospatent_api", "wb", "concordances", "eu_sanctions",
                                           "bea", "opensanctions")),
             *(f"data/processed/{d}" for d in (
                 "country_panel", "field_panel_2014", "ru_patents_google", "region_panel", "title_fields",
                 "title_subclasses", "ru_imports", "hs_field_maps", "field_exposure", "ban_coverage",
                 "subclass_ban_coverage", "field_holder_panel", "official_ipc_panels", "filings_panel", "tech_proximity",
                 "prewar_characteristics", "dualuse_2014", "industry_panel", "isic4_panel", "input_exposure", "input_exposure_ru",
                 "inventor_panel", "sdid_cases", "final_panels", "map_variants", "holder_ownership", "listed_holders", "country_field_panel"))]


def stata_bin():
    return shutil.which("stata-mp") or shutil.which("stata-se") or shutil.which("stata") or "stata"


def command_for(script: str) -> list:
    suffix = Path(script).suffix
    if suffix == ".py":
        return [sys.executable, "-I", "-W", "ignore", script]
    if suffix.lower() == ".r":
        return [RSCRIPT, script]
    if suffix == ".do":
        return [stata_bin(), "-b", "do", script]
    raise ValueError(f"don't know how to run {script}")


def git_commit() -> str:
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                           text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True,
                               text=True).stdout.strip()
        return h + ("-dirty" if dirty else "")
    except (subprocess.CalledProcessError, FileNotFoundError):
        inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=ROOT,
                                capture_output=True).returncode == 0 if shutil.which("git") else False
        return "uncommitted" if inside else "no-git"


def log_attempt(what: str, command: str, outcome: str, details: str) -> None:
    path = ROOT / "attempts-log.csv"
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["timestamp", "actor", "what", "command", "outcome", "details", "git_commit"])
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "run_all", what, command,
                    outcome, details, git_commit()])


def session_info(steps) -> None:
    """Document the software environment of this run (G3)."""
    lines = [f"Python {platform.python_version()} ({sys.executable})", f"Platform {platform.platform()}",
             f"Commit {git_commit()}", ""]
    if shutil.which("uv"):
        out = subprocess.run(["uv", "pip", "freeze", "--python", sys.executable],
                             cwd=ROOT, capture_output=True, text=True)
        lines += ["# Python packages (uv pip freeze; pinned in uv.lock)", out.stdout.strip(), ""]
    if any(s.lower().endswith(".r") for _, s, _ in steps) and shutil.which(RSCRIPT):
        out = subprocess.run([RSCRIPT, "-e", "sessionInfo()"], cwd=ROOT, capture_output=True, text=True)
        lines += ["# R sessionInfo() (pinned in renv.lock)", (out.stdout or out.stderr).strip(), ""]
    if any(s.endswith(".do") for _, s, _ in steps):
        lines += ["# Stata: version and ado packages are listed in README.md", f"binary: {stata_bin()}", ""]
    (ROOT / "data/logs/session_info.log").write_text("\n".join(lines) + "\n", encoding="utf-8")


def stata_failed(script: str) -> bool:
    """Stata batch mode exits 0 on error; its batch log in the cwd shows r(###);."""
    batch_log = ROOT / (Path(script).stem + ".log")
    if not batch_log.exists():
        return False
    text = batch_log.read_text(errors="replace")
    batch_log.unlink()  # the do-file keeps its own log under data/logs or empirics/logs
    return bool(re.search(r"^r\(\d+\);", text, re.M))


def validate_steps() -> None:
    names = [Path(s).stem for _, s, _ in STEPS]
    for i, (stage, script, needs) in enumerate(STEPS):
        assert stage in STAGES, f"{script}: unknown stage {stage}"
        for n in needs:
            assert n in names[:i], f"{script} needs {n}, which is not an earlier step"
    nums = [int(m.group(1)) for st, s, _ in STEPS if st == "empirics" and (m := re.match(r"(\d+)_", Path(s).name))]
    assert nums == sorted(nums), f"empirics scripts are not numbered in run order: {nums}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--with-collection", action="store_true")
    ap.add_argument("--stage", choices=STAGES)
    ap.add_argument("--only")
    ap.add_argument("--topic", help="empirics topic folder, e.g. 11_ukraine (or a unique prefix, e.g. 11)")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--set-baseline", action="store_true")
    args = ap.parse_args()
    validate_steps()

    steps = [s for s in STEPS if s[0] != "collection" or args.with_collection or args.stage == "collection"]
    if args.stage:
        steps = [s for s in steps if s[0] == args.stage]
    if args.topic:
        topics = sorted({Path(s[1]).parts[1] for s in STEPS if s[0] == "empirics"})
        hit = [t for t in topics if t == args.topic or t.startswith(args.topic)]
        if len(hit) != 1:
            sys.exit(f"--topic {args.topic!r} matches {hit or 'no topic'}; topics: {', '.join(topics)}")
        steps = [s for s in steps if s[0] == "empirics" and Path(s[1]).parts[1] == hit[0]]
    if args.only:
        steps = [s for s in steps if args.only in Path(s[1]).stem]
        if not steps:
            sys.exit(f"--only {args.only!r} matches no step")
    if args.list:
        for stage, script, needs in steps:
            print(f"{stage:<11} {script:<60} needs: {', '.join(needs) or '-'}")
        return

    for d in DATA_DIRS:
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-7s | %(message)s",
                        handlers=[logging.FileHandler(ROOT / "data/logs/run_all.log", mode="w"),
                                  logging.StreamHandler(sys.stdout)])
    log = logging.getLogger("run_all")
    invocation = "run_all.py " + " ".join(sys.argv[1:])
    log.info("START %s: %d steps", invocation, len(steps))
    session_info(steps)

    for stage, script, _ in steps:
        cmd = command_for(script)
        log.info("RUN [%s] %s", stage, " ".join(cmd))
        step_log = ROOT / ("empirics/logs" if stage == "empirics" else "data/logs") / (Path(script).stem + ".log")
        with step_log.open("w", encoding="utf-8") as fh:  # one log per script, overwritten each run (G5)
            rc = subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT).returncode
        if rc != 0 or (script.endswith(".do") and stata_failed(script)):
            log.error("FAILED %s (exit %d); see %s", script, rc, step_log.relative_to(ROOT))
            log_attempt("pipeline run", invocation, "failure", f"failed at {script}")
            sys.exit(rc or 1)
        log.info("DONE %s", script)

    if args.set_baseline or args.check:
        flag = ["--set-baseline"] if args.set_baseline else []
        rc = subprocess.run([sys.executable, CHECK_SCRIPT] + flag, cwd=ROOT).returncode
        if args.check and rc != 0:
            log.warning("outputs differ from archive/baseline: see data/logs/check_baseline.log")
            log_attempt("pipeline run + baseline check", invocation, "failure",
                        "outputs differ from baseline")
            sys.exit(1)
    subprocess.run([sys.executable, "empirics/common/collect_all_figures.py"], cwd=ROOT)  # browse folder empirics/all_figures/
    log.info("END run_all")
    log_attempt("pipeline run", invocation, "success", f"{len(steps)} steps")


if __name__ == "__main__":
    main()
