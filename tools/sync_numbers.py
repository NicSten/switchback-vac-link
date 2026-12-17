"""Rewrite headline numbers in README.md and docs/*.md from their single source.

Wrap a number the first time you write it:

    Estimated BOM <!-- dw:bom_total -->$38.50<!-- /dw -->, landed <!-- dw:landed -->$43.12<!-- /dw -->,
    <!-- dw:quoted_pct -->0%<!-- /dw --> supplier-quoted. Beam <!-- dw:p:array.beam_deg -->4.995°<!-- /dw -->.

Keys: bom_total, landed, quoted_pct, estimated_pct, retail, margin_pct (from bom/bom.csv and
params.yaml pricing), or p:<dotted.path> for any number in design/params.yaml.
Markers are HTML comments, so they don't show on GitHub.

    python tools/sync_numbers.py          # rewrite every marked number, keeping its format
    python tools/sync_numbers.py --check  # same as `gate_check.py numbers`

Glint's audit changed the beam to 4.995 deg and the BOM to $291.89; both had to be chased through
six files by hand. With markers, it's one command.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_check import MARK, NUM, headline_values, param  # noqa: E402
from params import ROOT  # noqa: E402


def fmt_like(shown, value):
    m = NUM.search(shown.replace(",", ""))
    if not m:
        return shown
    dec = len(m.group().split(".")[1]) if "." in m.group() else 0
    new = f"{value:,.{dec}f}" if "," in shown else f"{value:.{dec}f}"
    # replace the first number in the original text (with or without commas)
    old = re.search(r"-?[\d,]*\.?\d+", shown)
    return shown[:old.start()] + new + shown[old.end():]


def main():
    if "--check" in sys.argv:
        import gate_check
        gate_check.check_numbers()
        for f in gate_check.FAILS:
            print("FAIL", f)
        sys.exit(1 if gate_check.FAILS else 0)
    vals = headline_values()
    changed = 0
    for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")

        def sub(m):
            nonlocal changed
            key, shown = m.group(1), m.group(2)
            want = param(key[2:]) if key.startswith("p:") else vals[key]
            new = fmt_like(shown, want)
            if new != shown:
                changed += 1
                print(f"{p.name}: dw:{key} {shown.strip()} -> {new.strip()}")
            return m.group(0).replace(shown, new, 1) if shown else m.group(0)

        new_text = MARK.sub(sub, text)
        if new_text != text:
            p.write_text(new_text, encoding="utf-8")
    print(f"{changed} number(s) updated")


if __name__ == "__main__":
    main()
