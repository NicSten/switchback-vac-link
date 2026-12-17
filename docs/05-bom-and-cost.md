# One prototype kit
| Subsystem | Cost @1 (USD) |
|---|---:|
| Logic | 39.90 |
| Power | 24.00 |
| Housing | 3.00 |
| Build | 12.00 |
| **Total BOM** | **<!-- dw:bom_total -->78.90<!-- /dw -->** |

Distributor-quoted: $39.90 (<!-- dw:quoted_pct -->51%<!-- /dw -->); estimated: $39.00 (<!-- dw:estimated_pct -->49%<!-- /dw -->).
**Warning:** under 60 % of the BOM is quoted. Say so wherever the price claim appears.
Landed cost (x1.12): <!-- dw:landed -->$88.37<!-- /dw -->

| Channel | Max landed for retail | This design | Margin at target |
|---|---:|---:|---:|
| direct | $74 | $88 (**over**) | <!-- dw:margin_pct -->41%<!-- /dw --> |
| retail | $49 | $88 (**over**) | <!-- dw:margin_pct -->41%<!-- /dw --> |

The <!-- dw:retail -->$149<!-- /dw --> scenario is a sensitivity check only. The last column is gross margin at full selling price before channel deductions. Both caps fail. The pair of boards is quoted at $19.95 each from the [Adafruit product page](https://www.adafruit.com/product/5400) (read 2026-12-17, quantity 1 to 9). Everything else in the [line items](../bom/bom.csv) is estimated. Spot checks on the same date put a 1 ft USB-A to C cable at $3.95 and a cached Raspberry Pi 5.1 V 3 A supply page at $8.74, so the $12 USB allowance is about $0.70 low per board.

| Change | Saves before landing | Trade-off |
|---|---|---|
| Reuse verified USB kits | $24 | Requires compatible supplies at both ends |
| Bench-only unpackaged build | $2 | No shipping protection |

Combined, these reduce landed cost to <!-- dw:p:cost.reduced_landed -->$59.25<!-- /dw -->, enough for direct only. Excluded are motor controller, production enclosure, tooling, print time, engineering, certification, shipping to the buyer and artwork. Do not price a finished machine controller from this kit.
