# 09_inventors_mobility

Do inventors and researchers stop patenting or leave Russia? Inventor exit by field, inventors reappearing abroad (Google Patents on BigQuery), and researcher moves (OpenAlex affiliations).

Run: `uv run python empirics/09_inventors_mobility/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `47_analyze_inventor_exit.R` | do inventors leave the banned fields? Extensive vs intensive margin of the ban result, and inventor continuation (20 Nov 2026; emigration/exit channel, note 17). |
| `48_explore_movers_bigquery.R` | Russian inventors who reappear abroad (BigQuery, script 32; note 17). |
| `49_explore_openalex_movers.py` | Researcher mover rates from OpenAlex author affiliations (20 Nov 2026; note 17). |

## Figures

| Figure | Made by |
|---|---|
| [`fig63_inventor_margins`](figures/fig63_inventor_margins.png) | `47_analyze_inventor_exit.R` |
| [`fig64_inventor_continuation`](figures/fig64_inventor_continuation.png) | `47_analyze_inventor_exit.R` |
| [`fig65_movers_bigquery`](figures/fig65_movers_bigquery.png) | `48_explore_movers_bigquery.R` |
