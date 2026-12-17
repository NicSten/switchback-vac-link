# USB input envelope
| Load | Basis | Power |
|---|---|---|
| Pair of ESP32 modules | 500 mA each at 3.3 V continuously | 3.30 W |
| Indicators and USB electronics | 100 mA per board at 3.3 V continuously | 0.66 W |

Engineering reserves cover continuous activity with no sleep credit. They are unmeasured and cannot establish regulator capability. With a linear regulator model, efficiency = 3.3 / 5 = 66%. Loss is 1.02 W per board. Gate output follows.

    power: 6.00 W incl. conversion, 1.20 A at 5 V

The 10 W pair budget has 40% reserve.

**Regulator check (added by the second design audit, 2026-12-17).** The 600 mA per board envelope sizes the USB supply only. It is not a regulator operating point: the [Feather V2 guide](https://learn.adafruit.com/adafruit-esp32-feather-v2/pinouts) rates the onboard regulator at 500 mA peak, and at 1.02 W an AP2112K in SOT-25 (184 °C/W) would rise 188 °C, past its 160 °C shutdown. The budget line in params.yaml instead takes the ESP32 datasheet transmit peak, 240 mA at the default +19.5 dBm that the firmware leaves set, plus the 100 mA peripheral reserve: 340 of 500 mA (68%). At an estimated 130 mA continuous (95–100 mA receive with Wi-Fi sleep off plus processor and board parts) the regulator drops 0.22 W and reaches about 76 °C at the 35 °C endpoint. Confirm the fitted regulator and measure board current before relying on either figure. A 3 A source rating describes available current only. Scope rail droop and regulator temperature at sustained transmit before enclosing. Stop on thermal rise beyond part limits or brownout. No battery or runtime claim.

Use a keyed USB-C cable and listed current-limited USB supply per board. Start with a protected bench USB port limited to 1 A per board. No raw battery, automotive load dump, external coil or mains on the boards. No discrete fuse or TVS credited. Verify source protection and add separately reviewed branch protection for any future load.
