# USB input envelope
| Load | Basis | Power |
|---|---|---|
| Pair of ESP32 modules | 500 mA each at 3.3 V continuously | 3.30 W |
| Indicators and USB electronics | 100 mA per board at 3.3 V continuously | 0.66 W |

Engineering reserves cover continuous activity with no sleep credit. They are unmeasured and cannot establish regulator capability. With a linear regulator model, efficiency = 3.3 / 5 = 66%. Loss is 1.02 W per board. Gate output follows.

    power: 6.00 W incl. conversion, 1.20 A at 5 V

The 10 W pair budget has 40% reserve.

**Regulator check (added by the second design audit, 2026-12-17).** The 600 mA per board envelope sizes the USB supply only. It is not a regulator operating point: the [Feather V2 guide](https://learn.adafruit.com/adafruit-esp32-feather-v2/pinouts) rates the onboard regulator at 500 mA peak, and at 1.02 W an AP2112K in SOT-25 (184 °C/W) would rise 188 °C, past its 160 °C shutdown. The budget line in params.yaml instead takes the ESP32 datasheet transmit peak, 240 mA at +19.5 dBm, plus the 100 mA peripheral reserve: 340 of 500 mA (68%). The firmware now transmits at 11 dBm, but the datasheet gives no current at that level, so the full-power figure stays as the bound.

**Regulator rails (standard v2 pass, 2026-12-17).** Adafruit's Feather V2 Eagle schematic shows two AP2112-3.3 regulators, both fed from USB through Schottky D4: U2 supplies the ESP32 3.3 V net and U1 supplies the NeoPixel and STEMMA QT, switched on at boot by the Arduino variant. Each is a `power.rails` entry in params.yaml that the gate checks for current and junction temperature (AP2112 datasheet: 184 °C/W in SOT-25, 150 °C absolute maximum junction, checked with a 20 °C margin at 130 °C).

| Rail (each board) | Worst-case current | Dissipation | Junction at 35 °C |
|---|---|---|---|
| U2 continuous | <!-- dw:p:power.rails.0.i_ma -->185<!-- /dw --> mA of 500 (100 mA receive + 68 mA CPU + 2 mA TX duty + 15 mA board parts) | (5.1 − 3.3) V × 185 mA = 0.33 W | 96 °C |
| U2 transmit burst | 340 mA of 500 (68%) | about 1.3 ms bursts; heating is the continuous line | — |
| U1 NeoPixel and STEMMA QT | 60 mA of 600 (full-white pixel; about 1 mA in practice) | 0.11 W | 55 °C |
| USB adapter output | 410 mA of 3,000 | switch-mode, off board | — |

The 5.1 V input ignores D4's drop, which overstates dissipation. Measure board current before relying on any of these figures. A 3 A source rating describes available current only. Scope rail droop and regulator temperature at sustained transmit before enclosing. Stop on thermal rise beyond part limits or brownout. No battery or runtime claim.

Use a keyed USB-C cable and listed current-limited USB supply per board. Start with a protected bench USB port limited to 1 A per board. No raw battery, automotive load dump, external coil or mains on the boards. No discrete fuse or TVS credited. Verify source protection and add separately reviewed branch protection for any future load.
