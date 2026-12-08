"""Japanese export and import bans on Russia by product and date.

Input : data/raw/jp_sanctions/egov_kamotsushorei_504M60000400015_YYYYMMDD_*.xml  (METI Ordinance No. 15 of 2022, goods
        banned for export to Russia/Belarus under Export Trade Control Order Annexed Table 2-3; 11 e-Gov consolidated
        versions 2022-03-18 to 2026-10-16, file date = enforcement date)
        data/raw/jp_sanctions/kokuji_yunyukohyo.pdf  (current import notice, read by hand for J3; not parsed)
Output: data/clean/sanctions_lists/jp_ban_codes.csv  country, flow, version, source, code, ex  (format S1-S3)

Rules (J1-J3)
  J1 export bans = tariff-schedule references in the ordinance, written in kanji numerals: 第ＸＸ・ＸＸ項 (4-digit
     heading) and 第ＸＸＸＸ・ＸＸ号 (6-digit subheading). Ranges "第Ａ項から第Ｂ項まで" are expanded. References inside a
     parenthesis that ends in 除く ("excluding ...") are dropped before reading. Items defined only by technical
     specification (most of the March 2022 list) have no code and are not counted (as EU Annex VII Part A).
     Luxury goods defined in the operational circular (付表5; only the current version was downloaded) are not
     counted.
  J2 version date = enforcement date of the consolidated version.
  J3 import bans: the import notice (輸入公表, section 3-7(1)) lists the Russia-origin goods; only the current
     version is available, so dates are those announced in the press releases:
       alcoholic beverages 2203-2206, 220710, 2208; wood 440121, 440122, 4403, 4408; machinery and electrical
       machinery 8407, 8409, 8412-8415, 8418, 8419, 8421, 8422, 8424, 8428, 8431, 8443, 8450, 8462, 8466, 8471,
       8473, 8477, 8479, 8481-8483, 8703, 8708, 8711, 8714 (plus the rest of that table): 19 Apr 2022 (press
       release of 12 Apr 2022);
       crude oil 2709: 5 Dec 2022; petroleum products 2710: 5 Feb 2023; both "ex" (price-cap and Sakhalin-2
       exemptions);
       non-industrial diamonds 710210, 710231, 710239: 1 Jan 2024 (date not in the downloaded files; assumed from
       the G7 timing, to be checked).
     The crab entries of 3-7(8) and (10) are certificate requirements, not bans, and are not counted.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "jp_sanctions"
OUT = ROOT / "data" / "clean" / "sanctions_lists" / "jp_ban_codes.csv"

KD = dict(zip("〇一二三四五六七八九", "0123456789"))
REF = r"第([〇一二三四五六七八九]{2}・[〇一二三四五六七八九]{2})項|第([〇一二三四五六七八九]{4}・[〇一二三四五六七八九]{2})号"

MACH = ("8407 8409 8412 8413 8414 8415 8418 8419 8421 8422 8424 8428 8431 8443 8450 8462 8466 8471 8473 8477 "
        "8479 8481 8482 8483 8703 8708 8711 8714").split()
IMPORT = [  # (date, source, codes, ex) -- rule J3
    ("20220419", "import notice: alcohol", ["2203", "2204", "2205", "2206", "220710", "2208"], False),
    ("20220419", "import notice: wood", ["440121", "440122", "4403", "4408"], False),
    ("20220419", "import notice: machinery", MACH, False),
    ("20221205", "import notice: crude oil", ["2709"], True),
    ("20230205", "import notice: petroleum products", ["2710"], True),
    ("20240101", "import notice: diamonds", ["710210", "710231", "710239"], False),
]


def num(s):
    return "".join(KD.get(ch, "") for ch in s)


def drop_exclusions(s):
    """Remove innermost full-width parentheses whose text ends in 除く (rule J1), repeatedly."""
    pat = re.compile(r"（[^（）]*除く。?）")
    while True:
        s2 = pat.sub("", s)
        if s2 == s:
            return s
        s = s2


def parse(path):
    s = re.sub(r"<[^>]+>", "", path.read_text(encoding="utf-8"))
    s = drop_exclusions(s)
    codes = set()
    for m in re.finditer(f"(?:{REF})から(?:{REF})まで", s):  # ranges
        a = num(m.group(1) or m.group(2))
        b = num(m.group(3) or m.group(4))
        if len(a) == len(b) == 4:
            codes |= {f"{x:04d}" for x in range(int(a), int(b) + 1)}
        elif len(a) == len(b) == 6 and a[:4] == b[:4]:
            codes |= {f"{x:06d}" for x in range(int(a), int(b) + 1)}
        else:
            codes |= {a, b}
    for m in re.finditer(REF, s):
        codes.add(num(m.group(1) or m.group(2)))
    return [{"source": "METI Ordinance 15/2022", "code": c, "ex": False} for c in sorted(codes)]


def main():
    out = []
    for p in sorted(RAW.glob("egov_kamotsushorei_504M60000400015_*.xml")):
        ver = p.stem.split("_")[3]
        r = pd.DataFrame(parse(p))
        if not r.empty:
            out.append(r.assign(version=ver))
    exp = pd.concat(out).assign(country="JP", flow="export")
    dates = sorted({d for d, *_ in IMPORT})
    imp = pd.DataFrame([{"version": v, "source": s, "code": c, "ex": ex}
                        for v in dates for d, s, cs, ex in IMPORT if d <= v for c in cs]).assign(country="JP",
                                                                                                    flow="import")
    cols = ["country", "flow", "version", "source", "code", "ex"]
    r = pd.concat([exp[cols], imp[cols]]).drop_duplicates()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r.to_csv(OUT, index=False)
    print(r.groupby(["version", "flow"]).code.nunique().unstack(fill_value=0).to_string())
    last = exp[exp.version == exp.version.max()]
    print("export codes by chapter, latest:", last.code.str[:2].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
