# 02_main_design

Did the EU export bans of 2022-23 reduce Russian domestic patenting in the technology fields they covered? First stages on Western imports, the pre-registered main test (35 WIPO fields, PPML, field and year FE), its re-estimation with official IPC codes, raw series and summary figures, descriptions of the ban-coverage measures, and the check that the final panels reproduce the stored results.

Run: `uv run python empirics/02_main_design/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `111_explore_patents_by_field_figure.py` | domestic invention patents per WIPO field and filing year, in levels (FD1, 2 Dec 2026; user request: a picture of how many patents each field has). |
| `115_explore_sanctioner_coverage.py` | Coverage by sanctioner (US, EU, UK, Other = Japan/Korea/Taiwan, Total) and direction (export bans, import bans, both): national series over time and agreement of the 12 field measures (descriptive; no estimation). |
| `145_analyze_main_total_supplier.R` | the main field design with the new main dose (14 Dec 2026, user): Total supplier export-ban coverage in force in 2023Q1, on the three maps; with the EU list including Annex VII Part B and Annex II (rules B6, B7). |
| `146_explore_main_total_supplier_figure.R` | event studies of the main field design with the new main dose (Total supplier export-ban coverage, 2023Q1), EU and US supplier coverage separately, and Total at end-2023, from the tables of 145_analyze_main_total_supplier.R. |
| `147_analyze_export_import_bans.R` | export bans and import bans in the main field design, for Total, EU and US (user, 14 Dec 2026: "now do for export and imports"; groups "us, eu, total"), 2023Q1, three maps. |
| `148_explore_export_import_bans_figure.R` | event studies of export and import bans estimated jointly, for Total, EU and US (2023Q1 doses, HS 28-97), from the tables of 147_analyze_export_import_bans.R. |
| `154_explore_west_trade_base_figure.py` | Fields ordered by their pre-war trade with the West: the denominator of the main ban coverage (14 Dec 2026; user request). |
| `155_explore_west_trade_latest_figure.py` | Pre-war vs latest trade with the West by field: the denominator of ban coverage (fig165) next to the same basket in the last year of trade data (14 Dec 2026; user request). |
| `16_analyze_import_exposure_first_stage.R` | first stage of the import-substitution design (notes/09_import_exposure.md). |
| `17_analyze_ban_first_stage.R` | first stage with EU ban coverage as exposure (notes/10_ban_coverage.md). |
| `18_analyze_patents_ban_test.R` | main test, pre-registered in notes/11_patents_ban_test.md (do not change the main spec). |
| `25_analyze_patents_official.R` | main tests re-estimated with OFFICIAL IPC codes (Rospatent API for all years since session 5; script 23) instead of title-predicted fields/subclasses (session 5; note 14). |
| `26_explore_official_raw_series.R` | descriptive companion to 18 (session 5). Domestic invention patents with official IPC (fractional field counts), summed over fields in terciles of EU ban coverage (end-2023, industry map), indexed 2021 = 100, by holder type. |
| `28_explore_pitch_figures.R` | two figures that explain the continuous-treatment event study (fig38, left) (session 5). |
| `30_explore_raw_lines.R` | raw time series behind the continuous-treatment design, no regression (session 5). |
| `32_explore_summary_figure.R` | one-page summary of the main result for the advisor meeting (session 5). |
| `51_explore_field_ban_measures.R` | the 35 WIPO technology fields and their EU ban-coverage measures. |
| `52_check_final_panels.R` | do the final panel datasets (data/processed/final_panels/, process_final_panels.py) reproduce the stored main results? |

## Figures

| Figure | Made by |
|---|---|
| [`fig26_import_first_stage`](figures/fig26_import_first_stage.png) | `16_analyze_import_exposure_first_stage.R` |
| [`fig27_exposure_maps_agree`](figures/fig27_exposure_maps_agree.png) | `16_analyze_import_exposure_first_stage.R` |
| [`fig28_ban_first_stage`](figures/fig28_ban_first_stage.png) | `17_analyze_ban_first_stage.R` |
| [`fig29_ban_coverage_vs_drop`](figures/fig29_ban_coverage_vs_drop.png) | `17_analyze_ban_first_stage.R` |
| [`fig30_patents_ban_eventstudy`](figures/fig30_patents_ban_eventstudy.png) | `18_analyze_patents_ban_test.R` |
| [`fig31_patents_ban_ri`](figures/fig31_patents_ban_ri.png) | `18_analyze_patents_ban_test.R` |
| [`fig38_patents_official_es`](figures/fig38_patents_official_es.png) | `25_analyze_patents_official.R` |
| [`fig38a_fields_official_es`](figures/fig38a_fields_official_es.png) | `25_analyze_patents_official.R` |
| [`fig39_official_raw_series`](figures/fig39_official_raw_series.png) | `26_explore_official_raw_series.R` |
| [`fig41_change_vs_coverage`](figures/fig41_change_vs_coverage.png) | `28_explore_pitch_figures.R` |
| [`fig42_top_vs_bottom_third_es`](figures/fig42_top_vs_bottom_third_es.png) | `28_explore_pitch_figures.R` |
| [`fig45_raw_lines_quarters`](figures/fig45_raw_lines_quarters.png) | `30_explore_raw_lines.R` |
| [`fig46_raw_lines_fields`](figures/fig46_raw_lines_fields.png) | `30_explore_raw_lines.R` |
| [`fig48_summary`](figures/fig48_summary.png) | `32_explore_summary_figure.R` |
| [`fig66_final_panels_es`](figures/fig66_final_panels_es.png) | `52_check_final_panels.R` |
| [`fig73_field_ban_measures`](figures/fig73_field_ban_measures.png) | `51_explore_field_ban_measures.R` |
| [`fig122_patents_by_field`](figures/fig122_patents_by_field.png) | `111_explore_patents_by_field_figure.py` |
| [`fig127_sanctioner_coverage_national`](figures/fig127_sanctioner_coverage_national.png) | `` |
| [`fig128_sanctioner_coverage_field_corr`](figures/fig128_sanctioner_coverage_field_corr.png) | `` |
| [`fig129_sanctioned_product_counts`](figures/fig129_sanctioned_product_counts.png) | `` |
| [`fig160_main_total_supplier_es`](figures/fig160_main_total_supplier_es.png) | `` |
| [`fig161_export_import_bans_es`](figures/fig161_export_import_bans_es.png) | `` |
| [`fig165_west_trade_base`](figures/fig165_west_trade_base.png) | `` |
| [`fig166_west_trade_latest`](figures/fig166_west_trade_latest.png) | `` |

## Reads from other topics

- `industry_design.csv` from `04_industry_inputs/tables/`
