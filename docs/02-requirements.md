# Acceptance plan
Provisional targets for the indicator prototype. Run each field trial with clear sight and again beside a parked vehicle. Record misses separately from slow responses. Product release requires a separate hazard review.

| ID | Requirement | Target | Why | Verify by |
|---|---|---|---|---|
| P-1 | Select one load | 1 receiver | Avoid operating adjacent equipment | Bench check peer filtering with another board |
| P-2 | Hold to run | OFF on release | Operator retains control | Bench hold then release and watch indicator |
| P-3 | Allow motor integration | Only after documented approval | Voltage alone cannot rate motor contacts | Review manual, inrush, independent stop and controller listing before integration |
| S-1 | Reliable command pairs | ≥99 of 100 at 10 m | Garage crossing with obstacles | Field log press and release success on receiver |
| S-2 | Healthy link response | ≤250 ms per transition | Feedback should feel immediate | Bench scope button and receiver LED nets |
| S-3 | Lost link shutdown | ≤550 ms after last accepted reply | Lost OFF must expire | Bench silence remote and timestamp output |
| S-4 | Restart inhibit | 0 starts while held after reset or timeout | Reconnection could restart suction | Host tests now and bench reboot each end |
| S-5 | Local inhibit | OFF while pressed until renewed release and press | Radio may fail | Bench hold remote and hold receiver stop |
| S-6 | Remote indication | Clear by 300 ms plus loop delay without feedback | Stale feedback can mislead | Bench interrupt return path and scope LED |
| E-1 | Pair input | ≤10 W combined | USB power only | Bench measure both rails at continuous traffic |
| E-2 | Prevent polarity reversal | Keyed USB only | Protect board supply | Inspect connectors before energizing |
| E-3 | Dry operation | 10–35 °C | Open carriers expose controls | Bench repeat functional test at endpoints |
| E-4 | Dust and water exclusion | Clean dry bench only | No sealing in demo | Inspect before each use and exclude active dust |
| E-5 | Drop control | 0 mm free drop permitted | Open boards can short | Check supported placement and cable slack |
| E-6 | Isolation | 0 mains connections on prototype | Unverified switching could injure | Inspect wiring and firmware before test |

Derived checks tie range to timeout and feedback, hold control to boot inhibition, USB to polarity and strain relief, and open mechanics to a restricted environment. A field trial uses stationary equipment with dust generation disabled.

Added by the design audit (2026-12-16)

| ID | Requirement | Target | Why | Verify by |
|---|---|---|---|---|
| S-7 | Inhibit during press debounce | 0 starts without release | A pending press could masquerade as release | Host regression and bench sweep local stop release across the remote debounce interval |

Added by the second design audit (2026-12-17)

| ID | Requirement | Target | Why | Verify by |
|---|---|---|---|---|
| E-7 | Onboard regulator load | ≤500 mA peak per board and ≤125 °C junction estimate at 35 °C | E-1 bounds USB input but not the 500 mA Feather regulator | Bench current probe on 3V rail at sustained traffic and thermocouple on the regulator |

For S-1 count a pair only when both S-2 edges pass. For S-5 use a sustained local press and record the shortest detected pulse. For S-6 interrupt receiver-to-remote traffic and test across timer rollover.
