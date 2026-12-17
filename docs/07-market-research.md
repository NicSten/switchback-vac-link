# Alternatives at the workbench · 2026-12-16

Retail and distributor sites rejected requests from this environment. These are adjacent open builds whose documentation was accessible. Commercial VACLINK pricing, range and compatibility remain unverified. No purchase recommendation follows from these comparisons.

| Published project | Price and scope | Control | Power |
|---|---|---|---|
| [Bluetooth remote](https://github.com/nemooon/bluetooth-dust-collector-remote) | No price on page for sketch and dongle | Author reports start and stop on two compatible HiKOKI extractors | USB dongle |
| [VacHoseSwitchingBox](https://github.com/ChristopheMineau/VacHoseSwitchingBox) | No price on page for hub and control box | Wired remote selects three hose ports | 12 V DC control |
| [Gatekeeper](https://github.com/zandero/gatekeeper) | No package price verified for automated gates | Current sensing drives motorized gates | Supply rating unverified |

- A built-in radio can remove the external receiver only on compatible machines. Check the vacuum manual first.
- A wireless button avoids routing a control cable. It needs visible confirmation when a packet is lost.
- A manual command avoids current sensors and gate actuators. It leaves shutdown to the operator.

**Cost inference.** A complete retrofit adds motor switching, enclosure, testing and compliance work. A dongle for an existing smart vacuum avoids much of that work. Compare installed systems before treating the bench BOM as savings.

Free-space path loss grows with the square of frequency and distance. Subtract obstruction loss from received power before comparing with sensitivity. Motor starting current and contact duty govern switch selection independently of the radio.

## Component evidence

[ESP-NOW frame and rate](https://github.com/espressif/esp-idf/blob/v4.4.7/docs/en/api-reference/network/esp_now.rst), [board nets](https://github.com/adafruit/Adafruit-ESP32-Feather-V2-PCB), [Arduino variant](https://github.com/espressif/arduino-esp32/blob/2.0.17/variants/adafruit_feather_esp32_v2/pins_arduino.h) and [board clock](https://github.com/platformio/platform-espressif32/blob/v6.9.0/boards/adafruit_feather_esp32_v2.json) checked on the date above. [Feather V2](https://www.adafruit.com/product/5400) is the main quote request at quantity two. The second audit read it on 2026-12-17 at $19.95 each for 1 to 9 ($17.96 for 10 to 99). See the [planning allowances](../bom/bom.csv).
