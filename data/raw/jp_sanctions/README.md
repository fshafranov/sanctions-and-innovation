---
dataset: jp_sanctions
collection_type: acquisition
provider: Government of Japan. Ministry of Economy, Trade and Industry (METI) legal texts via the Digital Agency's e-Gov law database (laws.e-gov.go.jp API v2); METI notices and joint MOFA/MOF/METI press releases from meti.go.jp
url: https://laws.e-gov.go.jp/api/2/ (law ids 504M60000400015 and 324CO0000000378); https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/crimea.html
date_retrieved: 2026-12-02
license: e-Gov law data are public (Japanese statutes are not subject to copyright, Copyright Act art. 13); METI website content under the Public Data License (PDL1.0, CC BY 4.0 compatible)
format: XML (e-Gov law_data), JSON (revision lists), PDF
years: 2021-04 (pre-war baseline) to 2026-10-16 (latest revision); measures from 26 Feb 2022 onward
geography: Japan (exporter/importer); target countries Russia and Belarus
unit: legal text version (one file per revision in force from a given date); goods defined by Japanese tariff-schedule (HS) headings and subheadings or by technical specification
codebook: none; ordinance articles refer to 関税率表 (Customs Tariff Law schedule = HS) heading 第xx・xx項 (4-digit) or subheading 第xxxx・xx号 (6-digit), written in kanji numerals
script: none (manual download by Claude, 2 Dec 2026)
---

# jp_sanctions

## Description

Japan's export bans on Russia (and Belarus) under the Foreign Exchange and Foreign Trade Act are set in two
layers: the Export Trade Control Order (輸出貿易管理令, Cabinet Order) Annexed Table 2-3 lists the categories,
and METI Ordinance No. 15 of 2022 (輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令) lists the goods,
from 2022-04 increasingly by HS heading/subheading. Every revision of both is here as e-Gov consolidated XML
with its enforcement date, so the ban status of each HS code can be dated by diffing consecutive versions.
Revisions of the ordinance (enforcement date: content):
2022-03-18 (original: advanced/dual-use goods, no HS codes), 2022-04-05 (luxury goods; first tariff references),
2022-05-20 (quantum/3D printers etc.), 2022-06-17 (oil-refining equipment and others), 2022-10-07 (chemical-weapons
related goods), 2023-02-03, 2023-04-07 (industrial-base items, large HS expansion), 2023-08-09 (passenger
cars and other expansion), 2024-04-17, 2025-01-23, 2026-10-16.
Luxury goods are additionally defined in annex 付表5 of the operational circular (tsutatsu_unyo.pdf, current version only).
Import bans on Russian goods are in the import notice (kokuji_yunyukohyo.pdf, current version only).

### Ordinance on goods banned for export to Russia/Belarus (all 11 versions)

- `egov_kamotsushorei_504M60000400015_20220318_000000000000000.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20220318_000000000000000?response_format=xml&law_full_text_format=xml
  - size: 144,569 bytes; sha256 `c399b20fbf8f9ccb7107b624876940ae0787f42a86c531ecc79209833ed10367`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2022-03-18 (amending act original enactment, promulgated 2022-03-15, promulgated 2022-03-15). HS-based items are written as tariff-schedule references: 0 references to 4-digit headings (項) and 0 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20220405_504M60000400021.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20220405_504M60000400021?response_format=xml&law_full_text_format=xml
  - size: 171,801 bytes; sha256 `8f37cea2a8b7f24d599c32ad6b9759c439cbd6467527f572c337f98bf8182d97`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2022-04-05 (amending act 令和四年経済産業省令第二十一号, promulgated 2022-03-29). HS-based items are written as tariff-schedule references: 12 references to 4-digit headings (項) and 8 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20220520_504M60000400047.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20220520_504M60000400047?response_format=xml&law_full_text_format=xml
  - size: 203,992 bytes; sha256 `c1411f64ca1977e9417f900d953cb2d5f43b94bbe799d38cccec76d30f37f892`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2022-05-20 (amending act 令和四年経済産業省令第四十七号, promulgated 2022-05-13). HS-based items are written as tariff-schedule references: 12 references to 4-digit headings (項) and 8 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20220617_504M60000400052.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20220617_504M60000400052?response_format=xml&law_full_text_format=xml
  - size: 227,500 bytes; sha256 `494368efe92f10bfb122adf81c8359b864c58aa7a39aae1aed6f6cbd3337bd80`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2022-06-17 (amending act 令和四年経済産業省令第五十二号, promulgated 2022-06-10). HS-based items are written as tariff-schedule references: 25 references to 4-digit headings (項) and 62 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20221007_504M60000400077.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20221007_504M60000400077?response_format=xml&law_full_text_format=xml
  - size: 259,645 bytes; sha256 `fb26fc02458f53f5c32f901a43694370b7d12ad8a6ba528e5ff3a7ada5709038`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2022-10-07 (amending act 令和四年経済産業省令第七十七号, promulgated 2022-09-30). HS-based items are written as tariff-schedule references: 25 references to 4-digit headings (項) and 62 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20230203_505M60000400006.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20230203_505M60000400006?response_format=xml&law_full_text_format=xml
  - size: 327,263 bytes; sha256 `fd4144dfb37efc2b32ddc2a2cf43667dee70cd5d8f77d07ad4c6f875aefe6c31`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2023-02-03 (amending act 令和五年経済産業省令第六号, promulgated 2023-01-27). HS-based items are written as tariff-schedule references: 25 references to 4-digit headings (項) and 62 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20230407_505M60000400022.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20230407_505M60000400022?response_format=xml&law_full_text_format=xml
  - size: 352,622 bytes; sha256 `f35662eb1e567567948e45e67a1ae6be9fac0b541a84504648f3858a5a35d6b7`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2023-04-07 (amending act 令和五年経済産業省令第二十二号, promulgated 2023-03-31). HS-based items are written as tariff-schedule references: 86 references to 4-digit headings (項) and 66 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20230809_505M60000400040.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20230809_505M60000400040?response_format=xml&law_full_text_format=xml
  - size: 416,133 bytes; sha256 `1e45165228b927d663b464bf12e3b5771252fb5faf426b0f1e3fbe67cbe5a070`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2023-08-09 (amending act 令和五年経済産業省令第四十号, promulgated 2023-08-02). HS-based items are written as tariff-schedule references: 202 references to 4-digit headings (項) and 132 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20240417_506M60000400034.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20240417_506M60000400034?response_format=xml&law_full_text_format=xml
  - size: 420,526 bytes; sha256 `968bae41d7efbfc54779e562258adfa0134de87e9ebaf4ff0cc9a98c6142a360`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2024-04-17 (amending act 令和六年経済産業省令第三十四号, promulgated 2024-04-10). HS-based items are written as tariff-schedule references: 222 references to 4-digit headings (項) and 124 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20250123_507M60000400001.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20250123_507M60000400001?response_format=xml&law_full_text_format=xml
  - size: 430,261 bytes; sha256 `d9617a079c04418064337ab5b7a1ab3397cb31762c3da1ff8159c5f6ac3e8fa1`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2025-01-23 (amending act 令和七年経済産業省令第一号, promulgated 2025-01-16). HS-based items are written as tariff-schedule references: 257 references to 4-digit headings (項) and 109 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).
- `egov_kamotsushorei_504M60000400015_20261016_508M60000400076.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/504M60000400015_20261016_508M60000400076?response_format=xml&law_full_text_format=xml
  - size: 432,835 bytes; sha256 `434549287b510e4ad347b1013172128b4329e257f5e274ac9336f55d3cce8fc8`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令別表第二の三の規定に基づき貨物を定める省令 (METI Ordinance No. 15 of 2022; goods banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3) as in force from 2026-10-16 (amending act 令和八年経済産業省令第七十六号, promulgated 2026-10-09). HS-based items are written as tariff-schedule references: 261 references to 4-digit headings (項) and 99 to 6-digit subheadings (号), in kanji numerals; other items are defined by technical specification (no code).

### Export Trade Control Order (all 30 versions from 2022 plus the 2021 baseline)

- `egov_yushutsurei_324CO0000000378_20210407_503CO0000000140.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20210407_503CO0000000140?response_format=xml&law_full_text_format=xml
  - size: 338,776 bytes; sha256 `edff84568d68a4bd5b0fe72a8c798bd7d24fb39a456e0329e3840bd47d0f8c83`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2021-04-07 (amending order 令和三年政令第百四十号, promulgated 2021-04-07). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20220318_504CO0000000059.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20220318_504CO0000000059?response_format=xml&law_full_text_format=xml
  - size: 353,803 bytes; sha256 `fc016395e38b6409e4f327b49146e7a41601b8eb04795888d233a85b6101e542`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2022-03-18 (amending order 令和四年政令第五十九号, promulgated 2022-03-11). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20220405_504CO0000000122.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20220405_504CO0000000122?response_format=xml&law_full_text_format=xml
  - size: 361,904 bytes; sha256 `2321f0ef20186ee2b919d13c0c5537e8572f7ac8269e1aee9586ed1d34c3dbc2`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2022-04-05 (amending order 令和四年政令第百二十二号, promulgated 2022-03-29). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20220520_504CO0000000191.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20220520_504CO0000000191?response_format=xml&law_full_text_format=xml
  - size: 316,932 bytes; sha256 `06722bb8cc4a4806610f7133588d8bfc6e8afee291563dcbc354d56d95fe0584`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2022-05-20 (amending order 令和四年政令第百九十一号, promulgated 2022-05-13). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20220617_504CO0000000213.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20220617_504CO0000000213?response_format=xml&law_full_text_format=xml
  - size: 339,900 bytes; sha256 `c3377ed503f7934e2c611a3c30b3643a3a244a941b5ebb794ed11422ece94c74`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2022-06-17 (amending order 令和四年政令第二百十三号, promulgated 2022-06-10). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20221001_504CO0000000135.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20221001_504CO0000000135?response_format=xml&law_full_text_format=xml
  - size: 341,068 bytes; sha256 `603252f51af2818efb876bec4ed3d0f9cb4c0e2bae42cda6b631c62e80f9bdc0`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2022-10-01 (amending order 令和四年政令第百三十五号, promulgated 2022-03-31). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20221007_504CO0000000318.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20221007_504CO0000000318?response_format=xml&law_full_text_format=xml
  - size: 346,419 bytes; sha256 `85ed2ac1b17244526014edb402e81cabb414c73994c7d94d92bab193c94f9f67`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2022-10-07 (amending order 令和四年政令第三百十八号, promulgated 2022-09-30). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20221206_504CO0000000328.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20221206_504CO0000000328?response_format=xml&law_full_text_format=xml
  - size: 347,346 bytes; sha256 `af254753ab27797613c94301ab9d5f5c922b6a4bd720381d6127077b51653272`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2022-12-06 (amending order 令和四年政令第三百二十八号, promulgated 2022-10-06). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20230203_505CO0000000017.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20230203_505CO0000000017?response_format=xml&law_full_text_format=xml
  - size: 413,568 bytes; sha256 `ae956b901b6d4a084d36de9e3fd8a40c407063a7b08ff04ad4cb670c57a40f99`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2023-02-03 (amending order 令和五年政令第十七号, promulgated 2023-01-27). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20230407_505CO0000000160.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20230407_505CO0000000160?response_format=xml&law_full_text_format=xml
  - size: 440,441 bytes; sha256 `773d55d83d0bc5264d43d35f3f27aa38ed228be4106c257f92a51fc19229cb65`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2023-04-07 (amending order 令和五年政令第百六十号, promulgated 2023-03-31). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20230410_505CO0000000164.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20230410_505CO0000000164?response_format=xml&law_full_text_format=xml
  - size: 440,876 bytes; sha256 `f2596e9b59041ed4bdc0ff80bf435ecf41bd82637c0ae40acb3c9a78579f8ee9`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2023-04-10 (amending order 令和五年政令第百六十四号, promulgated 2023-04-10). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20230721_505CO0000000232.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20230721_505CO0000000232?response_format=xml&law_full_text_format=xml
  - size: 441,830 bytes; sha256 `4b1121c41c0da6efaca853d8673b829ba194d1e4117ac66019f22864cdf694c4`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2023-07-21 (amending order 令和五年政令第二百三十二号, promulgated 2023-06-30). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20230809_505CO0000000252.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20230809_505CO0000000252?response_format=xml&law_full_text_format=xml
  - size: 508,714 bytes; sha256 `c9b3ec336b670688d7429caf7add3ce0b574910d90a9ffcaaf188f8c814844c6`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2023-08-09 (amending order 令和五年政令第二百五十二号, promulgated 2023-08-02). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20231227_505CO0000000364.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20231227_505CO0000000364?response_format=xml&law_full_text_format=xml
  - size: 511,203 bytes; sha256 `31a9b939c508f6e21f219e7eae3d778c8de2c00b42f95c42876f4e75fc951bbc`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2023-12-27 (amending order 令和五年政令第三百六十四号, promulgated 2023-12-20). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20240417_506CO0000000165.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20240417_506CO0000000165?response_format=xml&law_full_text_format=xml
  - size: 517,698 bytes; sha256 `43c9fefc6c362125b9d64492d2b4e68bff4564208b2099b924c8f114472844e0`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2024-04-17 (amending order 令和六年政令第百六十五号, promulgated 2024-04-10). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20240703_506CO0000000227.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20240703_506CO0000000227?response_format=xml&law_full_text_format=xml
  - size: 518,688 bytes; sha256 `5250a46f32babda20cbb8bed119cc53cde2cb79166cd056c67566936c2c0fe2d`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2024-07-03 (amending order 令和六年政令第二百二十七号, promulgated 2024-06-26). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20241212_506CO0000000283.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20241212_506CO0000000283?response_format=xml&law_full_text_format=xml
  - size: 519,490 bytes; sha256 `4d88499f87cf1d2da8eb50d9170efa995fa3c5f85f1c76e0441191a8367694b0`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2024-12-12 (amending order 令和六年政令第二百八十三号, promulgated 2024-09-11). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20250123_507CO0000000001.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20250123_507CO0000000001?response_format=xml&law_full_text_format=xml
  - size: 526,273 bytes; sha256 `6f2b8d5490ae7e066e6887526e09c4a6840ae048db6524d20ffa66c10313356c`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-01-23 (amending order 令和七年政令第一号, promulgated 2025-01-16). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20250409_507CO0000000175.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20250409_507CO0000000175?response_format=xml&law_full_text_format=xml
  - size: 527,094 bytes; sha256 `d045806e9a70f09e560b0bfbaba11f31cd7ae4df456c8c8c8cdab946bdd4fa5f`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-04-09 (amending order 令和七年政令第百七十五号, promulgated 2025-04-09). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20250411_507CO0000000177.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20250411_507CO0000000177?response_format=xml&law_full_text_format=xml
  - size: 527,879 bytes; sha256 `fa076b2135d7fa471cf0853ff6e7fa510247ec7d40b0419ad46d3df2d3ef7ef5`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-04-11 (amending order 令和七年政令第百七十七号, promulgated 2025-04-11). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20250528_507CO0000000102.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20250528_507CO0000000102?response_format=xml&law_full_text_format=xml
  - size: 529,153 bytes; sha256 `3406ff528134eb276425f9bfa2c8b264a9b62180ba6a086e95618fca204d6334`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-05-28 (amending order 令和七年政令第百二号, promulgated 2025-03-28). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20250626_431CO0000000011.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20250626_431CO0000000011?response_format=xml&law_full_text_format=xml
  - size: 530,111 bytes; sha256 `ba2ad05673abc824c6d1926d7d153e9def663db5f8c5d78ddd06d5ff71b2e88a`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-06-26 (amending order 平成三十一年政令第十一号, promulgated 2019-01-23). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20251009_507CO0000000175.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20251009_507CO0000000175?response_format=xml&law_full_text_format=xml
  - size: 540,422 bytes; sha256 `c8f1ad11db6059501dae7b765e14488ebda6ea78032c003e94d44a559c416daf`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-10-09 (amending order 令和七年政令第百七十五号, promulgated 2025-04-09). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20251009_507CO0000000177.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20251009_507CO0000000177?response_format=xml&law_full_text_format=xml
  - size: 540,425 bytes; sha256 `3ba9562c581bc3560408a8f2c18f41835aad413d705d6a35627096a70393950b`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-10-09 (amending order 令和七年政令第百七十七号, promulgated 2025-04-11). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20251115_507CO0000000376.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20251115_507CO0000000376?response_format=xml&law_full_text_format=xml
  - size: 542,557 bytes; sha256 `3270cf02a1ee98a238c68fe17bfc15d84d9783316b5458ae5505fbd1d0ec8533`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-11-15 (amending order 令和七年政令第三百七十六号, promulgated 2025-11-14). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20251201_507CO0000000376.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20251201_507CO0000000376?response_format=xml&law_full_text_format=xml
  - size: 542,493 bytes; sha256 `ec68155629c68cf1593cb05ac3f9dd86b2a3b77e93b8294f17cf721f58ce381c`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2025-12-01 (amending order 令和七年政令第三百七十六号, promulgated 2025-11-14). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20260119_507CO0000000382.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20260119_507CO0000000382?response_format=xml&law_full_text_format=xml
  - size: 543,889 bytes; sha256 `df843a6517b4443c7ff3d29df2eba79ba2cb65dae378edf1a977647402112cf4`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2026-01-19 (amending order 令和七年政令第三百八十二号, promulgated 2025-11-19). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20260214_507CO0000000376.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20260214_507CO0000000376?response_format=xml&law_full_text_format=xml
  - size: 544,576 bytes; sha256 `bbde56055176d4c3488544ac96cc02b40a9b5bc818fbe20ba7c8d5dfb7fd834e`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2026-02-14 (amending order 令和七年政令第三百七十六号, promulgated 2025-11-14). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20260605_508CO0000000194.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20260605_508CO0000000194?response_format=xml&law_full_text_format=xml
  - size: 545,167 bytes; sha256 `1aebaf23e0b50f6764f66addc38b84bf89dd85cd1475819474655e41b680578a`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2026-06-05 (amending order 令和八年政令第百九十四号, promulgated 2026-06-05). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.
- `egov_yushutsurei_324CO0000000378_20261016_508CO0000000325.xml`
  - source: https://laws.e-gov.go.jp/api/2/law_data/324CO0000000378_20261016_508CO0000000325?response_format=xml&law_full_text_format=xml
  - size: 544,891 bytes; sha256 `f3639181291583102ed9abdd2d551700a602a2b7bcbe3f9f8f24226821278dae`
  - Japanese. e-Gov consolidated XML of 輸出貿易管理令 (Export Trade Control Order, Cabinet Order No. 378 of 1949) as in force from 2026-10-16 (amending order 令和八年政令第三百二十五号, promulgated 2026-10-09). Annexed Table 2-3 (別表第二の三) sets the categories of goods banned for export to Russia/Belarus (the goods themselves are specified in the ordinance above). Not every revision concerns Russia. 2021-04-07 version is the pre-war baseline.

### Revision lists

- `egov_kamotsushorei_504M60000400015_revisions.json`
  - source: https://laws.e-gov.go.jp/api/2/law_revisions/504M60000400015?response_format=json
  - size: 11,469 bytes; sha256 `657d265a7ba317fb2f7664483115a4643f9442c38f09e1b60ca5716a8a300cb6`
  - JSON. e-Gov revision history (promulgation/enforcement dates, amending act numbers) for law id 504M60000400015.
- `egov_yushutsurei_324CO0000000378_revisions.json`
  - source: https://laws.e-gov.go.jp/api/2/law_revisions/324CO0000000378?response_format=json
  - size: 38,392 bytes; sha256 `d51ea6b80248d0d6129d8406ca7298e72093acde318f829d01dea9fabe9075a0`
  - JSON. e-Gov revision history (promulgation/enforcement dates, amending act numbers) for law id 324CO0000000378.

### METI notices and press releases (official PDFs, those that could be downloaded)

- `20220226press_russia.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20220226press_russia.pdf
  - size: 1,861,765 bytes; sha256 `e108d94841b81ea21c67b0f267599d35afdb9b9449580d06cc354a332f35181e`
  - Japanese. Joint MOFA/MOF/METI press release of 26 Feb 2022 on measures under the Foreign Exchange and Foreign Trade Act (FEFTA) concerning Ukraine (first package: asset freezes, import/export ban with the so-called DPR/LPR). Scanned images, no text layer; no product codes.
- `20220226sanko.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20220226sanko.pdf
  - size: 84,904 bytes; sha256 `44e1cd0a50d6d774342f2862e1395ed6df00493faf9501d8a0423b7b483deb84`
  - Japanese. Reference: Cabinet understanding (閣議了解) of 26 Feb 2022 underlying the first FEFTA measures. No product codes.
- `20220308press_russia.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20220308press_russia.pdf
  - size: 1,199,913 bytes; sha256 `09d18b8baf33fbe4f81ed0a6cb24d8c1052a6d2050d917c4d01061717bcd43a4`
  - Japanese. Joint press release of 8 Mar 2022 (FEFTA measures; asset freezes on further Russian/Belarusian persons). Scanned, no text layer; no product codes.
- `20220318press_russia.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20220318press_russia.pdf
  - size: 295,951 bytes; sha256 `b2a7ac81c5494a6ffa6427410fb4391935e3a59576b74a953e9317f2e7702206`
  - Japanese. Joint press release of 18 Mar 2022 (FEFTA measures, asset-freeze designations). No product codes.
- `20220412press_russia.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20220412press_russia.pdf
  - size: 456,269 bytes; sha256 `eb3a21266eafa6d47e261e60c215b64bcba477fe9fe774aaefa881f1510900b8`
  - Japanese. Joint press release of 12 Apr 2022: asset freezes and the decision to ban imports of certain Russian goods (machinery, some wood products, vodka; effective 19 Apr 2022), with annexed designation lists (73 pp.). The press release itself gives no HS codes; the codes are in the import notice (輸入公表), see kokuji_yunyukohyo.pdf.
- `20220607press_russia.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20220607press_russia.pdf
  - size: 281,396 bytes; sha256 `3ff8f7b0ae463bc96142f90553065e09b21cd8882d0718549137ffbbdf9e6c6f`
  - Japanese. Joint press release of 7 Jun 2022 (FEFTA measures). Scanned, no text layer; no product codes.
- `20220930gaiyo.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20220930gaiyo.pdf
  - size: 410,516 bytes; sha256 `fd047f693c25dc7a35d36d56248cc9fefdf625b863b4ad8d66902ee5d5bbfcac`
  - Japanese. METI overview slides (概要) of the 30 Sep 2022 amendment of the Export Trade Control Order: export ban to Russia of chemical-weapons-related goods (effective 7 Oct 2022). Item descriptions; codes are in the ordinance (egov_kamotsushorei_..._20221007_...).
- `20230228press_russia.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/04_seisai/downloadCrimea/20230228press_russia.pdf
  - size: 228,800 bytes; sha256 `4d4baeee527306a9376e4dfde585db8fdc15d01da6636b5465e209f85e48a19e`
  - Japanese. Joint press release of 28 Feb 2023 announcing further FEFTA measures (asset freezes; announcement of the export ban on items contributing to strengthening Russia's industrial base, implemented by the ordinance in force 7 Apr 2023). No product codes.
- `kokuji_yunyukohyo.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/03_law/download_yunyu/kokuji_yunyukohyo.pdf
  - size: 237,315 bytes; sha256 `7b8f47a491fe8c27481cb205bfb979e6f2d2ad6e0a885adcfd6f0b9f15ef0a8b`
  - Japanese. Current consolidated import notice (輸入公表, METI Notice No. 170 of 1966) as served on 2 Dec 2026. Section 2 / 3-7 list the Russia-origin import bans and approvals with tariff codes: e.g. alcoholic beverages (22.03-22.08), crabs 0306.14/0306.33, crude oil 27.09 and petroleum products under the price cap, diamonds 7102.10/7102.21/7102.31 etc. Codes are written as 4-digit headings or 6-digit subheadings (kanji or full-width numerals). Only the current version; earlier versions (import-notice amendments of 26 Feb 2022, 12 Apr 2022, 5 Dec 2022, 6 Feb 2023, 20 Dec 2023, 10 Apr 2024, 2 Sep 2024, 12 Sep 2025) could not be downloaded (see Access quirks).
- `tsutatsu_unyo.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/03_law/download_yushutsu/tsutatsu_unyo.pdf
  - size: 924,191 bytes; sha256 `a83d033ab0a57b4c3b70958ae793e155145a10111a207d2929fec57d3bd4e199`
  - Japanese. Current consolidated METI circular 輸出貿易管理令の運用について (operational notice for the Export Trade Control Order), last amended by 輸出注意事項2026第13号 (published 18 Sep 2026, in force 22 Nov 2026). Annex 付表5 defines the luxury goods (奢侈品) covered by Annexed Table 2-3 item 3 (Russia luxury-goods export ban, in force 5 Apr 2022) by tariff code and price thresholds. Only the current version.
- `tsutatsu_yushutsu_russia.pdf`
  - source: https://www.meti.go.jp/policy/external_economy/trade_control/01_seido/03_law/download_yushutsu/tsutatsu_yushutsu_russia.pdf
  - size: 154,940 bytes; sha256 `9c649bece64840cb310641d915cab338ca38222d40a1161db9125fc75b24cfd4`
  - Japanese. Current METI circular ベラルーシ、ロシア又はウクライナ等を仕向地とする輸出承認について (輸出注意事項2023第25号 of 20 Dec 2023, last amended 輸出注意事項2025第1号): procedure for export approvals to Belarus, Russia and occupied Ukrainian regions. No product list.

## Access quirks

- e-Gov API v2 (`/law_revisions/{law_id}` and `/law_data/{law_revision_id}?response_format=xml&law_full_text_format=xml`)
  is open, no key. Each file is the full API response (`law_data_response` with `law_full_text`), unmodified.
- meti.go.jp is behind an AWS WAF bot challenge (CloudFront answers HTTP 202 with an empty body and
  `x-amzn-waf-action: challenge`). The HTML index page and the first ~10 PDFs downloaded, then nearly every request was
  challenged, including at one request per 12-70 s. The challenge needs a JavaScript browser and was not bypassed.
  Not obtained for this reason (all linked from the crimea.html page above): the per-package METI overviews (`*gaiyo.pdf`,
  e.g. 20220325russia_gaiyo, 20220513gaiyo, 20220610gaiyo, 20230127gaiyo, 20230331gaiyo, 20230728gaiyo, 20231215gaiyo,
  20240405gaiyo, 20240621gaiyo, 20250110gaiyo, 250912gaiyo, 261006gaiyo), the luxury-goods reference sheet
  (20220329_shashihin.pdf) and import-ban reference (20220412sanko.pdf), the remaining press releases, the amending
  instruments as promulgated (`boekikanri/download/export/YYYY/*_yushutsureitou.pdf`, `*_kamotsu.pdf`), the
  historical versions of the operational circular (`*_ex.pdf`, which carry the luxury-goods annex over time) and the
  historical import-notice amendments (`boekikanri/download/import/YYYY/*_im.pdf`), and the Common High Priority Items
  guidance (20241023_russia_guidance*.pdf). The amending instruments are covered in substance by the e-Gov version
  history; the historical luxury annex and import-notice versions are a real gap. These files can be fetched by hand in a
  browser from the crimea.html page; the Wayback Machine also holds most of them (not used here).
- Entity lists, asset freezes, services and price-cap documents on the same page were deliberately skipped (not product bans).
