---
dataset: us_sanctions
collection_type: acquisition
provider: Office of the Federal Register / GPO (eCFR, Federal Register on govinfo.gov); US Treasury OFAC (Sanctions List Service); International Trade Administration (Consolidated Screening List, data.trade.gov)
url: https://www.ecfr.gov/api/versioner/v1/ ; https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ ; https://data.trade.gov/downloadable_consolidated_screening_list/v1/ ; https://www.govinfo.gov/content/pkg/FR-<date>/pdf/<doc>.pdf (found via https://www.federalregister.gov/api/v1/)
date_retrieved: 2026-12-02
license: US federal government works, public domain (17 U.S.C. 105)
format: xml (eCFR, OFAC advanced), json (eCFR version list, CSL), csv (OFAC, CSL), pdf (Federal Register)
years: 15 CFR 746 point-in-time versions 2022-01-01 to 2026-07-23 (32 dates); OFAC SDN/non-SDN lists and CSL as of 2 Dec 2026; Federal Register documents 2021-04-19 to 2026-10-21
geography: United States (measures against Russia and Belarus)
unit: eCFR: full text of 15 CFR part 746 as in force on a date; OFAC/CSL: listed person or entity; FR: one executive order or OFAC notice
codebook: 15 CFR 746.8 and Supplements No. 2, 4, 5, 6 (HTS-6 / Schedule B coded lists of industrial, luxury and other goods for Russia and Belarus) and No. 7 (temporarily occupied regions); OFAC SDN CSV layout documented at https://ofac.treasury.gov/sdn-list-data-formats-data-schemas; CSL columns include start_date and federal_register_notice
script: none (manual download by Claude, 2 Dec 2026)
---

# us_sanctions

## Description

### 6. Export Administration Regulations, 15 CFR part 746 (Russia/Belarus: 746.8 and Supplements No. 1-7), eCFR point-in-time

One full XML of part 746 per date on which the eCFR records a change to part 746 from 2022 on (31 dates, 2022-03-03 to
2026-07-23), plus the version in force on 2022-01-01 as a pre-invasion baseline. The supplements with HTS-6 codes (Supp. 2
industrial sector list, Supp. 4 and 6 additional industry sector items, Supp. 5 luxury goods) are inside each file. Dates
are eCFR content dates (the date the amended text took effect in the eCFR), not Federal Register rule dates.

- `ecfr_versions_title15_part746.json`: https://www.ecfr.gov/api/versioner/v1/versions/title-15.json?part=746 (44,204 bytes, sha256 `76675d75f4b0459861f050cd67780be9d496b0c16b9d2e2a3b061fcaa269a764`): list of content versions (per section, with amendment dates) of part 746
- `ecfr_15cfr746_2022-01-01.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-01-01/title-15.xml?part=746 (63,501 bytes, sha256 `5ea1349479387b09ae3e222cafe025f40c28f9120f86eff758dd5dd67d929af4`)
- `ecfr_15cfr746_2022-03-03.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-03-03/title-15.xml?part=746 (79,026 bytes, sha256 `c4ae85416cd6867d0ad51dac21954029eb9f7adad3a8d229b151132b71086f06`)
- `ecfr_15cfr746_2022-03-08.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-03-08/title-15.xml?part=746 (93,106 bytes, sha256 `8ab9c32eead8d7f807e999621a9b27c1861fb532d675b869f13ad95daa98a3e5`)
- `ecfr_15cfr746_2022-03-09.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-03-09/title-15.xml?part=746 (92,530 bytes, sha256 `8771dee31a6bb6ba5afe45694baa6a00e353ffd0431f724cb511de5e2c4102b6`)
- `ecfr_15cfr746_2022-03-10.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-03-10/title-15.xml?part=746 (92,744 bytes, sha256 `054c4af205349bfee42c59b0ef8c2cd859f7aa57baffe72559494c37522860c2`)
- `ecfr_15cfr746_2022-03-16.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-03-16/title-15.xml?part=746 (207,870 bytes, sha256 `96ec9eeacacccbdff5c1ddc3631afc4d9f9416fd859677c37f2a293d1caa8f2a`)
- `ecfr_15cfr746_2022-04-12.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-04-12/title-15.xml?part=746 (208,635 bytes, sha256 `0a1803e556cc61dd5d543149eec95436797aab120cc0f8e2440f08e1b6361c75`)
- `ecfr_15cfr746_2022-04-14.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-04-14/title-15.xml?part=746 (208,647 bytes, sha256 `76b7d6affe0b44a546f79780cdaba21f73dcb3902756fc7cc867b6b14b82a31c`)
- `ecfr_15cfr746_2022-05-11.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-05-11/title-15.xml?part=746 (358,264 bytes, sha256 `24f7c12d149b394a75f24834e8c051c0cfc324d7c7811e5ee9f2e097bc347ebc`)
- `ecfr_15cfr746_2022-06-06.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-06-06/title-15.xml?part=746 (361,394 bytes, sha256 `d2fdafaf002adeb03778e481105697f0cab4c88a381f67e34fa5a55eda97287d`)
- `ecfr_15cfr746_2022-09-16.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-09-16/title-15.xml?part=746 (408,678 bytes, sha256 `d8f549d59ff2b22b1656bef1c7ac35925a30b941df6f99bc54caa90f7be0c917`)
- `ecfr_15cfr746_2022-10-13.xml`: https://www.ecfr.gov/api/versioner/v1/full/2022-10-13/title-15.xml?part=746 (408,691 bytes, sha256 `4f6b268272d5134ec765154dc5dfeacce6a4c5b3b6b42ef08dfee1090cd30d65`)
- `ecfr_15cfr746_2023-02-27.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-02-27/title-15.xml?part=746 (460,959 bytes, sha256 `d80397680559b3639730e549bb9594bdc0614272e6b43e707bf4dec932e11507`)
- `ecfr_15cfr746_2023-03-07.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-03-07/title-15.xml?part=746 (460,745 bytes, sha256 `b3fe39d6da2e32967ff1e41da1afff68cbf915ef7a836bab05330a3bfa2a824b`)
- `ecfr_15cfr746_2023-03-10.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-03-10/title-15.xml?part=746 (460,773 bytes, sha256 `71e5cef1c5cb6fdd949fbe578af3defe3516ac3430150f3671a47c4ca15457b7`)
- `ecfr_15cfr746_2023-03-13.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-03-13/title-15.xml?part=746 (460,966 bytes, sha256 `d2d7c60674bec937af30fd115895a03ed8835c018694f0084259d41b3b1113f1`)
- `ecfr_15cfr746_2023-03-14.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-03-14/title-15.xml?part=746 (461,380 bytes, sha256 `613d058b2bee6ee26b220ee719bb9aecd697fd937ab6459e67ac8771f87ed5c1`)
- `ecfr_15cfr746_2023-05-23.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-05-23/title-15.xml?part=746 (555,494 bytes, sha256 `94bdc2d2b25e497f62dced8e26abf0949e58125a057691e7fdfea64966356bc1`)
- `ecfr_15cfr746_2023-10-25.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-10-25/title-15.xml?part=746 (555,833 bytes, sha256 `cedb4e9d0d154c950c7ae1d57f2a16ffa600be9eb3c50e1de476e9b2407a0665`)
- `ecfr_15cfr746_2023-11-17.xml`: https://www.ecfr.gov/api/versioner/v1/full/2023-11-17/title-15.xml?part=746 (555,558 bytes, sha256 `8b016d0e506ef20c5463f9f0ea3f160e8e9c0fec7de899c5cbc3f7dac9902bb5`)
- `ecfr_15cfr746_2024-01-25.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-01-25/title-15.xml?part=746 (507,522 bytes, sha256 `04c6dbfdf3e2f6a848a773272911529a922b8e5cfc8d816a06cf9603c721315b`)
- `ecfr_15cfr746_2024-03-21.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-03-21/title-15.xml?part=746 (507,001 bytes, sha256 `30539bf1abdabcf7465a7d9052231ee690f7ae45a35f3a6b38bfa8e3412dd597`)
- `ecfr_15cfr746_2024-04-22.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-04-22/title-15.xml?part=746 (513,010 bytes, sha256 `d3012f721d7dbc2c1316b232f041796b88a832c56ad12ce7b522370e3d5fb055`)
- `ecfr_15cfr746_2024-04-29.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-04-29/title-15.xml?part=746 (513,299 bytes, sha256 `7c80a5b5d8035adaf338ee5f08f23e18999e4b79ed22ed23015f857081408b83`)
- `ecfr_15cfr746_2024-06-18.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-06-18/title-15.xml?part=746 (580,246 bytes, sha256 `aace320b37797e598c2b62690410460cdb43d8435f9aaaf03fc3805fd2956812`)
- `ecfr_15cfr746_2024-07-26.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-07-26/title-15.xml?part=746 (580,911 bytes, sha256 `f83e69c4597ba5386102b5c3eefce87a8b577560a7f5dc18835ab49dcf6d5683`)
- `ecfr_15cfr746_2024-08-27.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-08-27/title-15.xml?part=746 (580,840 bytes, sha256 `c212559dc39bf28a885dfdaefc318a89446347d858660d1d3d2c98afc23ab271`)
- `ecfr_15cfr746_2024-09-16.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-09-16/title-15.xml?part=746 (581,411 bytes, sha256 `85b3456c646498393f23791b5d541a6e8b2910fc6ccfba11aa6a0551dae6c6f2`)
- `ecfr_15cfr746_2024-10-23.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-10-23/title-15.xml?part=746 (581,697 bytes, sha256 `e5246f635a8703a2cf4b83fd22b7dd7a14ea856f5d9bdc005d508287148a718a`)
- `ecfr_15cfr746_2024-11-01.xml`: https://www.ecfr.gov/api/versioner/v1/full/2024-11-01/title-15.xml?part=746 (582,651 bytes, sha256 `410fa530903fc385c2a7a6873a8c2967e12669546065ca61af2a365175a9689a`)
- `ecfr_15cfr746_2025-09-02.xml`: https://www.ecfr.gov/api/versioner/v1/full/2025-09-02/title-15.xml?part=746 (581,207 bytes, sha256 `73b0d6f2bf215bc682c4ee3de37bfde7f764fe63d278cc664f2de3363aeca4ec`)
- `ecfr_15cfr746_2026-07-23.xml`: https://www.ecfr.gov/api/versioner/v1/full/2026-07-23/title-15.xml?part=746 (581,260 bytes, sha256 `722dc839791adbc8b90d61d779ce92f87d0e3bf4d75baf3e461b0fdc90842b8b`)

### 7. OFAC SDN list and consolidated non-SDN list, current versions (2 Dec 2026)

`*_ADVANCED.XML` are the advanced-format files (with sanctions entries, programs and dated events such as designation
dates); the CSV files are the legacy flat files (primary records, addresses, aliases, remarks; no designation dates;
the remarks field sometimes carries program tags like RUSSIA-EO14024). SDN_* = SDN list; CONS_* = consolidated non-SDN
lists (SSI sectoral sanctions identifications, NS-MBS, etc.).

- `ofac_ADD.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADD.CSV (1,701,937 bytes, sha256 `57ea3ad5e87e8c2111dad4738244b420925ad6d41aee33675fd05b031357d5e5`)
- `ofac_ALT.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ALT.CSV (1,066,862 bytes, sha256 `006a629ea4195a80e11a883745129fba643a85f9994a37da1ca09092cbeb9cee`)
- `ofac_CONS_ADD.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ADD.CSV (47,393 bytes, sha256 `ccd31b540b0f864ff07ffbb3faab645d96db04561a5797915cf992a43fd2128a`)
- `ofac_CONS_ADVANCED.XML`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ADVANCED.XML (4,580,958 bytes, sha256 `599771b4fb7363f5f0be0009372bbe23f2e3d39a361ad7d624564656c9c407a0`)
- `ofac_CONS_ALT.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_ALT.CSV (69,622 bytes, sha256 `106ba0e33579c5d20693e414ad66a9145329f1db012a18c3bdc8f84491a32b81`)
- `ofac_CONS_COMMENTS.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_COMMENTS.CSV (5,380 bytes, sha256 `90598524c9b4df9d1bda33e34036be990b761ddc376c6c4b191fe10f7a3353c3`)
- `ofac_CONS_PRIM.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/CONS_PRIM.CSV (268,568 bytes, sha256 `4fe4f7faf8c5c329bb9f7cd5e145794aa267b21ec2ee5df82bacdd1d60a20545`)
- `ofac_SDN.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV (5,855,533 bytes, sha256 `f97466c0c602c0924a403d139887fd76aa636c352ad9863f45e5823e47ad8a08`)
- `ofac_SDN_ADVANCED.XML`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ADVANCED.XML (129,079,302 bytes, sha256 `10e41d9b2b3650b719bbd344d4714a150090b9bf7462c61d2d2629cf9edee401`)
- `ofac_SDN_COMMENTS.CSV`: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_COMMENTS.CSV (48,137 bytes, sha256 `8255ce1eb2b85e08bac9e378eb8b28c59ca4926a3645f9421502cc11d48b86f1`)

### 8. Consolidated Screening List (ITA), includes the BIS Entity List, current version

All 11 US export-screening lists in one table (BIS Entity List, Unverified List, Military End User List, Denied Persons,
OFAC SDN and non-SDN lists, State ITAR debarred, etc.). Carries `start_date` (date of listing where the source provides it)
and `federal_register_notice`, so Entity List additions of Russian entities can be dated.

- `csl_consolidated.csv`: https://data.trade.gov/downloadable_consolidated_screening_list/v1/consolidated.csv (17,004,998 bytes, sha256 `afa11be4bc510c90f4c98723868e60e7392fd2780b2bf0d41a15c5dab279190c`)
- `csl_consolidated.json`: https://data.trade.gov/downloadable_consolidated_screening_list/v1/consolidated.json (34,298,243 bytes, sha256 `5e52595418b2d9b70ae86dbff1a00e9c1bc78b0a5c2521d026fad4a98396c030`)

### Import bans (executive orders) and OFAC determinations, Federal Register

US import bans on Russian goods are not in the EAR: they rest on EOs 14066 (energy), 14068 (seafood, alcohol, non-industrial
diamonds, plus products determined later: gold, and aluminum/copper/nickel), as amended by EO 14114, with OFAC determinations
under them (31 CFR part 587). Downloaded the EO texts and every OFAC Federal Register publication of Russia-program
determinations from 2022 on (found with the Federal Register API, agency foreign-assets-control-office). Note: the import
determinations name products and production cut-off dates; HTS codes appear only in a few places (EO 14114 diamond
subheadings; the annex in 2024-21798). The HTS-coded lists OFAC posts in FAQs on its website were not collected.

- `fr_2021-04-19_2021-08098_EO14024.pdf`: https://www.govinfo.gov/content/pkg/FR-2021-04-19/pdf/2021-08098.pdf (207,843 bytes, sha256 `da78bc50d4311c3e6096ba0143a055f5f3c5538127003488d405196f0b659d46`): EO 14024 (15 Apr 2021), blocking property, basis of the Russian Harmful Foreign Activities Sanctions Regulations (31 CFR 587), 86 FR 20249
- `fr_2022-02-23_2022-04020_EO14065.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-02-23/pdf/2022-04020.pdf (206,896 bytes, sha256 `6501bf5b2c7e6a137076769a329a4d97484daef03e86f09cc357df6886231db0`): EO 14065 (21 Feb 2022), so-called DNR/LNR regions of Ukraine: import, export and investment ban, 87 FR 10293
- `fr_2022-03-10_2022-05232_EO14066.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-03-10/pdf/2022-05232.pdf (195,671 bytes, sha256 `a3397944624fd41d47d0f851f87de6f0e73c35f4f1ba23861a499b4044f0f60c`): EO 14066 (8 Mar 2022), import ban on Russian crude oil, petroleum, LNG and coal, 87 FR 13625
- `fr_2022-03-15_2022-05554_EO14068.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-03-15/pdf/2022-05554.pdf (200,266 bytes, sha256 `da0bf9c3e4027782b7b2ea9a237741f785f555aaea1bb243392d2954296a4a78`): EO 14068 (11 Mar 2022), import ban on fish and seafood, alcoholic beverages, non-industrial diamonds and other products to be determined; export ban on luxury goods, 87 FR 14381
- `fr_2022-04-08_2022-07757_EO14071.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-04-08/pdf/2022-07757.pdf (190,628 bytes, sha256 `1b415b141a6f66eac23db075e88219f55db6fc21e704eba1ef6c76d098d19f3e`): EO 14071 (6 Apr 2022), new investment and services ban, 87 FR 20999
- `fr_2022-05-31_2022-11606.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-05-31/pdf/2022-11606.pdf (182,577 bytes, sha256 `aa17b3a8a95f04b29a3ebc8a847219cc0ffba6d321d3c5648f5d8746a94b8e97`): OFAC: two sectoral determinations under EO 14024 and a services determination under EO 14071, 87 FR 32307
- `fr_2022-05-31_2022-11608.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-05-31/pdf/2022-11608.pdf (226,001 bytes, sha256 `bde03be3c38f92661aa2f781cb24ddefc1a16020631a1875e627db60a2d839b2`): OFAC: financial services sectoral determination and Directives 1A, 2, 3, 4 under EO 14024, 87 FR 32303
- `fr_2022-09-15_2022-20030.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-09-15/pdf/2022-20030.pdf (173,216 bytes, sha256 `fa95f2aec6e6b7b82a8093f3af8ef2a36a191c8de786aa3ef6178e2e44798187`): OFAC: products determination under EO 14068 s.1(a)(i): import ban on gold of Russian origin (determination of 28 Jun 2022), 87 FR 56590
- `fr_2022-10-13_2022-22162.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-10-13/pdf/2022-22162.pdf (182,703 bytes, sha256 `cd0513564c4498011ba285f2b377bcc4a39970a43841be81820e25020f775533`): OFAC: sectoral determination under EO 14024 and services determination under EO 14071, 87 FR 62006
- `fr_2022-12-16_2022-27235.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-12-16/pdf/2022-27235.pdf (221,696 bytes, sha256 `1dba02d4f8409a13e449d2b96422d47b7b86d97f605f5f13002aefca991020d7`): OFAC: determination under EO 14071 (crude oil price cap services) and GLs 55-57, 87 FR 76931
- `fr_2022-12-27_2022-28153.pdf`: https://www.govinfo.gov/content/pkg/FR-2022-12-27/pdf/2022-28153.pdf (173,719 bytes, sha256 `0968da802788ab62a96eba811a151630d7d1cde2a3437cb7aef3ebe7fc741646`): OFAC: price cap determination under EO 14071, 87 FR 79255
- `fr_2023-03-21_2023-05645.pdf`: https://www.govinfo.gov/content/pkg/FR-2023-03-21/pdf/2023-05645.pdf (198,633 bytes, sha256 `7c49891cdaf94a2934d4a480248219c468b877155acd029a916662b93cea1161`): OFAC: sector determination under EO 14024, 88 FR 16887
- `fr_2023-06-05_2023-11977.pdf`: https://www.govinfo.gov/content/pkg/FR-2023-06-05/pdf/2023-11977.pdf (175,767 bytes, sha256 `81c968f24a27a77fa9e54a757b042781c417fa4d870774006e5d21a7b2a511d1`): OFAC: sectoral determination under EO 14024 and services determination under EO 14071, 88 FR 36645
- `fr_2023-12-26_2023-28662_EO14114.pdf`: https://www.govinfo.gov/content/pkg/FR-2023-12-26/pdf/2023-28662.pdf (208,794 bytes, sha256 `9124abb850718106855cffe4b86ee3dcf14cccaa349bf61adbf1208581c16b0c`): EO 14114 (22 Dec 2023), amends EO 14024 and 14068 (secondary sanctions on foreign financial institutions; import ban on Russian seafood and diamonds processed in third countries; diamonds defined by HTS 7102.10, 7102.31, 7102.39), 88 FR 89271
- `fr_2024-03-07_2024-04855.pdf`: https://www.govinfo.gov/content/pkg/FR-2024-03-07/pdf/2024-04855.pdf (237,932 bytes, sha256 `aa8e7ee98405d83b82732112cd66986237df6b8320636d060f48c9ec1078b806`): OFAC: two determinations under EO 14068 as amended by EO 14114 (fish/seafood and non-industrial diamonds, incl. those processed in third countries; diamond import phase-in from 1 Mar and 1 Sep 2024), 89 FR 16450
- `fr_2024-06-06_2024-12372.pdf`: https://www.govinfo.gov/content/pkg/FR-2024-06-06/pdf/2024-12372.pdf (209,325 bytes, sha256 `c5b04bda1a9c499cb23b9bbbbb3a834a04c335b312e753b9d7c0300cb8ffa7c2`): OFAC: determination under EO 14068 s.1(a)(i)(A): import ban on aluminum, copper and nickel of Russian origin produced on or after 13 Apr 2024 (determination of 12 Apr 2024; products named, no HTS list), plus EO 14071 services determination on metal exchange/warranting services, 89 FR 48324
- `fr_2024-07-18_2024-15709.pdf`: https://www.govinfo.gov/content/pkg/FR-2024-07-18/pdf/2024-15709.pdf (183,777 bytes, sha256 `58b6664321a14d761e6feda1b23c1a95e653385d275f678b805f396f576abf5f`): OFAC: services determination under EO 14071 (IT and software services), 89 FR 58286
- `fr_2024-09-25_2024-21798.pdf`: https://www.govinfo.gov/content/pkg/FR-2024-09-25/pdf/2024-21798.pdf (230,634 bytes, sha256 `4629a72bdc9690ab9642f363b3bc773fef0fa3d3b981aae6bda888d0de2b81ea`): OFAC: one determination under EO 14024 as amended and one new plus one amended determination under EO 14068 (seafood and diamonds), including the "Annex to Determination Regarding Certain Items or Class of Items of December 22, 2023" (EO 14114 items list for foreign financial institutions), 89 FR 78245
- `fr_2025-08-11_2025-15267_EO14329.pdf`: https://www.govinfo.gov/content/pkg/FR-2025-08-11/pdf/2025-15267.pdf (196,176 bytes, sha256 `b22b58b17e4d32f92c729d8be496e7b9d1c5b2dd57dfbe7f0f67aa6624552581`): EO 14329 (Aug 2025), "Addressing Threats to the United States by the Government of the Russian Federation" (additional duties on imports from a country importing Russian oil), 90 FR 38701
- `fr_2026-02-11_2026-02818_EO14384.pdf`: https://www.govinfo.gov/content/pkg/FR-2026-02-11/pdf/2026-02818.pdf (193,964 bytes, sha256 `6cf15cb734c2a0d524b1ad4a7fff2f9ddfa5e0870515c6901679adc9e8a38dd1`): EO 14384 (Feb 2026), "Modifying Duties To Address Threats ... by the Government of the Russian Federation", 91 FR 6501
- `fr_2026-02-25_2026-03832_EO14389.pdf`: https://www.govinfo.gov/content/pkg/FR-2026-02-25/pdf/2026-03832.pdf (193,540 bytes, sha256 `2acad37c7d751e037fd95db0809244a1423e0dc09b284246cf66df52efa1e8f7`): EO 14389 (Feb 2026), "Ending Certain Tariff Actions", 91 FR 9437 (downloaded because it may end the EO 14329/14384 duties; check the text)
- `fr_2026-10-21_2026-21599_EO14436.pdf`: https://www.govinfo.gov/content/pkg/FR-2026-10-21/pdf/2026-21599.pdf (195,679 bytes, sha256 `1b905a56aff471c75c3a76732476a3d80aa2769e24682b46ef7f082da57868b8`): EO 14436 (Oct 2026), "Implementing the Lindsey O. Graham Sanctioning Russia and Iran Act of 2026", 91 FR 66627

## Access quirks

- eCFR versioner `full` endpoint answers 406 unless the request allows compression (`Accept-Encoding: gzip`, curl `--compressed`).
- The Federal Register API (JSON) works for scripts, but federalregister.gov full-text XML URLs return a "Request Access"
  bot-check page, and govinfo.gov per-document XML URLs return an HTML page; only the govinfo PDFs (the official
  printed FR pages) were saved. Page headers in the PDFs may include adjacent documents from the same FR page.
- OFAC files: current snapshot only; OFAC does not publish dated archives of the list. Historical designation dates are in
  SDN_ADVANCED.XML and in the OpenSanctions copies (data/raw/opensanctions/).
- The OFAC program web page builds its document links with JavaScript; determinations issued on OFAC's website after the
  last Federal Register publication (Sep 2024) are therefore not covered.
