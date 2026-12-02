---
dataset: cn_correspondence
collection_type: acquisition
provider: Eurostat (Comext bulk download, COMEXT_METADATA/CLASSIFICATIONS_AND_RELATIONS/RELATIONS)
url: https://ec.europa.eu/eurostat/databrowser/bulk?lang=en&selectedTab=fileComext&breadcrumbFilter=COMEXT_METADATA%2FCLASSIFICATIONS_AND_RELATIONS%2FRELATIONS (linked from https://ec.europa.eu/eurostat/web/international-trade-in-goods/methodology)
date_retrieved: 2026-12-02
license: Eurostat copyright and reuse policy (reuse authorised with acknowledgement of the source)
format: tab-separated text, no header, 7 columns
years: CN 1988 through CN 2027 (successor validity start years 1989-2027; includes CN 2014-2026 transitions)
geography: EU (Combined Nomenclature)
unit: link between a CN 8-digit code with its validity period (predecessor) and a CN 8-digit code with its validity period (successor)
codebook: columns (inferred, no header in file) = predecessor CN8, predecessor valid from (dd/mm/yyyy), predecessor valid to, relation flag ("P" in every row), successor CN8, successor valid from, successor valid to (31/12/2500 = still valid)
script: none (manual download by Claude, 2 Dec 2026)
---

# cn_correspondence

## Description

`eurostat_comext/CN8-PRED-SUCC.txt`: Eurostat's predecessor/successor table for all CN 8-digit codes ever used in Comext,
unmodified. One row per (old code, new code) link at each CN change, so it is **many-to-many**: 3,625 predecessor codes
appear in more than one row (splits) and 3,759 successor codes appear in more than one row (merges). A code that
continues with the same number but a changed scope is listed as linking to itself (1,291 rows) alongside its other
successors. Codes whose number and scope did not change are **not** listed (identity is implied).
Rows by successor start year: 2014: 61, 2015: 33, 2016: 64, 2017: 1,787, 2018: 23, 2019: 14, 2020: 124, 2021: 20,
2022: 1,144, 2023: 42, 2024: 31, 2025: 66, 2026: 29, 2027: 43. 17,516 rows in total.

| file | URL | bytes | sha256 |
|---|---|---|---|
| `eurostat_comext/CN8-PRED-SUCC.txt` | https://ec.europa.eu/eurostat/api/dissemination/files?file=comext%2FCOMEXT_METADATA%2FCLASSIFICATIONS_AND_RELATIONS%2FRELATIONS%2FCN8-PRED-SUCC.txt | 1121023 | 8d6e0f967dd2224e0bbaa331ee221d2168475543592a76125af26721af34fcf1 |

Server file date 01/12/2026 11:48:47. Checksums are listed here only (not added to `data/raw/MANIFEST.sha256`).

## Access quirks

- Plain curl, no login. The listing at https://ec.europa.eu/eurostat/api/dissemination/files?dir=comext%2FCOMEXT_METADATA%2FCLASSIFICATIONS_AND_RELATIONS%2FRELATIONS
  also holds CN8-to-CPA/SITC/BEC/NST tables (not downloaded).
- Eurostat publishes no codebook for this file; column meanings are inferred from the content (see codebook above).
- The separate per-year CN correspondence spreadsheets in the Eurostat classifications library on CIRCABC
  (https://circabc.europa.eu/ui/group/c1b49c83-24a7-4ff2-951c-621ac0a89fd8/library/579984e5-610d-4adb-af35-a16e014a3cd9)
  were not downloaded: the page is a JavaScript app and its REST endpoint returns 401 (authentication) to curl.
  ShowVoc (showvoc.op.europa.eu) holds CN 2017-2027 as linked data and was not used.
