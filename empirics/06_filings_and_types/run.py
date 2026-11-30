"""Run the analysis scripts of this topic (06_filings_and_types) in order, through the project master script
(same logs and checks as run_all.py). Usage: uv run python empirics/06_filings_and_types/run.py [--list]
Inputs from data/processed/ and from other topics' tables must exist (run the data stages first)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.exit(subprocess.run([sys.executable, str(ROOT / "run_all.py"), "--topic", Path(__file__).parent.name, *sys.argv[1:]], cwd=ROOT).returncode)
