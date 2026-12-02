---
dataset: alta_forbidden_codes
collection_type: acquisition
provider: Alta-Soft (alta.ru)
url: https://www.alta.ru/tnved/forbidden_codes/
date_retrieved: 2026-12-02
license: unknown (commercial site, publicly viewable pages; for research use)
format: one HTML page (UTF-8), saved as served
years: lists as of 23.04.2026 (EU, 20th package), 07.11.2022 (UK), 09.04.2024 (USA, KOR), 23.01.2025 (JPN), 05.04.2024 (CHE), 13.04.2022 (CAN, AUS), as stated on the page
geography: sanctioning countries EU, USA, UK, JPN, CHE, CAN, AUS, KOR; target Russia
unit: table row = product code (or code group) x sanctioning country x flow direction, under a legal-basis group header
codebook: columns Код (code), Наименование (англ.) (English description), Наименование (Russian description), Страна (country), Направление (flow: Экспорт в РФ = export to Russia, Импорт из РФ = import from Russia, Транзит по РФ = transit through Russia, Реэкспорт в РФ = re-export to Russia; some EU rows say "Экспорт в РФ, Транзит по РФ")
script: none (download by Claude, 2 Dec 2026)
---

# alta_forbidden_codes

## Description

Alta-Soft's list of trade restrictions against Russia by sanctioning country ("Ограничения ЕС, США,
Великобритании, Японии, Швейцарии, Канады, Австралии и Республики Кореи на импортные и экспортные
операции с Россией"). Egorov, Korovkin, Makarin and Nigmatulina ("Trade Sanctions", 2025) used it as the
starting point of their country x product x date sanctions dataset.

Page structure: everything is on one page. There are no per-country pages, no pagination and no Excel/CSV
export; the country and direction filters on the page are client-side (JavaScript over the same table).
The page has an intro (sources; "as of" date per country; links to PDFs of EU Regulation 833/2014,
its Russian translation and the 20th EU package under /tnved/docs/, not downloaded) and one table of
10,874 data rows.

Fields per row: code, English description, Russian description, country, flow direction. There is no
date column and no per-row legal reference. The legal basis is given by 61 group-header rows
(class jSortableGroupHeader) that precede blocks of rows, e.g. "Статья 3k. Запрет на продажу, поставку..."
(EU Reg. 833/2014 articles), "Дополнение № 2 к части 746" (US EAR), "Зависимость от G7..." (UK).
Dates appear only inside some header texts (e.g. "С 01.01.2024", "с 20 марта 2024 года") and in
the per-country "as of" list.

Code level: not uniformly 10-digit TN VED. Codes are written as given in each country's act: HS 2-digit
chapters ("Группа 76"), 4-digit headings, 6-digit subheadings, 8-digit CN codes (some with "ex"),
a few 10-digit codes; Korean rows list several 10-digit codes per cell separated by <br>; Japanese rows use
"9999.99" with several codes per cell; some EU/CHE/JPN/KOR rows have no code (technology descriptions).
Korean rows have no Russian description.

Rows by country and flow (rows / approximate unique codes after splitting multi-code cells; a row with
"Экспорт в РФ, Транзит по РФ" counts under both flows):

| country | export to Russia | import from Russia | transit | re-export |
|---|---|---|---|---|
| EU  | 2,358 / 1,241 | 360 / 346 | 1,084 / 176 | 49 / 49 |
| USA | 2,275 / 2,131 | 13 / 19 | - | - |
| UK  | 1,394 / 1,398 | 523 / 520 | - | - |
| KOR | 1,931 / 1,590 | - | - | - |
| CHE | 579 / 477 | 271 / 269 | - | - |
| JPN | 505 / ~1,760 | 7 / 4 | - | - |
| CAN | 341 / 342 | 42 / 42 | - | - |
| AUS | 169 / 166 | 15 / 14 | - | - |

Files (1 file, 6,290,828 bytes):

- html/forbidden_codes_all_countries_all_flows.html: the full page, sha256
  9bec10850befe5cff042f31e79359a05777782dad5a3812bbaf8d5172a395fc5.

Not yet in `data/raw/MANIFEST.sha256`.

## Access quirks

robots.txt (User-agent: *) allows /tnved/forbidden_codes/; it disallows ?print, ?word and ?login variants,
which were not requested. One plain GET with a generic user agent returned HTTP 200 (gzip, about 0.66 MB
compressed); no login, paywall or bot challenge. The page's "captcha" strings belong to the site's login
widget, not to a challenge. The page is dynamic: a second fetch differed from the first only in the last
few kilobytes (session tokens), so checksums of re-downloads will not match.
