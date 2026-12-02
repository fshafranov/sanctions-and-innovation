---
dataset: egorov_et_al_repl_files
collection_type: provided
provider: Egorov, Korovkin, Makarin and Nigmatulina, via openICPSR
url: https://doi.org/10.3886/E230342V2 (sanctions data); openICPSR project 230462 (AEA P&P 2025 replication package)
date_retrieved: 2026-12-03
license: Creative Commons non-commercial (from 1 May 2026, per the package README); downloaded by the author after accepting the openICPSR terms
format: Stata .dta, zip
years: sanction start dates 2014-07-30 to 2024-05-30 (data as of 30 Dec 2024)
geography: 9 sanctioning countries/blocs: AU, CA, CH, EU, GB, JP, KR, TW, US
unit: sanctioning country x product code x date the ban took effect (bans on exports to Russia)
codebook: AEA PP Replication Package/README.pdf (inside 230462-V1.zip); variables below
script: none (manual download by the author, 3 Dec 2026)
---

# egorov_et_al_repl_files

## Description

Sanctions data of Egorov, Korovkin, Makarin and Nigmatulina, "Trade Sanctions" (2025) and "Trade Sanctions against
Russia: Stylized Facts" (AEA Papers and Proceedings 115, 578-82, 2025). Cite as: Egorov, Konstantin, Vasily Korovkin,
Alexey Makarin, and Dzhamilya Nigmatulina. Data on Sanctions against Russia. Ann Arbor, MI: ICPSR, 2025-05-19.
https://doi.org/10.3886/E230342V2.

| File | Size (bytes) | sha256 |
|---|---|---|
| ICPSR_230342-V2.1.zip | 102,607 | 3e7b8dc1d0d5e15f64d721cc6a7be4142f9e18633fb459d3911bb6a7e73f9e65 |
| data_sa_20241230.dta (same file as in the zip above) | 522,288 | f1f8b072e3ee1a1b21b877a0d971f673ef3fb272d5542d0ff4f254c76073a9d8 |
| 230462-V1.zip (AEA P&P replication package) | 113,731,884 | f26132c15cd227bd624b59dfd2f86e22fc920e6adfda41107a1cb522a8f58910 |

ICPSR_230342-V2.1.zip holds two files:
- `Data_sanctions_original.dta`, 12,829 rows: `code` (as written in the act; 2 to 10 digits), `date_s` (date the
  ban took effect; Russian label "Дата вступления в силу"), `country2` (ISO2, EU as a bloc).
- `data_sa_20241230.dta`, 10,517 rows: `country`, `country2`, `date_s`, `len` (digits of the original code),
  `code` (cut to at most 6 digits), and `code_2` to `code_6`, which are copies of `code` used as merge keys.

The rows of the second file by country are: UK 2,195; US 2,133; EU 1,910; JP 1,791; KR 1,109; CH 513; CA 364; TW 334;
AU 168. Code lengths in the original acts are mostly 6 digits (7,057 rows), then 8 (1,457), 10 (964), 4 (948) and
2 (69).

230462-V1.zip contains Stata code, the UN HS 2022-2017 conversion and correlation tables, a TN VED 2017-2022 table
(tnved.info), `panel_with_sanctions_compact.dta` (870 MB unzipped: UN Comtrade imports of Russia by partner x HS6 x
month, 2017 on) and README.pdf.

How the authors apply the data (merge_sanctions_to_COMTRADE.do):
- A 6-digit trade code counts as banned for a country if that country's code, cut to 6 digits, is a prefix of it.
- There is no "ex" (partial ban) flag and no flow type: the data covers bans on exports to Russia only.
- Codes are harmonised across HS 2017 and 2022 into "synthetic" codes following Pierce and Schott (2012).
- Bans dated 2021 or earlier (the 2014 lists and the UK's carried-over EU rules dated 2020-12-31) are treated as not
  sanctioned.

## Access quirks

openICPSR shows a Cloudflare bot check, and downloading requires a free account and accepting the terms, so the author
downloaded the files manually. Not yet listed in data/raw/MANIFEST.sha256.
