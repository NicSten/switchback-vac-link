// Phase sweep of press and release latency through the real link_core.h.
// Added by the second design audit (2026-12-17). switchback_sim.py only presses on poll
// boundaries, so every edge there is exactly one poll late. This sweeps the edge across a
// whole poll period and both loop phases, with 1 ms transit each way, with no lost exchange
// and with one lost exchange after debounce. It ignores Wi-Fi task latency, MAC retries
// and loop jitter; whatever is left of RESPONSE_MS is the allowance for those.
//   g++ -O2 -std=c++17 -Ifirmware/link/src sim/latency_sweep.cpp -o /tmp/sweep && /tmp/sweep
#include "link_core.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>

struct Result { int demand = -1, feedback = -1; };

static Result run(int edge, bool press, int remote_phase, int receiver_phase, int drops, int air_ms) {
    Receiver r; Button b;
    uint32_t sent = 0, seen = 0;
    Frame to_receiver{}, to_remote{};
    int due_receiver = -1, due_remote = -1, dropped = 0, debounced = -1;
    bool in_receiver = false, in_remote = false, reported = false;
    Result res;
    const int t0 = 1000 + edge;               // settle released (press) or arm and hold (release)
    for (int t = 0; t < t0 + 1500; t++) {
        bool held = press ? t >= t0 : (t >= 300 && t < t0);
        if (due_receiver == t) in_receiver = true;
        if (due_remote == t) in_remote = true;
        if (t >= receiver_phase && (t - receiver_phase) % LOOP_MS == 0) {
            r.tick(t, false);
            if (in_receiver) { in_receiver = false; r.accept(t, to_receiver); }
            if (uint32_t(t) - sent >= POLL_MS) {
                sent = t;
                Frame q = r.poll(t, uint32_t(t) * 7 + 1);
                bool lose = debounced >= 0 && dropped < drops;
                if (lose) dropped++;
                else { to_remote = q; due_remote = t + air_ms; }
            }
        }
        if (t >= remote_phase && (t - remote_phase) % LOOP_MS == 0) {
            Cmd c = b.sample(t, held);
            if (t >= t0 && debounced < 0 && c == (press ? On : Off)) debounced = t;
            if (in_remote) {
                in_remote = false;
                reported = to_remote.command == PollOn;
                seen = t;
                if (c != NoReply) { to_receiver = packet(to_remote.ticket, c); due_receiver = t + air_ms; }
            }
            if (uint32_t(t) - seen >= STALE_MS) reported = false;
        }
        bool fb = reported && uint32_t(t) - seen < STALE_MS;
        if (t >= t0) {
            if (res.demand < 0 && r.on == press) res.demand = t - t0;
            if (res.feedback < 0 && fb == press) res.feedback = t - t0;
        }
    }
    return res;
}

int main() {
    int worst_clean = 0;
    for (int drops = 0; drops <= 1; drops++)
        for (int press = 1; press >= 0; press--) {
            int worst = 0, best = 1 << 30, worst_fb = 0;
            for (int e = 0; e < int(POLL_MS); e++)
                for (int pr = 0; pr < int(LOOP_MS); pr++)
                    for (int px = 0; px < int(LOOP_MS); px++) {
                        Result x = run(e, press, pr, px, drops, 1);
                        if (x.demand < 0) { std::printf("missing edge at offset %d\n", e); return 1; }
                        worst = std::max(worst, x.demand); best = std::min(best, x.demand);
                        worst_fb = std::max(worst_fb, x.feedback);
                    }
            if (!drops) worst_clean = std::max(worst_clean, worst);
            std::printf("%s, %d lost exchange: receiver %d-%d ms, remote feedback <= %d ms, "
                        "%d ms of the %u ms target left for radio and scheduling\n",
                        press ? "press  " : "release", drops, best, worst, worst_fb,
                        int(RESPONSE_MS) - worst, RESPONSE_MS);
        }
    return worst_clean <= int(RESPONSE_MS) ? 0 : 1;
}
