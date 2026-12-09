---
dataset: ofac_sdn
collection_type: acquisition
provider: U.S. Treasury, Office of Foreign Assets Control (OFAC), Sanctions List Service
url: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ADVANCED.XML
date_retrieved: 2026-12-09 (list dated 2026-12-08)
license: U.S. government work, public domain
format: xml (OFAC advanced sanctions data standard)
years: current list; each entry carries the date it was created (designation date)
geography: all programmes
unit: one SanctionsEntry per designated person, entity or vessel (ProfileID = OFAC uid)
codebook: https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/ADVANCED_XML.xsd
script: data/scripts/collection/acquire_ofac_sdn.py
---

# ofac_sdn

## Description

The SDN list in OFAC's advanced XML format, used only for designation dates (EntryEvent "Created"), which the
OpenSanctions export lacks. Linked to OpenSanctions organisations through their referent "ofac-<ProfileID>" in
clean_opensanctions.py. Entries removed before the download date are not in the file. Checksum in manifest.json.
