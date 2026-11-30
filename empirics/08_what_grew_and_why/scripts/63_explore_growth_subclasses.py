"""Which technologies inside the growing fields gained patents after 2022, and who filed them? (26 Nov 2026;
question: why did biotech / medical / pharma patenting rise so much?) Descriptive.

Population: domestic invention patents, mass filers dropped (as the main panels), with official IPC codes from the
Rospatent API extract (which also carries titles and holder names). Pre = filing years 2019-2021, post = 2023-2024
(yearly means; 2022 transition, 2025 truncated by the grant lag). Counts are fractional over a patent's distinct units.
(1) IPC subclasses (4 characters) and main groups (e.g. A61K 36) ranked by the change in patents per year;
(2) university share of each unit's change;
(3) holders with the largest increase inside the five health/chemistry fields (13 medical technology, 14 organic fine
    chemistry, 15 biotechnology, 16 pharmaceuticals, 18 food chemistry);
(4) for the top main groups, the most frequent title words (Russian) and example titles.
Output: empirics/08_what_grew_and_why/tables/growth_subclasses.csv (with the WIPO field of each subclass), growth_maingroups.csv, growth_health_holders.csv,
        growth_maingroup_titles.csv
"""
import collections
import importlib.util
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
TAB = Path(__file__).resolve().parents[1] / "tables"  # this topic's tables
sp = importlib.util.spec_from_file_location("s10", ROOT / "data" / "scripts" / "processing" / "process_ru_patents_google.py")
s10 = importlib.util.module_from_spec(sp)
sp.loader.exec_module(s10)
BY_GROUP, BY_SUB, NAMES = s10.concordance()
PRE, POST = [2019, 2020, 2021], [2023, 2024]
HEALTH = {13, 14, 15, 16, 18}


def field_of(code):
    m = re.match(r"([A-H]\d\d[A-Z])\s*(\d+)/", code)
    return (BY_GROUP.get((m.group(1), m.group(2))) or BY_SUB.get(m.group(1))) if m else None


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


reg = pd.read_parquet(ROOT / "data" / "clean" / "rospatent" / "rospatent_inventions.parquet",
                      columns=["reg_no", "app_year", "domestic", "mass_filer", "holder_type", "holder1"])
reg["reg_no"] = reg.reg_no.astype(str)
reg = reg[reg.domestic & ~reg.mass_filer & reg.app_year.isin(PRE + POST)]
api = pd.read_parquet(ROOT / "data" / "clean" / "rospatent_api" / "rospatent_api_biblio.parquet", columns=["reg_no", "ipc", "title_ru"])
api["reg_no"] = api.reg_no.astype(str)
check(not api.reg_no.duplicated().any(), "API extract: reg_no not unique")
d = reg.merge(api, on="reg_no", how="inner")
cov = (d.groupby("app_year").size() / reg.groupby("app_year").size()).round(3)
print("share of register patents with API codes and titles, by filing year:\n", cov.to_string())
check(cov.min() > 0.9, f"API coverage below 90% in some year: {cov.to_dict()}")
d = d[d.ipc.str.len() > 0].copy()
d["period"] = d.app_year.map(lambda y: "pre" if y in PRE else "post")
d["subs"] = d.ipc.apply(lambda cs: sorted({c[:4] for c in cs if len(c) >= 4}))
d["groups"] = d.ipc.apply(lambda cs: sorted({m.group(1) + " " + m.group(2) for c in cs if (m := re.match(r"([A-H]\d\d[A-Z])\s*(\d+)/", c))}))
d["fields"] = d.ipc.apply(lambda cs: sorted({f for f in map(field_of, cs) if f}))
d["health"] = d.fields.apply(lambda fs: len(set(fs) & HEALTH) > 0)
d["uni"] = d.holder_type == "university"
nyears = {"pre": len(PRE), "post": len(POST)}


def growth(col, extra=()):
    x = d[["reg_no", "period", "uni", col, *extra]].explode(col).dropna(subset=[col])
    x["w"] = 1 / d[col].str.len().reindex(x.index)
    g = x.groupby([col, "period"]).w.sum().unstack(fill_value=0)
    gu = x[x.uni].groupby([col, "period"]).w.sum().unstack(fill_value=0)
    out = pd.DataFrame({"pre": g["pre"] / 3, "post": g["post"] / 2})
    out["change"] = out.post - out.pre
    out["pct"] = 100 * (out.post / out.pre - 1)
    out["uni_change"] = (gu.get("post", 0) / 2 - gu.get("pre", 0) / 3).reindex(out.index).fillna(0)
    return out.sort_values("change", ascending=False)


sub = growth("subs")
grp = growth("groups")
tot = d.groupby("period").size() / pd.Series(nyears)
print(f"\npatents per year: pre {tot['pre']:.0f}, post {tot['post']:.0f}, change {tot['post'] - tot['pre']:+.0f}")
check(abs(sub.change.sum() - (tot["post"] - tot["pre"])) < 1e-6, "subclass changes do not add up to the total change")
sub["field"] = sub.index.map(lambda k: BY_SUB.get(k))  # WIPO field of the subclass (None if split by main group)
sub.round(2).to_csv(TAB / "growth_subclasses.csv")
grp.round(2).to_csv(TAB / "growth_maingroups.csv")
print("\nTop 25 subclasses by change in patents per year:\n", sub.head(25).round(1).to_string())
print("\nBottom 15 subclasses:\n", sub.tail(15).round(1).to_string())
print("\nTop 30 main groups:\n", grp.head(30).round(1).to_string())

# holders inside the health/chemistry fields --------------------------------------------------------------------
h = d[d.health].groupby(["holder1", "holder_type", "period"]).size().unstack(fill_value=0)
h = pd.DataFrame({"pre": h.get("pre", 0) / 3, "post": h.get("post", 0) / 2})
h["change"] = h.post - h.pre
h = h.sort_values("change", ascending=False)
h.round(2).to_csv(TAB / "growth_health_holders.csv")
ht = d[d.health].groupby(["holder_type", "period"]).size().unstack(fill_value=0)
print("\nHealth/chemistry fields, patents per year by holder type:\n",
      pd.DataFrame({"pre": ht["pre"] / 3, "post": ht["post"] / 2}).assign(change=lambda t: t.post - t.pre).round(0).to_string())
print("\nTop 25 holders by increase (health/chemistry fields):\n", h.head(25).round(1).to_string())
top10 = h.head(10).change.sum(); allup = h.change.sum()
print(f"top 10 holders: {top10:+.0f} of {allup:+.0f} net in these fields; holders with any patent: {len(h)}")

# title words for the top main groups ---------------------------------------------------------------------------
STOP = set("для и в на с по из от к при его ее их а о об способ устройство применение получения получение " \
           "основе виде помощи средство средства способа или его".split())
rows = []
for g_ in grp.head(12).index:
    x = d[d.groups.apply(lambda gs: g_ in gs)]
    for per in ["pre", "post"]:
        t = x[x.period == per].title_ru.dropna().str.lower()
        words = collections.Counter(w for s in t for w in re.findall(r"[а-яё]{4,}", s) if w not in STOP)
        rows.append({"group": g_, "period": per, "n_patents": len(t),
                     "top_words": ", ".join(f"{w} ({c})" for w, c in words.most_common(12)),
                     "examples": " | ".join(x[x.period == per].sort_values("reg_no").title_ru.dropna().head(5))})
tw = pd.DataFrame(rows)
tw.to_csv(TAB / "growth_maingroup_titles.csv", index=False)
for r in tw[tw.period == "post"].itertuples():
    print(f"\n{r.group} (post, {r.n_patents} patents): {r.top_words}\n   e.g. {r.examples[:400]}")
