# USB input envelope
| Load | Basis | Power |
|---|---|---|
| Pair of ESP32 modules | 500 mA each at 3.3 V continuously | 3.30 W |
| Indicators and USB electronics | 100 mA per board at 3.3 V continuously | 0.66 W |

Engineering reserves cover continuous activity with no sleep credit. They are unmeasured and cannot establish regulator capability. With a linear regulator model, efficiency = 3.3 / 5 = 66%. Loss is 1.02 W per board. Gate output follows.

    power: 6.00 W incl. conversion, 1.20 A at 5 V

The 10 W pair budget has 40% reserve. A 3 A source rating describes available current only. Scope rail droop and regulator temperature at sustained transmit before enclosing. Stop on thermal rise beyond part limits or brownout. No battery or runtime claim.

Use a keyed USB-C cable and listed current-limited USB supply per board. Start with a protected bench USB port limited to 1 A per board. No raw battery, automotive load dump, external coil or mains on the boards. No discrete fuse or TVS credited. Verify source protection and add separately reviewed branch protection for any future load.
