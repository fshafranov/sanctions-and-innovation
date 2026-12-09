# 07_spillovers

Do the bans spill over to technologically close fields (neighbour exposure from co-classification), with both exposures corrected for map noise (ORIV)?

Run: `uv run python empirics/07_spillovers/run.py` (add `--list` to see the steps and what they need).

## Scripts

| Script | What it does |
|---|---|
| `112_robust_isic4_spillovers.R` | industry counterpart of the subclass "own vs rest of field" check of script 34 (SP4, 2 Dec 2026; user request), on ISIC Rev. |
| `34_analyze_spillovers.R` | technology spillovers of the export bans (session 5; note 13). |
| `35_robust_oriv_spillovers.R` | own vs neighbour exposure with BOTH terms corrected for map noise by ORIV (session 5; note 13). |

## Figures

| Figure | Made by |
|---|---|
| [`fig50_spillovers`](figures/fig50_spillovers.png) | `34_analyze_spillovers.R` |
| [`fig51_spillovers_es`](figures/fig51_spillovers_es.png) | `34_analyze_spillovers.R` |
| [`fig52_oriv_spillovers_es`](figures/fig52_oriv_spillovers_es.png) | `35_robust_oriv_spillovers.R` |
