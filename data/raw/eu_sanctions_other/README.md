---
dataset: eu_sanctions_other
collection_type: acquisition
provider: EU Publications Office (CELLAR API) for the legal acts; European Commission (DG FISMA, finance.ec.europa.eu) for the Common High Priority Items list
url: publications.europa.eu/resource/celex/<CELEX> (headers Accept: application/xhtml+xml and Accept-Language: eng); version lists from the CELLAR SPARQL endpoint https://publications.europa.eu/webapi/rdf/sparql; CHPL from https://finance.ec.europa.eu/publications/list-common-high-priority-items_en
date_retrieved: 2026-12-02
license: EU legal texts are reusable under Commission Decision 2011/833/EU (reuse permitted with source acknowledgement); only the authentic Official Journal is legally binding, consolidated versions are documentation only. CHPL: Commission publication, same reuse policy.
format: xhtml (consolidated legal acts), pdf (CHPL)
years: 269/2014 2014-03-21 to 2026-11-16; 2021/821 2021-06-11 (original act) to 2026-09-21; 428/2009 2021-01-01 and 2021-10-07; 692/2014 and 2022/263 2025-02-25; 765/2006 2021-12-02 to 2026-10-15; CHPL version of 2024-02-22
geography: EU
unit: consolidated version of a Council regulation (one file per consolidation date); CHPL: list of HS codes by tier
codebook: Reg. 269/2014 Annex I (persons and entities, with date of listing per entry); Reg. 2021/821 Annex I (dual-use items, Wassenaar-style control numbers, no HS codes); Reg. 765/2006 annexes (Belarus, incl. goods lists with CN codes); Reg. 692/2014 and 2022/263 annexes (CN-coded goods lists); CHPL tiers 1, 2, 3A, 3B, 4A, 4B with HS6 codes
script: none (manual download by Claude, 2 Dec 2026)
---

# eu_sanctions_other

## Description

EU sanctions acts other than Reg. 833/2014 (which is in data/raw/eu_sanctions/), unmodified as served. File names are the CELEX
numbers of consolidated versions (0YYYYRNNNN-YYYYMMDD = consolidated text as of that date). Version lists come from a CELLAR
SPARQL query for all `cdm:resource_legal_id_celex` values starting with `0<act>-`.

### 1. Council Regulation (EU) No 269/2014 (asset freeze, Annex I list of designated persons and entities): 82 files, 2014-03-21 to 2026-11-16

Every consolidated version CELLAR lists. Annex I entries carry the "Date of listing", so the latest version alone gives listing
dates of persons still listed; earlier versions are needed to see delistings and amendments.

- `02014R0269-20140321.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20140321 (71,637 bytes, sha256 `0233445b33922e6e496e9305bd46c468a8bb5840da03c3b9caf4c9b2c3be86a8`)
- `02014R0269-20140512.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20140512 (99,149 bytes, sha256 `ff7e812aba702e8d40bbcd921f83d60abc4afc27bd4358e09411426ddb351b38`)
- `02014R0269-20140712.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20140712 (119,685 bytes, sha256 `1f6f06ee6a1ff7d874600cde68126e892c9cf9b8b7994159d54c9801b4bde09f`)
- `02014R0269-20140730.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20140730 (216,235 bytes, sha256 `8a264b8b6ef1d5afd8fed963bcb80e9863a660eeed06d5fa04295cd36590c86e`)
- `02014R0269-20140912.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20140912 (381,564 bytes, sha256 `8bb507b541fca52338d8cafc83c82ba08497b3a3222ede07f7daacb9fa9cf58e`)
- `02014R0269-20141129.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20141129 (277,310 bytes, sha256 `e0e458a30911dde6d623a0273c67f25cd99d16edda902824a01f43660cd399ba`)
- `02014R0269-20150315.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20150315 (348,767 bytes, sha256 `db90c44b0bf24df6b2e9dde73607afb972c0d380e92e8095a7e76f0842602628`)
- `02014R0269-20150916.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20150916 (338,067 bytes, sha256 `fa9f31044339175aaaa13e7b908d926361d1652c3a564d5e0a8857005bd389ce`)
- `02014R0269-20160313.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20160313 (385,461 bytes, sha256 `89ccc92d12e5249e69cdbab12d1673a4d76e06bfe2645013f6f65c73df7cebe0`)
- `02014R0269-20160916.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20160916 (383,598 bytes, sha256 `2dd615db41f9dd2db5df999681f07264aaa2cba3c7c8ecfb99ea4d7691a689da`)
- `02014R0269-20161109.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20161109 (368,948 bytes, sha256 `4eac348a0fd021ab26777017601636338b6cb141b55030eddc56691d78e8fc17`)
- `02014R0269-20170315.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20170315 (383,816 bytes, sha256 `4014398de7b0368ca9a5a0e1cfd88fdd8b3acf12bedfa84afdc9f2150f8da815`)
- `02014R0269-20170727.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20170727 (385,291 bytes, sha256 `703403193cbc458579937e62ba3c5e6c336948d5797f0ac396d86e0df2ad416c`)
- `02014R0269-20170804.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20170804 (396,300 bytes, sha256 `846b458da0c1b6f9fccfa65ae09ca8de497f78f7c53e44f5bdbb8c69cca2e79d`)
- `02014R0269-20170916.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20170916 (394,366 bytes, sha256 `d95cfec881d9b03d3ee5abc46b3246c65c528773d84b156531b72cac070f080c`)
- `02014R0269-20171121.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20171121 (397,871 bytes, sha256 `8fc435d25b66379af62258b486d4e875fb5fa466d75655d2e68af0d29d8b7107`)
- `02014R0269-20180314.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20180314 (412,627 bytes, sha256 `860df32e616581ba11d35f6a82d23d8f5832831fda21f765a026fae669885291`)
- `02014R0269-20180514.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20180514 (422,845 bytes, sha256 `2a4b85a2a4ccd1d3862fe1297e05d983e02ce5b909ceb5e380c499a9e1b15de8`)
- `02014R0269-20180731.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20180731 (433,905 bytes, sha256 `3880e12c30e0a199e86ed7ed626c427e3801449f9cd94ddf8ca2485d68cb338a`)
- `02014R0269-20180915.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20180915 (441,388 bytes, sha256 `9e9a90b186cb1210a82c2e9e3563f86e5c91a2dbb149f37e1fcd9ac6755287f4`)
- `02014R0269-20181210.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20181210 (455,205 bytes, sha256 `5bf0fb64600952c1db16dd5512f956bd3068f4e95f62395354c8a8466e52390a`)
- `02014R0269-20190123.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20190123 (454,703 bytes, sha256 `af18623165a35287a707c365e62dc294a3124bf04941487739777ab9160e2106`)
- `02014R0269-20190316.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20190316 (477,176 bytes, sha256 `895b3259f48ea64ffa8e57615c8cdd91a487c27f258911494e80292a4a76833f`)
- `02014R0269-20190709.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20190709 (478,751 bytes, sha256 `be428d6f7381c3a2bd2f88686f489023c799cba7fc67989bbc093339d93864c9`)
- `02014R0269-20190914.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20190914 (488,361 bytes, sha256 `5d8f2948ac321614582d151db3785e42741b59297d7d8c4d626425d070349614`)
- `02014R0269-20200128.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20200128 (504,466 bytes, sha256 `f9359d265bb6f021129ae9d8dc2aade8194f540d8d1e227a10ec1c353c61d523`)
- `02014R0269-20200314.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20200314 (472,825 bytes, sha256 `f100fa8a78a5ed1b2b84e75203f16b638554b9cab0e57a7c623c995b1a847297`)
- `02014R0269-20200912.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20200912 (491,435 bytes, sha256 `5d0b4c241926b221dca6452280ef7c4528b4f338fcd86a1d2aff6cb23080384a`)
- `02014R0269-20201001.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20201001 (507,752 bytes, sha256 `9fe434b93ec98aca6080eb918ad7ea6f0c441163a71325b9768810e5e65eef03`)
- `02014R0269-20210316.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20210316 (520,909 bytes, sha256 `4769d6a1bb0a76a66544432fa4a04db6260ff33c86f982b93dcbd2e1b65eaa9a`)
- `02014R0269-20210914.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20210914 (530,325 bytes, sha256 `b3dce91d19e6822d1942a2708ad01a37d1cae0721ef2e6af13a45359288d6aaa`)
- `02014R0269-20211011.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20211011 (544,701 bytes, sha256 `9780d24d47fabd58d8428e9f4cd10ea4c99835ffe13ba6f1f1b0e80b703bf66d`)
- `02014R0269-20211213.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20211213 (552,503 bytes, sha256 `d9ebff6c4160142553536661e72e589bd0f522e1dd9f76a59869da82f43f4155`)
- `02014R0269-20220228.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220228 (1,212,343 bytes, sha256 `edd3544c6f85f647fd77d5c2b0fe681c82fd89fe89817e89db0928c996555f21`)
- `02014R0269-20220315.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220315 (1,648,777 bytes, sha256 `0bab9c84f3933eaf79d3071cff603be443d87a61e381f45466e06c12b638b69a`)
- `02014R0269-20220414.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220414 (1,997,904 bytes, sha256 `b382d8334a072d5b121e553b46d5e2d4c11bfafd34287babf48de82cff65261d`)
- `02014R0269-20220421.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220421 (2,010,209 bytes, sha256 `e2672c99f4bc8eb4d911770f1fe1e820f8043388d647baee39478bedbab1e613`)
- `02014R0269-20220604.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220604 (2,199,204 bytes, sha256 `8a42c6e57da5145fbc955e89993afe11348a9026948495a51e82ac490ae30f0f`)
- `02014R0269-20220721.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220721 (2,347,940 bytes, sha256 `53dc1a6706e5c89a2c5ca97baa67a838b006aa99304f96338e8ce14d41fbb247`)
- `02014R0269-20220804.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220804 (2,356,419 bytes, sha256 `a3648acf4917f18855ce2d89c7c08af1238ed078d231d37a384562a92c18acc4`)
- `02014R0269-20220901.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220901 (2,362,536 bytes, sha256 `b3f139db6b15b01eb36946a965a29b0fa90f21775cb62c27e674f7c717a1b669`)
- `02014R0269-20220916.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20220916 (2,424,839 bytes, sha256 `6c15f13fb69ba42de6efd8d33ef95932bcd43508a1d3e2da855b3935bc968964`)
- `02014R0269-20221006.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20221006 (2,505,897 bytes, sha256 `e8d299ade6994bb0809293b852c14edc0621769462c1b4da01cb178ad85222a4`)
- `02014R0269-20221020.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20221020 (2,516,372 bytes, sha256 `a2f03cb5f3da6dce592fa7bb865f4b8995b2ddd694fb4f6f460598ea5da10a4a`)
- `02014R0269-20221114.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20221114 (2,525,452 bytes, sha256 `ac5cdeb6344dbeedba8d7666c14ff5490463bcebbf79a4711441f671449b9384`)
- `02014R0269-20221216.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20221216 (2,914,690 bytes, sha256 `75c6cff465cad625bff191057dd7d95733041c4349bf4553a7dcb807027e1548`)
- `02014R0269-20230130.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230130 (2,918,632 bytes, sha256 `7c6cf82be8de0da63955f22d97f21beb2b6e508988af5fbe5954e8c481f90e23`)
- `02014R0269-20230208.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230208 (2,920,475 bytes, sha256 `8ef5fa9bb663e823192965f7351fb68f5688dda3500c0d3557199be9fa1e48f5`)
- `02014R0269-20230225.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230225 (3,223,252 bytes, sha256 `5954fe3eb3e7f34d00a6c6c58478b07aa0f3fbaeca7ae96fdf87d9449f057fe3`)
- `02014R0269-20230315.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230315 (3,308,189 bytes, sha256 `36d07e413c30cdddd7f96e4aec838c5d227d0a1a0edaafec69c787aec494fb20`)
- `02014R0269-20230426.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230426 (3,338,060 bytes, sha256 `a903808cada49ba41d164bc150352d7267bb2987a3b6ade119ddabd75083f87a`)
- `02014R0269-20230607.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230607 (3,346,806 bytes, sha256 `4122f58bf2a57406606e41cbc07dc443c78b02496267f41e3c9abadb4a2b800a`)
- `02014R0269-20230624.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230624 (3,610,191 bytes, sha256 `f4d337b7f0acd2e432b84919d24a0ae7c8eab5a1c33aa1279a077fa590248daf`)
- `02014R0269-20230720.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230720 (3,620,661 bytes, sha256 `d0739f079af2c7787b3d4555d476b552ea088a8089f46462899c2922f9e0ba54`)
- `02014R0269-20230728.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230728 (3,646,297 bytes, sha256 `2a3bf253b10c56d0d829294cd1fd2a3a5c7adf093d85fefe2e632b07b00f62c4`)
- `02014R0269-20230915.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20230915 (3,697,495 bytes, sha256 `efa48129a8e7ae874d98e84412b1753c83658ca99328b2bf24dd5abadfb7c8ef`)
- `02014R0269-20231219.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20231219 (4,051,840 bytes, sha256 `7bcc8e1b2b80af76539a79b64d3cb827e6968a4cc453bb56071f0e15ad599da4`)
- `02014R0269-20240103.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20240103 (4,058,674 bytes, sha256 `5172f4d8e59fc4ece814059e9ca055704a072cb1ee2bc94110c5636b11932774`)
- `02014R0269-20240223.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20240223 (4,523,723 bytes, sha256 `caa642d187ba3e24b5eb8ba3df9baff684a5ec71212d66fed79adb59b497913b`)
- `02014R0269-20240314.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20240314 (4,558,349 bytes, sha256 `7d7c21bb5506364b92ec845f76942a991a122f66f9da77313c51bb192cc14b5b`)
- `02014R0269-20240527.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20240527 (4,569,424 bytes, sha256 `db0c2452975ba9bf584b1a1a7a8eb20253a50b01bd04ba8d4bf044834b7b0848`)
- `02014R0269-20240628.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20240628 (4,883,839 bytes, sha256 `f9a919b2d36157e1bf73c7f29bcd885c7a9f591f25eab1f62e771b86d942468c`)
- `02014R0269-20240914.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20240914 (4,940,707 bytes, sha256 `9670ada626c448199e44a2d78ff3f096aa88a920cdc409071a2c70f99c1a11b1`)
- `02014R0269-20241216.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20241216 (5,327,719 bytes, sha256 `82b38fc9712e5efd834c0c7ae3013da31aaaf58aea710791cd42b3353938fd3c`)
- `02014R0269-20250224.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20250224 (5,750,945 bytes, sha256 `5b899728a554979987dda1ead1b8b38e88c3b647eb105b1f3fb38f42db0f83ac`)
- `02014R0269-20250316.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20250316 (5,781,094 bytes, sha256 `2358fa013a10381ff6a9d86b1b08960614ee59a15999e66a07e44ef5ec60744e`)
- `02014R0269-20250515.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20250515 (5,784,461 bytes, sha256 `7c627e037fe34af4cb18701f2bd151e557a54325d221d42ff2bcacfb034ee45b`)
- `02014R0269-20250520.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20250520 (6,345,862 bytes, sha256 `bec3813c4f3aebf40fdc5f1dd51c5a7071e19c15f49bc87c5f289def974a5ffd`)
- `02014R0269-20250719.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20250719 (6,711,422 bytes, sha256 `2c5e561b075b3b6ae39423d345b9bdb79721a27232c36c8ea04b51be361dc6e6`)
- `02014R0269-20250916.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20250916 (6,781,352 bytes, sha256 `bc62e8538c62d3b5bfae3e0cb7fe949f43ebb0d129a1619bcd8e520869bdad7d`)
- `02014R0269-20251023.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20251023 (7,097,236 bytes, sha256 `09a03b51e0000351b28cb819ef8f658b88ec9f2aaea41a982df9284ef957fefa`)
- `02014R0269-20251215.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20251215 (7,117,510 bytes, sha256 `d1de9745ba6d90e0ebf95e51010b7ec73d5a847fbe108e0d645e2f72f3e18103`)
- `02014R0269-20260316.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20260316 (7,237,400 bytes, sha256 `b53c6ad5020c5d53b829d6f77782f276495c6843573cb3bef4e8d4f7f2a1a25d`)
- `02014R0269-20260423.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20260423 (7,690,690 bytes, sha256 `d0bf94db4e4e8d1cb93ff25a96c867717bfbb4a6e567d730a7cb5146ac8df720`)
- `02014R0269-20260511.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20260511 (7,757,987 bytes, sha256 `6dc502dc5b6be02716c6614e2adbc77737fed3ca793388b46d4cc081d9c20409`)
- `02014R0269-20260615.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20260615 (7,882,230 bytes, sha256 `1c3cea3506481fc5a50b576b0c1524717e700c02ccd1252e1002aa90da49e6a4`)
- `02014R0269-20260717.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20260717 (7,904,992 bytes, sha256 `a2046778df5c91fbfb699f0e1410e881bbf1123544a09829f5403c3f72871aa5`)
- `02014R0269-20260807.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20260807 (8,439,050 bytes, sha256 `2e60314014f3d2cf4a72d7261a5b1e0c337b610c825162f408f10a32669d7bee`)
- `02014R0269-20260928.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20260928 (8,576,116 bytes, sha256 `22f79658785da57d06e2deb3abbe84381a16a634113be49054f8e7e2b8d65d84`)
- `02014R0269-20261012.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20261012 (12,079,930 bytes, sha256 `8c7d44d8cbac193cb3d735f4c57c2ebd4230061671f6e2b5db6f9bba4d6ed4da`)
- `02014R0269-20261015.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20261015 (12,107,896 bytes, sha256 `e599fa3c5eb9945940c87600204b980073ad645b9486a0daea844ce50f331c27`)
- `02014R0269-20261116.xhtml`: https://publications.europa.eu/resource/celex/02014R0269-20261116 (12,385,533 bytes, sha256 `755b53f29b76c5e52d5566093da151c49d2d60f9c81cfdeb04e56a7661650f49`)

### 2. Council Regulation (EU) 2021/821 (dual-use regulation, recast): 8 files, 2022-01-07 to 2026-09-21 consolidated, plus the original act

All consolidated versions CELLAR lists except the first (02021R0821-20210611), which returns 404 in every format; the original
act as published in the OJ (CELEX 32021R0821, in force 9 Sep 2021) is saved instead. Annex I defines the dual-use items that
Art. 2 of 833/2014 and Part A of its Annex VII refer to (control numbers, no HS codes; Annex VII Part B, since Oct 2022, lists CN codes and is parsed by clean_eu_sanctions.py, rule B6).

- `02021R0821-20220107.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20220107 (2,720,542 bytes, sha256 `bcd979129be38e58da7c2f5c5327b1e834881582b6b58673ff801085a6d9bd14`)
- `02021R0821-20220505.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20220505 (2,722,339 bytes, sha256 `fe926f79c22cc16975af0e3d7b7e3a12a2f2e04fc09e86ae5b0b40722241aa14`)
- `02021R0821-20230112.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20230112 (3,024,561 bytes, sha256 `eb057385de75d112eb8019bcb1d1a94836e1d926cafc993b64518ead1d7f3bd4`)
- `02021R0821-20230526.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20230526 (3,027,149 bytes, sha256 `00c79f13baf7fbfdfaf2327c0e58c8f6b4e5423abaaaed5a8932ddd8265e5ae5`)
- `02021R0821-20231216.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20231216 (3,044,161 bytes, sha256 `57c18708d6af5affd7aee52f2dd8708ba5d9bd6f1b083cdc2f6838a70f8475ef`)
- `02021R0821-20241108.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20241108 (3,096,307 bytes, sha256 `75ca66f2f62869b0aa3534b35fd4aa58852c465fe83c58f8175c0403be695c29`)
- `02021R0821-20251115.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20251115 (3,230,574 bytes, sha256 `6688509e40869c71fba495769f1af4315ee9e611f45598e632e0f381e6c1a597`)
- `02021R0821-20260921.xhtml`: https://publications.europa.eu/resource/celex/02021R0821-20260921 (3,231,736 bytes, sha256 `d29358c49f93a8672f10d1a32ae561a6a83934ab2a130652be29abba7ce6f1ea`)
- `32021R0821.xhtml`: https://publications.europa.eu/resource/celex/32021R0821 (5,914,063 bytes, sha256 `ad3e6c91e5dbdaeb3aaa56b0c7403f9817b76d5a1b55c6b29ef495a5c1858360`)

Predecessor Council Regulation (EC) No 428/2009: the consolidation of 2021-01-01 (in force until the recast applied on
9 Sep 2021) and the later consolidation 2021-10-07 that CELLAR also lists.

- `02009R0428-20210101.xhtml`: https://publications.europa.eu/resource/celex/02009R0428-20210101 (5,370,877 bytes, sha256 `a24f1bf71646fe5fc3cf0cb8bb7611b5e74af057c4e81a197abae2b6b36c82bd`)
- `02009R0428-20211007.xhtml`: https://publications.europa.eu/resource/celex/02009R0428-20211007 (5,709,544 bytes, sha256 `b82aee8ca5825d7155a2157bf59c95969269ce265e47beac83266b0add311dcd`)

### 3. Crimea/Sevastopol and non-government-controlled areas: latest consolidated versions only

Council Regulation (EU) No 692/2014 (Crimea and Sevastopol) and Council Regulation (EU) 2022/263 (non-government-controlled
areas of the Donetsk, Kherson, Luhansk and Zaporizhzhia oblasts). The latest consolidation CELLAR lists for each is 2025-02-25.
Other versions listed: 692/2014 2014-07-31, 2014-12-20, 2022-10-06, 2024-09-13; 2022/263 2022-02-23, 2022-04-14,
2022-10-07, 2024-09-13 (not downloaded).

- `02014R0692-20250225.xhtml`: https://publications.europa.eu/resource/celex/02014R0692-20250225 (188,834 bytes, sha256 `50062e4ab0a315810df7aa1c223723cd21acb824c8a142ad02254dec4637c511`)
- `02022R0263-20250225.xhtml`: https://publications.europa.eu/resource/celex/02022R0263-20250225 (194,569 bytes, sha256 `f119b89f8fd53b686dc6d9be714fe07d3150ddbfeb892851588f5e3eeb621770`)

### 4. Council Regulation (EC) No 765/2006 (Belarus): 22 files, 2021-12-02 to 2026-10-15

All consolidated versions from 2022 on, plus the 2021-12-02 version (the text in force on 1 Jan 2022) as a baseline.

- `02006R0765-20211202.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20211202 (589,842 bytes, sha256 `b67ba92beb276f318e9ea36ba4a14c33a9ea60b36b46eacb5732de33e8f56e1d`)
- `02006R0765-20220219.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20220219 (615,823 bytes, sha256 `272e014ff6301c40c6e079a62ee7b2f832b97c9db3ef2ab86db25b1bcfc68408`)
- `02006R0765-20220310.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20220310 (4,833,288 bytes, sha256 `d4cce0e6ac053461908b58ac0a6c5946117bc262090f95b051f9d2fed585d560`)
- `02006R0765-20220413.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20220413 (4,839,263 bytes, sha256 `0f5cc83990181f47f3ee5e0e3eeb9b5205d4651e9f4c975a210456b7a0caa485`)
- `02006R0765-20220604.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20220604 (4,884,816 bytes, sha256 `707214bcf6325f787a9282ce8cb2f992c62f6f98f892ebcc0a59952338d4b398`)
- `02006R0765-20220720.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20220720 (4,887,079 bytes, sha256 `aaa8a0b3c932dd453d589a985c77518eac540521ce524170b6445c3631cfab38`)
- `02006R0765-20230228.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20230228 (4,906,690 bytes, sha256 `b45dafeef616eb5aebe74101c16ecbd28782bd79c476296d944d9a4bc1e7daab`)
- `02006R0765-20230805.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20230805 (5,222,063 bytes, sha256 `86e588a5434ad04037f07cfa071b580647b2c2f435af863f70725975ad21419f`)
- `02006R0765-20240228.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20240228 (5,237,438 bytes, sha256 `e6a31afa53923dda6af2b03551f0ce0cc907b9388f7742c997d5091b15781128`)
- `02006R0765-20240701.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20240701 (8,997,912 bytes, sha256 `74783b1202882d08dd4cc1e2062c3f0e6126e8850393aaa7fb43fa42e1b9d5f1`)
- `02006R0765-20240805.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20240805 (9,055,614 bytes, sha256 `b7a76f03ee4b06f33301819e1828db61a488db9524a7dc81b192d6f46bfffc07`)
- `02006R0765-20240913.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20240913 (9,061,077 bytes, sha256 `3f65f71e48e72b540f6d610d8e39e5442ae5d3c41b235e54a53777c21e2da2c7`)
- `02006R0765-20241216.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20241216 (9,117,967 bytes, sha256 `5646f650bc3f101e0f29188a8b672e143fa0ae5fbb48eb9b0a309a52236ce910`)
- `02006R0765-20250226.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20250226 (9,369,356 bytes, sha256 `8afc88dd93182dad0f428fec851c3e9e7d725abd9eccf49020367a365c291316`)
- `02006R0765-20250327.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20250327 (9,437,017 bytes, sha256 `f60395be941669710007c8d80174ce3054496a8c8a886aff9d0ebff50933325d`)
- `02006R0765-20250720.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20250720 (9,501,431 bytes, sha256 `516224afc0860ef7ed2bd04bb0fc172f54c8f9dd0486d55484585e54535813d4`)
- `02006R0765-20251024.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20251024 (9,548,006 bytes, sha256 `8e8037de587533e09e836d3314e182b57d1d28058d12a9604564636543031846`)
- `02006R0765-20251217.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20251217 (9,554,142 bytes, sha256 `03d4336640a71c83f38602c5be574389350125ed61e8bc2aae3e3b5d76bb7aef`)
- `02006R0765-20260227.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20260227 (9,581,288 bytes, sha256 `3cc73754e66abcb8e92035f6d205fcec243e39e6fdb224e0be14dc08a1cddc9d`)
- `02006R0765-20260424.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20260424 (9,685,748 bytes, sha256 `8a3703892f061e0848247fa825c067fdc55423b4e178c7689a39cc6eb97be506`)
- `02006R0765-20260724.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20260724 (9,774,912 bytes, sha256 `91666a0d45373f6a318f0f9810e02f2ff4c7888727dbd1619c99183b8e3dbb88`)
- `02006R0765-20261015.xhtml`: https://publications.europa.eu/resource/celex/02006R0765-20261015 (9,769,815 bytes, sha256 `5279caf82efc6696041a10af6c0bbee379904a7c56a16532a662ada67f5f539a`)

### 5. Common High Priority Items list (CHPL), European Commission

- `chpl/chpl_current_2024-02-22.pdf`: https://finance.ec.europa.eu/document/download/5a2494db-d874-4e2b-bf2a-ec5a191d2dc0_en?filename=list-common-high-priority-items_en.pdf (180,410 bytes, sha256 `8c4bc8dbf0faa4573116395a3a84fa1aae66bf672a2910cbb282e9667c5d51f8`)

The list as last updated on 22 Feb 2024 (HS6 codes in tiers 1, 2, 3A, 3B, 4A, 4B; the 2024 update added five CNC machine-tool
codes to tier 4B). The Commission page offers only the current version. The version history (from the UK copy of the same list,
see data/raw/uk_sanctions/uk_chpl_content_api.json): first published late May 2023, 7 codes added 14 Sep 2023, HS6 8529.90
corrected 21 Sep 2023, 5 codes added to tier 4B 22 Feb 2024.

## Access quirks

- CELLAR needs `Accept-Language: eng` in addition to `Accept: application/xhtml+xml`; without it the server answers 400
  "Invalid content type CONTENT_STREAM ... without language".
- The SPARQL queries are slow (one took over a minute).
- 02021R0821-20210611 returns 404 (xhtml, html and pdf); the original act 32021R0821 is the substitute.
- Older CHPL versions: guessed finance.ec.europa.eu/system/files/2023-xx/ URLs either redirect to the current file or return
  429 (rate limit); the Wayback Machine was offline on 2 Dec 2026. Earlier versions not obtained.
