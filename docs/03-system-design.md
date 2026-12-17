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
| Receiver | 100 ms polls, 500 ms lease | Local stop disarms and invalidates outstanding ticket |
| Feedback | 300 ms freshness | LED represents last reported demand only. Dark can mean unknown |
| Radio | channel 1, 2412 MHz | Fixed peer address, no AP |
| Logic | 3.3 V, 240 MHz | No external signal conditioning |

**D-1** Choose matching ESP32 Feathers over a separate switch harness. Inventory has no confirmed boards. **D-2** Use a hold gesture over a latching toggle for this trial. **D-3** Poll over direct ESP-NOW instead of a router. Each random ticket is usable once within its poll interval. Receiver accepts OFF before ON after boot, stop or expiry. Remote reboot while held sends inhibit. Source filtering and tickets do not authenticate a sender. Keep the demo isolated from machinery.

## Checks
At 10 polls/s, poll and reply each use 8 bytes. Payload = 1,280 bit/s. Each unicast occupies about 1.27 ms at 1 Mbit/s: 192 µs long preamble, a 51-byte vendor action frame (408 µs), SIFS and ACK (314 µs), and DIFS with mean backoff (360 µs). That is 159 equivalent bytes, or 25,440 bit/s of 1 Mbit/s (2.5%) before contention or retries. The earlier 128-byte allowance left out the ACK and backoff (second audit, 2026-12-17). Measure occupied time under interference. UART at 100 bytes/s × 10 bits consumes 1,000 of 115,200 bit/s. Constant-time comparisons per event require no DSP. Benchmark on hardware for scheduling stalls.

During press debounce the remote skips replies so a pending press cannot rearm after stop. Debounce plus two poll periods takes up to 230 ms under ideal timing. That covers receiver action with one missed exchange or feedback with none. Allow 20 ms for processing and transit. Verify receiver response separately. That budget is exactly the 250 ms S-2 target, so it now has a line in params.yaml budgets and fails the 70% gate on purpose. The [phase sweep](../sim/latency_sweep.cpp) gives 231 ms with one lost exchange, leaving 19 ms for Wi-Fi task latency and retries; with none lost the worst is 131 ms. Polling at 50 ms would cut the one-loss case to about 150 ms (second audit, 2026-12-17; open). Lease expiry leaves 50 ms scheduling headroom to the shutdown target. The open carrier keeps the PCB antenna clear of metal. Validate with USB cables attached.

FSPL = 32.44 + 20 log10(MHz) + 20 log10(km) = 60.1 dB. Assume 10 dBm effective transmit, unity receive gain, 20 dB clutter and a conservative assumed threshold of −85 dBm. Predicted margin at 10 m is 14.9 dB. These are planning assumptions, not measured sensitivity or guaranteed range. See [radio references](07-market-research.md).
