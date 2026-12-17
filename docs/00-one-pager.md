# Switchback | Fund an indicator trial?

**Recommendation** Approve a supervised low-voltage trial once the parts and actual vacuum are confirmed. Defer motor switching.

A woodworker wants to start a vacuum from the bench. Switchback uses a handheld ESP32 button and a receiver that repeatedly asks whether the operator is still holding it. The receiver LED represents the request. If replies stop, the request expires. A new press is required after recovery.

| Decision metric | Evidence today |
|---|---|
| Garage reach | 10 m target with 14.9 dB modeled margin, 9.9 dB under another 5 dB loss. No field measurements |
| Control | 250 ms target for healthy edges. In simulation the final reply at 2.9 s expired at 3.4 s. Holding through recovery kept the request off |
| Economics | $78.90 kit, $88.37 landed, 51% quoted (boards) and 49% estimated. Both sales channels miss the illustrative $149 target before motor control or compliance |

The [audit](10-design-audit.md) found seven issues. It corrected a false release during debounce, expiry of stale feedback across timer rollover and the feedback timing analysis. Both firmware roles compile. [Watch the simulated dropout](../assets/demo.gif).

## Three risks that drive the decision
- A short stop pulse can escape software polling. Machinery needs an independent shutdown path and a reviewed motor-rated interface.
- The USB regulator may overheat under sustained load. Test rail droop and temperature on an open bench.
- The garage can attenuate radio traffic. Confirm cable fit and retention before moving the test pair around a parked vehicle.

## Next spend
1. Confirm appliance eligibility, inspect cable dimensions and obtain real quotes. No hardware spend.
2. If approved, source the pair of boards and USB kits. Allow $63.90 in materials, of which $39.90 is quoted.
3. Trial the carriers and run the garage matrix. Allow $3 for consumed materials and $12 for checkout and packaging. These are estimates. Equipment, engineering time, full spool purchases and mains hardware are excluded.

Nothing has been ordered. Use the [trial record](bench-record.md) to decide whether to proceed.
