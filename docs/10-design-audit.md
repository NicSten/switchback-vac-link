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
