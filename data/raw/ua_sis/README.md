---
dataset: ua_sis
collection_type: acquisition
provider: Ukrainian National Office for Intellectual Property and Innovations (UKRNOI), open-data API of the SIS
url: https://sis.nipo.gov.ua/api/v1/open-data/
date_retrieved: 2026-11-24 to 2026-11-25 (inventions, utility models 2012-2025); 2026-11-27 onward (extension below)
license: TODO
format: jsonl.gz per object type and month of the API's application date
years: applications dated 2000-2025 (API app_date; inventions and utility models 2012-2025 first, 2000-2011 and the other types added 27 Nov 2026; earlier years exist but were not needed)
geography: Ukraine
unit: application (invention, utility model, industrial design, IC topography, copyright registration), full API record
codebook: API description at https://sis.nipo.gov.ua/uk/services/api-description/
script: data/scripts/collection/acquire_ua_patents.py
---

# ua_sis

## Description

Ukrainian inventions (obj1_*), utility models (obj2_*), IC topographies (obj3_*), industrial designs (obj6_*), copyright
in a work (obj10_*) and copyright in a work made for hire (obj13_*), one full API record per line, unmodified; manifest.json
lists rows per file and download time. Used as a comparison and placebo country (rule UA1, clean_ua_sis.py,
process_ua_panels.py).

Checksums: `data/raw/MANIFEST.sha256`.

Copyright records (obj10, obj13) cover all kinds of works; computer programs and databases are identified by
data.CopyrightObjectKindDetails.CopyrightObjectKind[].CopyrightObjectKindName in cleaning. Coverage probe (27 Nov 2026):
inventions start in the 1970s (739 dated 1970-79, 9,001 dated 1980-89; Soviet-era applications carried into the
Ukrainian register), utility models in 1992, industrial designs in the 1970s (178 before 1990). Summed monthly counts
match the API's undated total for inventions, so no record lacks an app_date. Not collected: trademarks (4),
geographical indications (5), copyright contracts (11, 12).

## Access quirks

Public, no login. Limit 1 request per second, 10 records per page. Monthly windows use the API's app_date, which for
PCT national-phase entries is the entry date, not the filing date (I_22); filing dates come from I_22 in cleaning.
Unpublished applications have no bibliographic data (most 2025 filings).
