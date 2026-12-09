"""Patent applications by residents at national offices, by filing year and IPC main group, for Russia and comparison
countries, from Google Patents Public Data on BigQuery (QC1, 9 Dec 2026; user request: did health-field patenting
surge in other countries too, or only in Russia? i.e. the counterfactual for the least-covered fields Q1).

Unit counted: one invention application (application_kind 'A'; utility models and designs excluded) = one
application_number at the office, filed 2010-2025 (filing_date; 2025 incomplete because of the 18-month publication
lag). Domestic = an applicant (harmonised assignee) has the office's country code, or, with no assignee country, an
inventor has it; where the record has no applicant or inventor country codes at all (China, Japan: almost none in
Google Patents), an application claiming no foreign priority (a domestic first filing; priority application number
starting with another country code = foreign). India, Iran and Kazakhstan have almost no coverage (diagnostic of
9 Dec 2026) and drop out downstream.
IPC: the application's distinct main groups ("A61K31"); weight = 1 / number of distinct main groups, summed by group
(fractional over groups; process_country_field_panel.py maps groups to WIPO fields). Also the unweighted count of
applications per office x year (to check totals).

Offices: RU (same source as the comparison), CN, KR, JP, IN, TR, BR, IR, KZ, BY, UA, US, DE, FR, GB, IT, ES, PL, CZ, EP is
excluded (regional). Coverage of small offices in Google Patents varies: the panel step reports totals by year.

Login and project as acquire_bigquery_ru.py (env GCP_PROJECT, OAuth token cached by pydata-google-auth; nothing in
the repo). Aggregation runs inside BigQuery; the download is office x year x group (about 1-2 million rows).
Usage:
  GCP_PROJECT=<id> uv run python -I data/scripts/collection/acquire_bigquery_fields.py --dry-run   # bytes scanned only
  GCP_PROJECT=<id> uv run python -I data/scripts/collection/acquire_bigquery_fields.py
Output: data/raw/bigquery/fields_by_office_group.parquet  office, year, ipc_group, w (fractional applications)
        data/raw/bigquery/fields_by_office_totals.parquet office, year, applications
        data/raw/bigquery/manifest_fields.json (sql, bytes scanned, rows, time)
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
OFFICES = ["RU", "CN", "KR", "JP", "IN", "TR", "BR", "IR", "KZ", "BY", "UA", "US", "DE", "FR", "GB", "IT", "ES", "PL", "CZ"]

BASE = f"""
WITH apps AS (
  SELECT p.country_code AS office, p.application_number,
         ANY_VALUE(DIV(p.filing_date, 10000)) AS year,
         LOGICAL_OR(EXISTS(SELECT 1 FROM UNNEST(p.assignee_harmonized) a WHERE a.country_code = p.country_code)) AS res_a,
         LOGICAL_AND(NOT EXISTS(SELECT 1 FROM UNNEST(p.assignee_harmonized) a WHERE a.country_code != '')) AS no_a,
         LOGICAL_OR(EXISTS(SELECT 1 FROM UNNEST(p.inventor_harmonized) v WHERE v.country_code = p.country_code)) AS res_i,
         LOGICAL_AND(NOT EXISTS(SELECT 1 FROM UNNEST(p.inventor_harmonized) v WHERE v.country_code != '')) AS no_i,
         LOGICAL_OR(EXISTS(SELECT 1 FROM UNNEST(p.priority_claim) pc WHERE SUBSTR(pc.application_number, 1, 2) != p.country_code)) AS foreign_prio,
         ARRAY_CONCAT_AGG(ARRAY(SELECT REGEXP_EXTRACT(REPLACE(i.code, ' ', ''), r'^([A-H][0-9]{{2}}[A-Z][0-9]{{1,4}})/')
                                FROM UNNEST(p.ipc) i)) AS grp_codes
  FROM `patents-public-data.patents.publications` AS p
  WHERE p.country_code IN ({", ".join(f"'{o}'" for o in OFFICES)})
    AND p.filing_date BETWEEN 20100101 AND 20251231
    AND p.application_kind = 'A'
  GROUP BY office, p.application_number
),
res AS (
  SELECT office, year, application_number,
         ARRAY(SELECT DISTINCT g FROM UNNEST(grp_codes) g WHERE g IS NOT NULL) AS g
  FROM apps WHERE res_a OR (no_a AND res_i) OR (no_a AND no_i AND NOT foreign_prio)
)
"""
SQL_GROUPS = BASE + """
SELECT office, year, ipc_group, SUM(1 / ARRAY_LENGTH(g)) AS w
FROM res, UNNEST(g) AS ipc_group
WHERE ARRAY_LENGTH(g) > 0
GROUP BY office, year, ipc_group
"""
SQL_TOTALS = BASE + """
SELECT office, year, COUNT(*) AS applications, COUNTIF(ARRAY_LENGTH(g) > 0) AS with_ipc
FROM res GROUP BY office, year
"""

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()
creds = pydata_google_auth.get_user_credentials(["https://www.googleapis.com/auth/bigquery"], use_local_webserver=True)
c = bigquery.Client(project=os.environ["GCP_PROJECT"], credentials=creds)
meta = {"retrieved": datetime.now(timezone.utc).isoformat(), "source": "patents-public-data.patents.publications",
        "offices": OFFICES}
for name, sql in [("totals", SQL_TOTALS), ("group", SQL_GROUPS)]:
    dry = c.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
    gb = dry.total_bytes_processed / 1e9
    print(f"{name}: {gb:.1f} GB would be scanned")
    if args.dry_run:
        continue
    df = c.query(sql).to_dataframe()
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / f"fields_by_office_{name if name == 'totals' else 'group'}.parquet", index=False)
    meta[name] = {"sql": sql, "gb_scanned": round(gb, 2), "rows": len(df)}
    print(f"{name}: {len(df)} rows")
if not args.dry_run:
    (OUT / "manifest_fields.json").write_text(json.dumps(meta, indent=1))
