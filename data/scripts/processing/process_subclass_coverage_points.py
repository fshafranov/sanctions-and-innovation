"""EU ban coverage by IPC subclass at fixed points of the sanctions rollout, for all three product-to-patent maps
(CD1, 8 Dec 2026; user request: continuous-treatment DiD curves at subclass level on the ALP map, with coverage at
end-2023 and in 2023Q1).

Coverage (rule C1 at subclass level, as process_subclass_ban_coverage.py): share of the subclass's 2019-21 Western
manufactured imports (HS 28-97) that is under the 2022 EU bans (list eu2022),
    cov_s = sum_p w_ps W_p b_p / sum_p w_ps W_p,
with b_p the ban share of product p at the point:
    end2022 ... end2025  the consolidated version in force on 31 December of that year (as subclass_ban_coverage.csv);
    2023Q1               the mean over the days of 1 Jan - 31 Mar 2023 of the version in force each day (as the
                         quarterly scheme of process_ban_timing_panels.py at field level).
Maps (w_ps, summing to 1 per product):
    industry, text  data/processed/subclass_ban_coverage/hs07_subclass_{industry,text}.csv (process_subclass_ban_coverage.py)
    alp             Lybbert-Zolas ALP HS2007 -> IPC4 probability weights (raw zip, as process_alp_map.py), used directly
                    at subclass level (no split across WIPO fields is needed at this level).
The field column is the subclass's WIPO field (subclass entry, else the field most of its groups map to), as in
subclass_ban_coverage.csv. Field-level coverage for the same points is in field_ban_coverage*.csv (end of year) and
field_ban_coverage_periods.csv (scheme "quarter", period "2023Q1", column cov22).

Input : data/clean/eu_sanctions/eu_ban_hs07.csv, data/processed/ru_imports/ru_imports_hs6.parquet,
        data/processed/subclass_ban_coverage/hs07_subclass_{industry,text}.csv,
        data/raw/alp_crosswalk/ALP_IPC_Patent_v2209_Excl_Service.zip
Output: data/processed/subclass_ban_coverage/subclass_ban_coverage_points.csv   map, point, subclass, coverage, west_pre, field
"""
import importlib.util
import io
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
ZIP = ROOT / "data" / "raw" / "alp_crosswalk" / "ALP_IPC_Patent_v2209_Excl_Service.zip"
MEMBER = "ALP_IPC_excl_service/HS2007/hs2007_6_to_ipc4.txt"
POINTS_END = {f"end{y}": f"{y}1231" for y in range(2022, 2026)}
Q1 = ("2023Q1", pd.Timestamp("2023-01-01"), pd.Timestamp("2023-03-31"))


def alp_map():
    with zipfile.ZipFile(ZIP) as z:
        a = pd.read_csv(io.BytesIO(z.read(MEMBER)), dtype=str)
    a.columns = ["hs07", "subclass", "w"]
    a["hs07"] = a.hs07.str.zfill(6)
    a["w"] = a.w.astype(float)
    a = a.groupby(["hs07", "subclass"], as_index=False).w.sum()
    a["w"] /= a.groupby("hs07").w.transform("sum")
    return a


def ban_shares(ban):
    """Ban share of every product at each point: version in force at year end, and the day-weighted mean over 2023Q1."""
    wide = ban.pivot_table(index="hs07", columns="version", values="share", fill_value=0)
    versions = sorted(wide.columns)
    out = {}
    for name, day in POINTS_END.items():
        out[name] = wide[max(v for v in versions if v <= day)]
    days = pd.date_range(Q1[1], Q1[2])
    in_force = [max(v for v in versions if v <= d.strftime("%Y%m%d")) for d in days]
    out[Q1[0]] = sum(wide[v] for v in in_force) / len(days)
    return pd.DataFrame(out)


def main(out_dir=PROC / "subclass_ban_coverage"):
    ban = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
    ban = ban[ban.list == "eu2022"]
    b = ban_shares(ban)
    imp = pd.read_parquet(PROC / "ru_imports" / "ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
    imp = imp[imp.hs07.str[:2].astype(int).between(28, 97)]
    W = imp[(imp.group == "west") & imp.year.between(2019, 2021)].groupby("hs07").v.mean().rename("W").reset_index()

    maps = {k: pd.read_csv(PROC / "subclass_ban_coverage" / f"hs07_subclass_{k}.csv", dtype={"hs07": str})
            for k in ("industry", "text")}
    maps["alp"] = alp_map()
    rows = []
    for k, mp in maps.items():
        x = W.merge(mp, on="hs07")
        x["den"] = x.w * x.W
        den = x.groupby("subclass").den.sum()
        for point in b.columns:
            num = (x.den * x.hs07.map(b[point]).fillna(0)).groupby(x.subclass).sum()
            rows.append(pd.DataFrame({"map": k, "point": point, "subclass": den.index,
                                      "coverage": (num / den).values, "west_pre": den.values}))
    cov = pd.concat(rows)

    # subclass -> WIPO field, as in process_subclass_ban_coverage.py
    sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
    s10 = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(s10)
    by_group, by_sub, _ = s10.concordance()
    grp = pd.DataFrame([(s, f) for (s, _), f in by_group.items()], columns=["subclass", "field"])
    modal = grp.groupby("subclass").field.agg(lambda z: z.value_counts().index[0])
    cov["field"] = cov.subclass.map(by_sub).fillna(cov.subclass.map(modal))

    # checks: coverage in [0, 1]; year-end points reproduce subclass_ban_coverage.csv for the two shared maps
    assert cov.coverage.between(-1e-9, 1 + 1e-9).all()
    old_path = PROC / "subclass_ban_coverage" / "subclass_ban_coverage.csv"
    if old_path.exists():
        old = pd.read_csv(old_path)
        old = old[old.year.between(2022, 2025)].assign(point=lambda d: "end" + d.year.astype(str))
        m = cov.merge(old[["map", "point", "subclass", "coverage"]], on=["map", "point", "subclass"], suffixes=("", "_old"))
        diff = (m.coverage - m.coverage_old).abs().max()
        print(f"check against subclass_ban_coverage.csv: {len(m)} rows, max abs difference {diff:.2e}")
        assert diff < 1e-9

    out_dir.mkdir(parents=True, exist_ok=True)
    cov.to_csv(out_dir / "subclass_ban_coverage_points.csv", index=False)
    s = cov.pivot_table(index=["map", "subclass"], columns="point", values="coverage")
    print(s.groupby(level="map").agg(["mean", "min"]).round(3).T.to_string())
    print("subclasses with zero end-2023 coverage:", cov[(cov.point == "end2023") & (cov.coverage == 0)].groupby("map").size().to_dict())


if __name__ == "__main__":
    main()
