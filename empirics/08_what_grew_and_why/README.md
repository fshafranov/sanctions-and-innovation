# 08_what_grew_and_why

Which fields grew after 2022, and why? Patent totals, growth by field, industry and IPC subclass, holder types and regions, who drove the growth in the health fields (incumbents, switchers, newcomers), method patents, the Priority 2030 university programme, and inventors moving between fields.

Run: `uv run python empirics/08_what_grew_and_why/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `120_explore_q1_drivers.py` | Who drives patenting in the least-covered fields (Q1), which carry most of the main coefficient? |
| `121_robust_q1_drivers.R` | how much of the main coefficient does each holder group's post-war patenting carry? |
| `122_explore_q1_drivers_figure.py` | Figures for the Q1 drivers (QD1, 9 Dec 2026), from the tables of 120_explore_q1_drivers.py and 121_robust_q1_drivers.R (no estimation here). |
| `123_analyze_q1_other_countries.R` | did the least-covered fields (Q1, mostly health) grow after 2022 in other countries too, or only in Russia? |
| `124_explore_q1_countries_figure.R` | figures for the cross-country Q1 test (QC1, 9 Dec 2026), from the tables of 123_analyze_q1_other_countries.R (no estimation here). |
| `125_robust_placebo_countries.R` | placebo - Russia's ban coverage applied to each other country (QC2, 9 Dec 2026; user request). |
| `126_explore_placebo_countries_figure.R` | figures for the country placebo (QC2, 9 Dec 2026), from the tables of 125_robust_placebo_countries.R (no estimation here). |
| `127_explore_country_field_growth.py` | Which technology fields grew in each country? |
| `23_analyze_patents_holder_region.R` | EXPLORATORY (session 5). Two extensions of the main test (note 11): (A) Holder-type heterogeneity: field x holder type x year panel (firm, university, research institute, individual). |
| `61_explore_patent_totals.R` | total domestic invention patents per filing year, 2005-2025 (the main outcome summed over the 35 WIPO fields). |
| `62_explore_growth_by_unit.R` | which WIPO fields and NACE industries increased domestic patenting after 2022? |
| `63_explore_growth_subclasses.py` | Which technologies inside the growing fields gained patents after 2022, and who filed them? |
| `64_explore_growth_subclasses_figure.R` | fig80, the 20 IPC subclasses with the largest increase and the 20 with the largest decrease in domestic patents per year (2023-24 vs 2019-21), from 63_explore_growth_subclasses.py. |
| `75_explore_health_growth_sources.py` | Who drove the post-2022 rise in health patents? |
| `76_explore_health_growth_figure.R` | fig91 and fig92 from the tables of 75_explore_health_growth_sources.py (kept separate so that figure edits do not re-run the decomposition). |
| `88_explore_method_patents.py` | method vs product patents among Russian domestic inventions (FT2, 28 Nov 2026; user question: was there a rise of method patents after 2022?). |
| `89_explore_method_patents_figure.R` | fig102, method patents among Russian domestic inventions (FT2, 28 Nov 2026; user question: was there a rise of method patents after 2022?), from the tables of 88_explore_method_patents.py. |
| `90_explore_method_health_figure.R` | fig103, method and other patents per year in the bio-pharma-health WIPO fields (28 Nov 2026; user request: line graph of method and other patents for bio, pharma and health across years). |
| `91_explore_priority2030.R` | did the "Priority 2030" university programme drive the post-2021 growth of university patents? |
| `92_explore_priority2030_figure.R` | fig104, Priority 2030 participants vs other universities (P1), from the tables of 91_explore_priority2030.R. |
| `93_explore_inventor_moves.py` | do inventors move from high- to low-ban-coverage fields after 2022? |
| `94_explore_inventor_moves_figure.R` | fig105, inventor-level moves between fields by year (IM1), from the yearly rolling tables of 93_explore_inventor_moves.py (redrawn 28 Nov 2026 as lines by year instead of before/after bars, user request). |

## Figures

| Figure | Made by |
|---|---|
| [`fig35_patents_holder_es`](figures/fig35_patents_holder_es.png) | `23_analyze_patents_holder_region.R` |
| [`fig36_patents_region_es`](figures/fig36_patents_region_es.png) | `23_analyze_patents_holder_region.R` |
| [`fig77_patent_totals`](figures/fig77_patent_totals.png) | `61_explore_patent_totals.R` |
| [`fig78_growth_by_field`](figures/fig78_growth_by_field.png) | `62_explore_growth_by_unit.R` |
| [`fig79_growth_by_industry`](figures/fig79_growth_by_industry.png) | `62_explore_growth_by_unit.R` |
| [`fig80_growth_subclasses`](figures/fig80_growth_subclasses.png) | `64_explore_growth_subclasses_figure.R` |
| [`fig91_health_growth_sources`](figures/fig91_health_growth_sources.png) | `76_explore_health_growth_figure.R` |
| [`fig92_health_growth_top_holders`](figures/fig92_health_growth_top_holders.png) | `76_explore_health_growth_figure.R` |
| [`fig102_method_patents`](figures/fig102_method_patents.png) | `89_explore_method_patents_figure.R` |
| [`fig103_method_health`](figures/fig103_method_health.png) | `90_explore_method_health_figure.R` |
| [`fig104_priority2030`](figures/fig104_priority2030.png) | `92_explore_priority2030_figure.R` |
| [`fig105_inventor_moves`](figures/fig105_inventor_moves.png) | `94_explore_inventor_moves_figure.R` |
| [`fig134_q1_groups`](figures/fig134_q1_groups.png) | `122_explore_q1_drivers_figure.py` |
| [`fig135_q1_decomposition`](figures/fig135_q1_decomposition.png) | `122_explore_q1_drivers_figure.py` |
| [`fig136_q1_top_holders`](figures/fig136_q1_top_holders.png) | `122_explore_q1_drivers_figure.py` |
| [`fig137_q1_share_countries`](figures/fig137_q1_share_countries.png) | `124_explore_q1_countries_figure.R` |
| [`fig138_q1_countries_es`](figures/fig138_q1_countries_es.png) | `124_explore_q1_countries_figure.R` |
| [`fig139_placebo_countries_es`](figures/fig139_placebo_countries_es.png) | `126_explore_placebo_countries_figure.R` |
| [`fig140_placebo_countries_dist`](figures/fig140_placebo_countries_dist.png) | `126_explore_placebo_countries_figure.R` |
| [`fig141_field_growth_national`](figures/fig141_field_growth_national.png) | `127_explore_country_field_growth.py` |
| [`fig142_field_growth_pct`](figures/fig142_field_growth_pct.png) | `127_explore_country_field_growth.py` |
