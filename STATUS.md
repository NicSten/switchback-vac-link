# Switchback status

One line per stage. A stage is done when its gate in the skill passes. Tick it here in the
same commit. `python tools/gate_check.py files` fails if a ticked file is missing or still a stub.

- [x] 00 Setup (`/dw-new`): `CLAUDE.md, design/params.yaml`
- [x] 01 Client brief (`/dw-brief`): `docs/01-client-brief.md`
- [x] 02 Research (`/dw-research`): `docs/07-market-research.md`
- [x] 03 Requirements (`/dw-requirements`): `docs/02-requirements.md`
- [x] 04 Architecture (`/dw-architecture`): `docs/03-system-design.md`
- [ ] 05 BOM and cost (`/dw-bom`): `bom/bom.csv, docs/05-bom-and-cost.md` (open: the stage also writes this project's file in Deft-Works-Designs/inventory/projects/, which doesn't exist yet)
- [x] 06 Power (`/dw-power`): `docs/04-power-budget.md`
- [x] 07 Risks (part of `/dw-bom` and `/dw-power`, finished in `/dw-audit`): `docs/06-risks-and-open-questions.md`
- [x] 08 Simulation and demo (`/dw-sim`): `sim/README.md`
- [x] 09 Firmware bench sketch (`/dw-firmware`): `firmware/README.md`
- [x] 10 CAD and renders (`/dw-cad`): `docs/09-housings.md`
- [x] 11 Bench wiring (`/dw-wiring`): `docs/08-bench-wiring.md`
- [x] 12 Independent audit (`/dw-audit`, fresh session): `docs/10-design-audit.md`
- [x] 13 One-pager and README (`/dw-onepager`): `docs/00-one-pager.md, README.md`

## Decisions waiting on Nic

- Start with a shop vacuum. Confirm model, current, motor starting demand and manufacturer permission for remote starting before selecting a switching device.
- Test at 10 m indoors with a handheld remote. Confirm distance and obstructions.
- Confirm budget and control preference. Current assumptions are a $149 illustrative scenario, USB power and hold-to-run. Confirm before selecting a field design.
- Poll every 50 ms (chosen 2026-12-17 in the standard v2 pass). S-2 one-loss case 151 of 250 ms. To overrule, keep 100 ms and relax S-2 to about 360 ms.
- Transmit at 11 dBm (chosen 2026-12-17), the nearest ESP32 power level at or above the 10 dBm the link budget assumed. Lower (8.5 dBm) cuts link margin to 13.4 dB.

## Log

- 2026-12-16 · Local setup from 36cc412. ESP32 remote ON and OFF for a 120 V garage machine. Public demo repository approved by Nic.
- 2026-12-16 · Defined low-voltage proof and deferred load selection.
- 2026-12-16 · 02 Compare three published control approaches and record unavailable quotes
- 2026-12-16 · 03 Derive restart, stale feedback, power and environmental acceptance tests
- 2026-12-16 · 04 Budget ESP-NOW polling, response and obstruction margin
- 2026-12-16 · 05 Price one indicator kit and validate planned inventory
- 2026-12-16 · 06 Bound continuous USB input and regulator dissipation
- 2026-12-16 · 07 Rank hazards and specify first evidence needed
- 2026-12-16 · 08 Exercise the receiver core through dropout and recovery
- 2026-12-16 · 09 Compile both Feather roles and test the shared control logic
- 2026-12-16 · 10 Export paired carrier CAD and review four rendered views
- 2026-12-16 · 11 Verify onboard pin map and generate wiring views
- 2026-12-16 · 12 Audit seven findings and fix debounce, stale state and timing claim
- 2026-12-16 · 13 Publish the audited concept, reproduction checks and bench record
- 2026-12-17 · Second audit: 8 findings, 5 fixed (regulator model, zero-margin fits, board quote, airtime, negative constant); S-2 timing budget gated and open
- 2026-12-17 · Standard v2: 50 ms poll, 11 dBm TX power in firmware, regulator rails from the schematic, need/space bases, CAD-measured fits, repro list, marked headline numbers; stage 09 awaits CI compile
- 2026-12-17 · 09 closed: dw-ci GitHub Actions run 49961841786 compiled every firmware environment on espressif32@6.10.0 and passed gate_check --slow
