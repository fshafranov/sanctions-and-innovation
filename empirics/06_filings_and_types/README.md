# 06_filings_and_types

Does the result hold on filings (applications) instead of grants, for foreign filers, and for all technical patents (inventions plus utility models)?

Run: `uv run python empirics/06_filings_and_types/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `45_analyze_filings_by_origin.R` | does the ban-coverage result hold on FILINGS (published applications + fast grants, script 23b) instead of grants, and how do foreign filers respond? |
| `69_robust_inventions_plus_um.R` | the main field and industry tests on ALL Russian domestic technical patents, inventions + utility models (user request 26 Nov 2026), with heterogeneity by type. |
| `70_explore_inventions_plus_um_figure.R` | fig86 from the tables of 69_robust_inventions_plus_um.R (kept separate so that figure edits do not re-run the bootstrap). |

## Figures

| Figure | Made by |
|---|---|
| [`fig60_filings_origin`](figures/fig60_filings_origin.png) | `45_analyze_filings_by_origin.R` |
| [`fig86_inventions_plus_um`](figures/fig86_inventions_plus_um.png) | `70_explore_inventions_plus_um_figure.R` |
