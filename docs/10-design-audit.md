# Independent design audit · 2026-12-16

**Verdict** Proceed to a supervised LED trial only. A press in progress could rearm the receiver across local inhibit. The software correction passed host tests. Physical stop coverage, supply heating, RF performance and actual fit remain unproved.

| # | Severity | Finding | Status | Fix or next step |
|---|---|---|---|---|
| 1 | Major | During press debounce a false OFF could arm after stop | Fixed | Suppress that reply and test S-7 |
| 2 | Major | A stop shorter than a scheduling gap can disappear | Open | Scope sampling gaps and require independent shutdown for machinery |
| 3 | Moderate | Missed exchange and subsequent feedback need another poll beyond the stated bound | Fixed | Separate demand and indication timing |
| 4 | Moderate | Stale report could relight after millis rollover | Fixed | Clear stored state on expiry |
| 5 | Major | Input budget cannot qualify U2 at continuous load | Open | Verify AP2112 variant, load and junction temperature |
| 6 | Moderate | Cable height and adhesive security unverified | Open | Gauge and pull test |
| 7 | Minor | No price corroboration | Open | Obtain dated quotes |

## Requirements traceability
P-1 and P-2 stand for an isolated pair. P-3 remains a release gate. S-1 now counts timely pairs. S-2 through S-6 stand with pulse and rollover tests clarified. S-7 covers finding 1. E-1 through E-6 stand for supported, dry USB trials only. Inspection cannot establish thermal safety.

## Subsystem review
| Area | What I checked | Result |
|---|---|---|
| Radio | 8 of 250 bytes, 20 transmissions/s × 128 assumed bytes × 8 | 20,480 of 1,000,000 bit/s before retries. At 10 m, 10 − 60.1 − 20 + 85 gives 14.9 dB, falling to 9.9 with 5 dB extra loss |
| CPU and UART | Allow 50 comparisons or updates × 100 cycles × 500 loops/s, serial 100 bytes/s × 10 | 2.5 M of 240 M cycles/s on one core excluding driver and scheduling costs. 1,000 of 115,200 bit/s steady state |
| Pins and power | Variant, Eagle, diagram and header agree on 38 and 13. 3.3 V across 47 kΩ or 5.1 kΩ | 70 µA switch, ≤0.65 mA LED. Continuous 2 × 5 V × 0.6 A gives 6 W. At 20% more load, 7.2 W and modeled 1.224 W loss per board |
| Fit | 2.4 mm floor and walls, 1 mm board gaps, 3.6 mm stack below 6 mm rim | Centered plug leaves 4.43 mm each side. Check bend within 40 mm, underside pad contact and top access on samples |
| Cost | Two each boards, USB kits, trays and pad pairs plus one checkout and carton | 50 + 24 + 1 + 2 + 10 + 2 = $89, entirely estimated. Board, adapter and cable live checks unavailable under distributor access restrictions |

## Changes made
- Updated control logic, host regression, simulation and timing text. Trace still expires at 3400 ms and resumes at 5200 ms.
- Added compute budget, acceptance checks and risks.

## Next evidence
1. Review fitted regulator data, gauge a cable and obtain quotes.
2. Scope both supplies and button timing through stop, reset and radio interruption.
3. Run the garage matrix with indicators alone.

## Sources
[Board XML, Arduino variant, PlatformIO clock and ESP-IDF rate and payload references](07-market-research.md#component-evidence), [configured UART](../firmware/link/src/main.cpp) and [engineering assumptions](../design/params.yaml).

## Second audit (Dec 17, 2026)

**Verdict.** The hold-to-run lease logic still holds up: the host tests, the trace and a new phase sweep through the real `link_core.h` all show the receiver going dark on release, loss and reset, with no restart until a fresh press. What the first audit missed was in the numbers around the logic. The power model's operating point was impossible for the board: 600 mA per board against a 500 mA regulator, which would put an AP2112K 188 °C over ambient. Two fits passed with exactly zero margin because the pocket was built from the part size and the gate counted the designed gap as the required one. The S-2 timing budget equals its 250 ms target and was never gated, and the trace only pressed on poll boundaries. The board price was a $25 guess against a $19.95 list price. The fits, price, radio airtime and regulator line are now fixed in params.yaml and the docs. The timing budget is now gated and **fails on purpose** until someone chooses between a 50 ms poll and a relaxed S-2. Regulator current and temperature still need a bench measurement.

| # | Severity | Finding | Status | Fix or next step |
|---|---|---|---|---|
| 1 | Major | Power envelope of 600 mA at 3.3 V per board exceeds the Feather V2's 500 mA regulator rating. Its 1.02 W loss × 184 °C/W (AP2112, SOT-25) is a 188 °C rise, past the 160 °C shutdown. The gate passed because it only checks the 10 W pair input | Fixed (model), measurement Open | Added the budget `3.3 V regulator peak per board` at 340 of 500 mA (240 mA ESP32 TX at default +19.5 dBm plus 100 mA reserve, 68%). Thermal figures are in params `power` and docs/04 (about 76 °C at 35 °C for an estimated 130 mA). New E-7 and a new risk. Next: current probe on the 3V rail and a thermocouple on U2 at sustained traffic |
| 2 | Moderate | The S-2 budget (30 ms debounce + 2 × 100 ms poll + 20 ms allowance) equals the 250 ms target and was missing from `budgets`. `switchback_sim.py` presses only on poll boundaries, so every simulated edge is exactly 100 ms and the worst phase never ran | Fixed in the standard v2 pass (50 ms poll, see below) | Added `sim/latency_sweep.cpp` (also run by verify.py): 31–131 ms with no lost exchange, 31–231 ms with one, leaving 19 ms for Wi-Fi task latency and retries. Added the budget line, which fails the gate at 100%. Next: a 50 ms poll (about 150 ms, 60%) or a relaxed S-2, then regenerate trace, GIF, MP4 and plot |
| 3 | Moderate | Gate gaming in fits: "PCB length to open end" (52.8 of 52.8 mm) and "PCB width" (24.86 of 24.86 mm). Both pockets are part + 2 × the designed 1 mm gap, so they pass for any board | Fixed | `clearance_mm` is now the minimum needed, 0.4 mm (FDM ±0.25 plus PCB routing ±0.15, estimate), and `space_mm` is the CAD pocket. Both now have 1.2 mm margin. Next: gauge a printed tray with a board |
| 4 | Moderate | The Feather V2 was a $25 estimate and the BOM was 0% quoted. Adafruit lists $19.95 (1–9) | Fixed | Changed to a quote with URL and date. BOM is $78.90, landed $88.37, 51% quoted, reduced landed $59.25, propagated to docs/00, 05, 07 and the README. Both channel caps still fail at $149 |
| 5 | Minor | Radio airtime `need` used an unsourced 128 bytes per frame, which omits the ACK and backoff | Fixed | Derived 1.27 ms per unicast (preamble, 51-byte frame, SIFS + ACK, DIFS + mean backoff) = 159 equivalent bytes, 25,440 bit/s (2.5%) |
| 6 | Minor | `firmware/config.py` emitted `constexpr unsigned THRESHOLD_DBM=-85`, which wraps to 4294967211 | Fixed | Negative values are now emitted as `int`. settings.h regenerated |
| 7 | Minor | The link budget assumes 10 dBm transmit, but the firmware never sets TX power, so boards run at the IDF default of about 20 dBm. The range model is therefore conservative, but the current draw is at full power | Fixed in the standard v2 pass (11 dBm set in firmware, see below) | Item 1 budgets current at full power. Either call `esp_wifi_set_max_tx_power` to match the model or update `radio.tx_dbm` after measurement |
| 8 | Minor | Four of eight fits (pad width, pad spacing, antenna width, button offset) compare board features to the board and never touch the housing. The CAD omits the JST-PH battery connector. Adafruit gives 52.3 × 22.8 × 7.2 mm overall, against a 5.0 mm tallest stack in CAD. The top is open, so nothing interferes today | Open | Replace with real fits: plug overmold to tray floor (about 1.8 mm by estimate) and the connector envelope. Add the JST-PH to `mechanical` |

**Checks run**
- `python3 tools/gate_check.py` before changes: 0 fail, 0 warn. Two fits showed "needs 52.8 mm, has 52.8 mm" and "needs 24.86 mm, has 24.86 mm".
- `g++ -O2 -std=c++17 -Wall -Wextra -Isrc test_host/host_test.cpp` in firmware/link, then run: pass, no warnings. With `-Wsign-conversion -fsanitize=undefined,address`: pass, one warning (finding 6, now gone).
- `g++ -std=c++17 -Ifirmware/link/src sim/trace.cpp`: output is byte-identical to assets/trace.csv. Demand edges at 700, 1800, 2500, 3400, 5200 and 5800 ms. Expiry at 3400 ms is 500 ms after the last reply at 2900 ms.
- `g++ -O2 -std=c++17 -Ifirmware/link/src sim/latency_sweep.cpp`: press and release reach the receiver in 31–131 ms with no lost exchange and 31–231 ms with one. Remote feedback takes ≤229 ms with none lost. Exit 0.
- `python3 sim/range.py`: path loss 60.1 dB, margin 14.9 dB (recomputed by hand: 32.44 + 67.65 − 40.00 = 60.09 dB).
- `python3 firmware/config.py`: before changes, regenerated settings.h was identical. After the fixes, it changed only THRESHOLD_DBM, ASSUMED_AIR_BYTES and AIRTIME_BPS.
- `python3 tools/bom_total.py --md bom/summary.md`: $78.90, 51% quoted, landed $88.37. `verify.check_links()` and `check_board()` pass, including the total and landed assertions.
- Could not run: `sim/switchback_sim.py` (needs matplotlib and ffmpeg), `cad/switchback_housing.py` (needs cadquery), `tools/render_stl.py` (needs trimesh and matplotlib) and `pio run` (needs PlatformIO). The CAD pocket was recomputed by hand from the script: x from −1 to 51.8, y from −1 to 23.86. By eye, main.cpp matches the Arduino-ESP32 2.0.17 API (IDF 4.4 recv callback signature, `xQueueOverwrite` on a one-slot queue). GPIO38 is input-only with no internal pull-up, and Adafruit confirms an onboard one. GPIO13 is not a strapping or flash pin. No ADC is used. A re-read of the 2.0.17 variant header was rate-limited, so `BUTTON` and `LED_BUILTIN` rest on the first build.
- Spot prices on 2026-12-17: Adafruit 5400 at $19.95 (live), Adafruit 4473 1 ft USB-A to C cable at $3.95 (live), and Adafruit 4298 5.1 V 3 A supply at $8.74 (cached page, left as an estimate).
- `python3 tools/gate_check.py` after changes: 1 fail (`budgets`: Edge to receiver LED with one lost exchange, 250 of 250 ms = 100%, finding 2), 0 warn. Fits now show 51.6 of 52.8 mm and 23.66 of 24.86 mm.

**Sources:** [ESP32 datasheet, Table 5-4 and GPIO34–39](https://documentation.espressif.com/esp32_datasheet_en.html), [AP2112 datasheet](https://cdn.sparkfun.com/assets/2/e/d/f/2/AP2112_datasheet.pdf), [Feather V2 pinouts guide](https://learn.adafruit.com/adafruit-esp32-feather-v2/pinouts), [Adafruit 5400](https://www.adafruit.com/product/5400), [Adafruit 4473](https://www.adafruit.com/products/4473), [Adafruit 4298](https://www.adafruit.com/product/4298).

## Standard v2 pass (Dec 17, 2026)

Brought the repo to the Deft Works standard v2 gates. `python3 tools/gate_check.py --slow` went from 1 fail, 16 warn to 0 fail, 2 warn (BOM 51% quoted; stage 09 unticked until CI compiles). Changes:

- **50 ms poll (decision, Nic can overrule).** `requirements.poll_ms` 100 → 50, firmware, trace and sweep regenerated. The S-2 one-loss case is 131 ms swept + 20 ms allowance = 151 of 250 ms (60%), down from 251 ms. Checked against the other budgets first: airtime doubles to 50,880 bit/s (5.1% of 1 Mbit/s), CPU and UART are unchanged, transmit duty adds about 1 mA per board, and a new **Poll reply window** budget (27 of 50 ms, 54%) covers the shorter time a reply has to arrive. Trace demand edges are now 650, 1750, 2450, 3450, 5150 and 5750 ms; expiry at 3450 ms is 500 ms after the last reply at 2950 ms. The alternative is to keep 100 ms and relax S-2 to about 360 ms.
- **TX power set in firmware (finding 7).** ESP-IDF 4.4 stores only fixed levels and rounds a 10 dBm request down to 8.5 dBm, so the model moves to the nearest level at or above it: `radio.tx_dbm` 11, and `main.cpp` calls `esp_wifi_set_max_tx_power(44)`, reads it back and stays inactive on a mismatch. A `static_assert` rejects a params value that is not an exact level. Link margin is 15.9 dB, 10.9 dB with 5 dB extra loss.
- **Regulator rails.** The Feather V2 Eagle schematic names U2 AP2112-3.3 (ESP32 rail) and U1 AP2112-3.3 (NeoPixel and STEMMA QT, enabled at boot by the Arduino variant), both fed from USB through D4. `power.rails` now holds U2 continuous (185 mA worst case, 0.33 W, 96 °C junction at 35 °C, limit 130 °C), U2 transmit peak (340 of 500 mA), U1 (60 of 600 mA) and the USB adapter (410 of 3,000 mA). The `budgets` regulator line stays.
- **Bases.** Every budget has a `need_basis`; every fit has a `space_basis`, and `cad/switchback_housing.py` now measures each space from the solids, writes `cad/out/fits.json` and stops if params.yaml disagrees. No geometry changed, so STEP, STL and renders are unchanged.
- **Reproduction.** `sim/repro.yaml` reruns the trace, sweep, range model and CAD measurement and diffs settings.h, trace.csv, latency_sweep.txt, range.txt, fits.json and render.yaml.
- **Firmware.** Platform pinned to espressif32@6.10.0. The host test counts 39 checks, writes its times in `POLL_MS` and `TIMEOUT_MS`, and fails without relying on `assert`.
- **Headline numbers** in README, docs/00, 03, 04 and 05 are marked for `tools/sync_numbers.py`.

**Still open:** findings 2 and 5 of the first audit, measured regulator current and temperature (E-7), finding 8 of the second audit (fits 5–8 compare board features with the board, and the JST-PH connector is not modeled), the 49% estimated BOM, and a local `pio run` (PlatformIO's registry is unreachable here; CI compiles both roles).

**Sources:** [Feather V2 Eagle schematic](https://github.com/adafruit/Adafruit-ESP32-Feather-V2-PCB), [Arduino-ESP32 2.0.17 Feather V2 variant](https://github.com/espressif/arduino-esp32/blob/2.0.17/variants/adafruit_feather_esp32_v2/pins_arduino.h), [AP2112 datasheet](https://cdn.sparkfun.com/assets/2/e/d/f/2/AP2112_datasheet.pdf), [ESP-IDF v4.4.7 esp_wifi_set_max_tx_power](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32/api-reference/network/esp_wifi.html).
