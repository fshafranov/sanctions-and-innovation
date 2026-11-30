# 04_industry_inputs

The test at the level of NACE 3-digit industries, and whether bans on inputs matter as well as bans on outputs (EU and BEA input-output, Rosstat input-output, unbanned Western inputs); industry pre-trends and a binary high/low split.

Run: `uv run python empirics/04_industry_inputs/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `41_analyze_industry_design.R` | the main test at the industry level (rule IND1; session 5; note 15). |
| `42_analyze_input_exposure.R` | output vs input ban exposure at the industry level (rule IN1; session 5; note 15). |
| `43_analyze_rosstat_input_exposure.R` | Russia-specific input exposure (Rosstat 2021 input-output tables) at the industry level (rule RU1; session 5; note 15). |
| `44_robust_unbanned_western_inputs.R` | Check (20 Nov 2026, note 15): does UNbanned Western input access predict more patenting? |
| `50_robust_industry_pretrends.R` | sharper pre-trend checks for the industry design (script 41, fig57). |
| `57_explore_industry_ban_measures.R` | the NACE 3-digit manufacturing industries and their EU ban-coverage measures (industry counterpart of script 51 / fig73 for WIPO fields). |
| `58_robust_industry_high_low.R` | simple binary TWFE DiD for the industry design. |
| `59_explore_industry_high_low_figure.R` | fig76 from the tables of 58_robust_industry_high_low.R. |

## Figures

| Figure | Made by |
|---|---|
| [`fig57_industry_es`](figures/fig57_industry_es.png) | `41_analyze_industry_design.R` |
| [`fig58_input_exposure_es`](figures/fig58_input_exposure_es.png) | `42_analyze_input_exposure.R` |
| [`fig59_rosstat_input_es`](figures/fig59_rosstat_input_es.png) | `43_analyze_rosstat_input_exposure.R` |
| [`fig71_industry_pretrends`](figures/fig71_industry_pretrends.png) | `50_robust_industry_pretrends.R` |
| [`fig72_industry_tercile_totals`](figures/fig72_industry_tercile_totals.png) | `50_robust_industry_pretrends.R` |
| [`fig74_industry_ban_measures`](figures/fig74_industry_ban_measures.png) | `57_explore_industry_ban_measures.R` |
| [`fig75_industry_half_totals`](figures/fig75_industry_half_totals.png) | `50_robust_industry_pretrends.R` |
| [`fig76_industry_high_low_es`](figures/fig76_industry_high_low_es.png) | `59_explore_industry_high_low_figure.R` |
