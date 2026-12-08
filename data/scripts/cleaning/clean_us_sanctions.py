"""US export and import bans on Russia by product and date: export side from every eCFR version of 15 CFR part 746,
import side from the executive orders and OFAC determinations (hand-coded to HS, see U3).

Input : data/raw/us_sanctions/ecfr_15cfr746_YYYY-MM-DD.xml  (32 point-in-time versions, 2022-01-01 to 2026-07-23)
        data/raw/us_sanctions/fr_*.pdf                      (EOs 14066, 14068, 14114 and OFAC determinations; read by
                                                             hand for U3, not parsed)
Output: data/clean/sanctions_lists/us_ban_codes.csv  country, flow, version, source, code, ex  (format of rule S1-S3,
        clean_eu_import_bans.py)

Rules (U1-U4)
  U1 export bans = HTS-6 codes in Supplements No. 2, 4, 5 and 7 to part 746 (licence requirements under 746.8 with a
     policy of denial: industry sector lists, luxury goods, the Common High Priority items). Supplement 6 (chemicals
     by CAS number) and the Commerce Control List (ECCNs) carry no HS codes and are not counted, as Annex VII Part A
     on the EU side. Code = every 4- to 10-digit number in the first cell of a table row ("847989 or 854370").
  U2 versions before 2022-03-03 are dropped: Supplement 2 was then the 2014 oil-exploration licence list (as the
     EU's Annex II, rule B4). Version date = eCFR content date (the day the amended text took effect).
  U3 import bans are written in the EOs as product names, not codes. Hand-coded HS (HS 2007 headings/subheadings)
     and effective dates:
       EO 14066 (8 Mar 2022): crude oil 2709; petroleum fuels, oils and products of their distillation 2710, 2712,
         2713; liquefied natural gas 271111; coal and coal products 2701, 2702, 2704.
       EO 14068 (11 Mar 2022): fish, seafood and preparations thereof 03, 1604, 1605; alcoholic beverages 2203-2206,
         2208 (2207, undenatured ethanol, left out); non-industrial diamonds 710210, 710231, 710239 (the subheadings
         named in EO 14114).
       OFAC determination of 28 Jun 2022 (87 FR 56590): gold 7108.
       OFAC determination of 12 Apr 2024, in force 13 Apr 2024 (89 FR 48324): aluminium, copper and nickel, coded as
         the unwrought headings 7601, 7402, 7403, 7502 (the determination names the metals, not codes).
       OFAC determinations under EO 14114 (89 FR 16450): diamond jewellery 7113 from 1 Sep 2024, as "ex" (only
         jewellery with Russian diamonds).
  U4 tariffs (Column 2 rates from Apr 2022, the 200% aluminium duty of Mar 2023) are not bans and are not counted.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "us_sanctions"
OUT = ROOT / "data" / "clean" / "sanctions_lists" / "us_ban_codes.csv"
SUPPS = {"2", "4", "5", "7"}

IMPORT = [  # (effective date, source, codes, ex)  -- rule U3
    ("20220308", "EO 14066 energy", ["2709", "2710", "2712", "2713", "271111", "2701", "2702", "2704"], False),
    ("20220311", "EO 14068 seafood", ["03", "1604", "1605"], False),
    ("20220311", "EO 14068 alcohol", ["2203", "2204", "2205", "2206", "2208"], False),
    ("20220311", "EO 14068 diamonds", ["710210", "710231", "710239"], False),
    ("20220628", "EO 14068 gold determination", ["7108"], False),
    ("20240413", "EO 14068 Al/Cu/Ni determination", ["7601", "7402", "7403", "7502"], False),
    ("20240901", "EO 14114 diamond jewellery", ["7113"], True),
]


def parse(path):
    t = path.read_text(encoding="utf-8")
    sup = {m.group(1): m.start() for m in re.finditer(r'<DIV9 N="Supplement No\. (\d+) to Part 746"', t)}
    rows = []
    for k, pos in sup.items():
        if k not in SUPPS:
            continue
        end = min([p for p in sup.values() if p > pos] + [len(t)])
        for cell in re.findall(r"<TR>\s*<TD[^>]*>(.*?)</TD>", t[pos:end], re.S):
            cell = re.sub(r"<[^>]+>", " ", cell)
            for c in re.findall(r"\b\d{4}(?:\.?\d{2}){0,3}\b", cell):
                rows.append({"source": f"Supplement {k}", "code": c.replace(".", "")[:6], "ex": False})
    return rows


def main():
    out = []
    for p in sorted(RAW.glob("ecfr_15cfr746_*.xml")):
        ver = p.stem.split("_")[-1].replace("-", "")
        if ver < "20220303":
            continue  # U2
        out.append(pd.DataFrame(parse(p)).assign(version=ver))
    exp = pd.concat(out).assign(country="US", flow="export")

    # U3: cumulative import list, one version per effective date
    dates = sorted({d for d, *_ in IMPORT})
    imp = pd.DataFrame([{"version": v, "source": s, "code": c, "ex": ex}
                        for v in dates for d, s, cs, ex in IMPORT if d <= v for c in cs]).assign(country="US",
                                                                                                    flow="import")
    cols = ["country", "flow", "version", "source", "code", "ex"]
    r = pd.concat([exp[cols], imp[cols]]).drop_duplicates()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r.to_csv(OUT, index=False)
    print(r.groupby(["version", "flow"]).code.nunique().unstack(fill_value=0).to_string())
    print(r[r.version == r[r.flow == "export"].version.max()].groupby("source").code.nunique().to_string())


if __name__ == "__main__":
    main()
