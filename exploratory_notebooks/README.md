# Exploratory notebooks

Self-contained R Markdown notebooks that walk through parts of the analysis step by step, with the code, the
equations and the results in one document. They are for understanding and checking the pipeline, not part of it:
`run_all.py` does not run them, and where a notebook's analysis is also needed for the paper, the pipeline has its own
script (named in the notebook). Each notebook renders to HTML (git-ignored, large) and PDF (kept).

| Notebook | What it does |
|---|---|
| [`base_panel/base_panel_walkthrough.Rmd`](base_panel/base_panel_walkthrough.Rmd) ([PDF](base_panel/base_panel_walkthrough.pdf)) | Builds the IPC subclass x WIPO field x month base panel (patents by holder type; Western imports and banned imports for the industry, product-name and ALP maps) from the raw inputs, checks it against the main panels, and runs the main tables (with equations), field-specific trends, Russia vs Ukraine, DIDHAD, continuous-treatment DiD (contdid) and spec D with composition placebos. Writes `data/processed/base_panel/ru_base_cell_month.parquet`. Pipeline counterparts: `empirics/03_main_robustness/scripts/109_*`, `113_*`, `114_*`. |
| [`ban_coverage/ban_coverage_walkthrough.Rmd`](ban_coverage/ban_coverage_walkthrough.Rmd) ([PDF](ban_coverage/ban_coverage_walkthrough.pdf)) | From sanctions texts to field ban coverage: parses the EU Regulation 833/2014 annexes (all consolidated versions), converts CN codes to HS 2007 shares, explains and shows the three product-to-field maps (industry chain, product names, ALP) with examples and field baskets, and rebuilds the 2023Q1 dose and end-2023 coverage exactly. Independently parses the alta.ru list (the site Egorov et al. used; complete Wayback snapshot of 15 Mar 2023 and the current page) block by block and compares it, and Egorov et al.'s EU codes, with the official parse. Python chunks (reticulate, project .venv). Pipeline counterparts: `clean_eu_sanctions.py`, `process_hs_field_maps.py`, `process_alp_map.py`, `process_ban_coverage.py`, `process_ban_timing_panels.py`. |

Render from the project root (replace the path for the other notebook):

```bash
Rscript -e 'Sys.setenv(RSTUDIO_PANDOC="/Applications/RStudio.app/Contents/Resources/app/quarto/bin/tools/aarch64"); rmarkdown::render("exploratory_notebooks/base_panel/base_panel_walkthrough.Rmd", output_format = "all")'
```
