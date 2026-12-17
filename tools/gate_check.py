"""Mechanical quality gates for a Deft Works design repo (standard v2).

    python tools/gate_check.py               # every fast check
    python tools/gate_check.py bom fits      # some
    python tools/gate_check.py --slow        # also rerun sims and diff outputs (repro)
    python tools/gate_check.py --json FILE   # also write results as JSON (CI, scorecard)

Checks (each maps to a mistake a demo made):
  layout        the standard deliverable set exists (docs 00-10, params, BOM, STATUS, CI)
  files         every doc STATUS.md marks done exists and isn't a stub
  requirements  every requirement row has a target, a why and a verify-by
  bom           every BOM line has qty_basis, price_basis and a source; quotes have a URL
  budgets       every interface/compute budget is under 70 %, has a sourced limit and a need_basis
  fits          every fit has real margin (>= fits_min_margin_mm) and says where the space came from
  power         loads add up under budget; every regulator rail is under its current and
                thermal limit (Switchback's LDO would have run 188 C over ambient)
  numbers       headline numbers in README/docs marked <!-- dw:KEY -->value<!-- /dw --> match
                the BOM roll-up and params.yaml (Glint quoted 4.9 deg after the design said 4.995)
  hosttests     every firmware/*/test_host/*.cpp compiles warning-free with asserts on, and passes
  drift         bench docs say how the bench differs from the product
  repro         (--slow) commands in sim/repro.yaml regenerate their committed outputs exactly

Exit code is non-zero if anything fails, so CI blocks the merge. It does not judge the design;
that's the audit's job. It closes the holes a script can see so the audit spends its time on
physics, not typos.
"""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from params import P, ROOT  # noqa: E402

FAILS, WARNS, OKS = [], [], []


def fail(check, msg):
    FAILS.append(f"[{check}] {msg}")


def warn(check, msg):
    WARNS.append(f"[{check}] {msg}")


def ok(check, msg):
    OKS.append(f"[{check}] {msg}")
    print("  ok", msg)


STD = P.get("standard") or {}
BUDGET_MAX = float(STD.get("budget_max_fraction", 0.70))
FIT_MIN = float(STD.get("fits_min_margin_mm", 0.5))
QUOTED_MIN = float(STD.get("bom_quoted_min_fraction", 0.60))

REQUIRED = [
    "CLAUDE.md", "STATUS.md", "README.md", "design/params.yaml", "bom/bom.csv",
    "docs/00-one-pager.md", "docs/01-client-brief.md", "docs/02-requirements.md",
    "docs/03-system-design.md", "docs/04-power-budget.md", "docs/05-bom-and-cost.md",
    "docs/06-risks-and-open-questions.md", "docs/07-market-research.md",
    "docs/08-bench-wiring.md", "docs/09-housings.md", "docs/10-design-audit.md",
    "sim/README.md", "firmware/README.md", ".github/workflows/dw-ci.yml",
]


def check_layout():
    missing = [r for r in REQUIRED if not (ROOT / r).exists()]
    for m in missing:
        fail("layout", f"missing {m}")
    sketches = [p.parent for p in ROOT.glob("firmware/*/platformio.ini")]
    if not sketches:
        warn("layout", "no firmware/<sketch>/platformio.ini")
    for s in sketches:
        ini = (s / "platformio.ini").read_text(encoding="utf-8")
        for plat in re.findall(r"^\s*platform\s*=\s*(\S+)", ini, re.M):
            if "@" not in plat:
                fail("layout", f"{s.relative_to(ROOT)}: platform '{plat}' isn't pinned to a version")
        if not list(s.glob("test_host/*.cpp")):
            warn("layout", f"{s.relative_to(ROOT)} has no test_host/*.cpp")
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout
    junk = [t for t in tracked.splitlines() if "__pycache__" in t or t.startswith(".pio") or "/.pio/" in t]
    if junk:
        fail("layout", f"{len(junk)} cache files committed (e.g. {junk[0]}); git rm --cached them")
    if not missing:
        ok("layout", f"all {len(REQUIRED)} standard files present, {len(sketches)} sketch(es)")


def check_files():
    status = (ROOT / "STATUS.md").read_text(encoding="utf-8")
    open_stages = 0
    for line in status.splitlines():
        if re.match(r"- \[ \] \d\d ", line):
            open_stages += 1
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
    if open_stages:
        warn("files", f"{open_stages} stage(s) not ticked in STATUS.md")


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
    else:
        ok("requirements", f"{n} requirement rows complete")


def bom_rollup():
    rows = list(csv.DictReader(open(ROOT / "bom" / "bom.csv", encoding="utf-8")))
    total = quoted = 0.0
    for r in rows:
        try:
            ext = float(r["qty"]) * float(r["unit_usd"])
        except (ValueError, KeyError, TypeError):
            continue
        total += ext
        if (r.get("price_basis") or "").strip().lower().startswith("quote"):
            quoted += ext
    pr = P.get("pricing", {})
    landed = total * float(pr.get("landed_factor", 1.12))
    return rows, total, quoted, landed


def check_bom():
    rows, total, quoted, _ = bom_rollup()
    for i, r in enumerate(rows, start=2):
        tag = f"line {i} ({r.get('part') or r.get('item')})"
        if not (r.get("qty_basis") or "").strip():
            fail("bom", f"{tag}: no qty_basis (how was qty worked out?)")
        basis = (r.get("price_basis") or "").strip().lower()
        if not basis.startswith(("quote", "estimate")):
            fail("bom", f"{tag}: price_basis must start with 'quote' or 'estimate'")
        if basis.startswith("quote") and "http" not in (r.get("source") or ""):
            fail("bom", f"{tag}: quoted price with no source URL")
        try:
            float(r["qty"]), float(r["unit_usd"])
        except (ValueError, KeyError, TypeError):
            fail("bom", f"{tag}: qty or unit_usd isn't a number")
    share = quoted / total if total else 0
    msg = f"{len(rows)} lines, ${total:,.2f}, {share:.0%} distributor-quoted"
    if share < QUOTED_MIN:
        warn("bom", msg + f" (under {QUOTED_MIN:.0%}: say so wherever a price is claimed)")
    else:
        ok("bom", msg)


def check_budgets():
    if not P.get("budgets"):
        warn("budgets", "no budgets in params.yaml: list every bus, link, compute and memory limit")
    for b in P.get("budgets") or []:
        name = b.get("name", "?")
        if not b.get("source"):
            fail("budgets", f"{name}: limit has no source")
        if not (b.get("need_basis") or b.get("basis")):
            warn("budgets", f"{name}: no need_basis (how was 'need' worked out from the design?)")
        try:
            u = float(b["need"]) / float(b["limit"])
        except (KeyError, ValueError, ZeroDivisionError, TypeError):
            fail("budgets", f"{name}: need/limit missing or not numbers")
            continue
        line = f"{name}: {b['need']} of {b['limit']} {b.get('unit', '')} = {u:.0%}"
        if u > 1:
            fail("budgets", line + " (OVER the limit)")
        elif u > BUDGET_MAX and not b.get("accept"):
            fail("budgets", line + f" (over {BUDGET_MAX:.0%}, no headroom)")
        else:
            ok("budgets", line)


def check_fits():
    if not P.get("fits"):
        warn("fits", "no fits in params.yaml: list every part-in-space fit the CAD depends on")
    for f in P.get("fits") or []:
        name = f.get("name", "?")
        try:
            need = float(f["part_mm"]) + 2 * float(f.get("clearance_mm", 0))
            space = float(f["space_mm"])
        except (KeyError, ValueError, TypeError):
            fail("fits", f"{name}: part_mm/space_mm missing")
            continue
        margin = space - need
        line = f"{name}: needs {need:g} mm, has {space:g} mm, margin {margin:+.2f} mm"
        basis = str(f.get("space_basis") or f.get("basis") or "")
        if not basis:
            warn("fits", f"{name}: no space_basis (measured from which CAD feature or datasheet?)")
        elif basis.lower().startswith("estimate"):
            warn("fits", f"{name}: space is an estimate, not measured from the CAD")
        if margin < 0:
            fail("fits", line)
        elif margin < FIT_MIN and not f.get("accept"):
            fail("fits", line + f" (under {FIT_MIN} mm: the space was probably drawn to the part; "
                                "add real margin or an 'accept:' reason)")
        else:
            ok("fits", line)


def check_power():
    pw = P.get("power") or {}
    loads = pw.get("loads") or []
    if not loads:
        warn("power", "no power.loads in params.yaml")
    if loads:
        total = sum(float(x["w"]) for x in loads) / float(pw.get("converter_efficiency", 1) or 1)
        budget = float(pw.get("budget_w", 0) or 0)
        amps = total / float(pw.get("supply_v", 12))
        line = f"power: {total:.2f} W incl. conversion, {amps:.2f} A at {pw.get('supply_v', 12)} V"
        if budget and total > budget:
            fail("power", f"{line}, over the {budget} W budget")
        else:
            ok("power", line)
        for x in loads:
            if not x.get("basis"):
                warn("power", f"load '{x.get('name')}' has no basis")
    rails = pw.get("rails")
    if rails is None and loads:
        warn("power", "no power.rails: list each regulator with its current and thermal limit")
    for r in rails or []:
        name = r.get("name", "?")
        try:
            i, imax = float(r["i_ma"]), float(r["i_max_ma"])
        except (KeyError, ValueError, TypeError):
            fail("power", f"rail {name}: i_ma / i_max_ma missing")
            continue
        if not r.get("source"):
            fail("power", f"rail {name}: regulator limit has no source")
        u = i / imax
        line = f"rail {name}: {i:g} of {imax:g} mA = {u:.0%}"
        if u > BUDGET_MAX and not r.get("accept"):
            fail("power", line + f" (over {BUDGET_MAX:.0%})")
            continue
        linear = r.get("kind", "linear") == "linear"
        if linear and "vin" in r and "vout" in r:
            vin, vout = float(r["vin"]), float(r["vout"])
            drop = float(r.get("dropout_v", 0))
            if vin - vout <= drop:
                fail("power", f"rail {name}: linear regulator can't make {vout:g} V from {vin:g} V"
                     + (f" with {drop:g} V dropout" if drop else ""))
                continue
            if "theta_ja_c_w" not in r:
                warn("power", f"rail {name}: no theta_ja_c_w, so no thermal check")
        if linear and "theta_ja_c_w" in r:
            pd = (float(r["vin"]) - float(r["vout"])) * i / 1000
            tj = float(r.get("ambient_c", 40)) + pd * float(r["theta_ja_c_w"])
            tmax = float(r.get("tj_max_c", 125)) - 20
            line += f", {pd:.2f} W, Tj {tj:.0f} C (limit {tmax:.0f} C with 20 C margin)"
            if tj > tmax:
                fail("power", line)
                continue
        ok("power", line)


NUM = re.compile(r"-?\d*\.?\d+")


def headline_values():
    _, total, quoted, landed = bom_rollup()
    v = {"bom_total": total, "landed": landed, "quoted_pct": 100 * quoted / total if total else 0,
         "estimated_pct": 100 * (1 - quoted / total) if total else 0}
    retail = float((P.get("pricing") or {}).get("target_retail_usd", 0) or 0)
    if retail:
        v["retail"] = retail
        v["margin_pct"] = 100 * (retail - landed) / retail
    return v


def param(path):
    cur = P
    for k in path.split("."):
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    return float(cur)


MARK = re.compile(r"<!--\s*dw:([\w.:-]+)\s*-->(.*?)<!--\s*/dw\s*-->", re.S)


def check_numbers():
    vals = headline_values()
    n = 0
    for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        if not p.exists():
            continue
        for key, shown in MARK.findall(p.read_text(encoding="utf-8")):
            n += 1
            try:
                want = param(key[2:]) if key.startswith("p:") else vals[key]
            except (KeyError, ValueError, IndexError, TypeError):
                fail("numbers", f"{p.name}: unknown key dw:{key}")
                continue
            m = NUM.search(shown.replace(",", ""))
            if not m:
                fail("numbers", f"{p.name}: dw:{key} shows no number ('{shown.strip()}')")
                continue
            got = float(m.group())
            dec = len(m.group().split(".")[1]) if "." in m.group() else 0
            if abs(got - want) > 0.5 * 10 ** -dec + 1e-9:
                fail("numbers", f"{p.name}: dw:{key} says {shown.strip()} but the source gives {want:,.4g}"
                                " (run python tools/sync_numbers.py)")
    if n == 0:
        warn("numbers", "no <!-- dw:KEY --> markers; README price/BOM claims aren't checked "
                        "(see tools/sync_numbers.py)")
    elif not any(f.startswith("[numbers]") for f in FAILS):
        ok("numbers", f"{n} marked headline numbers match their source")


def check_hosttests():
    tests = sorted(ROOT.glob("firmware/*/test_host/*.cpp"))
    if not tests:
        warn("hosttests", "no firmware/*/test_host/*.cpp")
        return
    cxx = shutil.which("g++") or shutil.which("clang++")
    if not cxx:
        warn("hosttests", "no C++ compiler on PATH; host tests not run")
        return
    for t in tests:
        sketch = t.parent.parent
        incs = [f"-I{d}" for d in (sketch / "src", sketch, sketch / "include") if d.exists()]
        with tempfile.TemporaryDirectory() as td:
            exe = Path(td) / "t"
            cmd = [cxx, "-std=c++17", "-O1", "-Wall", "-Wextra", "-Werror", "-UNDEBUG", *incs, str(t), "-o", str(exe)]
            c = subprocess.run(cmd, capture_output=True, text=True)
            rel = t.relative_to(ROOT)
            if c.returncode:
                first = (c.stderr.strip().splitlines() or ["?"])[0]
                fail("hosttests", f"{rel} doesn't compile cleanly: {first}")
                continue
            r = subprocess.run([str(exe)], capture_output=True, text=True, cwd=ROOT, timeout=300)
            if r.returncode:
                fail("hosttests", f"{rel} failed (exit {r.returncode}): {(r.stdout + r.stderr).strip()[-200:]}")
            else:
                ok("hosttests", f"{rel} passes")


def check_drift():
    for p in (ROOT / "docs").glob("*bench*.md"):
        t = p.read_text(encoding="utf-8").lower()
        if "todo(stage)" in t:
            continue
        if "product" not in t:
            warn("drift", f"{p.name} never says how the bench differs from the product")


def check_repro():
    spec = ROOT / "sim" / "repro.yaml"
    if not spec.exists():
        warn("repro", "no sim/repro.yaml: committed sim outputs can't be re-checked")
        return
    import yaml
    jobs = yaml.safe_load(spec.read_text(encoding="utf-8")) or []
    if not jobs:
        warn("repro", "sim/repro.yaml lists no commands: committed sim outputs aren't re-checked")
    for job in jobs:
        with tempfile.TemporaryDirectory() as td:
            work = Path(td) / "repo"
            shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns(".git", ".pio", "__pycache__"))
            r = subprocess.run(job["run"], shell=True, cwd=work, capture_output=True, text=True,
                               timeout=int(job.get("timeout_s", 900)))
            if r.returncode:
                fail("repro", f"'{job['run']}' exited {r.returncode}: {r.stderr.strip()[-200:]}")
                continue
            for out in job.get("outputs", []):
                a, b = ROOT / out, work / out
                if not b.exists():
                    fail("repro", f"'{job['run']}' didn't write {out}")
                elif a.read_bytes() != b.read_bytes():
                    fail("repro", f"{out} differs from a fresh run of '{job['run']}': commit the rerun")
                else:
                    ok("repro", f"{out} reproduces")


FAST = {"layout": check_layout, "files": check_files, "requirements": check_requirements,
        "bom": check_bom, "budgets": check_budgets, "fits": check_fits, "power": check_power,
        "numbers": check_numbers, "hosttests": check_hosttests, "drift": check_drift}
CHECKS = {**FAST, "repro": check_repro}


def main():
    args = sys.argv[1:]
    out_json = None
    if "--json" in args:
        i = args.index("--json")
        out_json = args[i + 1]
        del args[i:i + 2]
    slow = "--slow" in args
    names = [a for a in args if not a.startswith("--")] or (list(CHECKS) if slow else list(FAST))
    for n in names:
        print(f"== {n}")
        try:
            CHECKS[n]()
        except Exception as e:  # a broken check is a failure, not a crash
            fail(n, f"check crashed: {type(e).__name__}: {e}")
    for w in WARNS:
        print("WARN", w)
    for f in FAILS:
        print("FAIL", f)
    print(f"\n{len(FAILS)} fail, {len(WARNS)} warn, {len(OKS)} ok")
    if out_json:
        Path(out_json).write_text(json.dumps({"checks": names, "fail": FAILS, "warn": WARNS, "ok": OKS},
                                             indent=1), encoding="utf-8")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
