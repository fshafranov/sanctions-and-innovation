---
dataset: cpc_scheme
collection_type: acquisition
provider: EPO and USPTO, Cooperative Patent Classification (CPC), bulk download
url: https://www.cooperativepatentclassification.org/cpcSchemeAndDefinitions/bulk
date_retrieved: 2026-12-21
license: none stated on the download page (CPC is published jointly by the EPO and the USPTO)
format: zip of tab-separated text (title list, symbol list) and XML (scheme, validity)
years: edition 2026.08
geography: classification (no geography)
unit: CPC symbol
codebook: CPC scheme documentation on the same site
script: data/scripts/collection/acquire_cpc_scheme.py
---

# cpc_scheme

## Description

English CPC, edition 2026.08, unmodified. CPC extends the IPC below its subgroups (every CPC symbol sits under an IPC
symbol) and adds the cross-cutting Y section. Downloaded next to the IPC (`data/raw/wipo_ipc_scheme`,
`data/raw/fips_ipc_ru`) for an IPC/CPC group -> HS product map (user request, 21 Dec 2026: IPC first, then CPC).

- `CPCTitleList202608.zip`: one file per section, tab-separated `symbol<TAB>level<TAB>title`, no header, e.g.
  `A61K31/50	4	Pyridazines; Hydrogenated pyridazines`. 254,314 symbols, 253,487 groups and subgroups. `level` is
  the depth in the hierarchy (main group = 1 below the subclass, as the IPC dots + 1, to be checked against the XML).
- `CPCSymbolList202608.zip`, `CPCValidityFile202608.zip`: symbols and their validity dates.
- `CPCSchemeXML202608.zip`: full scheme XML (hierarchy, notes, references).
- Not downloaded: `FullCPCDefinitionXML202608.zip` (definitions, 844 MB).

Sizes and sha256: `manifest.json` (and `data/raw/MANIFEST.sha256`).

## Coverage check (21 Dec 2026)

CPC codes on Russian invention grants filed 2015-2025 (Rospatent API, 96% of patents have CPC): 110,156 distinct
codes; 97.5% of code mentions have a title in 2026.08 (106,084 distinct codes). The rest were moved in later CPC
revisions (e.g. H04W72/042, H04W72/0413).

## Access quirks

Public, no key, robots.txt allows the bulk folder. No Russian CPC exists: FIPS's СПК page
(https://new.fips.ru/publication-web/classification/mpk/static?page=sovmestnaya-patentnaya-klassifikatsiya-spk, checked
by the user 21 Dec 2026) says Rospatent adopted CPC in 2013 as an internal classification next to the IPC, has
classified all invention and utility-model applications in CPC since 2016, and points to the English originals
(Espacenet, USPTO, this site).
