# 10_patent_quality

Patent quality beyond counts: citation-based and other measures from the literature, their artefacts after 2022, concentration of citations across holders, and claims and text from the full texts.

Run: `uv run python empirics/10_patent_quality/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `164_analyze_quality_outcomes.R` | the main field design (Total supplier export-ban coverage in 2023Q1, three maps) with quality-weighted patent counts as outcomes (18 Dec 2026; user request: run the "next step" of the 28 Nov quality note, i.e. |
| `165_explore_quality_outcomes_figure.R` | event studies of the main design (Total supplier ban coverage, 2023Q1) with quality-weighted patent counts, from the tables of 164_analyze_quality_outcomes.R. |
| `73_explore_patent_quality.R` | fig88, yearly means of the patent-level quality measures (Q1) for Russian domestic invention patents by filing year, 2005-2025. |
| `74_explore_quality_artefacts.R` | fig89, are the post-2022 rises in the quality measures real? |
| `77_explore_citation_concentration.py` | Which holders receive and make the forward citations, and does leaving one out change the citation measures? |
| `86_explore_claims_text.R` | preliminary check of claims and text measures of Russian domestic invention patents (FT2, 28 Nov 2026; user request: preliminary check with the full texts downloaded so far, all 35 WIPO fields and Russia's ban coverage as in the main design; no health split). |
| `87_explore_claims_text_figure.R` | fig101, event studies of claims and text measures on Russia's ban coverage (FT2, preliminary), from the tables of 86_explore_claims_text.R. |

## Figures

| Figure | Made by |
|---|---|
| [`fig88_patent_quality_trends`](figures/fig88_patent_quality_trends.png) | `73_explore_patent_quality.R` |
| [`fig89_quality_artefacts`](figures/fig89_quality_artefacts.png) | `74_explore_quality_artefacts.R` |
| [`fig90_quality_health_split`](figures/fig90_quality_health_split.png) | `74_explore_quality_artefacts.R` |
| [`fig101_claims_text_es`](figures/fig101_claims_text_es.png) | `87_explore_claims_text_figure.R` |
| [`fig174_quality_outcomes_es_all`](figures/fig174_quality_outcomes_es_all.png) | `` |
| [`fig175_quality_outcomes_es_nohealth`](figures/fig175_quality_outcomes_es_nohealth.png) | `` |
