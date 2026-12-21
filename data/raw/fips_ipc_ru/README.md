---
dataset: fips_ipc_ru
collection_type: acquisition
provider: FIPS (Federal Institute of Industrial Property, Rospatent), Russian edition of the International Patent Classification (МПК)
url: https://new.fips.ru/publication-web/classification/mpk?view=index
date_retrieved: 2026-12-21
license: none stated on the pages; the IPC is WIPO's classification, the Russian translation is published by Rospatent/FIPS
format: HTML, one gzip-compressed page per IPC subclass
years: edition 2026.01 (in force from 1 Jan 2026)
geography: classification (no geography)
unit: IPC subclass page (lists every main group and subgroup of the subclass)
codebook: page structure described below; IPC rules in data/raw/fips (Руководство к МПК 2025)
script: data/scripts/collection/acquire_fips_ipc_ru.py
---

# fips_ipc_ru

## Description

Russian titles of all IPC symbols, edition 2026.01, as FIPS publishes them: `pages/<subclass>.html.gz`, one page per
subclass (the 655 subclasses of WIPO's 2026.01 title list), unmodified. Collected for a map from IPC main groups and
subgroups to HS products in Russian, to match Russian patent texts and TN VED product names (user request,
21 Dec 2026). English titles of the same edition: `data/raw/wipo_ipc_scheme`.

Page structure: each symbol is a `<div class="row" data-symbol="A01B 1/08">` with the symbol in
`<div class="mpk_section">` and the Russian title in `<div class="mpk_section_note">`, e.g. `..с одним лезвием`. Leading
dots give the level below the main group (none = main group, `.` = first-level subgroup, ...); a subgroup title reads
as a continuation of its parent's title. Check on three pages (A01B, A01C, A01D): the symbols equal WIPO's 2026.01 list
exactly (224, 54, 320).

Per-page url, size and sha256: `manifest.json`; log: `acquire.log`.

## Collection and coverage (21 Dec 2026)

All 655 subclass pages collected (13:19-14:05 CET); 6 pages (A61B, A61C, B60B, B60C, B65G, C09C) failed on the first pass
(throttling, HTTP 429) and were fetched on a second pass. Cleaned by `data/scripts/cleaning/clean_ipc_cpc_titles.py`
into `data/clean/classifications/ipc_titles.parquet`: 79,349 of WIPO's 79,350 groups have a Russian title (missing:
H02J13/183), all 655 subclasses too (subclass title taken from the page head, notes and edition marks removed). 15
symbols on the pages are not in WIPO's 2026.01 list (codes moved in recent editions, e.g. G01N33/574, H02J3/20,
F26B21/02-14); they are left out of the cleaned table. WIPO guidance headings (589, e.g. "Surgery" above A61B 17/00) share the symbol of the group they introduce; they are kept as `heading_en`, not as rows. 98.3% of the IPC code mentions on 2015-2025 Russian grants have
a Russian title.

## Access quirks

The site's robots.txt (https://new.fips.ru/robots.txt) disallows `/publication-web/` for automated access. The
collection was authorised explicitly by the user (21 Dec 2026) and done slowly: one request at a time with a 2 s
pause, about 655 requests, no repeat requests for pages already saved. The old address www1.fips.ru returns a server
error. Pages do not end with `</html>`; completeness is checked by the presence of the symbol rows. The Rospatent
search API (key in ROSPATENT_TOKEN) also serves Russian titles (`/classification/ipc/code/`), but returned nothing for
about a third of the subgroups tested and for some main groups (21 Dec 2026), so it was not used.
