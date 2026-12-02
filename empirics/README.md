# Empirics: topic folders

Each folder answers one question and holds its own `scripts/`, `figures/`, `tables/`, a `README.md` and a `run.py`
(`uv run python empirics/<topic>/run.py` runs the topic; `uv run python run_all.py` runs everything). Script and figure
numbers are global and unchanged. `common/` has `00_setup.R` (sets each script's figure and table folders from its topic)
and the shared helpers; `figure_map.csv` maps the paths before the reorganisation (28 Nov 2026) to the current ones.
`all_figures/` (git-ignored) holds a copy of every figure (PNG) in one folder, sorted by number, for browsing; it is rebuilt at
the end of each `run_all.py` run or by `uv run python empirics/common/collect_all_figures.py`.

| Topic | Question | Scripts | Figures |
|---|---|---|---|
| [`01_cross_country`](01_cross_country/README.md) | Do sanctions change innovation at the country level? (first design) | 10 | 16 |
| [`02_main_design`](02_main_design/README.md) | Did the EU bans reduce patenting in the fields they covered? (main result) | 10 | 16 |
| [`03_main_robustness`](03_main_robustness/README.md) | How robust is the main result? | 28 | 26 |
| [`04_industry_inputs`](04_industry_inputs/README.md) | Industry-level test; do input bans matter? | 8 | 8 |
| [`05_episode_2014`](05_episode_2014/README.md) | What happened after the 2014 sanctions? | 6 | 10 |
| [`06_filings_and_types`](06_filings_and_types/README.md) | Filings, foreign filers, utility models | 3 | 2 |
| [`07_spillovers`](07_spillovers/README.md) | Do bans spill over to related fields? | 2 | 3 |
| [`08_what_grew_and_why`](08_what_grew_and_why/README.md) | Which fields grew after 2022, and why? | 14 | 12 |
| [`09_inventors_mobility`](09_inventors_mobility/README.md) | Do inventors stop or leave Russia? | 3 | 3 |
| [`10_patent_quality`](10_patent_quality/README.md) | Patent quality, citations, claims and text | 5 | 4 |
| [`11_ukraine`](11_ukraine/README.md) | Ukraine as placebo and comparison | 16 | 16 |
| [`12_regions`](12_regions/README.md) | Russian regions and maps | 2 | 12 |
