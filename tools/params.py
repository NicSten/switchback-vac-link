"""Load design/params.yaml, the single source of truth for every design number.

Usage from any script in the project:
    import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
    from params import P
    f0 = P["acoustics"]["frequency_hz"]
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PARAMS_FILE = ROOT / "design" / "params.yaml"


def load(path=PARAMS_FILE):
    if not Path(path).exists():  # lets gate_check report "missing" instead of crashing
        return {}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


P = load()
