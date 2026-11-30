# 05_episode_2014

The 2014 sanctions episode: field triple difference against other countries, Rospatent document types, official-IPC event studies with a long pre-period, dual-use exposure, and filings by origin.

Run: `uv run python empirics/05_episode_2014/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `06_analyze_field_triple_diff_2014.R` | Design A. Russia 2014, country x technology field x year (notes/02_theory_and_design.md). |
| `13_explore_ru_patents_types.R` | Russia 2014 within Rospatent, by field and document type (Design D, patents part). |
| `20_analyze_patents_2014.R` | EXPLORATORY. The field design of notes/11 applied to 2014 (notes/11 §2014). |
| `39_analyze_2014_official.R` | the 2014 episode with official IPC codes and a long pre-period (session 5; supersedes 16c, which used title-predicted fields). |
| `40_analyze_dualuse_2014.R` | the 2014 sanctions as treatment, with dual-use exposure (rule DU1; session 5; note 11 end). |
| `46_analyze_filings_2014.R` | the 2014 episode on FILINGS by origin (20 Nov 2026). |

## Figures

| Figure | Made by |
|---|---|
| [`fig6_field_eventstudy`](figures/fig6_field_eventstudy.png) | `06_analyze_field_triple_diff_2014.R` |
| [`fig7_field_permutation`](figures/fig7_field_permutation.png) | `06_analyze_field_triple_diff_2014.R` |
| [`fig8_field_raw_series`](figures/fig8_field_raw_series.png) | `06_analyze_field_triple_diff_2014.R` |
| [`fig9_ru_types_eventstudy`](figures/fig9_ru_types_eventstudy.png) | `13_explore_ru_patents_types.R` |
| [`fig10_ru_targeted_shares`](figures/fig10_ru_targeted_shares.png) | `13_explore_ru_patents_types.R` |
| [`fig32_patents_2014_eventstudy`](figures/fig32_patents_2014_eventstudy.png) | `20_analyze_patents_2014.R` |
| [`fig55_2014_official`](figures/fig55_2014_official.png) | `39_analyze_2014_official.R` |
| [`fig56_dualuse_2014`](figures/fig56_dualuse_2014.png) | `40_analyze_dualuse_2014.R` |
| [`fig61_filings_2014`](figures/fig61_filings_2014.png) | `46_analyze_filings_2014.R` |
| [`fig62_foreign_groups`](figures/fig62_foreign_groups.png) | `46_analyze_filings_2014.R` |
