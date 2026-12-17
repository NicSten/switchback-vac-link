# Does the receiver forget a run request after link loss?
Build two Adafruit ESP32 Feather V2 boards. Both default to inactive until the opposite station address is configured. Only onboard LEDs are driven. Keep all machinery disconnected.

From the repository root with PlatformIO Core and PyYAML installed run

```sh
python3 firmware/config.py
cd firmware/link
g++ -O2 -std=c++17 -Isrc test_host/host_test.cpp -o /tmp/test-link && /tmp/test-link
pio run
pio run -e receiver -t upload
pio device monitor -b 115200
```

Connect one board at a time. Reset after opening monitor. Record the printed station MAC. Repeat with the remote environment. Append a space and `-DPEER_MAC=0x02,0x11,0x22,0x33,0x44,0x55` to each environment's existing build_flags locally, substituting the opposite board's six octets. Rebuild and upload each role. Keep addresses out of commits.

Expected output once per second includes `RX active=1 LED=0 test=PASS` or TX and elapsed microseconds. Active means the peer was registered locally. Confirm the actual link by pressing the remote after releasing both buttons. Remote red reflects the most recent demand report until stale. Receiver button inhibits output. Holding through receiver reset must keep demand dark until release and a new press.

At startup each worker exercises 1000 random ticket exchanges. Single and dual core runs print worker and total wall times including random generation and scheduling. Dual runs double the work. The recurring known-answer test checks arming and lease expiry. No board timings, RF measurements or physical shutdown evidence yet. MAC filtering is spoofable. Timer expiry requires a running loop.

The platform is pinned to Espressif32 6.10.0 (standard v2, 2026-12-17), which CI compiles; it has not been built locally since, because the PlatformIO registry is unreachable here. Both roles set transmit power to 11 dBm after Wi-Fi starts (`esp_wifi_set_max_tx_power(44)`, read back and printed as `TX power 11.00 dBm`) and stay inactive if the radio reports another level. The poll is 50 ms. The host test counts every check and exits non-zero on any failure, also with `-DNDEBUG`.

Earlier build provenance (second audit) used PlatformIO Core 6.2 with locally staged upstream Espressif32 6.9.0, Arduino-ESP32 2.0.17, GCC 8.4.0 esp-2021r2-patch5, esptool 4.5.1 and SCons 4.11.1 because registry access was unavailable.
