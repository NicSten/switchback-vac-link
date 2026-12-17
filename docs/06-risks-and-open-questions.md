# Ranked risks
| # | Risk | Likelihood | Impact | Mitigation / first test |
|---|---|---|---|---|
| 1 | Unintended motor start, welded contacts or shock | Unknown | Critical | No mains connection. Obtain model, nameplate, inrush, manufacturer approval and qualified review of listed controller, overload protection and independent local isolation |
| 2 | Spoofed packets or a frozen receiver | Possible | Critical | LED only. Require authenticated pairing, hardware shutdown independent of firmware and fault injection before redesign |
| 3 | Fading and packet loss behind vehicle | Likely | High | Run S-1, interrupt each direction, capture latency and interference |
| 4 | USB sag or reset while held | Possible | High | Scope supply during TX and repeat reset matrix including remote-only reset |
| 5 | Dirt, cable pull or button bounce | Likely | Medium | Dry test only. Gauge connector, observe contact chatter and pull-test carrier |
| 6 | Mistaking LED for verified motor state | Possible | High | Test user interpretation and add independent current feedback before product use |

Confirm vacuum model and duty, actual garage span, handheld versus mounted remote, preferred gesture and price target. A radio command cannot replace an emergency stop.
Cost exposure is high because all lines are allowances and the eventual motor interface remains unpriced. Obtain distributor breaks and a controller quote before funding.

Added by the design audit (2026-12-16)

- Possible, high impact. A short local stop can fall between samples. Sweep pulse phase and measure the maximum loop gap. Use independent shutdown before motor integration.
- Possible, high impact. U2 may overheat despite ample USB input capacity. Check the fitted regulator and thermal limits before sustained operation.

Added by the second design audit (2026-12-17)

- Likely, medium impact. S-2 had no timing margin with one lost exchange at a 100 ms poll (251 ms with allowance against 250 ms). Standard v2 pass (2026-12-17): the poll is now 50 ms, giving 151 ms (60%). Residual risk: two or more lost exchanges in a row, or replies slower than the 50 ms reply window under interference, still cost a slow pair. Measure the reply window and loss bursts in the garage matrix.
- Possible, high impact. The power envelope (600 mA per board) exceeds the 500 mA regulator rating and would drive an AP2112K past thermal shutdown. Use it for USB sizing only. The schematic confirms U2 is an AP2112-3.3; the worst-case continuous estimate is 185 mA, about 96 °C junction at 35 °C. Measure board current and regulator temperature at sustained traffic (E-7).
