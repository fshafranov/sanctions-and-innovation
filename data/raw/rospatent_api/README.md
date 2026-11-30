---
dataset: rospatent_api
collection_type: acquisition
provider: Rospatent search platform API
url: https://searchplatform.rospatent.gov.ru/patsearch/v0.2/search
date_retrieved: 2026-11-19 (grants); 2026-11-20 (applications); 2026-11-26 (utility models); 2026-11-27 (industrial designs)
license: TODO
format: json.gz per filing week
years: filings 1994-2026 (grants), 2010-2026 (applications), 2005-2026 (utility models), 1992-2026 (industrial designs)
geography: Russia
unit: patent document
codebook: patent_search_api.docx (local, not redistributed)
script: data/scripts/collection/acquire_rospatent_api.py; acquire_rospatent_api_apps.py; acquire_rospatent_api_um.py; acquire_rospatent_api_designs.py
---

# rospatent_api

## Description

Full records of granted inventions (weeks/), published applications (weeks_A/), utility models (weeks_U/, kind U1) and
industrial designs (months_S/, dataset dsgn_ru, kind S, Locarno classes; one file per filing month, plus pre1992.json.gz).
All 100,978 dsgn_ru documents were saved, but the index ends with publications of 5 Dec 2023 (checked 27 Nov 2026):
no filings after 2023 and 2022-23 truncated. Current Russian designs: data/raw/rospatent_opendata/po.

Not collected (probe 27 Nov 2026): dataset ru_till_1994 (1,526,164 documents, mostly Soviet author's certificates SU
A1, 1,354,447) and dataset cis (other CIS offices). Software, databases and IC topologies are not in this API; see
data/raw/rospatent_opendata.

Checksums: `data/raw/MANIFEST.sha256`.

## Access quirks

Needs the author's API key in env ROSPATENT_TOKEN; one request at a time with a 1 s pause.

## docs/ (full texts, added 28 Nov 2026)

Full documents of Russian domestic invention patents (mass filers dropped) filed 2015-2025 from the document endpoint
`GET /patsearch/v0.2/docs/<id>`: abstract (ru, en), claims and description (ST96 XML), drawings list, cited documents
(`prototype_docs`) and citing documents so far (`referred_from`). One request per document; 4 parallel requests at
about 3.6 documents per second (user's choice; the API documentation states no rate limit). Files:
`docs/<filing year>/part_<k>.jsonl.gz` (500 documents each, unmodified responses), `docs/manifest.json` (document ids per
part, sha256), `docs/acquire.log`. Script: `data/scripts/collection/acquire_rospatent_api_docs.py`.
Completed 28 Nov 2026 17:55: 176,735 documents in 873 min, none unavailable (404: 0; 22 timeouts, all retried
successfully). With the 200 documents saved before that run (log line 1) the cleaned file has 176,935 unique documents; 99.9% have claims and a
description. All parts are listed in `data/raw/MANIFEST.sha256`.
