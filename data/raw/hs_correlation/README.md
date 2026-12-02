---
dataset: hs_correlation
collection_type: acquisition
provider: United Nations Statistics Division (UNSD) and World Customs Organization (WCO)
url: https://unstats.un.org/unsd/classifications/Econ/ (UNSD tables); https://www.wcoomd.org/en/topics/nomenclature/instrument-and-tools/hs-nomenclature-2022-edition/correlation-tables-hs-2017-2022.aspx and https://www.wcoomd.org/en/topics/nomenclature/instrument-and-tools/hs_nomenclature_previous_editions.aspx (WCO tables)
date_retrieved: 2026-12-02
license: none stated on the download pages; UN and WCO public documents (cite UNSD / WCO as source)
format: xls/xlsx (UNSD), pdf (WCO tables and UNSD methodological note)
years: HS 2007 <-> HS 2012, HS 2012 <-> HS 2017, HS 2017 <-> HS 2022
geography: classification concordance (no geography)
unit: link between an HS 6-digit subheading of one edition and one of the adjacent edition
codebook: UNSD correlation sheets = (newer HS, "ex" flag, older HS, relationship 1:1 / 1:n / n:1 / n:n); UNSD conversion sheets = one-to-one (newer HS, older HS); WCO Table I = newer -> older with "ex" prefix and remarks, Table II = older -> newer (transposition)
script: none (manual download by Claude, 2 Dec 2026)
---

# hs_correlation

## Description

Official correlation tables between adjacent HS editions. The UNSD files contain two sheets each: a **correlation**
sheet with the full many-to-many links (relationship column 1:1, 1:n, n:1, n:n; "ex" marks a partial subheading) and a
**conversion** sheet with a one-to-one mapping. The WCO tables (PDF) list only subheadings whose scope changed, with
"ex" prefixes; they are the legal source the UNSD tables are built from.

Files, unmodified, with exact source URL, size in bytes and sha256:

### unsd/

| file | covers | URL | bytes | sha256 |
|---|---|---|---|---|
| `HS 2012 to HS 2007 Correlation and conversion tables.xls` | HS 2012 <-> HS 2007; sheets "Correlation HS2012-HS2007" (5,366 rows incl. 2 header rows), "Conversion HS12-HS07" | https://unstats.un.org/unsd/classifications/Econ/tables/HS%202012%20to%20HS%202007%20Correlation%20and%20conversion%20tables.xls | 686592 | f9b6d658b67f574a15c531b5293cc1e7e5217c334b0a98f696d9c4c1da6dac39 |
| `HS2017toHS2012ConversionAndCorrelationTables.xlsx` | HS 2017 <-> HS 2012; sheets "Conversion HS17-HS12", "Correlation HS17-HS12" (6,143 rows) | https://unstats.un.org/unsd/classifications/Econ/tables/HS2017toHS2012ConversionAndCorrelationTables.xlsx | 210251 | 795b14a664a1a46e24bf72b45fae5128a05209c91f5f581ae419e57028497fac |
| `HS2022toHS2017ConversionAndCorrelationTables.xlsx` | HS 2022 <-> HS 2017; sheets "HS2022-HS2017 Conversions", "HS2022-HS2017 Correlations" (15,659 rows) | https://unstats.un.org/unsd/classifications/Econ/tables/HS2022toHS2017ConversionAndCorrelationTables.xlsx | 409859 | 8eb17f1db419eed133d44f831176a51f9d9df499cc82a491b999da53652ba038 |
| `HS2022 conversion to earlier HS versions and other classifications  - v.1.0.pdf` | UNSD methodological note on the HS 2022 conversions | https://unstats.un.org/unsd/classifications/Econ/corr-notes/HS2022%20conversion%20to%20earlier%20HS%20versions%20and%20other%20classifications%20%20-%20v.1.0.pdf | 914506 | ac3671c241646b3d98668473d003a7546ca45e3304d44a777b551cc19e5a26ff |

### wco/

File names are the WCO file names prefixed with the edition (`hs2012_`, `hs2017_`, `hs2022_`). Base URL
`https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/`.

| file | covers | URL (after base) | bytes | sha256 |
|---|---|---|---|---|
| `hs2022_table-i_en.pdf` | Table I, HS 2022 -> HS 2017, with remarks | `hs-nomenclature-2022/table-i_en.pdf?la=en` | 652048 | e6aa91163b993bee6d7bf77c2a5e01914c6a9794829f9164491442ec2b1c1361 |
| `hs2022_table-ii_en.pdf` | Table II, HS 2017 -> HS 2022 | `hs-nomenclature-2022/table-ii_en.pdf?la=en` | 341830 | 2ca3c6fdd0e18f274c5458cc2f73fc8dc47ebe2bac4c821afdb179d1c848e1bc |
| `hs2017_table_i_trp1712_en_rev1.pdf` | Table I, HS 2017 -> HS 2012 (rev. 1, both 2014 and 2015 Recommendations) | `hs-nomenclature-2017/2016/table_i_trp1712_en_rev1.pdf?la=en` | 386775 | 0c143ddcd4f670f6d2310afe16cdc4d324bec4c735ca3a016c29e9cda53c0f6a |
| `hs2017_table_ii_trp1217_en_rev1.pdf` | Table II, HS 2012 -> HS 2017 (rev. 1) | `hs-nomenclature-2017/2016/table_ii_trp1217_en_rev1.pdf?la=en` | 365506 | 00e04d7c307ec9211e3c994ad54cb8326365af830009d462a73ce5c1fdb98fa4 |
| `hs2017_table_i_a_trp1712_en.pdf` | Table I Annex, Chapter 44 under the 2014 Recommendation only (valid 2017) | `hs-nomenclature-2017/2016/table_i_a_trp1712_en.pdf?la=en` | 81522 | 26ce95520e06e3887af7ad5bd69f6471c496090d4b006a188d3df3ef050f9c6c |
| `hs2017_table_ii_a_trp1217_en.pdf` | Table II Annex, Chapter 44 (valid 2017) | `hs-nomenclature-2017/2016/table_ii_a_trp1217_en.pdf?la=en` | 83181 | 6a3f76d9c13411061de75d53cf9b6f8f268ab3a05946f532cedc6b33c7f78763 |
| `hs2017_corrigendum_1_en.pdf` | Corrigendum 1 to HS 2012-2017 tables | `hs-nomenclature-2017/2016/corrigendum_1_en.pdf?db=web` | 59762 | bea74bdd86da02646144bc3f8263f1a715ad4c5fa610f604699f906d162c39cc |
| `hs2017_corrigendum-2-to-the-correlation-tables-hs-2012-2017.pdf` | Corrigendum 2 to HS 2012-2017 tables | `hs-nomenclature-2017/2016/corrigendum-2-to-the-correlation-tables-hs-2012-2017.pdf?db=web` | 59119 | 0962cf45038a27218fa5d23be68f0fcbff1b754d2f596d901e852a3bf567b6c5 |
| `hs2012_i_trp1207rev3eng.pdf` | Table I, HS 2012 -> HS 2007 (rev. 3) | `hs-nomenclature-2012/correlations-2007-2012/i_trp1207rev3eng.pdf?la=en` | 98017 | a811946b3240aa8389c9f77258640acb0d0ed74e61529a39c56a829a0bbd6cd8 |
| `hs2012_ii_trp0712rev3eng_fr.pdf` | Table II, HS 2007 -> HS 2012 (rev. 3) | `hs-nomenclature-2012/correlations-2007-2012/ii_trp0712rev3eng_fr.pdf?la=en` | 41535 | 4e52d57c9dbf21cd63653d73d80b1bd3dc5e0aceaff0db1016ae0dbc7f73685c |
| `hs2012_correlation2012corrigendum1_en.pdf` | Corrigendum 1 to HS 2007-2012 tables (March 2011) | `hs-nomenclature-2012/correlations-2007-2012/correlation2012corrigendum1_en.pdf?db=web` | 3724 | eb5e3ce1f67912d440a200b7a10851984a69213f9e3a924e7ca3ef7b7dbe93a0 |
| `hs2012_correlation2012_corrigendum2_en.pdf` | Corrigendum 2 to HS 2007-2012 tables (July 2011) | `hs-nomenclature-2012/correlations-2007-2012/correlation2012_corrigendum2_en.pdf?db=web` | 3414 | 68265fa979097f1d064c3d38013c1ed391f6ec9e105cd653a77e3b20ae882e05 |

Checksums are listed here only (not added to `data/raw/MANIFEST.sha256`).

## Access quirks

- All files downloaded with plain curl, no login or terms. UNSD links are on the "Correlation and conversion tables"
  section of https://unstats.un.org/unsd/classifications/Econ/; the HS 2012/2007 file is legacy .xls (BIFF), the others .xlsx.
- UNSD sheet layouts differ: the 2012/2007 correlation sheet has a separate "ex" column; the 2022/2017 correlation sheet
  has no "ex" column (relationship column only). The first two rows are headers ("Between" / edition names).
- The UNSD HS 2022/2017 correlation sheet lists all subheadings (unchanged ones as 1:1), hence many more rows than the others.
- WCO tables are PDF only (no spreadsheet) and list only changed subheadings; the WCO 2022 page notes that some
  Chapter 85 links say "applicable subheadings" rather than a full list. The 2012 corrigenda are tiny PDFs that
  `file` reports as 0 pages but they contain text; the WCO says the electronic tables were already corrected.
- WCO 2017/2012 pages live under hs_nomenclature_previous_editions; the edition-page URLs for 2017 and 2012 return 404.
