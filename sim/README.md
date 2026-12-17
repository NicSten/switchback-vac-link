# Fault trace
From the root install requirements.txt, g++, and ffmpeg. Run `python3 sim/range.py` and `python3 sim/switchback_sim.py`. `python3 tools/gate_check.py repro` reruns every command in [repro.yaml](repro.yaml) and checks that the committed text outputs (settings.h, trace.csv, latency_sweep.txt, range.txt, cad/out/fits.json) come back byte for byte. Add `--quick` to omit MP4. The script regenerates settings, compiles the firmware core and writes assets/trace.csv plus GIF, MP4, still and timing plot.

The deterministic fixture samples a held button every 2 ms, debounces it, passes full poll and reply frames through the receiver, then suppresses both directions. Feedback trails demand by a poll. Tickets use deterministic values for repeatability. Check the second hold through loss and recovery. Only the following new press may restart.

## Latency sweep
The trace presses on poll boundaries, so each edge there lands exactly one poll later. `sim/latency_sweep.cpp` (added by the second audit, 2026-12-17) moves the edge across a full poll and both loop phases with 1 ms transit each way: `g++ -O2 -std=c++17 -Ifirmware/link/src sim/latency_sweep.cpp -o /tmp/sweep && /tmp/sweep`. Output is committed as [latency_sweep.txt](latency_sweep.txt). With the 50 ms poll (standard v2 pass, 2026-12-17): 31–81 ms to the receiver LED with no lost exchange and 31–131 ms with one, leaving 119 ms of the 250 ms S-2 target for Wi-Fi task latency, retries and loop jitter (the budget line adds a 20 ms allowance: 151 of 250 ms). Remote feedback reaches 129 ms with no loss and 179 ms with one. At the earlier 100 ms poll the one-loss case was 231 ms.

## Not modeled
RF delay, retries and fading (risk 3), forged packets and CPU stalls (2), supply transients (4), mechanical chatter and contamination (5), user interpretation (6) and motor physics (1) need the tests in docs/06. No measured range claim.
