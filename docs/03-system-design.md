# A receiver that asks before it runs

| Cost driver | Typical approach | Our approach | What it costs us |
|---|---|---|---|
| User interface | Custom pendant | Feather V2 button and red LED | Small control, tethered USB |
| Integration | Motor-rated switching assembly | Receiver LED represents demand | No actual suction or motor feedback |
| Connectivity | Vendor pairing | Fixed ESP-NOW peers | Provision MAC addresses at build time |

```
USB → Feather V2 remote [SW1 → GPIO38, GPIO13 → red LED]
          ↑ poll + observed demand     ↓ echoed ticket + ON/OFF
USB → Feather V2 receiver [SW1 → inhibit, GPIO13 → demand LED]
          ⋮ future isolated interface under separate review
          listed motor controller → compatible 120 V vacuum
```

| Parameter | Value | Note |
|---|---|---|
| Remote | 30 ms stable input | Start with release, then hold for ON |
| Receiver | <!-- dw:p:requirements.poll_ms -->50 ms<!-- /dw --> polls, 500 ms lease | Local stop disarms and invalidates outstanding ticket |
| Feedback | 300 ms freshness | LED represents last reported demand only. Dark can mean unknown |
| Radio | channel 1, 2412 MHz, 11 dBm | Fixed peer address, no AP. TX power set in firmware |
| Logic | 3.3 V, 240 MHz | No external signal conditioning |

**D-1** Choose matching ESP32 Feathers over a separate switch harness. Inventory has no confirmed boards. **D-2** Use a hold gesture over a latching toggle for this trial. **D-3** Poll over direct ESP-NOW instead of a router. Each random ticket is usable once within its poll interval. Receiver accepts OFF before ON after boot, stop or expiry. Remote reboot while held sends inhibit. Source filtering and tickets do not authenticate a sender. Keep the demo isolated from machinery.

## Checks
At 20 polls/s (one every 50 ms), poll and reply each use 8 bytes. Payload = 2,560 bit/s. Each unicast occupies about 1.27 ms at 1 Mbit/s: 192 µs long preamble, a 51-byte vendor action frame (408 µs), SIFS and ACK (314 µs), and DIFS with mean backoff (360 µs). That is 159 equivalent bytes, or 50,880 bit/s of 1 Mbit/s (5.1%) before contention or retries. The earlier 128-byte allowance left out the ACK and backoff (second audit, 2026-12-17). A reply must reach the receiver within one poll: 2 × 1.27 ms on air, up to 2 ms loop pickup at each end and the 20 ms processing allowance give 27 of 50 ms (54%), a budget line in params.yaml. Measure occupied time under interference. UART at 100 bytes/s × 10 bits consumes 1,000 of 115,200 bit/s. Constant-time comparisons per event require no DSP. Benchmark on hardware for scheduling stalls.

During press debounce the remote skips replies so a pending press cannot rearm after stop. Debounce plus two poll periods takes up to 130 ms under ideal timing. That covers receiver action with one missed exchange or feedback with none. Allow 20 ms for processing and transit. Verify receiver response separately. The [phase sweep](../sim/latency_sweep.cpp) ([output](../sim/latency_sweep.txt)) gives 131 ms with one lost exchange and 81 ms with none; with the 20 ms allowance the one-loss case is <!-- dw:p:budgets.6.need -->151 ms<!-- /dw --> of the <!-- dw:p:requirements.response_ms -->250 ms<!-- /dw --> S-2 target (60%). **D-4** Poll every 50 ms rather than 100 ms (standard v2 pass, 2026-12-17). At 100 ms the same case was 251 ms, over S-2 with no headroom. The cost is twice the airtime (still 5%) and a 50 ms reply window. Nic can instead keep 100 ms and relax S-2 to about 360 ms (251 ms at 70%). Lease expiry leaves 50 ms scheduling headroom to the shutdown target. The open carrier keeps the PCB antenna clear of metal. Validate with USB cables attached.

FSPL = 32.44 + 20 log10(MHz) + 20 log10(km) = 60.1 dB. Assume 11 dBm transmit, unity receive gain, 20 dB clutter and a conservative assumed threshold of −85 dBm. Predicted margin at 10 m is <!-- dw:p:protocol.margin_db -->15.9 dB<!-- /dw -->. The firmware sets 11 dBm with `esp_wifi_set_max_tx_power(44)` and goes inactive if the radio reports another level. ESP-IDF 4.4 keeps only fixed levels (8.5, 11, 13 dBm and so on) and rounds other requests down, so the model's earlier 10 dBm would have run at 8.5 dBm. Without the call the board would transmit at about 20 dBm. These are planning assumptions, not measured sensitivity or guaranteed range. See [radio references](07-market-research.md).
