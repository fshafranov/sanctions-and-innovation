"""Why do Ukrainian domestic filings break before the war? (28 Nov 2026; user question: why was 2020 messy?)
Descriptive. Finding: the break is the official fee increase of 19 July 2019 (Cabinet of Ministers resolution of 12 June
2019, in force 19 July 2019; the utility-model filing fee rose from 800 to 2,400 UAH, the first change since 2004),
not COVID or the August 2020 patent-law reform. Annual counts spread it over 2019 and 2020.

Input : data/clean/ua_sis/ua_sis_records.parquet (clean_ua_sis.py)
Sample: published records (filing date I_22 present), domestic = any applicant with country UA (as UA1), inventions and
        utility models, by filing date.
Output: empirics/11_ukraine/tables/ua_filings_monthly.csv  (month, obj_type, domestic, n), 2015-01 .. 2025-12
        empirics/11_ukraine/tables/ua_fee_break_rates.csv  (domestic filings per 30 days in windows around 19 July 2019)
        empirics/11_ukraine/tables/ua_fee_break_days.csv   (domestic filings per day, 1 Jul - 15 Aug 2019)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables
FEE = pd.Timestamp("2019-07-19")
TYPE = {1: "invention", 2: "utility_model"}


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


r = pd.read_parquet(ROOT / "data" / "clean" / "ua_sis" / "ua_sis_records.parquet",
                    columns=["obj_type_id", "filing_date", "applicant_cc", "has_biblio"])
r = r[r.has_biblio].copy()
r["fd"] = pd.to_datetime(r.filing_date, errors="coerce")
check(r.fd.notna().mean() > 0.99, "filing dates missing")
r["domestic"] = r.applicant_cc.apply(lambda l: "UA" in list(l) if l is not None else False)
r["obj_type"] = r.obj_type_id.map(TYPE)
m = r[r.fd.between("2015-01-01", "2025-12-31")]
m.groupby([m.fd.dt.to_period("M").astype(str).rename("month"), "obj_type", "domestic"]).size().rename("n") \
    .reset_index().to_csv(TAB / "ua_filings_monthly.csv", index=False)
d = r[r.domestic]
W = {"1 Jan - 18 Jul 2019": ("2019-01-01", "2019-07-18"), "19 Jul - 31 Dec 2019": ("2019-07-19", "2019-12-31"),
     "2018": ("2018-01-01", "2018-12-31"), "2020": ("2020-01-01", "2020-12-31"), "2021": ("2021-01-01", "2021-12-31"),
     "1 Jan - 23 Feb 2022": ("2022-01-01", "2022-02-23")}
rows = []
for lab, (a, b) in W.items():
    s = d[d.fd.between(a, b)]
    days = (pd.Timestamp(b) - pd.Timestamp(a)).days + 1
    for t, n in s.groupby("obj_type").size().items():
        rows.append({"window": lab, "obj_type": t, "per_30_days": n / days * 30.4})
rates = pd.DataFrame(rows).pivot(index="window", columns="obj_type", values="per_30_days").reindex(list(W))
rates.to_csv(TAB / "ua_fee_break_rates.csv")
days = d[d.fd.between("2019-07-01", "2019-08-15")].groupby([d.fd.dt.date.rename("day"), "obj_type"]).size().unstack(fill_value=0)
days.to_csv(TAB / "ua_fee_break_days.csv")
print(rates.round(0).to_string())
pre, post = rates.loc["1 Jan - 18 Jul 2019"], rates.loc["19 Jul - 31 Dec 2019"]
print("change at the fee increase:", (post / pre - 1).round(3).to_dict())
