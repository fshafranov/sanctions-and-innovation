"""Official ISIC Rev. 4 -> NACE Rev. 2 correspondence at class level (rule M4, 26 Nov 2026).

Replaces the earlier rule "NACE group = first 3 digits of the ISIC class", which is wrong wherever NACE splits an ISIC
group into several groups (43 of 137 manufacturing ISIC classes, e.g. ISIC 2520 weapons -> NACE 25.40, not 25.2 tanks
and containers; ISIC 2030 man-made fibres -> NACE 20.60, not 20.3 paints; ISIC 2821 agricultural machinery -> NACE
28.30, not 28.2).
Source table (UN Statistics Division): each NACE class belongs to exactly one ISIC class (NACE2part = 0 throughout);
an ISIC class with ISIC4part = 1 is split over several NACE classes. Without output data to weight the split, an ISIC
class is split equally over its NACE classes (w = 1 / number of NACE classes), then summed to NACE groups.

Input : data/raw/concordances/unsd_isic4_nace2/ISIC4_NACE2.txt (unstats.un.org, retrieved 26 Nov 2026, 18,838 bytes)
Output: data/clean/concordances/concord_isic4_nace2.csv   isic4, nace4, nace3, w   (w sums to 1 per isic4)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
F = ROOT / "data" / "raw" / "concordances" / "unsd_isic4_nace2" / "ISIC4_NACE2.txt"


def main():
    d = pd.read_csv(F, dtype=str)
    assert list(d.columns) == ["ISIC4code", "ISIC4part", "NACE2code", "NACE2part"], d.columns
    d = d[d.ISIC4code.str.fullmatch(r"\d{4}") & d.NACE2code.str.fullmatch(r"\d\d\.\d\d")].copy()
    assert (d.NACE2part == "0").all(), "a NACE class maps to several ISIC classes: equal splitting would be wrong"
    assert not d.NACE2code.duplicated().any(), "a NACE class appears twice"
    d["nace4"] = d.NACE2code.str.replace(".", "", regex=False)
    d["nace3"] = d.nace4.str[:3].astype(int)
    d["w"] = 1 / d.groupby("ISIC4code").nace4.transform("size")
    out = d.rename(columns={"ISIC4code": "isic4"})[["isic4", "nace4", "nace3", "w"]].sort_values(["isic4", "nace4"])
    out.to_csv(ROOT / "data" / "clean" / "concordances" / "concord_isic4_nace2.csv", index=False)
    m = out[out.isic4.str[:2].astype(int).between(10, 33)]
    wrong = m.groupby("isic4").apply(lambda g: (g.nace3 != int(g.name[:3])).any(), include_groups=False)
    print(f"{out.isic4.nunique()} ISIC classes, {len(out)} links; manufacturing: {m.isic4.nunique()} classes, "
          f"{(m.groupby('isic4').size() > 1).sum()} split over several NACE classes, "
          f"{wrong.sum()} whose NACE group differs from the first 3 ISIC digits")


if __name__ == "__main__":
    main()
