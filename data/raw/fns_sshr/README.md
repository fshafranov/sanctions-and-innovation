---
dataset: fns_sshr
collection_type: acquisition
provider: Federal Tax Service of Russia (FNS), open data
url: https://www.nalog.gov.ru/opendata/7707329152-sshr2019/
date_retrieved: 2026-12-09 (release data-20261125)
license: FNS open data (public)
format: zip of XML files (structure 2020-04-08)
years: latest reporting year only
geography: Russia
unit: one legal entity (full name, INN, average number of employees)
codebook: structure file linked on the dataset page
script: data/scripts/collection/acquire_fns_sshr.py
---

# fns_sshr

## Description

Name -> INN register used to link Rospatent holders (names only) to RFSD (INN, ownership code okfc). Only
organisations that reported headcount for the latest year; organisations dissolved earlier are missing.
Checksum in manifest.json. Not yet parsed.
