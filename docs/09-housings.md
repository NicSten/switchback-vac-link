# Open bench carriers
| Pair | USB end |
|---|---|
| ![pair](../assets/housing_hero.png) | ![entry](../assets/housing_front.png) |
| ![antenna](../assets/housing_rear.png) | ![pads](../assets/housing_detail.png) |

| Feature | Value | Why |
|---|---|---|
| Each carrier | 55.2 × 29.66 × 8.4 mm | Derived from 50.8 × 22.86 mm Feather outline and open USB end |
| Base and walls | 2.4 mm | Flat print with a continuous back |
| Lateral space | 1 mm per side | Allow for print shrinkage |
| Mount | Two 6 × 12 × 2 mm insulating pads | Reversible trial without board drilling |
| Cable | 16 mm assumed plug width, 40 mm external keepout | Validate cable bend and desk clearance |
| Top | Open | Access SW1, observe D3 and avoid an unverified plunger |

Every space in `params.yaml: fits` is measured from these solids by `cad/switchback_housing.py` and written to [cad/out/fits.json](../cad/out/fits.json); the script stops if params.yaml disagrees. Four of the eight fits still compare board features with the board outline rather than the housing (second audit finding 8).

Print **tray.stl only**, twice, base down. Orange identifies the remote. The other STEP and STL solids approximate component envelopes for interference checks. The [board layout](https://github.com/adafruit/Adafruit-ESP32-Feather-V2-PCB) supplies outline and centers. Confirm board revision, PCB thickness, underside parts under both pads, button access, LED visibility, plug height above the floor and antenna clearance before printing. Use headerless boards. Keep cable loads off the adhesive.

PETG is a trial material for the dry 10–35 °C range. Check creep at the warm endpoint. No seal, impact rating, fasteners or mains isolation are provided. A field version needs positive retention, a dust-resistant operator interface, cable strain relief and renewed thermal and radio tests before tooling.
