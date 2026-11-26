"""Shared helper (rule M4, 26 Nov 2026): ISIC Rev. 4 classes -> NACE Rev. 2 groups (3-digit) with the official UNSD
correspondence (data/clean/concordances/concord_isic4_nace2.csv, clean_isic4_nace2.py). Used by every script that
maps products or industries from ISIC to NACE: process_hs_field_maps.py, process_subclass_ban_coverage.py,
process_industry_panel.py, process_input_exposure.py, process_input_exposure_ru.py, process_map_variants.py.

Before M4 these scripts took the first 3 ISIC digits as the NACE group, which misassigns 43 of 137 manufacturing ISIC
classes (e.g. weapons to "tanks and containers"). Imported with importlib (scripts are run as files, not a package).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]


def isic_nace3():
    """isic4 -> nace3 with weight w (sums to 1 per isic4): equal split over the ISIC class's NACE classes."""
    c = pd.read_csv(ROOT / "data" / "clean" / "concordances" / "concord_isic4_nace2.csv", dtype={"isic4": str, "nace4": str})
    return c.groupby(["isic4", "nace3"]).w.sum().reset_index()


def to_nace3(links, weight="k", groups=None):
    """Spread rows with an `isic4` column and a weight column over NACE groups: returns the rows repeated per NACE
    group with `nace3` and the weight multiplied by the correspondence share. ISIC classes missing from the
    correspondence are reported and dropped. If `groups` is given, a NACE group outside it is spread equally over
    the given groups of the same division (and dropped if the division has none)."""
    m = isic_nace3()
    x = links.merge(m, on="isic4", how="left")
    miss = x[x.nace3.isna()].isic4.unique()
    if len(miss):
        print(f"  ISIC classes not in the UNSD correspondence (dropped): {sorted(miss)[:12]}{' ...' if len(miss) > 12 else ''}")
    x = x.dropna(subset=["nace3"])
    x["nace3"] = x.nace3.astype(int)
    x[weight] = x[weight] * x.w
    x = x.drop(columns="w")
    if groups is None:
        return x
    groups = sorted(set(groups))
    ok = x[x.nace3.isin(groups)]
    rest = x[~x.nace3.isin(groups)].copy()
    if len(rest):
        by_div = pd.DataFrame({"g": groups}).assign(div=lambda d: d.g // 10)
        rest["div"] = rest.nace3 // 10
        sp = rest.merge(by_div, on="div")
        sp[weight] = sp[weight] / sp["div"].map(by_div.groupby("div").size())   # equal split over the division's groups
        sp = sp.drop(columns=["nace3", "div"]).rename(columns={"g": "nace3"})
        lost = sorted(set(rest.nace3) - set(rest[rest["div"].isin(by_div["div"])].nace3))
        print(f"  NACE groups outside the target list: {sorted(set(rest.nace3))[:12]}; spread over their division"
              + (f"; dropped (no group in division): {lost}" if lost else ""))
        ok = pd.concat([ok, sp], ignore_index=True)
    return ok
