# Switchback · Deft Works Designs design repo

An ESP32 wireless remote for a 120 V garage vacuum

This is a Deft Works Designs **portfolio demo**: a fictional client (Alderwick Shop Systems) has
"contracted" Deft Works to design a product. The repo is the deliverable. Quality bar:
the Glint live sonar repo (NicSten/glint-live-sonar).

## How work runs here

- Follow the Deft Works playbook. Stages and their order are in `STATUS.md`; each has a
  `/dw-*` skill with its checklist and gate. Run `/dw-next` to do the next open stage.
- A stage is done only when its gate passes. Run `python tools/gate_check.py` before
  ticking anything in STATUS.md.
- `design/params.yaml` is the single source of truth for numbers. Never type a design
  number into a doc, script or CAD file without it being in params.yaml first. When a
  number changes, rerun the scripts that read it and grep the docs for the old value.
- Every interface (bus, link, compute) gets a line in `params.yaml: budgets` with the
  part's limit and where you read it. Every physical fit gets a line in `fits`.
- Prefer parts Nic already has. Inventory is `../Deft-Works-Designs/inventory`
  (`python ../Deft-Works-Designs/inventory/tools/inv.py list --status on_hand`).
  Nic works mostly in ESP32. Pick a different MCU only with a written reason.
- Prices: write "quote" only for a distributor price you read this session, with URL and
  date. Everything else is "estimate". Say what share is estimated wherever cost is claimed.
- Name competitors only for comparison. No real client, no real logos.

## Ask Nic before

Spending or ordering anything, creating or making public a GitHub repo, publishing
anything, contacting vendors. Pushing commits to this private repo needs no ask.

## Layout

docs/ numbered deliverables · design/params.yaml numbers · bom/ BOM csv · sim/ simulation
and demo · firmware/ PlatformIO bench sketches · cad/ CadQuery source, cad/out STEP+STL ·
assets/ images for the README · tools/ shared scripts.

## Commands

```
python tools/gate_check.py          # all mechanical gates
python tools/bom_total.py           # BOM roll-up and price check
python tools/render_stl.py          # renders from cad/render.yaml
pio run -d firmware/<sketch>        # firmware must compile before its stage is done
```
On Windows use `python`; on Linux/macOS `python3`.
