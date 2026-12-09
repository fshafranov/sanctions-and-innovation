# 13_entity_listings

Do Western entity listings (US Entity List and SDN, EU, UK) change the patenting of the listed Russian organisations? Listed organisations matched to Rospatent holders by name, staggered PPML event studies against never-listed and later-listed organisations, by ownership and holder type (after Zhang, Liu and Liu 2026 for China).

Run: `uv run python empirics/13_entity_listings/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `118_analyze_listing_event_study.R` | do Western entity listings change the patenting of the listed Russian organisations? |
| `119_explore_listing_figures.R` | figures for the entity-listing event studies (EL1, 9 Dec 2026), from the tables of 118_analyze_listing_event_study.R (no estimation here). |

## Figures

| Figure | Made by |
|---|---|
| [`fig132_listing_event_study`](figures/fig132_listing_event_study.png) | `119_explore_listing_figures.R` |
| [`fig133_listing_by_group`](figures/fig133_listing_by_group.png) | `119_explore_listing_figures.R` |
