---
dataset: alp_crosswalk
collection_type: acquisition
provider: Travis Lybbert and Nikolas Zolas, "Algorithmic Links with Probabilities" (ALP) patent crosswalks
url: https://sites.google.com/site/nikolaszolas/PatentCrosswalk (linked from are.ucdavis.edu and the WIPO publication page, id 3949)
date_retrieved: 2026-11-30
license: none stated; the authors ask users to cite Lybbert and Zolas (2014), Research Policy 43(3), 530-542
format: zip of comma-separated text files
years: version 2209 (files dated 2018-04)
geography: classification concordance (no geography)
unit: link between a product (HS 2002 / HS 2007, 1- to 6-digit) and an IPC class (1- to 4-character), with a probability weight
codebook: file names give direction and level, e.g. HS2007/hs2007_6_to_ipc4.txt = hs2007_6, ipc4, probability_weight (weights sum to 1 per product)
script: data/scripts/collection/acquire_alp_crosswalk.py
---

# alp_crosswalk

## Description

ALP_IPC_Patent_v2209_Excl_Service.zip: IPC-based crosswalks to economic classifications, excluding service industries
(the version the authors recommend), unmodified. Used for the third product-to-field map (MAP3,
data/scripts/processing/process_alp_map.py), member ALP_IPC_excl_service/HS2007/hs2007_6_to_ipc4.txt.

Checksums: manifest.json and `data/raw/MANIFEST.sha256`.

## Access quirks

Google Drive file id 1wsIflv45zCyLNvB1mcSWGS6vhfNC_qxv, downloaded via drive.usercontent.google.com with confirm=t;
4,926,289 bytes on 30 Nov 2026 (the script checks the size).
