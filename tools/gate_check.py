"""Mechanical quality gates for a Deft Works design repo.

    python tools/gate_check.py            # run every check
    python tools/gate_check.py bom fits   # run some

Checks (each maps to a mistake Glint made or nearly made):
  files         every doc that STATUS.md marks done exists and isn't still a stub
  requirements  every requirement row in docs/02 has a target, a why and a verify-by
  bom           every BOM line has qty_basis, price_basis and a source; quotes have a URL
  budgets       every interface/compute budget in params.yaml is under 70 % with a source
  fits          every mechanical fit in params.yaml has room (part + 2 x clearance <= space)
  power         loads add up under the budget in params.yaml
  drift         bench docs that differ from the product say so (looks for "bench" labels)

Exit code is non-zero if anything fails, so it can run in CI. It does not judge the
design; that's the audit's job. It only makes sure the obvious holes are closed first.
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from params import P, ROOT  # noqa: E402

FAILS, WARNS = [], []


def fail(check, msg):
    FAILS.append(f"[{check}] {msg}")


def warn(check, msg):
    WARNS.append(f"[{check}] {msg}")


def check_files():
    status = (ROOT / "STATUS.md").read_text(encoding="utf-8")
    for line in status.splitlines():
        if not re.match(r"- \[x\] ", line, re.I):
            continue
        paths = re.findall(r"`([^`]+)`", line)
        if not paths:
            continue
        for rel in paths[-1].split(","):  # last backticked group = output files
            p = ROOT / rel.strip()
            if not p.exists():
                fail("files", f"STATUS says done but {rel.strip()} is missing")
            elif p.is_file() and "TODO(stage)" in p.read_text(encoding="utf-8", errors="ignore"):
                fail("files", f"{rel.strip()} still has TODO(stage) placeholders")


def check_requirements():
    p = ROOT / "docs" / "02-requirements.md"
    if not p.exists():
        return
    n = 0
    for line in p.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5 or not re.match(r"^[A-Z]{1,3}-\d+$", cells[0]):
            continue
        n += 1
        rid, _, target, why, verify = cells[:5]
        for name, val in (("target", target), ("why", why), ("verify by", verify)):
            if not val or val in ("-", "?", "TBD"):
                fail("requirements", f"{rid} has no {name}")
        if why and len(why.split()) < 3:
            warn("requirements", f"{rid} why is very short ('{why}'); is it really justified?")
    if n == 0:
        warn("requirements", "no requirement rows found (expected | ID | Requirement | Target | Why | Verify by |)")


def check_bom():
    p = ROOT / "bom" / "bom.csv"
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    for i, r in enumerate(rows, start=2):
        tag = f"line {i} ({r.get('part') or r.get('item')})"
        if not (r.get("qty_basis") or "").strip():
            fail("bom", f"{tag}: no qty_basis (how was qty worked out?)")
        basis = (r.get("price_basis") or "").strip().lower()
        if basis not in ("quote", "estimate") and not basis.startswith(("quote", "estimate")):
            fail("bom", f"{tag}: price_basis must start with 'quote' or 'estimate'")
        if basis.startswith("quote") and "http" not in (r.get("source") or ""):
            fail("bom", f"{tag}: quoted price with no source URL")
        try:
            float(r["qty"]), float(r["unit_usd"])
        except (ValueError, KeyError):
            fail("bom", f"{tag}: qty or unit_usd isn't a number")


def check_budgets():
    for b in P.get("budgets") or []:
        name = b.get("name", "?")
        if not b.get("source"):
            fail("budgets", f"{name}: limit has no source")
        try:
            u = float(b["need"]) / float(b["limit"])
        except (KeyError, ValueError, ZeroDivisionError):
            fail("budgets", f"{name}: need/limit missing or not numbers")
            continue
        line = f"{name}: {b['need']} of {b['limit']} {b.get('unit', '')} = {u:.0%}"
        if u > 1:
            fail("budgets", line + " (OVER the limit)")
        elif u > 0.7:
            fail("budgets", line + " (over 70 %, no headroom)")
        else:
            print("  ok", line)


def check_fits():
    for f in P.get("fits") or []:
        name = f.get("name", "?")
        try:
            need = float(f["part_mm"]) + 2 * float(f.get("clearance_mm", 0))
            space = float(f["space_mm"])
        except (KeyError, ValueError):
            fail("fits", f"{name}: part_mm/space_mm missing")
            continue
        line = f"{name}: needs {need:g} mm, has {space:g} mm"
        if need > space:
            fail("fits", line)
        else:
            print("  ok", line)


def check_power():
    pw = P.get("power") or {}
    loads = pw.get("loads") or []
    if not loads:
        return
    total = sum(float(x["w"]) for x in loads) / float(pw.get("converter_efficiency", 1) or 1)
    budget = float(pw.get("budget_w", 0) or 0)
    amps = total / float(pw.get("supply_v", 12))
    print(f"  power: {total:.2f} W incl. conversion, {amps:.2f} A at {pw.get('supply_v', 12)} V")
    if budget and total > budget:
        fail("power", f"{total:.2f} W is over the {budget} W budget")
    for x in loads:
        if not x.get("basis"):
            warn("power", f"load '{x.get('name')}' has no basis")


def check_drift():
    docs = ROOT / "docs"
    for p in docs.glob("*bench*.md"):
        t = p.read_text(encoding="utf-8").lower()
        if "todo(stage)" in t:
            continue
        if "product" not in t:
            warn("drift", f"{p.name} never says how the bench differs from the product")


CHECKS = {"files": check_files, "requirements": check_requirements, "bom": check_bom,
          "budgets": check_budgets, "fits": check_fits, "power": check_power, "drift": check_drift}


def main():
    names = sys.argv[1:] or list(CHECKS)
    for n in names:
        print(f"== {n}")
        CHECKS[n]()
    for w in WARNS:
        print("WARN", w)
    for f in FAILS:
        print("FAIL", f)
    print(f"\n{len(FAILS)} fail, {len(WARNS)} warn")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
