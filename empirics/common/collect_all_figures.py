"""Collect every figure of every topic into one folder for browsing: empirics/all_figures/ (1 Dec 2026; user request:
scroll through all figures in one place). The folder holds copies (symbolic links were tried first and were slow to
preview in Finder). It is rebuilt from scratch on each call (run_all.py calls it at the end of every run), so it
matches the topic folders after each run; it is git-ignored.

Copies are PNG only (the PDFs are for the reports) and named with a zero-padded figure number so that the folder sorts
in figure order (fig038a_... before fig100_...); which topic a figure belongs to is in empirics/figure_map.csv.
Usage: uv run python empirics/common/collect_all_figures.py
"""
import re
import shutil
from pathlib import Path

EMP = Path(__file__).resolve().parents[1]
OUT = EMP / "all_figures"


def padded(name):
    """fig38a_x.png -> fig038a_x.png"""
    return re.sub(r"^fig(\d+)", lambda m: f"fig{int(m.group(1)):03d}", name)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    seen = {}
    for f in sorted(EMP.glob("*/figures/*.png")):
        name = padded(f.name)
        if name in seen:
            raise SystemExit(f"two figures map to {name}: {seen[name]} and {f}")
        seen[name] = f
        shutil.copy2(f, OUT / name)
    print(f"{len(seen)} figures copied to {OUT.relative_to(EMP.parent)}")


if __name__ == "__main__":
    main()
