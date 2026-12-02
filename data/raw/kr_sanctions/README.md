---
dataset: kr_sanctions
collection_type: acquisition
provider: Republic of Korea. Ministry of Trade, Industry and Energy (MOTIE; since 2025 renamed Ministry of Trade and Industry / 산업통상부, site motir.go.kr), Public Notice on Trade of Strategic Items (전략물자수출입고시) via the Ministry of Government Legislation's National Law Information Center (law.go.kr)
url: https://www.law.go.kr/행정규칙/전략물자수출입고시 (admRulId 33993); https://www.motir.go.kr/kor/article/ATCL3f49a5a8c
date_retrieved: 2026-12-02
license: Korean statutes and administrative rules are not protected by copyright (Copyright Act art. 7); government press releases under KOGL (공공누리) type 1 where marked
format: HWP/HWPX and PDF (annexes), HTML (notice text), PDF (press releases)
years: 2021-12-02 (baseline) to 2026-09-01 (latest version); measures from 28 Feb 2022 onward
geography: Republic of Korea (exporter); target countries Russia and Belarus
unit: version of the public notice (one set of files per version in force from a given date); items in Annex 2-2, Russia/Belarus part, from 2024 identified by HS 6-digit code
codebook: Annex 2-2 columns: 번호 (item no.), 대상품목 (item), 상세사양 (specification), Description (English), HS code, 수출지역 (destination: 러시아, 벨라루스 ...). General note 3: where an HS code is given, the HS code alone decides coverage.
script: none (manual download by Claude, 2 Dec 2026)
---

# kr_sanctions

## Description

Korea implements its Russia/Belarus export controls in the Public Notice on Trade of Strategic Items. Strategic
(Wassenaar etc.) items were denied for Russia from 28 Feb 2022 (press release 20220228); non-strategic items are
listed in Annex 2-2 (상황허가 대상품목, items needing a catch-all licence, denied in principle for Russia/Belarus):
57 items from 26 Mar 2022, 798 from 24 Apr 2023, 1,159 from 24 Feb 2024 (switch to HS 6-digit codes), 1,402 from
9 Sep 2024. Each law.go.kr version of the notice since Dec 2021 is here: Annex 2-2 (HWP/HWPX, plus PDF where law.go.kr
has one), Annex 24 (Russia/Belarus licensing guideline, from 2024), the notice text and the amendment text.
Press releases give the announced counts and dates.

### Files

- `lawgokr_20211202_notice2021-202_amendtext_admRulSeq2100000206759.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000206759&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 2,416 bytes; sha256 `1a4805b54d8f120e4b48c8233b25fca73e720afaf2a8e9466549314ecde1c6ac`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2021-202: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20211202_notice2021-202_annex2-2_fl110402225.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=110402225&bylClsCd=200201
  - size: 79,360 bytes; sha256 `5b4d4b0dd3cfd3adc73bff565f6d8f60e29ed63719c5e9da21545a8851b615a8`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2021-202, in force 2021-12-02. pre-war baseline (no Russia list). Format HWP (Hangul word processor). HS codes: none (spec/description-based).
- `lawgokr_20211202_notice2021-202_body_admRulSeq2100000206759.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000206759&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 300,234 bytes; sha256 `0864679b1420035cac882dfc860ce18db34b28a4cf0d81d7b73aa9db711f68e7`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2021-202, in force 2021-12-02, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20220326_notice2022-53_amendtext_admRulSeq2100000210042.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000210042&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,750 bytes; sha256 `d344360f1b30147552c96ffdef9f29328d2e9b744ad47f88fbd8da3dcdab0b61`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2022-53: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20220326_notice2022-53_annex2-2_fl114308477.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=114308477&bylClsCd=200201
  - size: 155,648 bytes; sha256 `d22fa6ff01722944bac29dd36ab6f9ad601a3234846737c05df54239e08071c6`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2022-53, in force 2022-03-26. Russia/Belarus part: 57 non-strategic items (in force 26 Mar 2022). Format HWP (Hangul word processor). HS codes: none (spec/description-based).
- `lawgokr_20220326_notice2022-53_body_admRulSeq2100000210042.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000210042&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 301,249 bytes; sha256 `cf8d0df34fbe3da2175ec5edf94398d30e5674a97123fe3a30a7d77e751b6c7f`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2022-53, in force 2022-03-26, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20230324_notice2022-224_amendtext_admRulSeq2100000216954.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000216954&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,948 bytes; sha256 `679764ff46671fd9934ab113ab8aae6059aab8b5f01f44db51d9d82014f08b53`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2022-224: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20230324_notice2022-224_annex2-2_fl122759121.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=122759121&bylClsCd=200201
  - size: 149,504 bytes; sha256 `6275b0aa7c6995eb07af3287a26b49e427aac6b2849d6555d67637f6aa0c2d0d`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2022-224, in force 2023-03-24. Russia/Belarus item count not checked (HWP only). Format HWP (Hangul word processor). HS codes: none (spec/description-based).
- `lawgokr_20230324_notice2022-224_body_admRulSeq2100000216954.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000216954&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 302,379 bytes; sha256 `f9bf52dad2787136f86e1b4eab0ef1ba0963708c24c434d074aa6d112878420f`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2022-224, in force 2023-03-24, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20230424_notice2023-75_amendtext_admRulSeq2100000222360.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000222360&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,647 bytes; sha256 `47ade3f4a9469765a3f8d158277c3b95e0d63a3ffd1198a4c2be052a3e3e086c`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2023-75: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20230424_notice2023-75_annex2-2_fl129145777.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=129145777&bylClsCd=200201
  - size: 493,568 bytes; sha256 `4de01f73dc622421d5edb7a64fc59c9cc257789e03e2deb8933cf5986f392cb5`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2023-75, in force 2023-04-24. Russia/Belarus items expanded to 798 (press release 2023-04-24). Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20230424_notice2023-75_annex2-2_fl129146147.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=129146147&bylClsCd=200201
  - size: 2,174,952 bytes; sha256 `7fd82f9846ee0519326a720156db04b4716ad2ae4c6e48578a2debc239e923ae`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2023-75, in force 2023-04-24. Russia/Belarus items expanded to 798 (press release 2023-04-24). Format PDF (PDF). HS codes: none (spec/description-based).
- `lawgokr_20230424_notice2023-75_body_admRulSeq2100000222360.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000222360&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 325,108 bytes; sha256 `8fe05bf152affcdd8bcc9a46b743e0ab750ffba97b7739383c6b11a373e54a25`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2023-75, in force 2023-04-24, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20230428_notice2023-74_amendtext_admRulSeq2100000222358.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000222358&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 2,024 bytes; sha256 `bf3f3f2d7cc744c6a207dd2ce9f2de1d4852fa395fa5cab2f8b5eb59b5795de3`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2023-74: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20230428_notice2023-74_annex2-2_fl127412627.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=127412627&bylClsCd=200201
  - size: 493,056 bytes; sha256 `3ceb2771a884e3a7b46331fdda06a733b92ceaee0e0c22a51d6c55ae55573c48`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2023-74, in force 2023-04-28. Russia/Belarus item count not checked (HWP only); promulgated with the 2023-04-24 notice. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20230428_notice2023-74_body_admRulSeq2100000222358.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000222358&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 304,256 bytes; sha256 `1fc5ddeb4a20a40c4552ab4cf4a15e326420fa51a29a2758f0be601823066936`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2023-74, in force 2023-04-28, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20240224_notice2024-31_amendtext_admRulSeq2100000236528.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000236528&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,854 bytes; sha256 `06864d8509e40c249e07e3cec4597a7592661bc905670e5dcac118405a517fc0`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2024-31: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20240224_notice2024-31_annex2-2_fl138090611.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=138090611&bylClsCd=200201
  - size: 643,584 bytes; sha256 `98086c11f8ac251bc252275db952b594fdad20b0649d8c470b6f8c5861a4e471`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-31, in force 2024-02-24. expanded to 1,159 items (682 added); from this version general-industrial items are controlled by HS 6-digit code. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20240224_notice2024-31_annex2-2_fl138090993.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=138090993&bylClsCd=200201
  - size: 1,955,865 bytes; sha256 `8a0f4aba24a11fa98f34539ca2d4eb3d654beaaf173193f2feff74696a139a6d`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-31, in force 2024-02-24. expanded to 1,159 items (682 added); from this version general-industrial items are controlled by HS 6-digit code. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20240224_notice2024-31_annex24_fl138091321.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=138091321&bylClsCd=200201
  - size: 103,936 bytes; sha256 `236a96ef1152334099131ba15463324ffa6232c4639e01d05b170829c5bbcbd7`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-31, in force 2024-02-24. expanded to 1,159 items (682 added); from this version general-industrial items are controlled by HS 6-digit code. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20240224_notice2024-31_annex24_fl138091327.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=138091327&bylClsCd=200201
  - size: 146,688 bytes; sha256 `13b914147f5c106a96550da287177f98d3cf26f9b677124ae28fff116c64501d`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-31, in force 2024-02-24. expanded to 1,159 items (682 added); from this version general-industrial items are controlled by HS 6-digit code. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20240224_notice2024-31_body_admRulSeq2100000236528.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000236528&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 336,655 bytes; sha256 `b8e8bfcda1b841b3a97bd76fee768177614b083c4148e695b3eca9bf5dcdff05`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2024-31, in force 2024-02-24, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20240621_notice2024-103_amendtext_admRulSeq2100000242780.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000242780&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,818 bytes; sha256 `02e655f8064420a6260103ffa958c10572780ab32954a34d67e4857303ac34e9`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2024-103: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20240621_notice2024-103_annex2-2_fl141433711.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=141433711&bylClsCd=200201
  - size: 638,976 bytes; sha256 `c6d6b7f0d6a412f611fa5dc017f0579c9215cb6839bfa0c3d366cea8a12061f1`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-103, in force 2024-06-21. highest Russia/Belarus item no. 1,159. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20240621_notice2024-103_annex2-2_fl141434161.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=141434161&bylClsCd=200201
  - size: 1,894,761 bytes; sha256 `898d42cc671b421fc0e5ab74837e41afdf4b002263518a3521db7e2ec9c66e4c`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-103, in force 2024-06-21. highest Russia/Belarus item no. 1,159. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20240621_notice2024-103_annex24_fl141434485.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=141434485&bylClsCd=200201
  - size: 103,936 bytes; sha256 `1568c135cd299364c46382bcba3062960cc092fd9287b0ee9dc19da3a1c14f00`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-103, in force 2024-06-21. highest Russia/Belarus item no. 1,159. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20240621_notice2024-103_annex24_fl141434491.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=141434491&bylClsCd=200201
  - size: 154,283 bytes; sha256 `7b18ae2e232fb69496d1eafe2fcdd45aa2bee595a34bd39b2db0d73d2ac0f588`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-103, in force 2024-06-21. highest Russia/Belarus item no. 1,159. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20240621_notice2024-103_body_admRulSeq2100000242780.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000242780&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 338,432 bytes; sha256 `8f0d443e2c00de67c923464d88e25100b58684a30b5d0d2d3b75c48489f6b2d5`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2024-103, in force 2024-06-21, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20240909_notice2024-144_amendtext_admRulSeq2100000246820.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000246820&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,597 bytes; sha256 `630df4d76430fcd28e923505514c8b72ce58d95cec263769289a2444fd4622cb`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2024-144: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20240909_notice2024-144_annex2-2_fl144047887.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=144047887&bylClsCd=200201
  - size: 713,728 bytes; sha256 `92e983551fcc04bce7915fa208a07a5ba0a37082abaa5cea225f280243062204`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-144, in force 2024-09-09. expanded to 1,402 items (243 added, nos. 1160-1402). Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20240909_notice2024-144_annex2-2_fl144048423.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=144048423&bylClsCd=200201
  - size: 2,097,591 bytes; sha256 `2eb9b641fe2d7e807764b17ff6ca355975030cc0fe885c865e4f50dc24045df4`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-144, in force 2024-09-09. expanded to 1,402 items (243 added, nos. 1160-1402). Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20240909_notice2024-144_annex24_fl144048747.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=144048747&bylClsCd=200201
  - size: 57,344 bytes; sha256 `903bf08ca3e29cbd05fadb77ca0369175ce9b9acbad5ca0e093063fa96d10407`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-144, in force 2024-09-09. expanded to 1,402 items (243 added, nos. 1160-1402). Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20240909_notice2024-144_annex24_fl144048753.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=144048753&bylClsCd=200201
  - size: 154,109 bytes; sha256 `0c0d0855928039abd9dfbc06e9c372d366ecd1aff5c22805e587dba88f2daa03`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2024-144, in force 2024-09-09. expanded to 1,402 items (243 added, nos. 1160-1402). Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20240909_notice2024-144_body_admRulSeq2100000246820.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000246820&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 339,474 bytes; sha256 `089d464ede3ab6586cc9536c86a7dfce544cef71b49166de8539ef5eaed4c64a`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2024-144, in force 2024-09-09, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20250228_notice2025-20_amendtext_admRulSeq2100000254982.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000254982&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,760 bytes; sha256 `de9fd0a27e7819188d028bd7d744e3048ee001c36d80cea65ef6244d0949660b`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2025-20: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20250228_notice2025-20_annex2-2_fl151040883.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=151040883&bylClsCd=200201
  - size: 713,728 bytes; sha256 `92e983551fcc04bce7915fa208a07a5ba0a37082abaa5cea225f280243062204`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-20, in force 2025-02-28. highest Russia/Belarus item no. 1,402; per the press release of 2025-02-24 a licence exemption for medical devices was added. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20250228_notice2025-20_annex2-2_fl151041419.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=151041419&bylClsCd=200201
  - size: 2,203,021 bytes; sha256 `af44611ea9f3d0b42bee289d72dfe35f7f6a96e024195d3244c574b8245e89de`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-20, in force 2025-02-28. highest Russia/Belarus item no. 1,402; per the press release of 2025-02-24 a licence exemption for medical devices was added. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20250228_notice2025-20_annex24_fl151041765.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=151041765&bylClsCd=200201
  - size: 53,760 bytes; sha256 `6671b3ad361fd0c4fb2938d783c16bea49c5934d6fd195ef179184afca7fd566`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-20, in force 2025-02-28. highest Russia/Belarus item no. 1,402; per the press release of 2025-02-24 a licence exemption for medical devices was added. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20250228_notice2025-20_annex24_fl151041771.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=151041771&bylClsCd=200201
  - size: 228,163 bytes; sha256 `f8b844792650bb44f71ba2c2692047fd4203fe5df3510710909bfb53b3ae2efe`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-20, in force 2025-02-28. highest Russia/Belarus item no. 1,402; per the press release of 2025-02-24 a licence exemption for medical devices was added. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20250228_notice2025-20_body_admRulSeq2100000254982.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000254982&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 354,172 bytes; sha256 `3d44a37a42487c530f0fbae63c6110ac8efcbe987cb2a8679c1aeb24f2d99c21`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2025-20, in force 2025-02-28, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20251231_notice2025-37_amendtext_admRulSeq2100000270104.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000270104&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 1,317 bytes; sha256 `9f77a42959d146ff3170bd2c85912a2ef7724694d7383317462dad7fbde55035`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2025-37: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20251231_notice2025-37_annex2-2_fl160651349.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=160651349&bylClsCd=200201
  - size: 717,312 bytes; sha256 `bd8f7b31e398830ea45511b4535e6f0aa2a4d4253f75a5d739c1b2b111132684`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-37, in force 2025-12-31. highest Russia/Belarus item no. 1,402. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20251231_notice2025-37_annex2-2_fl160651885.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=160651885&bylClsCd=200201
  - size: 2,139,492 bytes; sha256 `30711aaba4348fc8cccf2420a89acf032afc54880d4b20118583e74cb1fcbc8a`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-37, in force 2025-12-31. highest Russia/Belarus item no. 1,402. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20251231_notice2025-37_annex24_fl160652207.hwp`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=160652207&bylClsCd=200201
  - size: 57,856 bytes; sha256 `6ef2531815f22aecc064a31e6e40787578af1c9c515ee6968b52420f61c36051`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-37, in force 2025-12-31. highest Russia/Belarus item no. 1,402. Format HWP (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20251231_notice2025-37_annex24_fl160652213.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=160652213&bylClsCd=200201
  - size: 167,635 bytes; sha256 `f277f559658340fd762e7237355fc67e32ff584e0b5b132855492c903ba2b33d`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2025-37, in force 2025-12-31. highest Russia/Belarus item no. 1,402. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20251231_notice2025-37_body_admRulSeq2100000270104.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000270104&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 361,410 bytes; sha256 `6f76f2a5a2b27d56668186306fa140d703a708bddc3874a77b9e1a7115814b54`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2025-37, in force 2025-12-31, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_20260901_notice2026-101_amendtext_admRulSeq2100000284150.html`
  - source: https://www.law.go.kr/LSW/admRulRvsInfoR.do (POST admRulSeq=2100000284150&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 5,795 bytes; sha256 `4125e04247b039d4d09aaed3b3b9d85da2f8d2fa5637b22dabfe1048fe9c1de1`
  - Korean. 제정·개정문 (amendment text as promulgated) of notice 2026-101: what was changed, incl. which annex items were added, with effective dates.
- `lawgokr_20260901_notice2026-101_annex2-2_fl169180603.hwpx`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=169180603&bylClsCd=200201
  - size: 582,822 bytes; sha256 `4adfc9d2c15b544d48a9846030db925ca01c4b67a6d4d552597875897b363c86`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2026-101, in force 2026-09-01. highest Russia/Belarus item no. 1,402; latest version as of 2 Dec 2026. Format HWPX (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20260901_notice2026-101_annex2-2_fl169181139.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=169181139&bylClsCd=200201
  - size: 2,105,380 bytes; sha256 `dca385749a59d7ee98d1087b9cf9c70185fa939405f35b7af3de3c78ed84ed89`
  - Korean (with English item descriptions from 2024). Annex 2-2 (별표 2의2, 상황허가 대상품목: list of items requiring a situational/catch-all licence; the Russia/Belarus part is the de facto export-ban list, licences being denied in principle) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2026-101, in force 2026-09-01. highest Russia/Belarus item no. 1,402; latest version as of 2 Dec 2026. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20260901_notice2026-101_annex24_fl169181453.hwpx`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=169181453&bylClsCd=200201
  - size: 14,324 bytes; sha256 `adbe0895c0d920126a0934910875288991222cc7bb180e6401670dc059a9314f`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2026-101, in force 2026-09-01. highest Russia/Belarus item no. 1,402; latest version as of 2 Dec 2026. Format HWPX (Hangul word processor). same content as the PDF of this version where one exists.
- `lawgokr_20260901_notice2026-101_annex24_fl169181459.pdf`
  - source: https://www.law.go.kr/LSW/flDownload.do?flSeq=169181459&bylClsCd=200201
  - size: 167,647 bytes; sha256 `09983fddf8a8ba31c8e062bfe586b687975404c7c7296393a9b318a242de7e51`
  - Korean (with English item descriptions from 2024). Annex 24 (별표 24, 국제사회 수출통제 공조를 위한 러시아, 벨라루스 허가 지침: licensing guideline for Russia/Belarus, incl. exceptions) of 전략물자수출입고시 (Public Notice on Trade of Strategic Items), MOTIE notice 2026-101, in force 2026-09-01. highest Russia/Belarus item no. 1,402; latest version as of 2 Dec 2026. Format PDF (PDF). HS codes: 6-digit, written xxxx.xx, in an "HS code" column for items 799 onward; ~1,150 distinct codes in the 2024-09 and later versions.
- `lawgokr_20260901_notice2026-101_body_admRulSeq2100000284150.html`
  - source: https://www.law.go.kr/LSW/admRulLsInfoR.do (POST admRulSeq=2100000284150&joTpYn=Y&languageType=KO&chrClsCd=010201)
  - size: 467,520 bytes; sha256 `7975c298533c3d3f3d5f78234abc0ad1c74e1e3998db551b08fdcc8c0ef65f15`
  - Korean. Full text (HTML fragment as served by law.go.kr) of 전략물자수출입고시, notice 2026-101, in force 2026-09-01, incl. articles on Russia/Belarus and the 부칙 (transitional provisions, effective dates). Annex contents are only linked, not inline.
- `lawgokr_revision_history_list.html`
  - source: https://www.law.go.kr/LSW/admRulHstListR.do (POST admRulSeq=2100000284150)
  - size: 8,628 bytes; sha256 `d704f43c5a744444f110fdeb4975b3cb590035120d74350948fc2a904dd94f2e`
  - Korean. law.go.kr revision history list of 전략물자수출입고시 (all versions since 2009 with notice numbers, promulgation and enforcement dates).
- `motir_press_20220228_bbs165358_1.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/1391d2d70cf06bc859af715540400d7f/9a9db098b587ee18b321c826f3707a49
  - size: 176,194 bytes; sha256 `89ad223f9ce0bd4d1ec4bfe3083b770791e1f4907ff0726194730d2d3dc6ac26`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/165358/view): (참고자료 14시엠바고)무역안보정책과, 산업통상자원부, 對러 수출통제 본격 동참 (2).
- `motir_press_20220308_bbs165382_2.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/201f63b371e4031dac29c47d2b1f0828/9a9db098b587ee18b321c826f3707a49
  - size: 274,468 bytes; sha256 `50ad21a45e8a42a105887966c8c43e883b4f304ed6ea51bb6cefa108412dfbd5`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/165382/view): (참고자료)무역안보정책과, 한국의 對러시아·벨라루스 FDPR 면제국 확정 관련 산업부-美상무부 공동성명 발표.
- `motir_press_20220324_bbs165431_3.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/45aa28ab23415aabb0f8e03c78b584db/9a9db098b587ee18b321c826f3707a49
  - size: 362,090 bytes; sha256 `2b4ed21bcd75b297eb217fdfb7fee69995a4decdf3da36db5829d4a8bef04a2d`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/165431/view): 0324(25조간)무역안보정책과, 대러시아, 벨라루스 비전략물자 품목·수출허가 가이드라인 설명회 개최.
- `motir_press_20230224_bbs166852_4.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/b06abbabef5290f41b38c338516772e2/9a9db098b587ee18b321c826f3707a49
  - size: 373,685 bytes; sha256 `88b0eed49e497736e2fb5b3f0e66d3f9905653d0cb2ac8305f6868cc8ff02a96`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/166852/view): (참고자료 24일(금) 15시엠바고)무역안보정책과, 전략물자 수출입고시 개정안 행정예고.
- `motir_press_20230424_bbs167113_5.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/46bdd3e1a7c4fee32d59b75deb9f6de0/9a9db098b587ee18b321c826f3707a49
  - size: 193,485 bytes; sha256 `3bd237e55ec74535afde9944d9308ead788a1faee3a52937b10d0c74e2d749b8`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/167113/view): 역안보정책과, 일본 화이트리스트 복원 및 대(對)러시아 수출통제 강화 「전략물자수출입고시」 개정안 공포·시행.
- `motir_press_20231226_bbs168405_6.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/b396d0bff1c27f9445aa39ba089ca3db/9a9db098b587ee18b321c826f3707a49
  - size: 349,934 bytes; sha256 `55a4b8b3325d005ce47641ce3e0912800c0cb7f83c62de96e61a22a21a169a12`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/168405/view): (참고자료)무역안보정책과, 제33차 전략물자 수출입고시 개정안 행정예고.
- `motir_press_20240220_bbs168632_7.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/66ab579c28cb8665f5194a05962bccb4/9a9db098b587ee18b321c826f3707a49
  - size: 377,174 bytes; sha256 `bc39d21f8a8fc31d14a506092a9d729dff821af749756a65882845c3e5dfc689`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/168632/view): 0220(21조간)무역안보정책과, 제33차 전략물자 수출입고시 시행.
- `motir_press_20240628_bbs169257_8.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/896db2fe82f553646a4748bcc55ed18c/9a9db098b587ee18b321c826f3707a49
  - size: 188,044 bytes; sha256 `a50b7bd9da6a0db9be7cbaf461256afa5b4808b8091f71358acf149f22baad10`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/169257/view): 고자료, 28일(금) 14시엠바고)무역안보정책과, 대(對) 러시아, 벨라루스 상황허가 대상품목 243개 추가.
- `motir_press_20240905_bbs169485_9.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/f0fa71f718e585ab7c0577520db7f37a/9a9db098b587ee18b321c826f3707a49
  - size: 207,132 bytes; sha256 `f681326a945699d97a28b32dabdb8f8ecf8c1b7998a393519681b21394c1f839`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/169485/view): 0905(6조간)무역안보정책과, 제35차 전략물자 수출입고시 및무허가수출 행정처분 부과지침 개정 시행.
- `motir_press_20241206_bbs169902_10.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/50687508577a2eef4bc927c3a0ebe6bc/9a9db098b587ee18b321c826f3707a49
  - size: 184,429 bytes; sha256 `2a173fbd8e9ae1f9489dffada1774a76e8dbc18870851d92427c050e582fd116`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/169902/view): (참고자료)무역안보정책과, 국제 수출통제 공조를 위한 「전략물자 수출입고시」 개정안 행정예고.
- `motir_press_20250224_bbs170186_11.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/2b7f359dbc89d151e17149559195e8c4/9a9db098b587ee18b321c826f3707a49
  - size: 280,658 bytes; sha256 `a87e1e4f48f25750d0f2ac51255f129a9127ab15c48bb53ac84638c3870fad7b`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/170186/view): 0221(24조간)무역안보정책과, 국제 수출통제 공조를 위한 「전략물자 수출입고시」 개정안 시행.
- `motir_press_20251126_bbs171246_12.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/5ff4052d7c6498c9aebe096b6211b41c/9a9db098b587ee18b321c826f3707a49
  - size: 157,216 bytes; sha256 `de75322b4b115e76f3b9c6dec001c0a85d0a470eec6d66d16eb9e2ea97daaa72`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/171246/view): 1125(26석간)무역안보정책과, 제37차 전략물자수출입고시 개정 행정예고.
- `motir_press_20260901_bbs172143_13.pdf`
  - source: https://www.motir.go.kr/attach/down/095a2dda9c864e1d90d751f7668a1117/c73ab37394595bb4c3c19d501db80206/9a9db098b587ee18b321c826f3707a49
  - size: 209,143 bytes; sha256 `c6d5fd9ffa60729a31faeb41b915e53136ce25a162e4988a44f6972db5204439`
  - Korean. MOTIE/MOTIR press release PDF (article page https://www.motir.go.kr/kor/article/ATCL3f49a5a8c/172143/view): 0831(01석간)무역안보정책과, 국제 수출통제 공조를 위한 「전략물자 수출입고시」 개정안 시행.

## Access quirks

- law.go.kr pages are built by JavaScript; the content comes from POST endpoints (`/LSW/admRulLsInfoR.do`,
  `/LSW/admRulRvsInfoR.do`, `/LSW/admRulHstListR.do`) with `admRulSeq` = version id. Attachments are served by
  `/LSW/flDownload.do?flSeq=...&bylClsCd=200201` (file name and type in Content-Disposition). Each annex comes as a HWP/HWPX
  original and, from the 2023-04-24 version, also a PDF. No login.
- The law.go.kr history lists only versions loaded into the database: from 2022 the versions in force 2022-03-26,
  2023-03-24, 2023-04-24, 2023-04-28, 2024-02-24, 2024-06-21, 2024-09-09, 2025-02-28, 2025-12-31, 2026-09-01.
  Versions before 2023-04-24 exist only as HWP (no PDF on law.go.kr); HWP is a binary Hangul format (readable with
  pyhwp/hwp5txt or LibreOffice with the H2Orestart extension). The notice in force 28 Feb/1 Mar 2022 (strategic-items denial)
  is not a separate version in the history; the press release 20220228 documents it.
- Korea imposed no import bans on Russian goods; none were found.
- The press release of 2022-03-16 (bbs 165410) with a list of Russia's own export bans was skipped (Russian counter-measures, not Korean bans).
