"""Roll up bom/bom.csv and check the price promise in design/params.yaml.

    python tools/bom_total.py            # markdown tables to the terminal
    python tools/bom_total.py --md FILE  # also write them to FILE (paste into docs/05)

bom.csv columns:
  subsystem, item, part, qty, qty_basis, unit_usd, price_basis, source, inventory_id, note
  qty_basis   how qty was worked out, e.g. "32 channels / 2 per dual switch". Glint
              double-counted a part because this wasn't written down.
  price_basis "quote" (distributor price you read, with source URL + date) or "estimate"
  inventory_id  id from Deft-Works-Designs/inventory if Nic already has the part
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from params import P, ROOT  # noqa: E402

BOM = ROOT / "bom" / "bom.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", help="also write the markdown output to this file")
    args = ap.parse_args()

    rows = list(csv.DictReader(open(BOM, encoding="utf-8")))
    if not rows:
        sys.exit("bom/bom.csv has no rows yet")
    by_sub = defaultdict(float)
    quoted = est = 0.0
    for r in rows:
        ext = float(r["qty"]) * float(r["unit_usd"])
        by_sub[r["subsystem"]] += ext
        if r["price_basis"].strip().lower().startswith("quote"):
            quoted += ext
        else:
            est += ext
    total = sum(by_sub.values())
    pr = P.get("pricing", {})
    landed = total * float(pr.get("landed_factor", 1.12))
    retail = float(pr.get("target_retail_usd", 0) or 0)

    out = ["| Subsystem | Cost @%s (USD) |" % pr.get("volume", "?"), "|---|---:|"]
    out += [f"| {k} | {v:,.2f} |" for k, v in by_sub.items()]
    out += [f"| **Total BOM** | **{total:,.2f}** |", ""]
    share = quoted / total if total else 0
    out.append(f"Distributor-quoted: ${quoted:,.2f} ({share:.0%}); estimated: ${est:,.2f} ({1 - share:.0%}).")
    if share < 0.6:
        out.append("**Warning:** under 60 % of the BOM is quoted. Say so wherever the price claim appears.")
    out.append(f"Landed cost (x{pr.get('landed_factor', 1.12)}): ${landed:,.2f}")
    if retail:
        out += ["", "| Channel | Max landed for retail | This design | Margin at target |", "|---|---:|---:|---:|"]
        for ch, frac in pr.get("channels", {}).items():
            cap = retail * float(frac)
            verdict = "fits" if landed <= cap else "**over**"
            out.append(f"| {ch} | ${cap:,.0f} | ${landed:,.0f} ({verdict}) | {(retail - landed) / retail:.0%} |")
    text = "\n".join(out)
    print(text)
    if args.md:
        Path(args.md).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
