"""Russia's imports AND exports by HS6 product (HS 2007) x partner x year, from CEPII BACI, for coverage measures by
sanctioning country and by direction (export bans weight by what a sanctioner sold to Russia, import bans by what it
bought from Russia; process_sanctioner_coverage.py).

Input : data/raw/baci/BACI_HS07_V202601.zip  (same file as process_ru_imports.py; values in thousand current US$,
        reconciled from importer and exporter reports)
Output: data/processed/ru_trade/ru_trade_partner_hs6.parquet  flow, year, hs6, partner, v
          flow    = "ru_imports" (Russia is importer j) or "ru_exports" (Russia is exporter i)
          partner = ISO2 code for each coalition member (EU27 states one by one, US, GB, CA, JP, KR, TW, SG, AU, NZ,
                    CH, NO, IS, LI), "CN" (China + Hong Kong + Macao) or "XX" (all other countries)

Rules (T1-T2)
  T1 Coalition = the same list as rule I1 (process_ru_imports.py); Taiwan is BACI code 490 ("Other Asia, nes").
     Partners are kept one by one so that sanctioner groups (US, EU, other) can be formed later.
  T2 Years 2007-2024 (all years in the release).
"""
import re
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
ZIP = ROOT / "data" / "raw" / "baci" / "BACI_HS07_V202601.zip"
OUT = ROOT / "data" / "processed" / "ru_trade" / "ru_trade_partner_hs6.parquet"

EU27 = "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
WEST_ISO2 = EU27 + "US GB CA JP KR SG AU NZ CH NO IS LI".split()
RUS = 643


def main():
    z = zipfile.ZipFile(ZIP)
    names = z.namelist()
    cc = pd.read_csv(z.open(next(n for n in names if n.startswith("country_codes"))))
    code2iso = {}
    for _, r in cc.iterrows():
        if r.country_iso2 in WEST_ISO2:
            code2iso[r.country_code] = r.country_iso2
        elif r.country_iso3 in ("CHN", "HKG", "MAC"):
            code2iso[r.country_code] = "CN"
    code2iso[490] = "TW"
    missing = set(WEST_ISO2) - set(code2iso.values()) - {"LI"}  # BACI reports Liechtenstein with Switzerland
    assert not missing, f"coalition members not found in BACI country codes: {missing}"

    out = []
    for n in sorted(x for x in names if re.match(r"BACI_HS07_Y\d{4}", x)):
        d = pd.read_csv(z.open(n), dtype={"t": "int16", "i": "int32", "j": "int32", "k": "str", "v": "float64"},
                        usecols=["t", "i", "j", "k", "v"])
        d = d[(d.i == RUS) | (d.j == RUS)]
        d["flow"] = (d.j == RUS).map({True: "ru_imports", False: "ru_exports"})
        d["partner"] = d.i.where(d.j == RUS, d.j).map(code2iso).fillna("XX")
        g = d.groupby(["flow", "t", "k", "partner"]).v.sum().reset_index()
        out.append(g)
        tot = g.groupby("flow").v.sum() / 1e6
        print(n, f"imports {tot.get('ru_imports', 0):.1f} bn, exports {tot.get('ru_exports', 0):.1f} bn US$")
    r = pd.concat(out).rename(columns={"t": "year", "k": "hs6"})
    r["hs6"] = r.hs6.str.zfill(6)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r.to_parquet(OUT, index=False)
    grp = r.partner.map(lambda p: "EU" if p in EU27 else p if p in ("US", "CN", "XX") else "other_west")
    print(r.assign(grp=grp).pivot_table(index=["flow", "year"], columns="grp", values="v", aggfunc="sum")
          .div(1e6).round(1).to_string())


if __name__ == "__main__":
    main()
