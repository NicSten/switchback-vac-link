# Switchback | Fund an indicator trial?

**Recommendation** Approve a supervised low-voltage trial once the parts and actual vacuum are confirmed. Defer motor switching.

A woodworker wants to start a vacuum from the bench. Switchback uses a handheld ESP32 button and a receiver that repeatedly asks whether the operator is still holding it. The receiver LED represents the request. If replies stop, the request expires. A new press is required after recovery.

| Decision metric | Evidence today |
|---|---|
| Garage reach | 10 m target with <!-- dw:p:protocol.margin_db -->15.9 dB<!-- /dw --> modeled margin at 11 dBm, <!-- dw:p:audit.stressed_margin_db -->10.9 dB<!-- /dw --> under another 5 dB loss. No field measurements |
| Control | <!-- dw:p:requirements.response_ms -->250 ms<!-- /dw --> target for healthy edges; modeled worst case <!-- dw:p:budgets.6.need -->151 ms<!-- /dw --> with one lost exchange at a 50 ms poll. In simulation the final reply at 2.95 s expired at 3.45 s. Holding through recovery kept the request off |
| Economics | <!-- dw:bom_total -->$78.90<!-- /dw --> kit, <!-- dw:landed -->$88.37<!-- /dw --> landed, <!-- dw:quoted_pct -->51%<!-- /dw --> quoted (boards) and <!-- dw:estimated_pct -->49%<!-- /dw --> estimated. Both sales channels miss the illustrative <!-- dw:retail -->$149<!-- /dw --> target before motor control or compliance |

The [audit](10-design-audit.md) found seven issues. It corrected a false release during debounce, expiry of stale feedback across timer rollover and the feedback timing analysis. Both firmware roles compile. [Watch the simulated dropout](../assets/demo.gif).

## Three risks that drive the decision
- A short stop pulse can escape software polling. Machinery needs an independent shutdown path and a reviewed motor-rated interface.
- The USB regulator may overheat under sustained load. Test rail droop and temperature on an open bench.
- The garage can attenuate radio traffic. Confirm cable fit and retention before moving the test pair around a parked vehicle.

## Next spend
1. Confirm appliance eligibility, inspect cable dimensions and obtain real quotes. No hardware spend.
2. If approved, source the pair of boards and USB kits. Allow $63.90 in materials, of which <!-- dw:p:cost.board_pair -->$39.90<!-- /dw --> is quoted.
3. Trial the carriers and run the garage matrix. Allow $3 for consumed materials and $12 for checkout and packaging. These are estimates. Equipment, engineering time, full spool purchases and mains hardware are excluded.

Nothing has been ordered. Use the [trial record](bench-record.md) to decide whether to proceed.
