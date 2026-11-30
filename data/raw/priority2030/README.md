---
dataset: priority2030
collection_type: acquisition
provider: Ministry of Science and Higher Education of the Russian Federation, programme "Priority 2030" (operator site priority2030.ru)
url: https://api.socio.center/public/priority/list (JSON behind https://priority2030.ru/participants/)
date_retrieved: 2026-11-28
license: TODO
format: json (unmodified API response)
years: current list as of the download (programme from 2021)
geography: Russia
unit: participating university (INN, full and short name, city, region, founder ministry, state, track group)
codebook: group 1 main track, 2 creative universities, 3 candidates, 4 reorganisation, 5 Far East track
script: data/scripts/collection/acquire_priority2030.py
---

# priority2030

## Description

Universities in the Russian academic leadership programme "Priority 2030" (government decree no. 729 of 13 May 2021).
Used to test whether the post-2021 growth of university patents reflects the programme's targets (rule P1).

## Caveats

- The list is the current one, not the 2021 selection: it has no entry or exit year. Universities added after 2021 or
  dropped since are not distinguished (the 2021 selection had 106 universities, the current list has 141).
- Names change with reorganisations and mergers; matching to patent holders is by name (no INN in the patent register).
