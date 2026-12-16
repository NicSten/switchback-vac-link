# Bench record

Use this sheet once per board pair and firmware revision. Duplicate the CSV for each location. Leave measurements empty until recorded. Use LEDs only. A completed sheet provides evidence about this bench setup alone.

The bench records LED state. A product trial would also need independent motor-state sensing and a qualified stop circuit.

| Setup | Record before testing |
|---|---|
| Date and operator | |
| Firmware commit and role builds | |
| Board revision and supply current limit | |
| Distance, obstacles and antenna orientation | |
| Ambient temperature and channel traffic | |
| Current probe and timing instrument | |

## Trial protocol

1. With the vacuum disconnected, start from a dark receiver LED. A second observer should record the receiver separately so a stale remote indication cannot count as successful actuation.
2. Start time at the physical switch edge, including debounce. Stop at the receiver indicator transition. Record press and release latency in milliseconds. On any missing edge enter “miss” instead of a latency. Flag unintended restarts independently.
3. Run the full S-1 series with each obstruction condition. Count a pair as delivered only when both edges arrive in order within the S-2 deadline. Report the worst observed latency, misses and unintended starts separately. Keep raw captures. Never average away a late stop.
4. In a separate fault series interrupt the radio while holding, then recover without releasing. Log the interval from the last accepted command to output low. Repeat with both reset cases and local stop. A missed stop or unsolicited restart ends the trial pending review.
5. Attach the supply minimum, peak input power, warmest regulator reading and any resets. Record evidence paths with each run.

Consult the [acceptance table](02-requirements.md) before assigning a result. Keep test fixtures and observed results in separate files.
