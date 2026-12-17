# USB-only bring-up
![Wiring](wiring/bench.png)

| Block | Part | Notes |
|---|---|---|
| Remote and receiver | feather-esp32-v2 | Two Adafruit 5400 boards, integrated buttons and LEDs |
| Power | usbc-5v3a-adapter | One protected supply per board, USB data cable for flashing |

| GPIO | Net | Goes to | Why this pin |
|---|---|---|---|
| 38 | RUN_BUTTON | SW1 to ground, R9 pull-up to 3.3 V | Input-only pin with external bias, remote hold or receiver inhibit |
| 13 | DEMAND_LED | R10 then red D3 to ground | Output-capable, remote report or receiver demand |

The [board source and variant](07-market-research.md) define both nets. Neither is a boot strap or allocated to onboard flash or PSRAM. GPIO13 also serves JTAG and ADC2. Disable external debug use and avoid analog reads during Wi-Fi. GPIO38 needs its onboard 47 kΩ pull-up. Check idle near 3.3 V and pressed near ground (about 70 µA, contact resistance negligible against the pull-up). Even with zero diode drop, 5.1 kΩ limits indicator current to 0.65 mA. Do not connect a coil. No external analog bus, shared ground, clock or jumper wires between boards.

[Timing budget](03-system-design.md) covers both links. UART diagnostics at 100 bytes/s × 10 bits fit 115200 baud. Radio uses 8 bytes × 8 bits × 2 directions × 20 Hz (50 ms poll) before overhead. No software clock divider.

| Bench | Eventual product | Consequence |
|---|---|---|
| USB and exposed buttons | Qualified power and guarded controls | Repeat power, impact and contamination tests |
| D3 at logic voltage | Isolated controller for approved 120 V appliance | Cannot verify contact or motor behavior |
| MAC allowlist | Authenticated pairing | Bench traffic can be forged |
| Software inhibit | Independent stop | A hung processor defeats software |

1. Disconnect all machinery. Inspect the headerless boards. Supply each separately through protected 5 V USB limited to 1 A. Check 3.3 V and stop for overheating or resets.
2. Follow the [firmware procedure](../firmware/README.md). Check serial at 115200, both timing reports, idle LEDs and PASS. Verify the two station addresses.
3. Pair and reset. Observe active=1 on each, release both, hold remote, then release. Scope SW1 and receiver D3 for S-2. Compare the delayed remote indication.
4. Hold remote and press local stop. Use a sustained local press. Short pulses can be missed. Verify no restart until release and a fresh press. Repeat with receiver reset and remote reset. Interrupt radio, timestamp final valid reply with debug instrumentation and verify S-3 and S-6. Stop on unexpected light.
5. Perform the [field matrix](02-requirements.md) with LEDs alone. Record location, obstacles, supply minimum, misses and worst latency.
