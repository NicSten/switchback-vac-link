"""Run from anywhere after installing requirements.txt, g++ and PlatformIO."""
import csv
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[1]
LINK = ROOT / 'firmware/link'
PY = sys.executable


def run(*args, cwd=ROOT):
    subprocess.run(args, cwd=cwd, check=True)


def check_links():
    for page in ROOT.rglob('*.md'):
        if '.pio' in page.parts or '.venv' in page.parts:
            continue
        for target in re.findall(r'\]\(([^)]+)\)', page.read_text()):
            if '://' in target or target.startswith('#'):
                continue
            if not (page.parent / target.split('#')[0]).exists():
                raise ValueError(f'{page}: broken link {target}')


def check_board():
    config = yaml.safe_load((ROOT / 'design/params.yaml').read_text())
    pins = (LINK / 'pins.h').read_text()
    diagram = (ROOT / 'docs/wiring/bench.svg').read_text()
    for role, key in [('RUN_BUTTON', 'button'), ('DEMAND_LED', 'indicator')]:
        number = config['board'][key]
        assert re.search(rf'\b{role}\s*=\s*{number};', pins), role
        assert f'GPIO{number}' in diagram, role
    with (ROOT / 'bom/bom.csv').open() as ledger:
        total = sum(float(row['qty']) * float(row['unit_usd']) for row in csv.DictReader(ledger))
    assert round(total, 2) == config['cost']['total']
    assert round(total * config['pricing']['landed_factor'], 2) == config['cost']['landed']


if __name__ == '__main__':
    run(PY, 'tools/gate_check.py')
    check_links()
    check_board()
    header = LINK / 'src/settings.h'
    before = header.read_bytes()
    run(PY, 'firmware/config.py')
    assert before == header.read_bytes(), 'Regenerated settings differ. Review and commit them.'
    with TemporaryDirectory() as tmp:
        binary = Path(tmp) / 'test'
        run('g++', '-O2', '-std=c++17', '-Isrc', 'test_host/host_test.cpp', '-o', binary, cwd=LINK)
        run(binary)
        sweep = Path(tmp) / 'sweep'
        run('g++', '-O2', '-std=c++17', '-Ifirmware/link/src', 'sim/latency_sweep.cpp', '-o', sweep)
        run(sweep)
    run(PY, 'sim/range.py')
    run(PY, 'sim/switchback_sim.py', '--quick')
    run('pio', 'run', '-d', LINK)
