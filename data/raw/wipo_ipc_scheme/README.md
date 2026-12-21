---
dataset: wipo_ipc_scheme
collection_type: acquisition
provider: WIPO, International Patent Classification (IPC), IT support and download area
url: https://www.wipo.int/classifications/data/ipc/ITSupport_and_download_area/20260101/
date_retrieved: 2026-12-21
license: none stated on the download pages; IPC published by WIPO (cite WIPO, International Patent Classification, edition 2026.01)
format: zip of tab-separated text (title list) and XML (scheme, definitions, catchword index, concordance, valid symbols)
years: edition 2026.01 (in force from 1 Jan 2026)
geography: classification (no geography)
unit: IPC symbol (section, class, subclass, main group, subgroup)
codebook: WIPO IPC master files documentation, https://www.wipo.int/classifications/data/ipc/ITSupport_and_download_area/Documentation/
script: data/scripts/collection/acquire_wipo_ipc_scheme.py
---

# wipo_ipc_scheme

## Description

The full IPC, edition 2026.01, with the title of every symbol, unmodified. Downloaded for a map from IPC main groups and
subgroups to HS products, one level below the Lybbert-Zolas subclass crosswalk (idea PM1; user request 21 Dec 2026).

- `EN_ipc_title_list_20260101.zip`: one text file per section (A-H), tab-separated `symbol<TAB>title`, no header.
  80,734 symbols: 655 subclasses, 8,257 main groups, the rest subgroups. Symbol format: subclass (4 characters) +
  main group (4 digits, zero-padded) + subgroup (6 digits, left-aligned, zero-padded right), e.g. `A61K0031415000`
  = A61K 31/415, `A61K0008000000` = main group A61K 8/00. Subgroup titles are short and read as continuations of the
  parent title (e.g. "characterised by special physical form"); the hierarchy (dot levels) is in the scheme XML.
- `ipc_scheme_20260101.zip`: master scheme XML (English and French), with hierarchy, notes and references.
- `ipc_definitions_20260101.zip`: definitions XML (longer explanations, for part of the scheme), English and French.
- `ipc_catchwordindex_20260101.zip`: catchword index XML (keywords pointing to symbols), English and French.
- `ipc_concordancelist_20260101.zip`: old -> new symbols for the changes made in this edition only.
- `ipc_valid_symbols_20260101.zip`: valid symbols with introduction dates (XML, HTML).

Sizes and sha256: `manifest.json` (and `data/raw/MANIFEST.sha256`).

## Coverage check (21 Dec 2026)

Of the IPC codes on Russian invention grants (Rospatent API, `data/clean/rospatent_api/rospatent_api_biblio.parquet`),
filed 2015-2025: 98.3% of code mentions have a title at full-code level, 99.0% at main-group level; filed 2000-2014:
95.3% / 96.8%. The rest are codes from older editions that were moved since (e.g. A23L 3/00 -> A23B, G06K 9/00 ->
G06V, H04L 29/06). Mapping them needs the concordance lists of the earlier editions (same download area, one folder
per edition), not downloaded yet.

## Access quirks

Public, no key. The old address www.wipo.int/ipc/itos4ipc/... redirects to /classifications/data/ipc/.... WIPO
publishes only English and French; the Russian IPC (МПК) is published by Rospatent (FIPS), whose site blocks scripted
access. The 2027.01 edition is already listed in the download area (not in force yet).
