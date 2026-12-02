---
dataset: uk_sanctions
collection_type: acquisition
provider: FCDO (UK Sanctions List); The National Archives, legislation.gov.uk (SI 2019/855 revised versions); gov.uk (Common High Priority Items list)
url: https://www.gov.uk/government/publications/the-uk-sanctions-list (files at https://sanctionslist.fcdo.gov.uk/docs/) ; https://www.legislation.gov.uk/uksi/2019/855/<date>/data.xml ; https://www.gov.uk/government/publications/russia-sanctions-common-high-priority-items-list
date_retrieved: 2026-12-02
license: Open Government Licence v3.0 (UK Sanctions List, gov.uk content, legislation.gov.uk)
format: csv and xml (sanctions list), xml (Crown Legislation Markup Language, SI), html and json (CHPL)
years: UK Sanctions List as of 2 Dec 2026 (report date 02-Dec-2026); SI 2019/855 point-in-time versions 2021-03-11 to 2026-05-20 (46 dated versions plus the latest); CHPL as of 22 Feb 2024
geography: United Kingdom
unit: sanctions list: one row per name/alias of a designated person, entity or ship; SI: full revised text valid from a date
codebook: UK Sanctions List columns incl. Regime Name, Unique ID, Date Designated, Last Updated, Sanctions Imposed; SI 2019/855 Part 5 (Trade: export, import, supply and service prohibitions) and Schedules 2A-3J (goods lists; most give commodity codes)
script: none (manual download by Claude, 2 Dec 2026)
---

# uk_sanctions

## Description

### 9. UK Sanctions List (FCDO), current version

The FCDO UK Sanctions List, all regimes; filter `Regime Name` = Russia. Carries `Date Designated` and `Last Updated` per entry. First line of the CSV is a
"Report Date" line before the header.

- `UK-Sanctions-List.csv`: https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.csv (50,578,584 bytes, sha256 `48d2080750c8fedfcccb24b1bec57f8185a73ea6e10fbeb63a1af6cd0e3c2601`)
- `UK-Sanctions-List.xml`: https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.xml (22,294,404 bytes, sha256 `af8acf7d5babcc80b02c86bc699d09817b45e6c78ef025c22ec005ab8c4321a4`)

### 10. The Russia (Sanctions) (EU Exit) Regulations 2019 (SI 2019/855), revised versions

Every point-in-time revised version from the one in force on 1 Jan 2022 (valid from 2021-03-11) to the latest (valid from
2026-05-20), obtained by following the `dct:replaces` link in each version back to the previous one. File date = date
from which that revised text is valid. Each file is the whole SI, including Part 5 (Trade) with the export prohibitions and
the import prohibitions (in the latest text: arms, iron and steel products and processed iron/steel, metals, Schedule 3D
and 3DA revenue-generating goods, oil and processed oil products, gold, gold jewellery and processed gold, diamonds and
processed/synthetic diamonds, coal, uranium, LNG, and imports from non-government controlled Ukrainian territory) and the
Schedules that list the goods, mostly by commodity code (Schedules 2A-2E, 3, 3A-3J).
Provisions also carry RestrictStartDate attributes and amendment footnotes naming the amending SIs.

- `uksi_2019_855_2021-03-11_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2021-03-11/data.xml (693,874 bytes, sha256 `22ce4c3fc8a31ee06e7a583320a8933d14a3f07e0c93df8bda7979cb255b924c`)
- `uksi_2019_855_2022-02-10_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-02-10/data.xml (716,664 bytes, sha256 `66e6ec99989470c4c97df95e2f657292c42ff2966f2aeeac162251f0fe2694c4`)
- `uksi_2019_855_2022-03-01_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-03-01/data.xml (1,253,019 bytes, sha256 `1d6346267756dfa496af2a776d17fa7713c911c5971724f31c83b56f5d9e3d31`)
- `uksi_2019_855_2022-03-08_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-03-08/data.xml (1,366,861 bytes, sha256 `0d24eeb321970b5fcf777c903f86936d424f3a4b9145535e61bc56d3548e213f`)
- `uksi_2019_855_2022-03-30_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-03-30/data.xml (1,562,508 bytes, sha256 `35e508b35d4b0a867a8518e5b3ca3a01f25e89a1e86680037e340961af2c9395`)
- `uksi_2019_855_2022-04-14_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-04-14/data.xml (2,076,802 bytes, sha256 `1d921cf1fc05503b115bb9711d330da6d1c39ea428a8f1da46802ed60aca8d19`)
- `uksi_2019_855_2022-04-28_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-04-28/data.xml (2,076,268 bytes, sha256 `34b00205978c2aedd22148828a37497696da784f670b24ada65c9bba263c6042`)
- `uksi_2019_855_2022-04-29_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-04-29/data.xml (2,127,621 bytes, sha256 `3a9235422c9130845ce0f13f71d1f40dec0b30364ee04918067b28e431a46d46`)
- `uksi_2019_855_2022-06-23_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-06-23/data.xml (3,050,686 bytes, sha256 `924896eae1c661b1b0d88430b6b7a95cf58311159cfdf98a85d300290b93d4ec`)
- `uksi_2019_855_2022-07-15_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-07-15/data.xml (3,076,760 bytes, sha256 `232ef380ff6053c75e6689065babce630482786678ddb6b0d2fca84ea3b51d8e`)
- `uksi_2019_855_2022-07-18_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-07-18/data.xml (3,118,786 bytes, sha256 `30e711f8817c10903d67a9d32851a9795c6c81b3e323f5e3063aed2a61a9baac`)
- `uksi_2019_855_2022-07-19_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-07-19/data.xml (3,171,032 bytes, sha256 `e2b9e58bfaa2b8740302521cbc1831fd15835f3bf6d47cc36e33e2c9381aee6a`)
- `uksi_2019_855_2022-07-20_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-07-20/data.xml (3,170,993 bytes, sha256 `b2d91a0131184a168a4c2b1076d215c0ee3d02624d1b9550d37ee5613ad76f7e`)
- `uksi_2019_855_2022-07-21_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-07-21/data.xml (3,749,755 bytes, sha256 `cdf35747d7eb0b7118562db64826e385f8e1ea4593cd25a503002b2a4badd490`)
- `uksi_2019_855_2022-08-09_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-08-09/data.xml (3,763,140 bytes, sha256 `ad6aa243b15ce2169c775deb263fffc181ffc6ce44537b0ca5effe161bfc7e00`)
- `uksi_2019_855_2022-08-30_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-08-30/data.xml (3,776,722 bytes, sha256 `58acff31ef1205928e99e55b4ee66b9c9e3af57c9a12c10d6c2e192a24da21fb`)
- `uksi_2019_855_2022-10-29_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-10-29/data.xml (4,395,942 bytes, sha256 `1ee2fbedd245cdd5b8371c4e115d435c37644030484676dcad42e529a84d2f90`)
- `uksi_2019_855_2022-11-10_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-11-10/data.xml (4,395,942 bytes, sha256 `2946a6b7a1d588ca90f6fc05b43525b8fb6132a96cf682bd35b2834f4b72592a`)
- `uksi_2019_855_2022-12-05_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-12-05/data.xml (4,530,355 bytes, sha256 `ab225c309191682696fe576295d0ec62b3f08ad19a2c409acdb3410ded78a355`)
- `uksi_2019_855_2022-12-15_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-12-15/data.xml (4,531,686 bytes, sha256 `73486a56f0b0487625ad988000b1bd202d3909a720e39e807f79cbe7faebe158`)
- `uksi_2019_855_2022-12-16_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2022-12-16/data.xml (4,842,276 bytes, sha256 `3f357640e5b381ff7aed07bdf5be07504fd0dfaa1e76fe332c327f743a8a73ad`)
- `uksi_2019_855_2023-01-01_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-01-01/data.xml (4,913,712 bytes, sha256 `323a31d4250ed9615a6409c046144ecd09bdc20314c51a20dd82e7a1a1d02013`)
- `uksi_2019_855_2023-02-07_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-02-07/data.xml (4,919,577 bytes, sha256 `55d3d57dfb03bb2cdd81ffca253c004bbc72557f275b5463514b100d44869074`)
- `uksi_2019_855_2023-03-09_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-03-09/data.xml (4,920,317 bytes, sha256 `0bb9b26c616a6d6e511aa30654ea1ad70477dc71998b4a2e32c77e7cac7f88a8`)
- `uksi_2019_855_2023-04-21_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-04-21/data.xml (5,484,993 bytes, sha256 `51dcd5941a85a0b76fb878d483269360479e94540c0a7924d2e56d93b40f6d46`)
- `uksi_2019_855_2023-06-20_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-06-20/data.xml (5,512,077 bytes, sha256 `23c8c8a4a23db30d91fd306f8c8f9a6c594c1adc7f046b7b70473fefa435497c`)
- `uksi_2019_855_2023-06-30_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-06-30/data.xml (5,595,465 bytes, sha256 `c53503100b67ae22d36bed06f1281642b50cac6a8e9c3821e334004ed693ceae`)
- `uksi_2019_855_2023-07-20_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-07-20/data.xml (5,597,477 bytes, sha256 `cfaedf1056f09b949a48b757261bad4b03fff711c38bea9eceb6837d720c653b`)
- `uksi_2019_855_2023-09-30_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-09-30/data.xml (5,619,471 bytes, sha256 `6ec3039c380255c7107733c53abb7faeb00ada7b6d26c5725a446e07787c5f00`)
- `uksi_2019_855_2023-12-15_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-12-15/data.xml (6,338,976 bytes, sha256 `6848643a1ab4cdaa737599add14512d054464ceab150037791d846f3a9ce5311`)
- `uksi_2019_855_2023-12-26_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2023-12-26/data.xml (6,355,971 bytes, sha256 `fad2b7bb62272e0143e0aef6b369a9ce394503d142a3aa2d0324f1a6e4532293`)
- `uksi_2019_855_2024-01-01_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-01-01/data.xml (6,438,077 bytes, sha256 `14bd9b1f0a37bf3773c2a74790e83fa923a88a152db2306d804e45a31826a195`)
- `uksi_2019_855_2024-03-01_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-03-01/data.xml (6,467,538 bytes, sha256 `bfa1e7ac51cc29d32681d8bd88011b88e16aeb8c6683108fd498b4a7a074c3bd`)
- `uksi_2019_855_2024-03-14_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-03-14/data.xml (6,467,538 bytes, sha256 `c4e423f49c77da5c8af4f5d927a06f38e2ff2ef71151c921cdff8fe22b7fe009`)
- `uksi_2019_855_2024-05-16_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-05-16/data.xml (6,567,582 bytes, sha256 `affb59fe4fbbeb9fa9024a5b678318385fbfdf94b5e88e2a05012cc0cce5045d`)
- `uksi_2019_855_2024-05-28_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-05-28/data.xml (6,599,627 bytes, sha256 `60a02cb433fa9e63182cfe4c1a84dcbdba0ffde720b44c6ef14df23223192e8c`)
- `uksi_2019_855_2024-07-31_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-07-31/data.xml (6,598,954 bytes, sha256 `7e16e4d28fcf3c3495ad7f22c62a068cd25928c193bb3c0c0d46506fa5982e2e`)
- `uksi_2019_855_2024-09-06_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-09-06/data.xml (6,623,905 bytes, sha256 `998831f80ae319fa8ea3daf6a428e3922476830e7a5fb06e404382190e62300b`)
- `uksi_2019_855_2024-10-03_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-10-03/data.xml (6,624,683 bytes, sha256 `bb4751919679e492ee238d24be1b40e2d7216e80432fbe8e10d0332003c41502`)
- `uksi_2019_855_2024-12-05_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2024-12-05/data.xml (6,760,424 bytes, sha256 `8f92a5a406a7a04c95abdcd7a99b748499fd71930139a286a246d83507d80a32`)
- `uksi_2019_855_2025-04-18_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2025-04-18/data.xml (6,790,258 bytes, sha256 `bfa89d7d69168e33cb8db7583049eaca20db5f4e237ef95da0d28397052634ec`)
- `uksi_2019_855_2025-04-24_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2025-04-24/data.xml (7,191,466 bytes, sha256 `e2eb7276877a86e6c4b53624d037e152bc03a88a8c646007596790396719f0c2`)
- `uksi_2019_855_2025-05-14_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2025-05-14/data.xml (7,214,163 bytes, sha256 `a3a1a7bad1416dbb914b6f6b52c553e0935f83502807ee5654de3c40ddd85972`)
- `uksi_2019_855_2025-12-11_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2025-12-11/data.xml (7,214,801 bytes, sha256 `10b99820e43e3d4759d4cdc933df54cbcaa1e8b92a7a2303302b9d70f0def293`)
- `uksi_2019_855_2026-01-19_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2026-01-19/data.xml (7,216,145 bytes, sha256 `0598392ee907fb6e542ef39d4b78f6125f9013d4313be535ec92e717b55f0c80`)
- `uksi_2019_855_2026-05-13_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/2026-05-13/data.xml (7,207,753 bytes, sha256 `48ffa3de3f6d96c4970646603003cd7e25b824556d2b76effb9c1cc9358e2dc8`)
- `uksi_2019_855_latest_data.xml`: https://www.legislation.gov.uk/uksi/2019/855/data.xml (7,966,930 bytes, sha256 `146f749d478109c2e8c72d7620eaab8dbe1352d270d35828e95566935573e99f`): latest revised version (dct:valid 2026-05-20, dc:modified 2026-05-26)

There is no separate gov.uk commodity-code list for the Russia trade measures: the guidance "Trading under sanctions with
Russia" (https://www.gov.uk/guidance/trading-under-sanctions-with-russia) points to the Schedules of the SI for the codes.

### Common High Priority Items list (UK publication)

The same CHPL as the EU/US/Japan list (HS6 codes by tier), as an HTML attachment on gov.uk. The content-API JSON carries
the change history: first published 29/30 May 2023; 7 codes added 14 Sep 2023; 8529.90 corrected 21 Sep 2023; 5 CNC
machine-tool codes added to tier 4B 22 Feb 2024; translations 2024.

- `uk_chpl_content_api.json`: https://www.gov.uk/api/content/government/publications/russia-sanctions-common-high-priority-items-list (34,824 bytes, sha256 `3a6b762f9cffc7e709c89ecc16f468ec91191c973f6e602146bf056bfcb62bfc`): gov.uk metadata incl. change history (version dates of the list)
- `uk_chpl_english.html`: https://www.gov.uk/government/publications/russia-sanctions-common-high-priority-items-list/russia-sanctions-common-high-priority-items-list (90,124 bytes, sha256 `b975c1948742a4639ca42f61abc070bc78ef730ed9a110a95b1b59401b86ac0f`)

## Access quirks

- The old docs.fcdo.gov.uk links redirect to the gov.uk landing page; the files are at sanctionslist.fcdo.gov.uk/docs/.
- legislation.gov.uk serves data.xml for any valid-from date; the first request for 2025-12-11 returned HTTP 500 and
  succeeded on retry. Use compression; the uncompressed files are 0.7-8 MB each.
- Versions before 2021-03-11 were not downloaded (the regime then had no trade lists relevant to 2022+).
