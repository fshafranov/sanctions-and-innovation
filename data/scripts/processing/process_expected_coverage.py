"""Expected and recentered EU ban coverage (SS1, 9 Dec 2026; user request: shift-share reading of the coverage measure
with recentering in the sense of Borusyak and Hull (2023, Econometrica), on the three product-to-patent maps, at field
and subclass level).

Coverage is a shift-share measure (rule C1, as process_ban_coverage.py and process_subclass_coverage_points.py):
    cov_u = sum_p s_up b_p,   s_up = w_pu W_p / sum_p' w_p'u W_p'
with shares s_up from the map weights w_pu and Russia's mean 2019-21 Western imports W_p (HS chapters 28-97), and
shocks b_p = share of HS07 product p under the 2022 EU bans in the consolidated version in force on 31 Dec 2023.

Recentering: the ban decisions are treated as exchangeable within product groups (strata). Shuffling the b_p among
the products of the same stratum gives counterfactual ban lists; expected coverage is the mean over them,
    E[cov_u] = sum_p s_up * bbar_{g(p)},   bbar_g = unweighted mean of b_p over the products of stratum g,
and recentered coverage is cov_u - E[cov_u]. Strata (own choice, flagged): HS 2-digit chapter (main) and HS 4-digit
heading (finer). Product pool: all HS07 products with positive 2019-21 Western imports in chapters 28-97 (the products
behind every map's coverage). R = 500 shuffles per stratum definition are stored for randomisation inference.

Input : data/clean/eu_sanctions/eu_ban_hs07.csv, data/processed/ru_imports/ru_imports_hs6.parquet,
        data/processed/hs_field_maps/hs07_field_{industry,text,alp}.csv,
        data/processed/subclass_ban_coverage/hs07_subclass_{industry,text}.csv, ALP subclass weights (raw zip, as
        process_subclass_coverage_points.alp_map)
Output: data/processed/expected_coverage/product_shocks.csv      hs07, hs2, hs4, W, b, bbar_hs2, bbar_hs4
        data/processed/expected_coverage/expected_coverage.csv   level, map, strata, unit, coverage, expected, recentered
        data/processed/expected_coverage/coverage_draws.parquet  level, map, strata, draw, unit, coverage (shuffled)
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
OUT = PROC / "expected_coverage"
R = 500
SEED = 20261209


def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def main():
    ban = pd.read_csv(ROOT / "data" / "clean" / "eu_sanctions" / "eu_ban_hs07.csv", dtype={"hs07": str, "version": str})
    ban = ban[ban.list == "eu2022"]
    v = ban.version[ban.version <= "20231231"].max()
    b = ban[ban.version == v].groupby("hs07").share.max()

    imp = pd.read_parquet(PROC / "ru_imports" / "ru_imports_hs6.parquet").rename(columns={"hs6": "hs07"})
    imp = imp[imp.hs07.str[:2].astype(int).between(28, 97)]
    W = imp[(imp.group == "west") & imp.year.between(2019, 2021)].groupby("hs07").v.mean()
    W = W[W > 0]
    shocks = pd.DataFrame({"hs07": W.index, "W": W.values})
    shocks["hs2"] = shocks.hs07.str[:2]
    shocks["hs4"] = shocks.hs07.str[:4]
    shocks["b"] = shocks.hs07.map(b).fillna(0.0)
    for s in ("hs2", "hs4"):
        shocks[f"bbar_{s}"] = shocks.groupby(s).b.transform("mean")
    OUT.mkdir(parents=True, exist_ok=True)
    shocks.to_csv(OUT / "product_shocks.csv", index=False)
    print(f"ban version {v}; {len(shocks)} products with 2019-21 Western imports (HS 28-97), "
          f"{(shocks.b > 0).sum()} banned; chapters {shocks.hs2.nunique()}, headings {shocks.hs4.nunique()}")
    var = shocks.groupby("hs2").b.agg(["mean", "std", "size"])
    print("chapters with no variation in ban status:", int((var["std"].fillna(0) == 0).sum()), "of", len(var))
    print("chapter 30 (pharmaceutical products):", var.loc["30"].round(3).to_dict() if "30" in var.index else "absent")

    pts = load("pts", ROOT / "data" / "scripts" / "processing" / "process_subclass_coverage_points.py")
    maps = {("field", k): pd.read_csv(PROC / "hs_field_maps" / f"hs07_field_{k}.csv", dtype={"hs07": str})
            .rename(columns={"field": "unit"}) for k in ("industry", "text", "alp")}
    for k in ("industry", "text"):
        maps[("subclass", k)] = pd.read_csv(PROC / "subclass_ban_coverage" / f"hs07_subclass_{k}.csv",
                                            dtype={"hs07": str}).rename(columns={"subclass": "unit"})
    maps[("subclass", "alp")] = pts.alp_map().rename(columns={"subclass": "unit"})

    # shuffled ban vectors, one set per stratum definition, shared by all maps and levels
    rng = np.random.default_rng(SEED)
    draws = {}
    for s in ("hs2", "hs4"):
        idx = shocks.groupby(s).indices
        B = np.empty((len(shocks), R))
        for r in range(R):
            col = shocks.b.to_numpy().copy()
            for rows in idx.values():
                col[rows] = col[rng.permutation(rows)]
            B[:, r] = col
        draws[s] = B

    pos = pd.Series(np.arange(len(shocks)), index=shocks.hs07)
    rows, drows = [], []
    for (level, mp), m in maps.items():
        x = m.merge(shocks[["hs07", "W"]], on="hs07")
        x["den"] = x.w * x.W
        units = np.sort(x.unit.unique())
        ui = pd.Series(np.arange(len(units)), index=units)
        S = np.zeros((len(units), len(shocks)))
        np.add.at(S, (ui[x.unit].to_numpy(), pos[x.hs07].to_numpy()), x.den.to_numpy())
        S /= S.sum(axis=1, keepdims=True)
        cov = S @ shocks.b.to_numpy()
        for s in ("hs2", "hs4"):
            exp_ = S @ shocks[f"bbar_{s}"].to_numpy()
            C = S @ draws[s]
            # the shuffles are exact draws of the assignment, so their mean is the analytic expectation up to
            # simulation error (5 Monte Carlo standard errors)
            mc = C.std(axis=1) / np.sqrt(R)
            assert (np.abs(C.mean(axis=1) - exp_) <= 5 * mc + 1e-9).all(), (level, mp, s)
            rows.append(pd.DataFrame({"level": level, "map": mp, "strata": s, "unit": units.astype(str), "coverage": cov,
                                      "expected": exp_, "recentered": cov - exp_}))
            d = pd.DataFrame(C, columns=np.arange(1, R + 1))
            d["unit"] = units.astype(str)
            d = d.melt(id_vars="unit", var_name="draw", value_name="coverage")
            drows.append(d.assign(level=level, map=mp, strata=s, draw=d.draw.astype(int)))
    ec = pd.concat(rows)

    # checks: actual coverage reproduces the stored end-2023 coverage of the main files
    f1 = pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage.csv")
    f2 = pd.read_csv(PROC / "ban_coverage" / "field_ban_coverage_alp.csv")
    fc = pd.concat([f1, f2]).query("sample == 'manuf' and event == 'eu2022' and year == 2023")[["map", "field", "coverage"]]
    m = ec[ec.level == "field"].merge(fc.rename(columns={"field": "unit"}).astype({"unit": str}),
                                      left_on=["map", ec[ec.level == "field"].unit.astype(str)],
                                      right_on=["map", "unit"], suffixes=("", "_stored"))
    d1 = (m.coverage - m.coverage_stored).abs().max()
    sc = pd.read_csv(PROC / "subclass_ban_coverage" / "subclass_ban_coverage_points.csv").query("point == 'end2023'")
    m2 = ec[ec.level == "subclass"].merge(sc.rename(columns={"subclass": "unit"})[["map", "unit", "coverage"]],
                                          on=["map", "unit"], suffixes=("", "_stored"))
    d2 = (m2.coverage - m2.coverage_stored).abs().max()
    print(f"check against stored coverage: fields {len(m)} rows, max diff {d1:.1e}; subclasses {len(m2)} rows, max diff {d2:.1e}")
    assert d1 < 1e-6 and d2 < 1e-6

    ec.to_csv(OUT / "expected_coverage.csv", index=False)
    pd.concat(drows).to_parquet(OUT / "coverage_draws.parquet", index=False)

    # summary: how much of the cross-unit variance in coverage is expected (structural) vs recentered
    for (level, mp, s), g in ec.groupby(["level", "map", "strata"]):
        print(f"{level:8s} {mp:8s} {s}: sd(cov) {g.coverage.std():.3f}, sd(expected) {g.expected.std():.3f}, "
              f"sd(recentered) {g.recentered.std():.3f}, corr(cov, expected) {g.coverage.corr(g.expected):.2f}")
    names = pd.read_csv(PROC / "title_fields" / "ru_domestic_field_year_imputed.csv").drop_duplicates("field").set_index("field").field_en
    t = ec[(ec.level == "field") & (ec.strata == "hs2")].assign(field_en=lambda d: d.unit.astype(int).map(names))
    t = t.pivot(index="field_en", columns="map", values=["coverage", "expected"]).round(2)
    print(t.sort_values(("coverage", "industry")).head(10).to_string())


if __name__ == "__main__":
    main()
