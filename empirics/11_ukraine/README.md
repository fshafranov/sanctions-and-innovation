# 11_ukraine

Ukraine as a placebo and comparison country: Russia's ban coverage in Ukrainian data, the Russia-minus-Ukraine triple difference (yearly and quarterly), the 2019 Ukrainian fee break, changes associated with the war alone, and total patents in both countries.

Run: `uv run python empirics/11_ukraine/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `65_robust_ukraine_placebo.R` | Ukraine as a placebo and comparison country for the Russian ban design (rule UA1). |
| `66_explore_ukraine_placebo_figure.R` | fig81 from the tables of 65_robust_ukraine_placebo.R (kept separate so that figure edits do not re-run the bootstrap). |
| `67_explore_ua_growth.R` | which fields, industries and IPC subclasses gained in Ukraine after 2022 (Ukraine counterpart of scripts 62 and 64). |
| `68_explore_ua_totals.R` | Ukrainian domestic patents per filing year, 2012-2024, in total and split by Russia's EU ban coverage (35 WIPO fields at the median, industry map; same split as fig78 and fig82). |
| `78_explore_ua_fee_break.py` | Why do Ukrainian domestic filings break before the war? |
| `79_explore_ua_fee_break_figure.R` | fig93, monthly Ukrainian filings 2015-2025 by type and origin, with the official fee increase of 19 July 2019, the full-scale invasion (24 Feb 2022) and the fee discounts for individual inventors and non-profit applicants (Cabinet resolution 859 of 15 Aug 2023 |
| `80_explore_ua_war_changes.py` | Ukrainian domestic patenting before and after the full-scale invasion: the Russian analyses replicated for Ukraine (UA4, 28 Nov 2026; user request: changes in patents associated with the war alone, Ukraine having no sanctions). |
| `81_explore_ua_war_figures.R` | figures for the Ukrainian war changes (UA4) from the tables of 80_explore_ua_war_changes.py and the quarterly panels (process_ua_panels.py, UA3) and half-year quality means (process_ua_patent_quality.py, UQ1). |
| `82_robust_ukraine_placebo_quarterly.R` | the Ukraine placebo and the Russia-minus-Ukraine triple difference of script 65, re-estimated on the clean Ukrainian window with quarterly panels (UA5, 28 Nov 2026; user request). |
| `83_explore_ukraine_placebo_q_figure.R` | fig98 from the tables of 82_robust_ukraine_placebo_quarterly.R (kept separate so that figure edits do not re-run the bootstrap). |
| `84_robust_ru_ua_total_patents.R` | Russia and Ukraine compared on TOTAL domestic patents (inventions + utility models together), quarterly (UA6, 28 Nov 2026; user request: total patents, not inventions and utility models separately; no computationally intensive bootstrap or permutation inferenc |
| `85_explore_ru_ua_total_figure.R` | figures for the Russia-Ukraine comparison on total domestic patents (inventions + utility models), from the tables of 84_robust_ru_ua_total_patents.R (UA6). |
| `95_explore_ip_type_composition.py` | how much each type of protection takes from the total, Russia and Ukraine (IP1, 30 Nov 2026; user request, before deciding which types to compare beyond inventions and utility models). |
| `96_explore_ukraine_figures_mpl.py` | Russia-Ukraine total domestic patents by filing month, in the shared matplotlib style (UA7, 30 Nov 2026; user request: a nicer, monthly version of fig99, which is kept). |
| `97_robust_ru_ua_comparable.R` | Russia and Ukraine compared in ways that allow for a different war shock and for structurally different patents (UA8, 30 Nov 2026; user request: approaches A-D; no bootstrap or permutation inference for now). |
| `98_explore_ru_ua_comparable_figure.R` | fig110, the Russia-Ukraine comparison by approach (UA8, 30 Nov 2026), from the tables of 97_robust_ru_ua_comparable.R. |

## Figures

| Figure | Made by |
|---|---|
| [`fig81_ukraine_placebo`](figures/fig81_ukraine_placebo.png) | `66_explore_ukraine_placebo_figure.R` |
| [`fig82_ua_growth_field`](figures/fig82_ua_growth_field.png) | `67_explore_ua_growth.R` |
| [`fig83_ua_growth_industry`](figures/fig83_ua_growth_industry.png) | `67_explore_ua_growth.R` |
| [`fig84_ua_growth_subclass`](figures/fig84_ua_growth_subclass.png) | `67_explore_ua_growth.R` |
| [`fig85_ua_totals`](figures/fig85_ua_totals.png) | `68_explore_ua_totals.R` |
| [`fig93_ua_fee_break`](figures/fig93_ua_fee_break.png) | `79_explore_ua_fee_break_figure.R` |
| [`fig94_ua_war_totals`](figures/fig94_ua_war_totals.png) | `81_explore_ua_war_figures.R` |
| [`fig95_ua_ru_fields`](figures/fig95_ua_ru_fields.png) | `81_explore_ua_war_figures.R` |
| [`fig96_ua_war_oblasts`](figures/fig96_ua_war_oblasts.png) | `81_explore_ua_war_figures.R` |
| [`fig97_ua_quality`](figures/fig97_ua_quality.png) | `81_explore_ua_war_figures.R` |
| [`fig98_ukraine_placebo_quarterly`](figures/fig98_ukraine_placebo_quarterly.png) | `83_explore_ukraine_placebo_q_figure.R` |
| [`fig99_ru_ua_total_quarterly`](figures/fig99_ru_ua_total_quarterly.png) | `85_explore_ru_ua_total_figure.R` |
| [`fig100_ru_ua_total_es`](figures/fig100_ru_ua_total_es.png) | `85_explore_ru_ua_total_figure.R` |
| [`fig106_ip_type_composition`](figures/fig106_ip_type_composition.png) | `95_explore_ip_type_composition.py` |
| [`fig107_ru_ua_total_monthly`](figures/fig107_ru_ua_total_monthly.png) | `96_explore_ukraine_figures_mpl.py` |
| [`fig110_ru_ua_comparable`](figures/fig110_ru_ua_comparable.png) | `98_explore_ru_ua_comparable_figure.R` |

## Reads from other topics

- `growth_subclasses.csv` from `08_what_grew_and_why/tables/`
