"""Regenerate empirics/README.md and each topic's README.md (script and figure lists from the files; questions from Q and
SHORT below). Run after adding scripts or figures: uv run python -I empirics/common/make_topic_readmes.py (28 Nov 2026)."""
import csv, re
from pathlib import Path
E = Path(__file__).resolve().parents[1]  # empirics/
Q = {
 "01_cross_country": "Do Western sanctions change innovation outcomes at the country level? The project's first design: local projections, staggered DiD and synthetic DiD for single cases (Russia 2014 and 2022, Iran 2012), with simulation, covariate and diagnostic checks. Superseded as the main design by the field-level test (02).",
 "02_main_design": "Did the EU export bans of 2022-23 reduce Russian domestic patenting in the technology fields they covered? First stages on Western imports, the pre-registered main test (35 WIPO fields, PPML, field and year FE), its re-estimation with official IPC codes, raw series and summary figures, descriptions of the ban-coverage measures, and the check that the final panels reproduce the stored results.",
 "03_main_robustness": "How robust is the main field result? Pre-trends (sector x year FE, pre-war controls, HonestDiD, small-cluster bootstrap), estimators (PPML, OLS, logs; weights), product-to-technology maps and their measurement error (ORIV), leave-one-out, IPC subclasses, a staggered dose over 2014 and 2022, the 2022 dual-use bans, and the title-classifier check.",
 "04_industry_inputs": "The test at the level of NACE 3-digit industries, and whether bans on inputs matter as well as bans on outputs (EU and BEA input-output, Rosstat input-output, unbanned Western inputs); industry pre-trends and a binary high/low split.",
 "05_episode_2014": "The 2014 sanctions episode: field triple difference against other countries, Rospatent document types, official-IPC event studies with a long pre-period, dual-use exposure, and filings by origin.",
 "06_filings_and_types": "Does the result hold on filings (applications) instead of grants, for foreign filers, and for all technical patents (inventions plus utility models)?",
 "07_spillovers": "Do the bans spill over to technologically close fields (neighbour exposure from co-classification), with both exposures corrected for map noise (ORIV)?",
 "08_what_grew_and_why": "Which fields grew after 2022, and why? Patent totals, growth by field, industry and IPC subclass, holder types and regions, who drove the growth in the health fields (incumbents, switchers, newcomers), method patents, the Priority 2030 university programme, and inventors moving between fields.",
 "09_inventors_mobility": "Do inventors and researchers stop patenting or leave Russia? Inventor exit by field, inventors reappearing abroad (Google Patents on BigQuery), and researcher moves (OpenAlex affiliations).",
 "10_patent_quality": "Patent quality beyond counts: citation-based and other measures from the literature, their artefacts after 2022, concentration of citations across holders, and claims and text from the full texts.",
 "11_ukraine": "Ukraine as a placebo and comparison country: Russia's ban coverage in Ukrainian data, the Russia-minus-Ukraine triple difference (yearly and quarterly), the 2019 Ukrainian fee break, changes associated with the war alone, and total patents in both countries.",
 "12_regions": "Russian regions: exposure to the West and changes in patents and publications after 2014 and 2022, with maps.",
 "13_entity_listings": "Do Western entity listings (US Entity List and SDN, EU, UK) change the patenting of the listed Russian organisations? Listed organisations matched to Rospatent holders by name, staggered PPML event studies against never-listed and later-listed organisations, by ownership and holder type (after Zhang, Liu and Liu 2026 for China).",
}
SHORT = {"01_cross_country": "Do sanctions change innovation at the country level? (first design)",
 "02_main_design": "Did the EU bans reduce patenting in the fields they covered? (main result)",
 "03_main_robustness": "How robust is the main result?", "04_industry_inputs": "Industry-level test; do input bans matter?",
 "05_episode_2014": "What happened after the 2014 sanctions?", "06_filings_and_types": "Filings, foreign filers, utility models",
 "07_spillovers": "Do bans spill over to related fields?", "08_what_grew_and_why": "Which fields grew after 2022, and why?",
 "09_inventors_mobility": "Do inventors stop or leave Russia?", "10_patent_quality": "Patent quality, citations, claims and text",
 "11_ukraine": "Ukraine as placebo and comparison", "12_regions": "Russian regions and maps",
 "13_entity_listings": "Do entity listings change listed organisations' patenting?"}
fm = list(csv.DictReader(open(E / "figure_map.csv")))
def header(p):
    out = []
    for l in p.read_text(errors="ignore").splitlines()[:8]:
        l = l.strip().lstrip("#").strip().strip('"').strip()
        if not l or l.startswith(("source(", "import", "from ")):
            if out: break
            continue
        out.append(l)
    h = re.sub(r"^\S+\.(R|py):\s*", "", " ".join(out))
    m = re.search(r"^(.{40,260}?[.?])(\s|$)", h)
    return (m.group(1) if m else h[:260]).strip()
idx = ["# Empirics: topic folders", "", "Each folder answers one question and holds its own `scripts/`, `figures/`, `tables/`, a `README.md` and a `run.py`",
       "(`uv run python empirics/<topic>/run.py` runs the topic; `uv run python run_all.py` runs everything). Script and figure",
       "numbers are global and unchanged. `common/` has `00_setup.R` (sets each script's figure and table folders from its topic)",
       "and the shared helpers; `figure_map.csv` maps the paths before the reorganisation (28 Nov 2026) to the current ones.", "",
       "| Topic | Question | Scripts | Figures |", "|---|---|---|---|"]
for t in sorted(Q):
    d = E / t
    sc = sorted(p.name for p in (d / "scripts").iterdir())
    figs = sorted({p.stem for p in (d / "figures").glob("*")}, key=lambda s: (int(re.match(r"fig(\d+)", s).group(1)) if re.match(r"fig(\d+)", s) else 999, s))
    writer = {Path(r["new_path"]).stem: r["written_by"] for r in fm if r["kind"] == "figures"}
    cross = sorted({(m.group(1), m.group(2)) for p in (d / "scripts").iterdir() for m in re.finditer(r'tab_dir\("([^"]+)"\), "([^"]+)"|"empirics" / "([^"]+)" / "tables" / "([^"]+)"', p.read_text()) if m.group(1)})
    L = [f"# {t}", "", Q[t], "", f"Run: `uv run python empirics/{t}/run.py` (add `--list` to see the steps and what they need).", "",
         "## Scripts", "", "| Script | What it does |", "|---|---|"]
    L += [f"| `{s}` | {header(d / 'scripts' / s).replace('|', '/')} |" for s in sc]
    L += ["", "## Figures", "", "| Figure | Made by |", "|---|---|"]
    L += [f"| [`{f}`](figures/{f}.png) | `{writer.get(f, '')}` |" for f in figs]
    if cross:
        L += ["", "## Reads from other topics", ""] + [f"- `{fn}` from `{top}/tables/`" for top, fn in cross]
    (d / "README.md").write_text("\n".join(L) + "\n")
    idx.append(f"| [`{t}`]({t}/README.md) | {SHORT[t]} | {len(sc)} | {len(figs)} |")
(E / "README.md").write_text("\n".join(idx) + "\n")
print("ok")
