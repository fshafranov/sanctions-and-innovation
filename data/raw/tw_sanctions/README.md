---
dataset: tw_sanctions
collection_type: acquisition
provider: Taiwan (ROC). Ministry of Economic Affairs (MOEA), International Trade Administration (貿易署, formerly Bureau of Foreign Trade), and the Executive Yuan Gazette; all files retrieved from Internet Archive Wayback Machine captures of the official URLs (secondary copy, see Access quirks)
url: https://www.trade.gov.tw/Pages/List.aspx?nodeID=4600 (list page); https://gazette.nat.gov.tw/ ; captures at https://web.archive.org/
date_retrieved: 2026-12-02
license: government announcements and gazette not protected by copyright (ROC Copyright Act art. 9); trade.gov.tw content under the Open Government Data License where applicable
format: PDF, HTML
years: 2022-04-06 to 2024-12-04 (latest version found; no later amendment found)
geography: Taiwan (exporter); target countries Russia and Belarus
unit: version of the High-Tech Commodities List for Exportation to Russia and Belarus; Part 1 items by ECCN, Part 2 items by HS 6-digit code
codebook: Part 2 entries: HS code (xxxx.xx, 6-digit) and Chinese description, grouped by CHPL tier and further groups (machine tools etc.)
script: none (manual download by Claude, 2 Dec 2026)
---

# tw_sanctions

## Description

Taiwan bans (licence required, denied in principle) exports to Russia and Belarus of goods on the
輸往俄羅斯及白俄羅斯高科技貨品清單, part of the MOEA announcement 戰略性高科技貨品種類、特定戰略性高科技貨品種類及輸出管制地區.
Versions: 2022-04-06 (Russia, ECCN categories 3-9), 2022-05-06 (Belarus added), 2023-01-04 (categories 0-2 added),
2024-01-25 (45 HS-6 CHPL items), 2024-03-08 (77 machine-tool HS codes), 2024-06-14 (nitrocellulose 3912.20),
2024-12-04 (5 more HS codes). Dates are announcement (in-force) dates from the announcement pages included here.
Before 2024 the list has no HS codes (ECCN/spec only). Taiwan has no import bans on Russian goods (none found).

### Files

- `gazette_eg030206_20241105_announcement_Eg.htm`
  - source: https://gazette.nat.gov.tw/EG_FileManager/eguploadpub/eg030206/ch04/type1/gov31/num5/Eg.htm via https://web.archive.org/web/20241112095459id_/
  - size: 6,687 bytes; sha256 `e616e98508d1e1701c2bcf031d6872a451d453ec77dac8c69c4d6245a0994955`
  - Chinese. HTML version of the same gazette announcement.
- `gazette_eg030206_20241105_announcement_Eg.pdf`
  - source: https://gazette.nat.gov.tw/EG_FileManager/eguploadpub/eg030206/ch04/type1/gov31/num5/Eg.pdf via https://web.archive.org/web/20250401153110id_/
  - size: 132,624 bytes; sha256 `020208bd632a9e422855c597deabe7879d0f2b6869d49b80e057166841f95e04`
  - Chinese. Executive Yuan Gazette text of the MOEA announcement of 5 Nov 2024 amending the list, in force 4 Dec 2024. 1 p.
- `gazette_eg030206_20241105_list_BB.pdf`
  - source: https://gazette.nat.gov.tw/EG_FileManager/eguploadpub/eg030206/ch04/type1/gov31/num5/images/BB.pdf via https://web.archive.org/web/20241105105001id_/
  - size: 1,076,780 bytes; sha256 `e5058c6c1f692b113bd673d5f02378da16579bb44b279d70eb9c7b877ff851db`
  - Chinese. The same list (in force 4 Dec 2024) as published in the Executive Yuan Gazette vol. 30 no. 206 (5 Nov 2024). Identical sha256 to the trade.gov.tw file.
- `trade_20220406_High-Tech_Commodities_List_for_Exportation_to_Russia_EN_File3F49C42E5FF147E0.pdf`
  - source: https://www.trade.gov.tw/App_Ashx/File.ashx?FileID=3F49C42E5FF147E0 via https://web.archive.org/web/20220818022123id_/
  - size: 762,923 bytes; sha256 `4703e83b5e841e9ddb2a99dd29062af7d42521fb25d7c5e124c7a81eed3cddd4`
  - English. "High-Tech Commodities List for Exportation to Russia", attachment to MOEA announcement 經貿字第11104601450號 of 6 Apr 2022 (in force the same day). Wassenaar categories 3-9 by ECCN (e.g. 3A991); no HS codes. 36 pp.
- `trade_20230104_announcement_File0D460D23D0115A11.pdf`
  - source: https://www.trade.gov.tw/App_Ashx/File.ashx?FileID=0D460D23D0115A11 via https://web.archive.org/web/20230604193633id_/
  - size: 490,250 bytes; sha256 `ad8e9768dae3eac2f332ff4734bff21e7bde804d168ac41014d27c6224978dbb`
  - Chinese. MOEA announcement 經貿字第11140106300號 of 4 Jan 2023 (in force the same day) adding Wassenaar categories 0-2 to the Russia/Belarus list. Scanned, no text layer; no codes.
- `trade_PageFile742117_High-Tech_Commodities_List_for_Exportation_to_Russia_and_Belarus_EN_wb20240304.pdf`
  - source: https://www.trade.gov.tw/Files/PageFile/742117/High-Tech%20Commodities%20List%20for%20Exportation%20to%20Russia%20and%20Belarus.pdf via https://web.archive.org/web/20240304175121id_/
  - size: 763,531 bytes; sha256 `d772e133fae80f1ed0917b005adfc93153d9a5a423e704edb315e3cacc94489a`
  - English. "High-Tech Commodities List for Exportation to Russia and Belarus", the 6 May 2022 version (Belarus added; categories 3-9 by ECCN; no HS codes). Same file still captured unchanged in May 2026 (same Wayback digest). 36 pp.
- `trade_PageFile784625_list_ZH_20240530_784625fcts320240530111912.pdf`
  - source: https://www.trade.gov.tw/Files/PageFile/784625/784625fcts320240530111912.pdf via https://web.archive.org/web/20240603033357id_/
  - size: 1,055,994 bytes; sha256 `794b963baf577f45ea78c012e76fe12101384e7155be7efb50f08dbfc7232b99`
  - Chinese. 輸往俄羅斯及白俄羅斯高科技貨品清單, version uploaded 30 May 2024 and in force 14 Jun 2024 (nitrocellulose 3912.20 added). Part 1: ECCN items, categories 0-9; Part 2: HS-based items (Common High Priority List tiers, machine tools 8456-8466 etc.), 119 distinct HS 6-digit codes written xxxx.xx. Cumulative, so it also contains the HS items of 25 Jan 2024 (45 CHPL items) and 8 Mar 2024 (77 machine-tool codes). 62 pp.
- `trade_PageFile784625_list_ZH_20241105_784625d02zh20241105172011.pdf`
  - source: https://www.trade.gov.tw/Files/PageFile/784625/784625d02zh20241105172011.pdf via https://web.archive.org/web/20250110201913id_/
  - size: 1,076,780 bytes; sha256 `e5058c6c1f692b113bd673d5f02378da16579bb44b279d70eb9c7b877ff851db`
  - Chinese. Same list, version uploaded 5 Nov 2024 and in force 4 Dec 2024 (adds 3912.12, 3912.31, 3912.90, 8466.93, 8501.10). 124 distinct HS 6-digit codes in Part 2. Still the file served on the trade.gov.tw list page in April 2026 (Wayback revisit), so it appears to be the current version. Byte-identical to gazette_eg030206_20241105_list_BB.pdf. 62 pp.
- `trade_page_20220406_nodeID39_pid740505_wb20220514210801.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=39&pid=740505 via Wayback 20220514210801
  - size: 92,909 bytes; sha256 `10354f3957709655dbafdac560757da797423e37f69f416b36ea22b099364977`
  - Chinese. Announcement page, 6 Apr 2022: Russia high-tech list added, in force immediately (經貿字第11104601450號). Lists attachment FileIDs.
- `trade_page_20220406_nodeID4599_pid740243_wb20250707202753.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=4599&pid=740243 via Wayback 20250707202753
  - size: 96,283 bytes; sha256 `933e47eac7b207cd4690b866a3b69ddba5224a03b2714c3fa9dff9e6cc7f20d3`
  - Chinese. Same 6 Apr 2022 announcement under the high-tech section, with full text.
- `trade_page_20220506_nodeID4599_pid742121_wb20220602132259.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=4599&pid=742121 via Wayback 20220602132259
  - size: 86,291 bytes; sha256 `191e3649d6f67899139baedcac0e79fe53fa082d8f37478a49bc7a0554d9acbe`
  - Chinese. Announcement of 6 May 2022: list renamed to Russia and Belarus (Belarus added), in force immediately.
- `trade_page_20230104_nodeID39_pid755244_wb20251116111344.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=39&pid=755244 via Wayback 20251116111344
  - size: 102,171 bytes; sha256 `cfc76f0961499498556bd2366e3cada81c54a74ebcbfc27d5d2fe8681bca0a33`
  - Chinese. Announcement of 4 Jan 2023 (經貿字第11140106300號): categories 0-2 added, in force immediately.
- `trade_page_20230104_nodeID4599_pid755261_wb20250707202753.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=4599&pid=755261 via Wayback 20250707202753
  - size: 96,618 bytes; sha256 `02a2caf5106067d5876704581563a220344d88660f3bcb31ed0b78c0f7ce4fce`
  - Chinese. Same 4 Jan 2023 announcement under the high-tech section.
- `trade_page_20231226_nodeID4599_pid775866_wb20250807064710.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=4599&pid=775866 via Wayback 20250807064710
  - size: 96,886 bytes; sha256 `c4064273f7ce65f84db8cb36c9ce85311460a728bea7cd6294ab867b3287eaa7`
  - Chinese. Announcement of 26 Dec 2023: HS-6-based control items added (CHPL), in force 25 Jan 2024.
- `trade_page_20240207_nodeID4599_pid778191_wb20250807063538.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=4599&pid=778191 via Wayback 20250807063538
  - size: 96,496 bytes; sha256 `4d8aaf24346a9f3b49463c6e88c9b1910c47212a55a8f4c2764044093b2744d3`
  - Chinese. Announcement of 7 Feb 2024: 77 machine-tool HS codes added, in force 8 Mar 2024.
- `trade_page_20240530_nodeID4599_pid784624_wb20250807063734.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=4599&pid=784624 via Wayback 20250807063734
  - size: 96,573 bytes; sha256 `bfa4a776b6dce726c43cc1615d761a92a63916efb3559903d40781cff3f43fa7`
  - Chinese. Announcement of 30 May 2024: nitrocellulose HS code added, in force 14 Jun 2024.
- `trade_press_20231226_nodeID40_pid775880_wb20240423073420.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=40&pid=775880 via Wayback 20240423073420
  - size: 93,648 bytes; sha256 `e192aa0a1381c1588f4253c56d6ce91f2e17fb7ac4664a28f38a12f773de2e3b`
  - Chinese. MOEA press release of 26 Dec 2023: 45 HS-code items (Common High Priority List) controlled from 25 Jan 2024.
- `trade_press_20241105_nodeID40_pid792781_wb20261029111802.html`
  - source: https://www.trade.gov.tw/Pages/Detail.aspx?nodeID=40&pid=792781 via Wayback 20261029111802
  - size: 98,493 bytes; sha256 `0100cd3d94c05aaaa20edcb69c54aaaa23fed5f77b84791bccb709b5a3a4a0e0`
  - Chinese. MOEA press release of 5 Nov 2024: 5 HS codes added (391212, 391231, 391290, 846693, 850110), in force 4 Dec 2024; links the gazette files.

## Access quirks

- All official Taiwanese sources refused access from here: trade.gov.tw answered HTTP 403 "FORBIDDEN" (HiNet CDN rule) to
  every request incl. the home page; moea.gov.tw / law.moea.gov.tw returned a Cloudflare block page; gazette.nat.gov.tw
  returned HTTP 521; customs.gov.tw and portal.sw.nat.gov.tw did not connect. Probably geographic or network blocking.
  Therefore every file here is a Wayback Machine capture of the official URL, fetched raw with the `id_` flag (original bytes as
  archived, no Wayback rewriting; HTML pages archived gzip-compressed were stored decompressed). The capture timestamp is in
  the source line. These are secondary copies; verify against trade.gov.tw from a Taiwanese network if needed.
- Not obtained (not archived): the Chinese list PDFs attached to the announcements of 6 Apr 2022, 6 May 2022,
  4 Jan 2023, 26 Dec 2023 (in force 25 Jan 2024) and 7 Feb 2024 (in force 8 Mar 2024), and the announcement PDFs except
  4 Jan 2023. The two ECCN-only English lists stand in for 2022, and the cumulative June 2024 list contains the Jan/Mar 2024
  HS items (dates of entry inferred from the announcements). The 45-item CHPL list page (List.aspx?nodeID=4600) was not archived.
- The official MOEA law database (law.moea.gov.tw, e.g. GL001290, GL001639) holds the announcements but was blocked.
