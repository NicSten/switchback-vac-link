# Switchback | Client brief

Alderwick Shop Systems, a fictional client, wants a garage woodworker to start dust collection without walking away from the bench. The operator should be able to stop it from the same position.

Deft Works will explore a handheld ESP32 remote and a receiver beside the vacuum. Milwaukee VACLINK is a usability reference. Cross-brand pairing is outside scope.

## Constraints
- Control 1 relay channel for a nominal 120 V AC load.
- Send 2 explicit commands, ON and OFF, across the garage using ESP32 hardware.

## Assumptions
- Start with a shop vacuum. Confirm model, current, motor starting demand and manufacturer permission for remote starting before selecting a switching device.
- Test at 10 m indoors with a handheld remote. Confirm distance and obstructions.
- Leave cost, size and power sources open until requirements review.

## Concept acceptance
Demonstrate operation on a low-voltage indicator. Record received commands and actual output at the target distance. Repeating ON must leave the output on. OFF must clear it. Test lost communication, reboot and reconnection. Require shutdown on link timeout and a fresh command after recovery. Show unknown status if confirmation is missing.

Keep a local stop independent of radio. Assess an enclosed, listed motor-rated controller with an isolated control input before any mains work. A wireless command cannot serve as an emergency stop. Exclude live mains testing, hazardous machinery, certification, tooling, patent clearance and manufacturing.

## Repository plan
| Deliverable | Purpose |
|---|---|
| docs/00 | Portfolio summary |
| docs/01 | Brief |
| docs/02 | Verifiable requirements |
| docs/03 | Radio and control architecture |
| docs/04 | Power budget |
| docs/05 and bom/ | Parts and cost |
| docs/06 | Risks and decisions |
| docs/07 | Market research |
| docs/08 and docs/wiring/ | Low-voltage bench setup |
| docs/09 and cad/ | Housings and fit |
| docs/10 | Independent audit |
| design/ and tools/ | Parameters and checks |
| sim/ and firmware/ | Fault tests and ESP32 demo |
| assets/ | Evidence from the demo |
