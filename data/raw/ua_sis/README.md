---
dataset: ua_sis
collection_type: acquisition
provider: Ukrainian National Office for Intellectual Property and Innovations (UKRNOI), open-data API of the SIS
url: https://sis.nipo.gov.ua/api/v1/open-data/
date_retrieved: 2026-11-24 to 2026-11-25
license: TODO
format: jsonl.gz per object type and month of the API's application date
years: applications dated 2012-2025 (API app_date)
geography: Ukraine
unit: application (invention or utility model), full API record
codebook: API description at https://sis.nipo.gov.ua/uk/services/api-description/
script: data/scripts/collection/acquire_ua_patents.py
---

# ua_sis

## Description

Ukrainian inventions (obj1_*) and utility models (obj2_*), one full API record per line, unmodified; manifest.json
lists rows per file and download time. Used as a comparison and placebo country (rule UA1, clean_ua_sis.py,
process_ua_panels.py).

Checksums: `data/raw/MANIFEST.sha256`.

## Access quirks

Public, no login. Limit 1 request per second, 10 records per page. Monthly windows use the API's app_date, which for
PCT national-phase entries is the entry date, not the filing date (I_22); filing dates come from I_22 in cleaning.
Unpublished applications have no bibliographic data (most 2025 filings).
