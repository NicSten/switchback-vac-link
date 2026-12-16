# Fault trace
From the root install requirements.txt, g++, and ffmpeg. Run `python3 sim/range.py` and `python3 sim/switchback_sim.py`. Add `--quick` to omit MP4. The script regenerates settings, compiles the firmware core and writes assets/trace.csv plus GIF, MP4, still and timing plot.

The deterministic fixture samples a held button every 2 ms, debounces it, passes full poll and reply frames through the receiver, then suppresses both directions. Feedback trails demand by a poll. Tickets use deterministic values for repeatability. Check the second hold through loss and recovery. Only the following new press may restart.

## Not modeled
RF delay, retries and fading (risk 3), forged packets and CPU stalls (2), supply transients (4), mechanical chatter and contamination (5), user interpretation (6) and motor physics (1) need the tests in docs/06. No measured range claim.
