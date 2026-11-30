---
dataset: rospatent_opendata
collection_type: acquisition
provider: Rospatent (Federal Service for Intellectual Property), open data portal
url: https://rospatent.gov.ru/opendata (sets 7730176088-evm, -bd, -tims, -po)
date_retrieved: 2026-11-27 (data versions dated 2026-11-02)
license: Rospatent open-data terms of use (https://rospatent.gov.ru/content/uploadfiles/opendata-terms-of-use.docx)
format: CSV, UTF-8 with BOM, comma-separated, quoted multi-line cells (one name per line in authors/right holders)
years: registrations from 1996-1997 (start of the registries) to October 2026
geography: Russia
unit: registration of a computer program (evm), database (bd) or integrated-circuit topology (tims); industrial design patent (po)
codebook: meta.csv in each folder; column names are in the header row
script: data/scripts/collection/acquire_rospatent_opendata.py
---

# rospatent_opendata

## Description

Full Russian registries of computer programs, databases, IC topologies and industrial design patents, as Rospatent
publishes them; one CSV per registry, unmodified, plus the dataset's meta.csv. Programs, databases and topologies are
registered without examination for novelty, so they measure software/database output rather than patented inventions;
designs are examined and granted as patents. Rows carry registration and application numbers and dates, authors and
right holders with country codes in brackets, the object's name, creation year, publication data, whether the record
is current (actual) and a link to the FIPS page.

The design registry (po) is the up-to-date source for Russian designs: the search API's dsgn_ru dataset
(data/raw/rospatent_api/months_S) stops at publications of 5 Dec 2023, so designs filed from 2022 on are incomplete
there. The API records add Locarno classes; the registry has holders, authors and dates.

Checksums and sizes: manifest.json (and `data/raw/MANIFEST.sha256`).

## Access quirks

Public, no key. The server leaves GlobalSign's intermediate certificate out of the TLS handshake, so Python's certifi
bundle fails verification; the script downloads through the system curl, which verifies against the macOS trust store.
The FIPS record links in the files point to www1.fips.ru, which is blocked for scripted access (DDoS-Guard).
