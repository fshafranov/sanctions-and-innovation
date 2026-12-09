"""Shared helpers for Russian organisation names (not a pipeline step): a normalised name core for matching
(rule HN1) and ownership from the legal form written in the name (rule HN2). Used by clean_opensanctions.py,
process_holder_ownership.py and process_listed_holders.py (9 Dec 2026).

HN1 core(name): lower case, ё -> е, quotes unified, text in brackets dropped (abbreviations, status words such as
    "(национальный исследовательский университет)"), the legal-form phrases in LEGAL and the abbreviations in ABBR
    removed, everything but letters and digits replaced by spaces. Two names match when their cores are equal.
HN2 legal_form(name): "state" = federal or municipal unitary or treasury enterprise, state budget or autonomous
    institution (incl. public universities and Academy institutes), state corporation, or the Russian Federation as
    holder (state-owned by law); "private" = limited liability company or closed / non-public joint-stock company;
    "jsc" = public or open joint-stock company or plain AO (ownership cannot be read from the name: many are state
    holdings' subsidiaries); "unknown" otherwise.
"""
import re

LEGAL = [
    "федеральное государственное бюджетное образовательное учреждение высшего профессионального образования",
    "федеральное государственное бюджетное образовательное учреждение высшего образования",
    "федеральное государственное автономное образовательное учреждение высшего профессионального образования",
    "федеральное государственное автономное образовательное учреждение высшего образования",
    "федеральное государственное казенное военное образовательное учреждение высшего образования",
    "государственное образовательное учреждение высшего профессионального образования",
    "федеральное государственное бюджетное учреждение науки", "федеральное государственное бюджетное учреждение",
    "федеральное государственное унитарное предприятие", "федеральное казенное предприятие",
    "общество с ограниченной ответственностью", "публичное акционерное общество", "открытое акционерное общество",
    "закрытое акционерное общество", "непубличное акционерное общество", "акционерное общество",
    "автономная некоммерческая организация", "государственная корпорация", "научно-производственное предприятие",
]
ABBR = r"\b(ооо|оао|зао|пао|ао|нао|фгуп|фгбу|фгбоу во|фгаоу во|фкп|ано|гк|нпп|ап|ооо нпп)\b"


def core(s) -> str:
    s = str(s).lower().replace("ё", "е")
    s = re.sub(r"[«»“”„\"']", '"', s)
    s = re.sub(r"\([^()]*\)", " ", s)
    for p in LEGAL:
        s = s.replace(p, " ")
    s = re.sub(ABBR, " ", s)
    s = re.sub(r"[^0-9a-zа-я]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def legal_form(x) -> str:
    x = str(x).lower().replace("ё", "е")
    if re.search(r"российская федерация, от имени|государственная корпорация|госкорпорац", x):
        return "state"
    if re.search(r"унитарн|фгуп|\bгуп\b|казенн|\bфкп\b", x):
        return "state"
    if re.search(r"бюджетн|автономн\w* (образоват|учрежд)|государственн\w* (военн\w* )?(научн\w* |образовательн\w* )?учрежд"
                 r"|\bфгбу|\bфгау|\bфгбоу|\bфгаоу|\bгоу\b|академи\w+ наук", x):
        return "state"
    if re.search(r"закрыт\w* акционерн|\bзао\b|непубличн\w* акционерн", x):
        return "private"
    if re.search(r"акционерн|\bпао\b|\bоао\b|\bао\b|\bнао\b", x):
        return "jsc"
    if re.search(r"ограниченн\w* ответств|\bооо\b", x):
        return "private"
    return "unknown"
