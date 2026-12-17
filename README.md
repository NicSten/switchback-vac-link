# Switchback · ESP32 garage vacuum remote (Deft Works Designs concept)

> Portfolio project for Alderwick Shop Systems, a fictional client. Competitors appear only for comparison. **LED bench demo only. Keep machinery disconnected.**

![Simulated press, lost link, recovery and rearm](assets/demo.gif)

The [simulation](sim/README.md) runs the firmware state machine. Watch the second hold. After radio loss the receiver goes dark. Restoring the link does not restart it. A release and a fresh press are required. [Watch MP4](assets/demo.mp4) · [Timing plot](assets/performance.png) · [Raw trace](assets/trace.csv)

## How it works

Hold the remote button to request suction. A second ESP32 polls the remote and gives each response a short lifetime. Its red LED stands in for the requested load. The remote LED shows the last reported demand. A dark remote LED can also mean lost communication. Neither indicator confirms that a motor stopped.

| Decision | Switchback | [Published alternatives](docs/07-market-research.md) |
|---|---|---|
| Operator action | Hold to run | Manual commands or current sensing |
| Link | ESP-NOW between fixed peers | Bluetooth or wired controls |
| Power | Separate USB supplies | USB dongle or wired DC supply |
| Compatibility | Independent indicator prototype | Some remotes need a compatible extractor |
| Cost evidence | <!-- dw:bom_total -->$78.90<!-- /dw --> for one kit, <!-- dw:quoted_pct -->51%<!-- /dw --> quoted | Comparable package prices unavailable |

**Cost at one kit** is <!-- dw:quoted_pct -->51%<!-- /dw --> distributor-quoted (the two boards) and <!-- dw:estimated_pct -->49%<!-- /dw --> estimated. The <!-- dw:landed -->$88.37<!-- /dw --> landed model misses both direct and retail cost ceilings at the illustrative <!-- dw:retail -->$149<!-- /dw --> price. It excludes the 120 V controller and qualification. [Line items](bom/bom.csv) · [Roll-up](bom/summary.md)

## Design record

00. [Decision brief](docs/00-one-pager.md)
01. [Client brief](docs/01-client-brief.md)
02. [Requirements and tests](docs/02-requirements.md)
03. [Architecture and radio budget](docs/03-system-design.md)
04. [Power budget](docs/04-power-budget.md)
05. [Cost scenarios](docs/05-bom-and-cost.md)
06. [Risks](docs/06-risks-and-open-questions.md)
07. [Research](docs/07-market-research.md)
08. [Bench wiring](docs/08-bench-wiring.md)
09. [Mechanical fit](docs/09-housings.md)
10. [Independent audit](docs/10-design-audit.md)

[Parameters](design/params.yaml) · [Firmware and pairing](firmware/README.md) · [CAD source](cad/switchback_housing.py) · [STEP](cad/out/tray.step) · [STL](cad/out/tray.stl) · [Bench record](docs/bench-record.md) · [Trial CSV](docs/trials.csv)

![Two open carriers with simplified component envelopes](assets/housing_hero.png)

![Low-voltage board connections](docs/wiring/bench.png)

## Reproduce the demo

Use Python 3.12, g++, FFmpeg and a system Cairo library. Run from the repository root on Linux.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt platformio
python sim/switchback_sim.py
python tools/verify.py
python cad/switchback_housing.py
python tools/render_stl.py
python docs/wiring/make_bench_wiring.py
```

The full simulation writes the MP4. The verifier checks links, pins, costs, settings, host tests, simulation and both PlatformIO builds. The first build needs ESP32 tool packages. See [build provenance](firmware/README.md).

## Status

Software checks and CAD exports are complete. No boards have been flashed or measured. Nothing was ordered. Start with the [bench protocol](docs/08-bench-wiring.md) and confirm the [open decisions](STATUS.md) before considering motor control.
