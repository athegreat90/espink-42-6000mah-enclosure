# ESPink enclosure workspace

- Work in millimeters. Keep manufacturer evidence and inferred register in `cad/parameters/hardware.json` and configurable fabrication values in `design.json`.
- Regenerate using `.venv/bin/python -m scripts.generate-models`. Run model validation and pytest before rerendering and packaging. Refresh the original metrology after any reference update.
- Use only the genuine P2S 0.4 mm factory profile with the appropriate PETG. Use the existing Cloud OrcaSlicer CLI for slicing. Keep slicer and geometry-only 3MF files clearly identified.
- Keep the original Live archive and other upstream assets local. Review sources and licenses before redistributing any manufacturer asset.
- Test fit first with the coupons and inert dummy. Treat display seating, charging, polarity, thermal accuracy, radio performance and durability as physically unverified until documented.
- Avoid physical printer connections, automatic publication and embedded CAD document scripts.
