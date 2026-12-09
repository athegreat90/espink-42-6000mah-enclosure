# ESPink-4.2 integrated enclosure release report

**Version 0.1.0 · December 9, 2026 · Digital release candidate**

The enclosure fits the supplier's nominal 906090 cell envelope and registered v3.1 board and display envelopes in a single **110 × 108 × 30.5 mm** body. It has a removable four-screw rear cover, a captive separator tray, accessible USB-C, seven sensor vents, and no front fasteners. The prototype is ready for coupon printing and inert fit checks. Live-cell operation, thermal accuracy and print performance require physical qualification.

## Design selection

OpenSCAD 2021.01 builds editable CSG from separate hardware and design parameter files. FreeCAD 1.0.0 read the reference board solid-model STEP. The enclosure release includes STL and geometry-only 3MF. No enclosure STEP is generated because this OpenSCAD pipeline has no solid-model STEP exporter.

The compact proposal retained the factory shell footprint but left insufficient room for extraction fingers, the cable body, the upper battery clearance and an antenna-side corridor. The selected balanced design turns the cell 90° in the display plane and moves it to the right of that corridor. A modular desktop stand keeps the same printable case. A wall bracket was deferred until grip, load and battery retention are tested.

The manufacturer 3MF was authenticated and inspected. It had five watertight solids, separate print-bed translations, a 95.840 × 87.191 × 9.802 mm front, a 95.840 × 87.191 × 8.102 mm rear, a stand and two control extensions. Cross sections located the 85.534 × 65.582 mm face aperture, 84.534 × 64.582 mm throat, and USB-C section centered at X −23.45 mm. The independent re-creation preserves those aperture and USB lateral datums and the original detents' X spacing. It replaces the rear snaps with screws and uses edge retainers for the board. The manufacturer Live 3MF is preserved only as a local reference because redistribution rights could not be established. [Measured geometry and matrices](original-measurements.json) · [Hardware measurements and sources](../references/hardware/measurements.md)

## Mechanical verification

| Component or interface | Measured CAD result |
|---|---|
| Exterior / rear panel / typical side wall | 110 × 108 × 30.5 mm / 2.5 mm / 2.5 mm |
| Front face and separator floor | 2.15 mm and 2.0 mm at tested locations |
| Battery envelope and pocket | Nominal cell 90 × 60 × 9 mm. Pocket 95 × 65 × 12.8 mm. |
| Battery free space | 2.5 mm per nominal straight side, 1.95 mm at the floor chamfer, and 4.2 mm from nominal cell top to lid. |
| Cover and tray | 1.75 mm tongue engagement, 0.35 mm nominal wall gap, and 0.4 mm of vertical tray capture play. Six tray ledges checked. |
| Board below the separator | The highest component in the registered board STEP envelope clears the separator underside by 2.2515 mm. |
| Sensor breathing space | Four bottom and three right round/teardrop openings have unblocked geometric probes through the wall and internal passage to the sensor neighborhood. |
| Antenna | A left-side keep-out was estimated from the module STEP and CPL. Cell starts 10 mm beyond the modeled keep-out boundary in X. Tray and screw envelopes cleared the keep-out in CAD. |
| Fasteners | Four M2.5 × 8 mm rear screws in blind pilots and four M2.5 × 5 mm retainer screws. Cover fastener envelopes are clear of the battery. |
| Connector and flex | USB-C cable-body, JST and ribbon envelopes cleared the checked geometry. The port tunnel uses 45° shoulders and a short top bridge. |

Nine automated tests and the standalone geometry validator passed. All twelve model and coupon STLs were watertight, consistently oriented, single-shell, manifold and positive in volume. The checks found zero duplicate faces, degenerate faces or intersecting non-adjacent triangles. Boolean checks found zero modeled overlap for the enclosure pieces, battery insertion, checked PCB/display/sensor envelopes and fasteners versus the battery keep-out. OrcaSlicer imported all seven geometry objects in both the assembly and coupon 3MFs. The modeled envelopes simplify the actual assembled hardware and leave optical alignment, clip contact, plug seating and air-exchange performance for physical verification. [Detailed measurements](mechanical-validation.json) · [3MF import proof](geometry-3mf-import.json)

## P2S slicing

OrcaSlicer **2.5.3** ran headlessly with the factory **Bambu Lab P2S 0.4 nozzle**, **Textured PEI Plate**, and authentic P2S PETG profiles. Production plates contained the front, rear, tray and four retainers. The verified archives record black color selection, factory PETG temperature, flow and cooling, and zero warnings in strict mode. The stand and coupon plate were sliced separately. No printer connection was used.

| Configuration | Time | Filament | Layers | Support | Bridge and internal bridge | Preset cost¹ |
|---|---:|---:|---:|---:|---:|---:|
| Efficient Matte, 0.24 mm / 3 walls / 15% | 2h 49m 32s | 118.53 g | 117 | 0 g | 4.19 g | 1.66 |
| Balanced Matte, 0.20 mm / 4 walls / 20% | 3h 05m 42s | 116.82 g | 140 | 0 g | 6.01 g | 1.63 |
| Premium Matte, 0.16 mm / 4 walls / 25% | 3h 23m 44s | 116.63 g | 175 | 0 g | 4.15 g | 1.63 |
| Balanced Basic, 0.20 mm / 4 walls / 20% | 2h 56m 33s | 106.59 g | 140 | 0 g | 5.48 g | 1.49 |
| Matte fit pieces | 53m 39s | 18.17 g | 100 | 0 g | 0.07 g | 0.25 |
| Matte stand | 51m 31s | 19.04 g | 114 | 0 g | 1.33 g | 0.27 |

¹ The slicer used a preset cost of 13.99 per kg. Currency and actual spool price are local inputs. Overhang-wall weight was approximately 0.001–0.002 g on the production slices. Bridge material includes internal layers and does not establish bridge quality on a physical printer.

Use **Balanced PETG Matte Black** first for its four walls and 0.20 mm layer height. Premium lowers visible layer height at the cost of roughly 18 additional minutes. Efficient saves roughly 16 minutes and uses three walls. Orient the front and rear exterior faces against the plate for a consistent finish. Inspect the first layers, cable roof, and bosses in the slicer preview and on the coupons. [Matte slicing evidence](slicing-matte.json) · [Basic slicing evidence](slicing-basic.json) · [Bambu Studio settings](../profiles/bambustudio/README.md)

## Files and tooling

- The release includes 12 STL models and coupons, eight geometry-only 3MF files, three full OrcaSlicer project exports, and 14 PNGs including a dimension sheet, CAD and automation. The reference-envelope 3MF contains overlapping digital test solids for inspection. Use the individual part exports or coupon plate for printing. [Models](../models/) · [All CAD views](../renders/) · [OpenSCAD source](../cad/assembly/model.scad)
- OpenSCAD MCP negotiated protocol 2025-11-25 on private standalone stdio. Tools `check_openscad` and `export_model` independently produced a watertight 90 × 60 × 9 mm reference. Production CSG exports and Orca slicing used the CLI adapters. [MCP verification](mcp-check.json)
- GitHub Actions validates, generates, renders, packages and uploads artifacts on an unprivileged Linux runner. The version-tag workflow makes a candidate artifact. Both workflows passed official actionlint 1.7.12. A clean ZIP extraction re-fetched the pinned original, installed the locked Python environment, reran all nine tests, regenerated CAD and renders, sliced Balanced, and verified the rebuilt ZIP checksum. The source workspace had no remote, so a hosted Actions run and public release remain unverified. [Clean regeneration log](clean-release-check.log) · [CI workflow](../.github/workflows/cad.yml) · [Tag workflow](../.github/workflows/release.yml)

## Physical verification and limitations

Print the fit pieces and the engraved **INERT DUMMY** first. Confirm optical alignment, flex bend and PCB seating with unpowered hardware. Check the original aperture against the exact screen revision. Check the full travel of USB-C plugs, reset access, retainer contact and cover screw depth. Dry-fit the dummy through repeated install and removal cycles and inspect for scuffs or pinch points. Verify that handling the stand does not cover the sensor vents or pull on the USB port. Use the [BOM, tools and assembly checklist](../README.md).

The board schematic shows the TP4054, approximately 0.5 A and board battery polarity. The manufacturer recommends a smaller cell. Confirm the exact 906090 connector polarity, charger behavior and component temperatures before connecting or charging it. Measure the temperature and humidity error with the case open and closed during idle, Wi-Fi and charging. Test RSSI with and without the battery and enclosure. Verify shock retention and serviceability separately. This candidate has no electrical, mechanical or thermal certification. [Hardware evidence](../references/hardware/measurements.md)

## Release

`dist/ESPink_42_6000mAh_Enclosure_v0.1.0.zip` contains the redistributable project, with per-file checksums in `SHA256SUMS` and an adjacent ZIP SHA-256 file. This candidate stays on `feature/espink-42-6000mah-enclosure`. No merge, tag, publication or printer upload occurred.
