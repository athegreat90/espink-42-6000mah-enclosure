# ESPink-4.2 integrated 6,000 mAh enclosure

Version **0.1.0** is a mechanically validated prototype release for the LaskaKit ESPink-4.2 **v3.1** with the monochrome **Good Display GDEQ042T81** and nominal **906090** LiPo envelope. The enclosure is **110 × 108 × 30.5 mm** and holds the display, PCB and battery within one housing. The battery can be accessed by removing the rear cover while the display assembly stays installed. Compatibility is digital and requires the physical checks below before using a live cell.

[CAD preview](renders/isometric.png) · [Exploded assembly](renders/exploded-assembly.png) · [Mechanical drawing](renders/mechanical-drawing.png) · [Release and validation report](reports/final-report.md)

## Bill of materials

| Quantity | Item |
|---:|---|
| 1 | ESPink-4.2 v3.1 PCB and GDEQ042T81 display assembly |
| 1 | LaskaKit LiPol 906090 6,000 mAh battery, after mechanical and independent electrical qualification |
| 1 each | Main enclosure, rear cover and captive battery separator, printed in PETG |
| 4 | Identical printed PCB edge retainers |
| 4 | M2.5 × 8 mm pan-head screws for cover, measured under the head |
| 4 | M2.5 × 5 mm pan-head screws for the printed retainers |
| Optional | Removable non-conductive pads at verified bare PCB edge zones. Keep pad material clear of the glass, solder joints and battery pouch. |
| Optional | Printed desktop stand and non-slip feet |

The release targets Bambu PETG Matte Black. Bambu PETG Basic is also sliced and documented. M2.5 leaves more material around the pilot and more clearance from the tray than M3. The pilots are designed for light direct threading after coupon calibration. A metal insert is unnecessary for this version. Replace the printed part if a pilot strips or cracks.

## Print and slice

Import individual files from `models/stl/` or the matching geometry-only 3MFs. Use the supplied orientations. Front enclosure and cover go cosmetic face down, separator and stand base down, and retainers flat. For four retainers, make four copies of the single retainer file. The assembled `Assembly.3mf` shows nested parts at their assembly positions. Use the individual models for plate setup. `Test_Pieces.3mf` is a plate layout of the seven test pieces.

### Bambu Studio

Choose **Bambu Lab P2S**, **0.4 mm**, **Textured PEI Plate**, and the matching **Bambu PETG Matte** or **Bambu PETG Basic** filament preset. For Balanced use **0.20 mm, four walls, five top and five bottom layers, 20% gyroid, support off**, and leave the manufacturer filament temperature, cooling and flow settings intact. Arrange the parts, review bridges over the USB-C roof and narrow lateral openings, and check first-layer and brim interaction around the front aperture. Save your own Bambu Studio project. The geometry is in millimeters. Import in Bambu Studio remains untested.

### OrcaSlicer

The `models/3mf/orcaslicer/` archives are complete, verified **OrcaSlicer** projects. OrcaSlicer 2.5.3 created them with the genuine P2S profile. The projects are useful for reviewing toolpaths. Use the presets in the local slicer for your installed printer and filament and review hardware settings before any physical run. `profiles/orcaslicer/quality.json` contains the exact job overrides.

## Fit checks before assembly

1. Print the USB, screen, fastener and tongue coupons, battery pocket gauge, and the **INERT DUMMY**. Confirm that the dummy drops into the gauge and tray and lifts out without wedging. Inspect pouch-contact surfaces for sharp seams and burrs using the dummy.
2. With the board and battery disconnected, check bezel seating against the actual glass and inspect flex routing. Confirm the full useful image area is visible and locator contact remains on the permitted panel border. The board must seat without bending the display. Adjust the editable register if needed.
3. Insert the exact USB-C cables into the unpowered board through the coupon and then the enclosure. Confirm full plug seating and release with several intended plug housings. Check button and switch reach.
4. Choose the pilot fit from the four labeled-by-order diameters **1.95, 2.10, 2.25, 2.40 mm**. A screw should start cleanly and grip without whitening the PETG. Check the lid tab slip fit without force and confirm all pilot depths.
5. Dry assemble with the inert dummy. Check finger access, no play that can chafe leads, no marks from screws, no pinched ribbon or JST wires, and free cover seating. Repeat in portrait and landscape orientations, and test the stand for tip stability and cable access.
6. Verify board and battery polarity independently against the schematic and the exact cell connector before mating. Confirm the charger and cell pairing with the manufacturer or through a qualified electrical check. Compare enclosure temperature, cell temperature and SHT40 readings during idle, Wi-Fi refresh and charging against open-air baselines. Only proceed after the hardware and thermal checks pass.

## Assembly and battery replacement

Place the verified display-and-board assembly into the front face from the rear, with USB-C on the lower side. Route the folded display flex into its board connector without a crease or trapped edge. Fit four PCB retainers at the measured X datums. Point their longer ends inward and use the shorter M2.5 screws. Check the contact areas against bare PCB edge zones and use compliant removable pads only where needed. Keep the clamps and pads off the glass and clear of components.

Lower the separator onto the six ledges. Orient the lead notch toward the left-side electronics corridor and guide the disconnected lead through it. Keep the cable off screw posts and away from the separator's perimeter. Once the electrical and thermal checks are complete, seat the verified battery without pressure. Fit the rear cover tabs and use the four M2.5 × 8 mm screws. They thread into blind pilots isolated from the pouch.

To replace the battery, disconnect USB-C and open the rear cover. Unplug the battery by its connector housing. If the housing is below the separator, lift the tray and supported cell together just enough to expose it. Use the finger relief to lift the disconnected cell. Keep a soldering iron, screwdriver and other sharp tools away from the pouch. Stop if the cell is damaged, swollen, warm unexpectedly, or resists removal.

## Regenerate and validate

The workspace uses OpenSCAD 2021.01, Python 3.12 and hash-locked uv dependencies. FreeCAD independently read the reference board STEP. The enclosure is OpenSCAD CSG, with no native solid STEP exporter in this build. Hardware data and editable design dimensions are separate JSON sources. In Codex Cloud the optional Orca and MCP steps use the existing sibling `ai-cad-environment`.

```bash
./scripts/setup-cloud.sh
./scripts/download-references.sh
.venv/bin/python -m scripts.inspect-reference
.venv/bin/python -m scripts.generate-models
.venv/bin/python -m scripts.validate-models
.venv/bin/python -m pytest -q
.venv/bin/python -m scripts.generate-renders
.venv/bin/python -m scripts.slice-models --require --fit-pieces
.venv/bin/python -m scripts.package-release
```

[Manufacturer sources and licensing](references/sources.md) · [Hardware measurements and electrical evidence](references/hardware/measurements.md) · [Bambu Studio profile settings](profiles/bambustudio/README.md)
