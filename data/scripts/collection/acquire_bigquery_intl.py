"""International (PCT, office WO) and Eurasian (EAPO, office EA) patent applications by applicant country, filing year
and IPC main group, from Google Patents Public Data on BigQuery (QC1, 9 Dec 2026; user request: compare Russia with
world trends in one database, as others have done with Eurasian patents).

Why: Russia's own office is not covered by Google after mid-2022, so the national-office comparison takes Russia from
Rospatent. PCT and EAPO applications are filed by applicants from every country (Russia included, before and after
2022) and are recorded the same way for all, so Russia and the comparison countries come from one source.

Unit: one application_number at WO (all PCT applications; their kind code is not 'A') or EA (application_kind 'A'), filed 2010-2025
(international / regional filing date; 2025 incomplete). Applicant country = harmonised assignee country codes; with
none, inventor country codes. An application with applicants from several countries counts once for each country
(whole counting by country). IPC: distinct main groups, weight 1 / number of groups (as acquire_bigquery_fields.py).
Usage:
  GCP_PROJECT=<id> uv run python -I data/scripts/collection/acquire_bigquery_intl.py --dry-run
  GCP_PROJECT=<id> uv run python -I data/scripts/collection/acquire_bigquery_intl.py
Output: data/raw/bigquery/intl_by_country_group.parquet  office (WO/EA), country, year, ipc_group, w
        data/raw/bigquery/intl_by_country_totals.parquet office, country, year, applications
        data/raw/bigquery/manifest_intl.json
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pydata_google_auth
from google.cloud import bigquery

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "bigquery"
BASE = r"""
WITH apps AS (
  SELECT p.country_code AS office, p.application_number,
         ANY_VALUE(DIV(p.filing_date, 10000)) AS year,
         ARRAY_CONCAT_AGG(ARRAY(SELECT a.country_code FROM UNNEST(p.assignee_harmonized) a WHERE a.country_code != '')) AS ac,
         ARRAY_CONCAT_AGG(ARRAY(SELECT v.country_code FROM UNNEST(p.inventor_harmonized) v WHERE v.country_code != '')) AS ic,
         ARRAY_CONCAT_AGG(ARRAY(SELECT REGEXP_EXTRACT(REPLACE(i.code, ' ', ''), r'^([A-H][0-9]{2}[A-Z][0-9]{1,4})/')
                                FROM UNNEST(p.ipc) i)) AS grp_codes
  FROM `patents-public-data.patents.publications` AS p
  WHERE p.country_code IN ('WO', 'EA') AND p.filing_date BETWEEN 20100101 AND 20251231
    AND (p.application_kind = 'A' OR p.country_code = 'WO')
  GROUP BY office, p.application_number
),
res AS (
  SELECT office, year, application_number,
         ARRAY(SELECT DISTINCT c FROM UNNEST(IF(ARRAY_LENGTH(ac) > 0, ac, ic)) c) AS countries,
         ARRAY(SELECT DISTINCT g FROM UNNEST(grp_codes) g WHERE g IS NOT NULL) AS g
  FROM apps
)
"""
SQL_GROUPS = BASE + """
SELECT office, country, year, ipc_group, SUM(1 / ARRAY_LENGTH(g)) AS w
FROM res, UNNEST(countries) AS country, UNNEST(g) AS ipc_group
WHERE ARRAY_LENGTH(g) > 0
GROUP BY office, country, year, ipc_group
"""
SQL_TOTALS = BASE + """
SELECT office, country, year, COUNT(*) AS applications
FROM res, UNNEST(countries) AS country GROUP BY office, country, year
"""

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()
creds = pydata_google_auth.get_user_credentials(["https://www.googleapis.com/auth/bigquery"], use_local_webserver=True)
c = bigquery.Client(project=os.environ["GCP_PROJECT"], credentials=creds)
meta = {"retrieved": datetime.now(timezone.utc).isoformat(), "source": "patents-public-data.patents.publications"}
for name, sql in [("totals", SQL_TOTALS), ("group", SQL_GROUPS)]:
    gb = c.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)).total_bytes_processed / 1e9
    print(f"{name}: {gb:.1f} GB would be scanned")
    if args.dry_run:
        continue
    df = c.query(sql).to_dataframe()
    df.to_parquet(OUT / f"intl_by_country_{name}.parquet", index=False)
    meta[name] = {"sql": sql, "gb_scanned": round(gb, 2), "rows": len(df)}
    print(f"{name}: {len(df)} rows")
if not args.dry_run:
    (OUT / "manifest_intl.json").write_text(json.dumps(meta, indent=1))
