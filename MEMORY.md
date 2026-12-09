# Project memory

- The workspace targets ESPink-4.2 v3.1 with GDEQ042T81, a 906090 nominal 90 × 60 × 9 mm LiPo and Bambu P2S 0.4 mm Textured PEI. Default material is Bambu PETG Matte Black.
- Original LaskaKit Live 3MF at 4083d886 was downloaded unchanged and excluded from distribution because licensing could not be established. The measured screen aperture is 85.534 × 65.582 mm at the face and 84.534 × 64.582 mm at the throat, center Y 5.5045 mm.
- New enclosure is 110 × 108 × 30.5 mm. The turned battery sits toward the right, with a 2 mm insulating separator, 2.5 mm nominal pocket clearance per side, 4.2 mm lid gap and slide relief. The cover captures the tray with 0.4 mm nominal play. Blind cover pilots are outside the modeled battery and antenna keep-out.
- Compact stacking and a separate battery module were rejected due to servicing, wiring and antenna constraints. The balanced shared shell uses four M2.5 fasteners, with a detachable desktop stand. A wall bracket was omitted pending physical tests.
- OpenSCAD independently reconstructs the enclosure from dimensions. FreeCAD read the hardware source STEP. Standalone OpenSCAD MCP checked the nominal battery block. OrcaSlicer uses the authenticated P2S preset via CLI. Hosted CAD MCP actions and Bambu Studio native projects were unavailable.
- Physical priorities are optical alignment, clip contact, actual battery and wire envelope, connector polarity, TP4054 suitability and temperature, SHT40 error during charging and Wi-Fi, radio signal strength, drop and vibration, and stand tip stability.
