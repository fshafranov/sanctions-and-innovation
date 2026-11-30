"""Final panel datasets (26 Nov 2026, user request): the two estimation panels, final versions, as single, self-contained CSVs with a codebook,
so the main results can be re-estimated without the pipeline.

  wipo_field_panel.csv   WIPO technology field (35) x filing year 2000-2025: domestic invention patents (official IPC)
                         merged with EU ban coverage (main test, script 25_analyze_patents_official.R)
  industry_panel.csv     NACE Rev. 2 3-digit manufacturing industry x filing year 2005-2025: patents via the
                         Dorner-Harhoff table merged with ban coverage (rule IND1, script 41_analyze_industry_design.R)
  CODEBOOK.md            variables, sample flags, and the one-line estimating equations

Nothing is re-coded here: values are copied from the processed workfiles; the only additions are zero-filled missing
cells (as the R scripts do with complete()), z-scores on the estimation sample and sample flags.
Checked by empirics/02_main_design/scripts/52_check_final_panels.R (re-estimates the stored main results from these files only).

Input : data/processed/official_ipc_panels/ru_domestic_field_year_official.csv
        data/processed/ban_coverage/field_ban_coverage.csv
        data/processed/industry_panel/industry_year_patents.csv, industry_ban_coverage.csv
Output: data/processed/final_panels/{wipo_field_panel.csv, industry_panel.csv, CODEBOOK.md}
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
OUT = PROC / "final_panels"
MAIN_YEARS = (2015, 2025)


def zscore(s):
    return (s - s.mean()) / s.std()   # sample SD, as R's scale()


def wipo_panel():
    pat = pd.read_csv(PROC / "official_ipc_panels" / "ru_domestic_field_year_official.csv")
    pat = pat[pat.year.between(2000, 2025)]
    grid = pd.MultiIndex.from_product([range(1, 36), range(2000, 2026)], names=["field", "year"]).to_frame(index=False)
    d = grid.merge(pat, on=["field", "year"], how="left").fillna({"n_frac": 0.0, "n_first": 0.0})

    cov = pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage.csv")
    cov = cov[(cov["sample"] == "manuf") & (cov.event == "eu2022") & (cov.year == 2023)]
    names = cov[cov["map"] == "industry"][["field", "field_en"]].rename(columns={"field_en": "field_name"})
    wide = cov.pivot(index="field", columns="map", values="coverage").rename(
        columns={"industry": "coverage", "text": "coverage_text"}).reset_index()
    assert len(wide) == 35 and wide.notna().all().all()
    wide["ban_z"] = zscore(wide.coverage)
    wide["ban_text_z"] = zscore(wide.coverage_text)

    d = d.merge(names, on="field").merge(wide, on="field")
    d["sector"] = pd.cut(d.field, [0, 8, 13, 24, 32, 35], labels=["El", "In", "Ch", "Me", "Ot"]).astype(str)
    d["post"] = (d.year >= 2022).astype(int)
    d["main_sample"] = d.year.between(*MAIN_YEARS).astype(int)
    cols = ["field", "field_name", "sector", "year", "n_frac", "n_first", "coverage", "coverage_text", "ban_z",
            "ban_text_z", "post", "main_sample"]
    d = d[cols].sort_values(["field", "year"])
    assert len(d) == 35 * 26 and d.main_sample.sum() == 385
    return d


def industry_panel():
    pat = pd.read_csv(PROC / "industry_panel" / "industry_year_patents.csv")
    cov = pd.read_csv(PROC / "industry_panel" / "industry_ban_coverage.csv")
    inds = sorted(cov.nace3.unique())
    grid = pd.MultiIndex.from_product([inds, range(2005, 2026)], names=["nace3", "year"]).to_frame(index=False)
    d = grid.merge(pat, on=["nace3", "year"], how="left").fillna({"n": 0.0}).merge(cov, on="nace3")

    pre = d[d.year.between(2015, 2019)].groupby("nace3").n.mean().rename("n_mean_2015_19")
    d = d.merge(pre, on="nace3")
    d["in_sample"] = ((d.n_mean_2015_19 >= 10) & (d.west_imports > 0)).astype(int)
    # z-score as in script 41: R's scale() over the main-sample industry-years (SD with n - 1 over rows,
    # not 54 industries; 0.8 % larger z than an industry-level SD). NaN for industries outside the sample.
    rows = d[(d.in_sample == 1) & d.year.between(*MAIN_YEARS)].coverage
    d["ban_z"] = ((d.coverage - rows.mean()) / rows.std()).where(d.in_sample == 1)
    d["post"] = (d.year >= 2022).astype(int)
    d["main_sample"] = ((d.in_sample == 1) & d.year.between(*MAIN_YEARS)).astype(int)
    cols = ["nace3", "division", "year", "n", "coverage", "west_imports", "n_hs", "n_mean_2015_19", "in_sample",
            "ban_z", "post", "main_sample"]
    d = d[cols].sort_values(["nace3", "year"])
    k = d[d.in_sample == 1].nace3.nunique()
    assert k > 0 and d.main_sample.sum() == k * 11
    return d


CODEBOOK = """# Final panel datasets: codebook

Built by `data/scripts/processing/process_final_panels.py` ({date}); checked by
`empirics/02_main_design/scripts/52_check_final_panels.R`, which re-estimates the stored main results from these two files only.
Patents are Russian **domestic invention patents** (Rospatent, official IPC codes from the Rospatent API, mass filers
dropped), counted by **filing year**. Ban coverage is the share of Russia's 2019-21 Western imports of manufactured
goods (HS 28-97) that were on the EU export-ban lists by end-2023.

## 1. `wipo_field_panel.csv` - WIPO technology field x year (main test)

{n_wipo} rows = 35 fields x 2000-2025. Main sample (`main_sample == 1`): 2015-2025, 385 rows.

| Variable | Description |
|---|---|
| `field` | WIPO technology field, 1-35 (WIPO 2008 IPC-technology concordance) |
| `field_name` | field name (English) |
| `sector` | WIPO sector of the field: El electrical engineering (1-8), In instruments (9-13), Ch chemistry (14-24), Me mechanical engineering (25-32), Ot other (33-35) |
| `year` | filing year |
| `n_frac` | **main outcome.** Patents, fractional: a patent with k distinct fields adds 1/k to each. 0 where no patent |
| `n_first` | patents by the first-listed IPC code only (integer counts) |
| `coverage` | **treatment, main map.** Ban coverage of the field's Western imports, HS -> field through the Dorner-Harhoff industry map; 0-1, time-invariant |
| `coverage_text` | same, HS -> field through the product-name (text) map; robustness |
| `ban_z` | `coverage` standardised across the 35 fields (mean 0, SD 1) - the regressor in the main test |
| `ban_text_z` | `coverage_text` standardised |
| `post` | 1 from 2022 |
| `main_sample` | 1 for 2015-2025 |

Main test (pre-registered): PPML, `n_frac ~ ban_z:post | field + year`, 2015-2025, SE clustered by field; event study
with base year 2021; randomization inference permuting `ban_z` across fields.

## 2. `industry_panel.csv` - NACE 3-digit manufacturing industry x year (rule IND1)

{n_ind} rows = {k_ind} industries with mapped imports x 2005-2025. Main sample: the {k_sample} industries with `in_sample == 1`,
2015-2025, {n_main} rows.

| Variable | Description |
|---|---|
| `nace3` | NACE Rev. 2 group (3-digit, e.g. 261 = electronic components), manufacturing divisions 10-32, repair (33) excluded |
| `division` | NACE 2-digit division |
| `year` | filing year |
| `n` | **outcome.** Patents assigned to the industry: each IPC subclass's (fractional) count is split over industries with the Dorner-Harhoff horizontal table (share of the subclass's German patents made in each industry), restricted to manufacturing and renormalised. 0 where none |
| `coverage` | **treatment.** Ban coverage of the industry's Western imports: HS07 -> ISIC4 (repair 33xx dropped, equal split) -> NACE 3-digit; 0-1, time-invariant |
| `west_imports` | Russia's 2019-21 Western imports mapped to the industry (thousand current USD, annual mean 2019-21, BACI) |
| `n_hs` | number of HS products mapped to the industry |
| `n_mean_2015_19` | mean `n` in 2015-2019 (sample rule) |
| `in_sample` | 1 if `n_mean_2015_19 >= 10` and `west_imports > 0` ({k_sample} industries) |
| `ban_z` | `coverage` standardised over the {n_main} main-sample industry-years (as in script 41; equals the industry-level z-score times {zfac:.3f}); missing outside the sample |
| `post` | 1 from 2022 |
| `main_sample` | 1 if `in_sample == 1` and 2015-2025 |

Main specification: PPML, `n ~ ban_z:post | nace3 + year`, 2015-2025, SE clustered by industry; variant with
`nace3 + division^year` (industries alone in their division are absorbed by division x year and drop out); event study base 2021.

## 3. Re-estimating (R, fixest)

```r
library(fixest)
w <- subset(read.csv("wipo_field_panel.csv"), main_sample == 1)
fepois(n_frac ~ ban_z:post | field + year, data = w, cluster = ~field)          # main test
fepois(n_frac ~ i(year, ban_z, ref = 2021) | field + year, data = w, cluster = ~field)   # event study
i <- subset(read.csv("industry_panel.csv"), main_sample == 1)
fepois(n ~ ban_z:post | nace3 + year, data = i, cluster = ~nace3)              # industry design
fepois(n ~ ban_z:post | nace3 + division^year, data = i, cluster = ~nace3)
```

Stata: `ppmlhdfe n_frac c.ban_z#c.post if main_sample, absorb(field year) vce(cluster field)`.
Coefficients are per SD of coverage (a coefficient of -0.1 means about 10 % fewer patents after 2022 per SD more
coverage). Current estimates: empirics/02_main_design/tables/patents_official.csv and industry_design.csv.
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    w, i = wipo_panel(), industry_panel()
    w.to_csv(OUT / "wipo_field_panel.csv", index=False)
    i.to_csv(OUT / "industry_panel.csv", index=False)
    (OUT / "CODEBOOK.md").write_text(CODEBOOK.format(date=pd.Timestamp.today().date(), n_wipo=len(w), n_ind=len(i),
                                                     k_ind=i.nace3.nunique(), k_sample=(ks := i[i.in_sample == 1].nace3.nunique()),
                                                     n_main=ks * 11, zfac=((11 * ks - 1) / (11 * (ks - 1))) ** 0.5))
    print(f"wipo_field_panel.csv: {len(w)} rows, main sample {w.main_sample.sum()}")
    print(f"industry_panel.csv: {len(i)} rows ({i.nace3.nunique()} industries), main sample {i.main_sample.sum()}")


if __name__ == "__main__":
    main()
