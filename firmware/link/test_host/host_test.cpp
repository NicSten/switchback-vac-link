// Host regression for the shared link logic. Times are written in POLL_MS and TIMEOUT_MS so the
// test follows params.yaml. Every check runs and is counted (no reliance on assert alone), so a
// failure names its line and the exit code is non-zero even when built with -DNDEBUG.
#include <cstdint>
#include <cstdio>
#include "link_core.h"

static int failures = 0, checks = 0;
#define CHECK(cond)                                                       \
    do {                                                                  \
        ++checks;                                                         \
        if (!(cond)) {                                                    \
            ++failures;                                                   \
            std::printf("FAIL line %d: %s\n", __LINE__, #cond);           \
        }                                                                 \
    } while (0)

int main() {
    constexpr uint32_t P = POLL_MS, T = TIMEOUT_MS;
    CHECK(selfTest());

    // Radio power: the params value must be a level the ESP32 stores exactly (link budget).
    CHECK(txLevelExact(TX_QUARTER_DBM));
    CHECK(txLevelExact(44) && !txLevelExact(40) && !txLevelExact(84));

    // Remote button: boot held -> inhibit; release proves OFF; pending press gives no reply (S-7).
    Button b;
    CHECK(b.sample(0, true) == Inhibit);
    CHECK(b.sample(50, true) == Inhibit);
    b.sample(60, false);
    CHECK(b.sample(90, false) == Off);
    CHECK(b.sample(100, true) == NoReply);
    CHECK(b.sample(105, false) == Off);
    b.sample(110, true);
    CHECK(b.sample(140, true) == On);

    // Receiver after a local stop must see OFF before it will turn on (S-4, S-5).
    Receiver r;
    r.tick(110, true);
    r.poll(120, 1);
    CHECK(b.sample(141, true) == On);
    CHECK(r.accept(141, packet(1, On)) && !r.on);

    auto reply = [&](uint32_t when, Cmd c) {
        r.poll(when, when);
        bool accepted = r.accept(when, packet(when, c));
        CHECK(accepted);
    };
    reply(0, On);
    CHECK(!r.on);
    reply(P, Off);
    reply(2 * P, On);
    CHECK(r.on);

    // A ticket is single use, must match, must carry the tag and must arrive within one poll.
    CHECK(!r.accept(2 * P + 1, packet(2 * P, Off)));
    r.poll(3 * P, 123);
    CHECK(!r.accept(3 * P + 1, packet(124, On)));
    Frame bad = packet(123, On);
    bad.tag[0] = 0;
    CHECK(!r.accept(3 * P + 2, bad));
    CHECK(!r.accept(4 * P, packet(123, On)));
    r.poll(4 * P, 77);
    CHECK(r.accept(5 * P - 1, packet(77, On)) && r.on);  // last instant of the reply window

    // Lease: dark exactly TIMEOUT_MS after the last accepted reply (S-3), then OFF before ON.
    const uint32_t last = 5 * P - 1;
    r.tick(last + T - 1);
    CHECK(r.on);
    r.tick(last + T);
    CHECK(!r.on && !r.armed);
    uint32_t t = last + T + P;
    reply(t, On);
    CHECK(!r.on);

    // Local stop while running, then the remote still holding: stays off (S-5).
    reply(t += P, Off);
    reply(t += P, On);
    CHECK(r.on);
    r.tick(t + 1, true);
    CHECK(!r.on);
    reply(t += P, On);
    CHECK(!r.on);

    // Inhibit from a rebooted remote clears demand (S-4).
    reply(t += P, Off);
    reply(t += P, On);
    reply(t += P, Inhibit);
    CHECK(!r.on);

    // millis() rollover: the lease still expires TIMEOUT_MS after the last reply.
    reply(UINT32_MAX - 2 * P, Off);
    reply(UINT32_MAX - P, On);
    const uint32_t wrapped = uint32_t(UINT32_MAX - P + T);
    r.tick(wrapped - 1);
    CHECK(r.on);
    r.tick(wrapped);
    CHECK(!r.on);

    std::printf("%d of %d host checks passed (POLL_MS=%u, TIMEOUT_MS=%u)\n", checks - failures, checks,
                unsigned(P), unsigned(T));
    return failures ? 1 : 0;
}
