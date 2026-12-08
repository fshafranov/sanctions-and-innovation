"""Cross-check (not part of the measure): our parsed export-ban lists vs the Egorov, Korovkin, Makarin and Nigmatulina
(2025) data, country by country, on 30 May 2024 (the last date in their data). The pipeline does not read their data.

Input : data/raw/egorov_et_al_repl_files/data_sa_20241230.dta     (country2, date_s, code cut to <= 6 digits)
        data/processed/sanction_lists/ban_hs07.csv                (process_sanction_lists_hs07.py)
        data/processed/ru_trade/ru_trade_partner_hs6.parquet      (process_ru_trade_partners.py)
        data/clean/concordances/concord_hsvintage_hs07.csv
Output: data/processed/sanction_lists/check_egorov.csv  country, products and coalition-import shares banned in ours,
        theirs, both, only ours, only theirs (manufactured goods, HS 28-97, 2019-21 coalition imports as weights)

Their codes are treated as in their merge: a product is banned if the country's code is a prefix of it; codes dated
before 2022 are dropped (as they do); HS 2022 vintage. Share = fraction of the HS07 product's source codes banned,
as rule L1.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
DATE = "20240530"
PAIRS = {"EU": "EU", "US": "US", "UK": "GB", "JP": "JP", "KR": "KR", "TW": "TW"}  # ours -> their country2


def main():
    eg = pd.read_stata(ROOT / "data" / "raw" / "egorov_et_al_repl_files" / "data_sa_20241230.dta")
    eg["d"] = pd.to_datetime(eg.date_s).dt.strftime("%Y%m%d")
    eg = eg[(eg.d >= "20220101") & (eg.d <= DATE)]
    conc = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_hsvintage_hs07.csv", dtype=str)
    conc = conc[conc.vintage == "HS2022"].copy()
    conc["n_src"] = conc.groupby("hs07").src.transform("size")

    trade = pd.read_parquet(PROC / "ru_trade" / "ru_trade_partner_hs6.parquet")
    trade = trade[(trade.flow == "ru_imports") & trade.year.between(2019, 2021) & ~trade.partner.isin(["CN", "XX"])]
    W = trade.groupby("hs6").v.sum() / 3
    W = W[(W.index.str[:2].astype(int) >= 28) & (W.index.str[:2].astype(int) <= 97)]

    ban = pd.read_csv(PROC / "sanction_lists" / "ban_hs07.csv", dtype={"version": str, "hs07": str})
    ban = ban[(ban.flow == "export") & (ban.version <= DATE)]
    rows = []
    for ours, theirs in PAIRS.items():
        g = ban[ban.country == ours]
        o = (g[g.version == g.version.max()].set_index("hs07").share if not g.empty else pd.Series(dtype=float))
        codes = eg.loc[eg.country2 == theirs, "code"].astype(str).str.replace(r"\D", "", regex=True)
        src = conc[conc.src.apply(lambda s: any(s.startswith(c) for c in set(codes)))] if len(codes) else conc.iloc[:0]
        t = src.groupby("hs07").agg(n=("src", "nunique"), n_src=("n_src", "first"))
        t = (t.n / t.n_src) if len(t) else pd.Series(dtype=float)
        o, t = o.reindex(W.index, fill_value=0), t.reindex(W.index, fill_value=0)
        rows.append({"country": ours, "n_codes_theirs": codes.nunique(),
                     "products_ours": int((o > 0).sum()), "products_theirs": int((t > 0).sum()),
                     "share_ours": (W * o).sum() / W.sum(), "share_theirs": (W * t).sum() / W.sum(),
                     "share_both": (W * pd.concat([o, t], axis=1).min(axis=1)).sum() / W.sum(),
                     "share_only_ours": (W * (o - t).clip(lower=0)).sum() / W.sum(),
                     "share_only_theirs": (W * (t - o).clip(lower=0)).sum() / W.sum()})
    r = pd.DataFrame(rows).round(3)
    r.to_csv(PROC / "sanction_lists" / "check_egorov.csv", index=False)
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
