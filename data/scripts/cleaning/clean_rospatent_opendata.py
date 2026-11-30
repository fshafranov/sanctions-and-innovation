"""Clean the Rospatent open-data registries of computer programs, databases, IC topologies and industrial designs
(IP1, 30 Nov 2026; user request: how much each type of protection takes from the total, Russia and Ukraine).

Input : data/raw/rospatent_opendata/{evm,bd,tims,po}/data-*.csv (acquire_rospatent_opendata.py; one row per registration
        or design patent; holders one per line, each with a "(CC)" country suffix)
Output: data/clean/rospatent_opendata/rospatent_opendata.parquet
  registry (software, database, chip_layout, design), reg_no, reg_date, app_no, app_date, holder_cc (list of the holders'
  country codes, in order), n_holders, holder1 (first holder without the country suffix), actual (bool)
Checks printed: rows per registry, share with dates and with a country code, registrations per year.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "rospatent_opendata"
OUT = ROOT / "data" / "clean" / "rospatent_opendata" / "rospatent_opendata.parquet"
REG = {"evm": "software", "bd": "database", "tims": "chip_layout", "po": "design"}
CC = re.compile(r"\(([A-Z]{2})\)\s*$")


def holders(cell):
    lines = [x.strip() for x in str(cell or "").split("\n") if x.strip() and str(cell) != "nan"]
    return lines, [m.group(1) for m in (CC.search(x) for x in lines) if m]


def main():
    out = []
    for folder, name in REG.items():
        files = sorted((RAW / folder).glob("data-*.csv"))
        assert len(files) == 1, (folder, files)
        d = pd.read_csv(files[0], dtype=str, encoding="utf-8-sig", keep_default_na=False)
        hcol = "patent holders" if folder == "po" else "right holders"
        assert {"registration number", "registration date", "application number", "application date", hcol, "actual"} <= set(d.columns), folder
        h = d[hcol].map(holders)
        x = pd.DataFrame({
            "registry": name, "reg_no": d["registration number"].str.strip(),
            "reg_date": pd.to_datetime(d["registration date"], format="%Y%m%d", errors="coerce"),
            "app_no": d["application number"].str.strip(),
            "app_date": pd.to_datetime(d["application date"], format="%Y%m%d", errors="coerce"),
            "holder_cc": h.map(lambda t: t[1]), "n_holders": h.map(lambda t: len(t[0])),
            "holder1": h.map(lambda t: CC.sub("", t[0][0]).strip() if t[0] else None),
            "actual": d["actual"].str.lower().eq("true"),
        })
        dup = x.reg_no.duplicated().sum()
        x = x.drop_duplicates("reg_no")
        print(f"{name:12s} rows {len(d):>7d}, duplicate reg_no dropped {dup}, reg_date {x.reg_date.notna().mean():.3f}, "
              f"app_date {x.app_date.notna().mean():.3f}, any country code {x.holder_cc.str.len().gt(0).mean():.3f}, "
              f"any RU holder {x.holder_cc.map(lambda c: 'RU' in c).mean():.3f}")
        out.append(x)
    d = pd.concat(out, ignore_index=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_parquet(OUT, index=False)
    print(d.assign(y=d.reg_date.dt.year).query("y >= 2010").pivot_table(index="y", columns="registry", values="reg_no",
                                                                          aggfunc="size").fillna(0).astype(int).to_string())


if __name__ == "__main__":
    main()
