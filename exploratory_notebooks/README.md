# Exploratory notebooks

Self-contained R Markdown notebooks that walk through parts of the analysis step by step, with the code, the
equations and the results in one document. They are for understanding and checking the pipeline, not part of it:
`run_all.py` does not run them, and where a notebook's analysis is also needed for the paper, the pipeline has its own
script (named in the notebook). Each notebook renders to HTML (git-ignored, large) and PDF (kept).

| Notebook | What it does |
|---|---|
| [`base_panel/base_panel_walkthrough.Rmd`](base_panel/base_panel_walkthrough.Rmd) ([PDF](base_panel/base_panel_walkthrough.pdf)) | Builds the IPC subclass x WIPO field x month base panel (patents by holder type; Western imports and banned imports for the industry, product-name and ALP maps) from the raw inputs, checks it against the main panels, and runs the main tables (with equations), field-specific trends, Russia vs Ukraine, DIDHAD, continuous-treatment DiD (contdid) and spec D with composition placebos. Writes `data/processed/base_panel/ru_base_cell_month.parquet`. Pipeline counterparts: `empirics/03_main_robustness/scripts/109_*`, `113_*`, `114_*`. |

Render from the project root:

```bash
Rscript -e 'Sys.setenv(RSTUDIO_PANDOC="/Applications/RStudio.app/Contents/Resources/app/quarto/bin/tools/aarch64"); rmarkdown::render("exploratory_notebooks/base_panel/base_panel_walkthrough.Rmd", output_format = "all")'
```
