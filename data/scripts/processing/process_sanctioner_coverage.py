"""Ban coverage by technology field for each sanctioner group (US, EU, UK, Other, Total) and each direction (export bans,
import bans, both), at the end of every quarter 2021Q4-2026Q3. Generalises rule C1 (process_ban_coverage.py), whose
outputs are unchanged.

Input : data/processed/sanction_lists/ban_hs07.csv            (process_sanction_lists_hs07.py)
        data/processed/ru_trade/ru_trade_partner_hs6.parquet    (process_ru_trade_partners.py)
        data/processed/hs_field_maps/hs07_field_{text,industry,alp}.csv
Output: data/processed/sanction_lists/field_sanctioner_coverage.csv
          map, sample, weighting, date, sanctioner, flow, field, field_en, coverage, coverage_noex
        data/processed/sanction_lists/national_sanctioner_coverage.csv   same without map/field (all products)
        data/processed/sanction_lists/field_sanctioner_trade_base.csv   map, sample, sanctioner, flow, field, base
          (the group's pre-war trade with Russia in the field, thousand US$/yr: denominator of "own")

Notation. c = coalition country, hs = HS07 product, f = field, w(hs,f) = map weight, t = quarter-end date.
  b^X_c(hs,t) = share of hs that country c bans for direction X in its list in force at t (latest version <= t);
                X = export (c may not sell to Russia) or import (c may not buy from Russia).
  M_c(hs) = Russia's imports from c, E_c(hs) = Russia's exports to c, both mean 2019-21 (BACI, thousand US$).
  V^export = M, V^import = E.

Rules (V1-V5)
  V1 sanctioner groups: US; EU (EU27); UK; Other = Japan, South Korea, Taiwan (the other coalition members with
     parsed lists); Total = US + EU + UK + Other. (UK split from Other on 8 Dec 2026, user request: the UK's
     early, gold-heavy import bans dominated Other.) Coalition members without a parsed list (Canada, Australia, New Zealand,
     Singapore, Switzerland incl. Liechtenstein, Norway, Iceland) ban nothing in the main measure but stay in the
     denominator. Variant groups "Other_efta" and "Total_efta" give Switzerland, Norway and Iceland the EU list
     (they adopt the EU annexes, with lags that are ignored here).
  V2 weighting "supplier" (additive; US + EU + UK + Other = Total):
        cov^X_G(f,t) = sum_hs w(hs,f) sum_{c in G} V^X_c(hs) b^X_c(hs,t) / sum_hs w(hs,f) V^X_West(hs)
     = the share of the field's pre-war trade with the whole coalition (in direction X) that was cut off by the
     trading partner's own ban.
     weighting "list" (the logic of the current main measure, rule C1):
        cov^X_G(f,t) = sum_hs w(hs,f) V^X_West(hs) max_{c in G} b^X_c(hs,t) / sum_hs w(hs,f) V^X_West(hs)
     = the share of the field's coalition trade in products that some member of G bans. Not additive. For G = EU,
     X = export this is rule C1 with the current EU parse.
     weighting "own" (added 8 Dec 2026, user request: "how much of the group's own trade with Russia is covered"):
        cov^X_G(f,t) = sum_hs w(hs,f) sum_{c in G} V^X_c(hs) b^X_c(hs,t) / sum_hs w(hs,f) sum_{c in G} V^X_c(hs)
     = the share of the group's own pre-war trade with Russia (in the field) that its own bans cover; 0-1 for every
     group, not additive (Total is the trade-weighted mean of the groups, over parsed members only). Fields where a
     group traded little give noisy values: the denominators are written to field_sanctioner_trade_base.csv.
  V3 both directions: cov^both_G = (num^export + num^import) / (den^export + den^import), i.e. coverage of the
     field's total pre-war trade (imports plus exports) with the coalition (with the group, for "own").
  V4 samples as C3: manuf = HS chapters 28-97, all = every chapter.
  V5 coverage_noex sets products banned only through "ex" (partial) codes to zero (as C2).
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
OUT = PROC / "sanction_lists"

EU27 = "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
LIST_OF = {"EU": "EU", "US": "US", "GB": "UK", "JP": "JP", "KR": "KR", "TW": "TW"}  # partner -> list country
UNPARSED = ["CA", "AU", "NZ", "SG", "CH", "NO", "IS"]
EFTA = ["CH", "NO", "IS"]
GROUPS = {"US": ["US"], "EU": ["EU"], "UK": ["GB"], "Other": ["JP", "KR", "TW"],
          "Total": ["US", "EU", "GB", "JP", "KR", "TW"],
          "Other_efta": ["JP", "KR", "TW"] + EFTA, "Total_efta": ["US", "EU", "GB", "JP", "KR", "TW"] + EFTA}
FLOWS = {"export": "ru_imports", "import": "ru_exports"}
DATES = pd.date_range("2021-12-31", "2026-09-30", freq="QE")


def main():
    trade = pd.read_parquet(PROC / "ru_trade" / "ru_trade_partner_hs6.parquet")
    trade = trade[trade.year.between(2019, 2021) & (trade.partner != "XX") & (trade.partner != "CN")]
    trade["p"] = trade.partner.where(~trade.partner.isin(EU27), "EU")
    V = {X: trade[trade.flow == fl].groupby(["hs6", "p"]).v.sum().div(3).unstack(fill_value=0)
         for X, fl in FLOWS.items()}
    hs = sorted(set(V["export"].index) | set(V["import"].index))
    for X in V:
        V[X] = V[X].reindex(hs, fill_value=0)
        V[X]["West"] = V[X].sum(axis=1)
    chap = pd.Series([int(h[:2]) for h in hs], index=hs)

    ban = pd.read_csv(PROC / "sanction_lists" / "ban_hs07.csv", dtype={"version": str, "hs07": str})

    def b(country, X, t, noex):
        """share banned by country's list for direction X in force at t, indexed by hs (rule V1/V5)."""
        g = ban[(ban.country == country) & (ban.flow == X) & (ban.version <= t.strftime("%Y%m%d"))]
        if g.empty:
            return pd.Series(0.0, index=hs)
        g = g[g.version == g.version.max()].set_index("hs07")
        s = g.share.where(~g.ex_only, 0) if noex else g.share
        return s.reindex(hs, fill_value=0.0)

    # per hs: numerators for each (date, group, flow, weighting, noex)
    rows = {}
    for t in DATES:
        for X in FLOWS:
            for noex in (False, True):
                bb = {p: b(LIST_OF.get(p, "EU"), X, t, noex) for p in list(LIST_OF) + EFTA}
                for G, members in GROUPS.items():
                    sup = sum(V[X][p] * bb[p] for p in members)
                    lst = V[X]["West"] * pd.concat([bb[p] for p in members], axis=1).max(axis=1)
                    rows[(t, G, X, "supplier", noex)] = sup
                    rows[(t, G, X, "list", noex)] = lst
    num = pd.DataFrame(rows)  # hs x keys
    num.columns.names = ["date", "sanctioner", "flow", "weighting", "noex"]
    den = pd.DataFrame({X: V[X]["West"] for X in FLOWS})
    denG = pd.DataFrame({(G, X): sum(V[X][p] for p in members) for G, members in GROUPS.items() for X in FLOWS})
    print("pre-war coalition trade (bn US$/yr), share without a parsed list:")
    for X in FLOWS:
        tot = V[X][[c for c in V[X].columns if c != "West"]].sum()
        print(f"  {X} bans weight Russia's {FLOWS[X]}: {tot.sum() / 1e6:.1f} bn;",
              "unparsed members", f"{tot[UNPARSED].sum() / tot.sum():.3f}", "EFTA", f"{tot[EFTA].sum() / tot.sum():.3f}")

    maps = {"national": pd.DataFrame({"hs07": hs, "field": 0, "w": 1.0})}
    for m in ["text", "industry", "alp"]:
        maps[m] = pd.read_csv(PROC / "hs_field_maps" / f"hs07_field_{m}.csv", dtype={"hs07": str})[["hs07", "field", "w"]]

    out, bases = [], []
    for mname, mp in maps.items():
        for sname, keep in [("manuf", chap.between(28, 97)), ("all", chap > 0)]:
            W = (mp[mp.hs07.isin(chap.index[keep])].pivot_table(index="hs07", columns="field", values="w",
                                                                  aggfunc="sum").reindex(hs, fill_value=0).fillna(0))
            Nf = W.T.values @ num.values  # field x keys
            Df = W.T.values @ den.values  # field x flows
            nf = pd.DataFrame(Nf, index=W.columns, columns=num.columns)
            df = pd.DataFrame(Df, index=W.columns, columns=den.columns)
            dg = pd.DataFrame(W.T.values @ denG.values, index=W.columns, columns=denG.columns)
            for X in FLOWS:
                part = nf.xs(X, axis=1, level="flow").div(df[X], axis=0)
                out.append(part.stack(["date", "sanctioner", "weighting", "noex"], future_stack=True)
                           .rename("cov").reset_index().assign(flow=X, map=mname, sample=sname))
            # "own": supplier numerators over the group's own trade
            sup = {X: nf.xs(X, axis=1, level="flow").xs("supplier", axis=1, level="weighting") for X in FLOWS}
            for X, num_x, den_x in [("export", sup["export"], lambda G: dg[(G, "export")]),
                                    ("import", sup["import"], lambda G: dg[(G, "import")]),
                                    ("both", sup["export"] + sup["import"],
                                     lambda G: dg[(G, "export")] + dg[(G, "import")])]:
                own = pd.concat({G: num_x.xs(G, axis=1, level="sanctioner").div(den_x(G).replace(0, np.nan), axis=0)
                                 for G in GROUPS}, axis=1, names=["sanctioner"])
                out.append(own.stack(["sanctioner", "date", "noex"], future_stack=True).rename("cov").reset_index()
                           .assign(flow=X, map=mname, sample=sname, weighting="own"))
                bases.append(pd.DataFrame({G: den_x(G) for G in GROUPS}).rename_axis("field").reset_index()
                             .melt(id_vars="field", var_name="sanctioner", value_name="base")
                             .assign(flow=X, map=mname, sample=sname))
            both = (nf.xs("export", axis=1, level="flow") + nf.xs("import", axis=1, level="flow")).div(
                df["export"] + df["import"], axis=0)
            out.append(both.stack(["date", "sanctioner", "weighting", "noex"], future_stack=True)
                       .rename("cov").reset_index().assign(flow="both", map=mname, sample=sname))
    r = pd.concat(out)
    r = (r.pivot_table(index=["map", "sample", "weighting", "date", "sanctioner", "flow", "field"], columns="noex",
                       values="cov").rename(columns={False: "coverage", True: "coverage_noex"}).reset_index())
    r.columns.name = None
    r["date"] = r.date.dt.strftime("%Y-%m-%d")
    names = (pd.read_csv(PROC / "title_fields" / "ru_domestic_field_year_imputed.csv")
             .drop_duplicates("field").set_index("field").field_en)
    nat = r[r["map"] == "national"].drop(columns=["map", "field"])
    nat.to_csv(OUT / "national_sanctioner_coverage.csv", index=False)
    f = r[r["map"] != "national"].copy()
    f["field_en"] = f.field.map(names)
    f.to_csv(OUT / "field_sanctioner_coverage.csv", index=False)
    bs = pd.concat(bases)
    bs[bs["map"] != "national"][["map", "sample", "sanctioner", "flow", "field", "base"]].to_csv(
        OUT / "field_sanctioner_trade_base.csv", index=False)

    q4 = nat[nat.date.str[5:] == "12-31"]
    for w in ["supplier", "own", "list"]:
        print(f"\nnational coverage, weighting = {w}, year ends:")
        print(q4[q4.weighting == w].pivot_table(index=["sample", "flow", "sanctioner"], columns="date",
                                                values="coverage").round(3).to_string())
    a = f[(f.date == "2023-12-31") & (f["sample"] == "manuf") & (f.sanctioner.isin(["US", "EU", "UK", "Other", "Total"]))]
    for m in ["industry", "alp"]:
        x = a[a["map"] == m].pivot_table(index="field", columns=["weighting", "flow", "sanctioner"], values="coverage")
        print(f"\nfield coverage end-2023 (manuf, {m}) summary:\n", x.describe().T[["mean", "std", "min", "max"]]
              .round(3).to_string())


if __name__ == "__main__":
    main()
