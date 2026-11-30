"""Run the analysis scripts of this topic (09_inventors_mobility) in order, through the project master script
(same logs and checks as run_all.py). Usage: uv run python empirics/09_inventors_mobility/run.py [--list]
Inputs from data/processed/ and from other topics' tables must exist (run the data stages first)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.exit(subprocess.run([sys.executable, str(ROOT / "run_all.py"), "--topic", Path(__file__).parent.name, *sys.argv[1:]], cwd=ROOT).returncode)
