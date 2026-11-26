---
dataset: concordances
collection_type: provided
provider: IAB (Dorner & Harhoff 2018, FDZ Methodenreport 07/2017)
url: TODO
date_retrieved: TODO
license: TODO
format: 7z, csv
years: n/a
geography: n/a
unit: IPC/NACE correspondence
codebook: IAB FDZ Methodenreport 07/2017
script: none (manual download)
---

# concordances

## Description

Dorner-Harhoff IPC-NACE concordance tables (vertical and horizontal). HS/ISIC/HS-vintage concordances come from the R package `concordance` (clean_concordances.R).

`unsd_isic4_nace2/ISIC4_NACE2.txt`: official ISIC Rev. 4 -> NACE Rev. 2 correspondence at class level, UN Statistics
Division, https://unstats.un.org/unsd/classifications/Econ/tables/ISIC/ISIC4_NACE2/ISIC4_NACE2.txt (retrieved
26 Nov 2026, 18,838 bytes, server date 10 Dec 2011; Eurostat's correspondence page lists only NACE 2 <-> 2.1). Columns
ISIC4code, ISIC4part, NACE2code, NACE2part; each NACE class belongs to one ISIC class. Cleaned by
`data/scripts/cleaning/clean_isic4_nace2.py` (rule M4).

Checksums: `data/raw/MANIFEST.sha256`.

## Access quirks

None known.
