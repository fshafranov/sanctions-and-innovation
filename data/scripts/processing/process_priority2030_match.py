"""Russian domestic invention patents of universities, flagged by participation in "Priority 2030" (P1, 28 Nov 2026;
user request: test whether the post-2021 growth of university patents reflects the programme's patent targets).

Input : data/raw/priority2030/participants_20261128.json (acquire_priority2030.py; current list, no entry year)
        data/processed/patent_quality/ru_domestic_patent_quality.parquet (filing year, fields, holder type, quality measures)
        data/clean/rospatent/rospatent_inventions.parquet (first holder name)
Matching (no INN in the patent register): both names reduced to a key = the text inside the outermost quotes (the
university's own name), lower case, ё -> е, brackets and "имени ..." dropped, punctuation removed. A holder matches a
participant if the keys are equal, or if one key contains the other and the extra words are only abbreviations
(<= 7 letters, e.g. "фгбоу", "ниу", "белгу", "станкин") or administrative / honorific words (ADMIN). The longest
matching participant key wins. Extra substantive words reject the match, so "московский государственный университет"
(not a participant) does not match "... университет геодезии и картографии", and "воронежский государственный
университет инженерных технологий" does not match "воронежский государственный университет".
Unit for non-participants: the same key (name variants over time collapse to one unit; renamed universities do not).
Output: data/processed/priority2030/university_patents.parquet: reg_no, app_year, fields, unit (participant id or key),
        named (False: truncated holder name without a university word, unusable as a unit), participant (bool), p_group (track), p_founder (ministry), fwd3, inforce, team, scope, npl_any
        data/processed/priority2030/university_patents.csv (the same, fields as "13|15", for R)
        data/processed/priority2030/holder_match.csv: holder name, key, participant id, match type, patents (for audit)
Checks: every participant with any patent-like name is listed with its patent count; match shares printed.
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "processed" / "priority2030"
ADMIN = set("государственное государственный образовательное учреждение высшего профессионального образования бюджетное "
            "автономное казенное федеральное федерального агентства по здравоохранению и социальному развитию мпс россии "
            "министерства здравоохранения российской федерации императора александра петра великого i университет национальный "
            "исследовательский".split())


def key(s):
    s = str(s or "").replace("ё", "е").replace("Ё", "Е")
    m = re.search(r'[«"](.+)[»"]', s)
    s = (m.group(1) if m else s).lower()
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"\bимени\b.*$|\bим\.\s.*$", "", s)
    s = re.sub(r"[^а-яa-z0-9 -]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def extra_ok(long, short):
    if short not in long:
        return False
    rest = long.replace(short, " ").split()
    return all(len(w) <= 7 or w in ADMIN for w in rest)


# Predecessor names of participants renamed or merged (from general knowledge, 28 Nov 2026; found as non-participant
# units whose patents stop when the participant's start): regex on the key -> participant id.
PRED = {
    r"стали и сплавов|\bмисис\b": "nncym1tit8",  # МИСИС (Moscow Institute of Steel and Alloys)
    r"медико-стоматологическ": "iuy2cfyblp",  # Russian University of Medicine (former Moscow State Medical-Dental University)
    r"информационных технологий механики и оптики|\bитмо\b": "d9yz4kbcs4",  # ИТМО
    r"самарский государственный аэрокосмический": "7il9n1naj6",  # Samara University
    r"^московский технологический университет$|радиотехники электроники и автоматики|\bмирэа\b": "chfjnbc9gd",  # RTU MIREA
    r"нижегородская государственная медицинская академия": "vt81dqczsu",  # ПИМУ
    r"^башкирский государственный университет$|уфимский государственный авиационный технический": "la5zy15hzd",  # УУНиТ (2022 merger)
    r"саратовский государственный аграрный университет": "heo0www7bu",  # Vavilov University (2022 rename)
}


def match(k, keys):
    if k in keys:
        return keys[k], "exact"
    for pat, pid in PRED.items():
        if re.search(pat, k):
            return pid, "predecessor"
    c = [pk for pk in keys if len(pk) >= 15 and len(k) >= 15 and (extra_ok(k, pk) or extra_ok(pk, k))]
    return (keys[max(c, key=len)], "contains") if c else (None, None)


def main():
    p = pd.DataFrame(json.loads((ROOT / "data" / "raw" / "priority2030" / "participants_20261128.json").read_text())["data"]["participants"])
    assert p.id.is_unique and len(p) == 141
    p["key"] = p.name.map(key)
    keys = dict(zip(p.key, p.id))
    assert len(keys) == len(p), "two participants share a key"
    q = pd.read_parquet(ROOT / "data" / "processed" / "patent_quality" / "ru_domestic_patent_quality.parquet",
                        columns=["reg_no", "app_year", "holder_type", "fields", "fwd3", "inforce", "team", "scope", "npl_any"])
    q["reg_no"] = q.reg_no.str.lstrip("﻿")
    reg = pd.read_parquet(ROOT / "data" / "clean" / "rospatent" / "rospatent_inventions.parquet", columns=["reg_no", "holder1"])
    reg["reg_no"] = reg.reg_no.astype(str).str.replace("﻿", "")
    u = q[q.holder_type == "university"].merge(reg, on="reg_no", how="left", validate="1:1")
    assert u.holder1.notna().mean() > 0.99
    names = u.groupby("holder1").size().rename("patents").reset_index()
    names["key"] = names.holder1.map(key)
    names[["pid", "how"]] = pd.DataFrame(names.key.map(lambda k: match(k, keys)).tolist(), index=names.index)
    OUT.mkdir(parents=True, exist_ok=True)
    names.to_csv(OUT / "holder_match.csv", index=False)
    u = u.merge(names[["holder1", "key", "pid"]], on="holder1", how="left")
    u["participant"] = u.pid.notna()
    u["unit"] = u.pid.fillna("k:" + u.key)
    # truncated register names ("Государственное", "... учреждение высшего") cannot be matched: flagged, not a unit
    u["named"] = u.participant | u.key.str.contains(r"университет|академи|институт|училищ|консерватор", regex=True)
    u = u.merge(p[["id", "group", "founder", "shortName"]].rename(columns={"id": "pid", "group": "p_group", "founder": "p_founder",
                                                                          "shortName": "p_name"}), on="pid", how="left")
    cols = ["reg_no", "app_year", "fields", "unit", "named", "participant", "p_name", "p_group", "p_founder", "fwd3", "inforce", "team", "scope", "npl_any"]
    u[cols].to_parquet(OUT / "university_patents.parquet", index=False)
    u[cols].assign(fields=u.fields.map(lambda f: "|".join(str(int(x)) for x in f))).to_csv(OUT / "university_patents.csv", index=False)
    pc = u[u.participant].groupby("pid").size()
    p["patents"] = p.id.map(pc).fillna(0).astype(int)
    print(names.how.value_counts(dropna=False).to_string())
    print(f"university patents by participants: {u.participant.mean():.3f}; participants with patents: {(p.patents > 0).sum()} of {len(p)}")
    print("participants without patents:", ", ".join(p[p.patents == 0].shortName))
    print(names[names.how == "contains"].sort_values("patents", ascending=False).head(15)[["key", "pid", "patents"]].to_string())


if __name__ == "__main__":
    main()
