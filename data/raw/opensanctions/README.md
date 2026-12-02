---
dataset: opensanctions
collection_type: acquisition
provider: OpenSanctions (OpenSanctions Datenbanken GmbH), aggregating official lists
url: https://data.opensanctions.org/datasets/latest/<dataset>/<file> (dataset pages at https://www.opensanctions.org/datasets/<dataset>/)
date_retrieved: 2026-12-02
license: CC BY-NC 4.0 (Creative Commons Attribution-NonCommercial 4.0); free for non-commercial use such as academic research, commercial use needs a paid licence; cite OpenSanctions
format: csv (targets.simple.csv), json lines (entities.ftm.json, FollowTheMoney entities), json (index.json metadata)
years: current versions of 2 Dec 2026 (eu_fsf 20261202205706-bfu, us_ofac_sdn 20261202221132-oeo, gb_fcdo_sanctions 20261202224327-hhc, sanctions 20261202194705-gcl); first_seen dates go back to the start of OpenSanctions crawling (about 2021-2023)
geography: EU, US, UK lists; the sanctions collection covers all sanctions lists OpenSanctions tracks
unit: targets.simple.csv: one row per sanctioned person/entity/vessel; entities.ftm.json: one JSON entity per line (Person, Company, Sanction, Address, ...)
codebook: https://www.opensanctions.org/docs/bulk/csv/ (simple CSV) and https://followthemoney.tech/explorer/ (FtM schema: Sanction has listingDate, startDate, endDate, program, reason)
script: none (manual download by Claude, 2 Dec 2026)
---

# opensanctions

## Description

OpenSanctions exports for the Russia-relevant source datasets plus the consolidated `sanctions` collection, unmodified.
One subfolder per dataset: `eu_fsf` (EU Financial Sanctions Files, covers 269/2014 and 765/2006 listings), `us_ofac_sdn`
(OFAC SDN), `gb_fcdo_sanctions` (UK FCDO Sanctions List), `sanctions` (all sanctions lists; targets.simple.csv only, as
its FtM file is 386 MB).

Dates: `targets.simple.csv` has `first_seen` / `last_seen` / `last_change` (when OpenSanctions first saw the entity,
not the official listing date) and a `sanctions` text field with program, legal act and, for EU entries, the listing date.
Official listing dates are in `entities.ftm.json`: `Sanction` entities carry `listingDate` and `startDate` (EU FSF) or the
designation date where the source provides it. Filter Russia by `program_ids`: EU-UKR (269/2014, 2,982 targets), EU-RUS (86) and EU-RUSDA (96, hybrid threats);
US-RUSHAR (EO 14024, 6,118), US-UKRRUS-REL (505); GB-RUS (3,564); US-BRUS / EU Belarus programs for circumvention.

- `eu_fsf/entities.ftm.json`: https://data.opensanctions.org/datasets/latest/eu_fsf/entities.ftm.json (16,510,519 bytes, sha256 `856c2cb799dd9fba8a38f83013d331cd35614d80e911e08558309511dc711301`)
- `eu_fsf/index.json`: https://data.opensanctions.org/datasets/latest/eu_fsf/index.json (6,386 bytes, sha256 `9021e869dc7a34700281c457f47d4fccc482b2ff2ecd2b0482f9286a6f08d89f`)
- `eu_fsf/targets.simple.csv`: https://data.opensanctions.org/datasets/latest/eu_fsf/targets.simple.csv (2,696,224 bytes, sha256 `59efac07a9b77120562620744435f2d850f933889d7f5ffcb945e45766b19ed3`)
- `gb_fcdo_sanctions/entities.ftm.json`: https://data.opensanctions.org/datasets/latest/gb_fcdo_sanctions/entities.ftm.json (21,520,221 bytes, sha256 `84ccffa013731cd3331dcc1f0bf7052740517d24d404d8e59a02cbcbdf9ac6f7`)
- `gb_fcdo_sanctions/index.json`: https://data.opensanctions.org/datasets/latest/gb_fcdo_sanctions/index.json (4,500 bytes, sha256 `4ba9b2551d17852f8dc97bf253e012cb1c89a265a1c43626a397cc55aa93d304`)
- `gb_fcdo_sanctions/targets.simple.csv`: https://data.opensanctions.org/datasets/latest/gb_fcdo_sanctions/targets.simple.csv (7,126,069 bytes, sha256 `523121ee51c0030e87aebcf42a6ef165a6e1b8051d2126400bb1ad412b42b8d9`)
- `sanctions/index.json`: https://data.opensanctions.org/datasets/latest/sanctions/index.json (7,435 bytes, sha256 `3f95c7a2de6d5bbffe07f833798556d1ec23697493590bc5a821344365abf9d3`)
- `sanctions/targets.simple.csv`: https://data.opensanctions.org/datasets/latest/sanctions/targets.simple.csv (83,526,489 bytes, sha256 `673f1afa9b7cfb8d4d1ee223c085a4ee945e7b02cac4d67a5d6f44b5b91d56ee`)
- `us_ofac_sdn/entities.ftm.json`: https://data.opensanctions.org/datasets/latest/us_ofac_sdn/entities.ftm.json (53,768,543 bytes, sha256 `8e26b22bb9db453a8f57127e909d635b828616bc407c805166bffa3eff226d03`)
- `us_ofac_sdn/index.json`: https://data.opensanctions.org/datasets/latest/us_ofac_sdn/index.json (4,455 bytes, sha256 `a0f53ee1ed296cca6d0e153930939b9e1eec9562db14a909b08bf08d1fd0b49b`)
- `us_ofac_sdn/targets.simple.csv`: https://data.opensanctions.org/datasets/latest/us_ofac_sdn/targets.simple.csv (7,646,214 bytes, sha256 `1f972885e00b803e3f984d1c2f235632965c9f5c322f1075f971f9fd388f84c9`)

## Access quirks

No key or login needed for the bulk files. `datasets/latest/` always serves the newest build; the exact build ids are
in each index.json (`version`), and dated copies are at https://data.opensanctions.org/artifacts/<dataset>/<version>/.
Licence: CC BY-NC 4.0, non-commercial use only.
