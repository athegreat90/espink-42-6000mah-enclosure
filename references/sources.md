# Manufacturer sources and rights

| Source | Used for | Provenance |
|---|---|---|
| LaskaKit Live 4.2 original enclosure | Front aperture, shell and original retention and port positions | Commit `4083d8860d1bf3a763dbf0a1fe71ce52cfb7eccf`; SHA-256 `fcf6b8880d5c1cb7de158f6aca03cd306cf230f806497f42505b360f9d9487ac` |
| LaskaKit ESPink-42 v3.1 hardware repository | STEP, board schematic, placement CSV, BOM and monochrome display drawing | Commit `1f06718b92bf183963202fe00e08c0a8686c4a25`; observed file hashes are pinned in the reference downloader |
| LaskaKit ESPink-4.2 listing | Board revision, display model and advertised device envelope | Manufacturer product page, checked December 9, 2026 |
| LaskaKit 906090 listing | Battery body, ratings, protection and lead length | Manufacturer product page, checked December 9, 2026 |
| LaskaKit original enclosure listing | Product revision context and support reply describing a 5 mm cell | Manufacturer product page, checked December 9, 2026 |

The Live repository had no license in the pinned root, the license API returned HTTP 404, and the 3MF `LicenseTerms` field was blank. Original enclosure redistribution rights are unconfirmed. Keep the unmodified model in the ignored local reference folder. The hardware repository supplies the TAPR Open Hardware License v1.0, available unmodified through the downloader. That separate license should not be applied to the Live enclosure without permission. The deliverable uses independently constructed CAD based on functional dimensions and ships no upstream mesh, STEP, source PDFs or graphics. All model previews in the release depict this project's new geometry.

Run `./scripts/download-references.sh` to reproduce the pinned local references, then run `.venv/bin/python -m scripts.inspect-reference` to repeat the mesh metrology. The script reads bounded geometry XML without extracting ZIP paths or processing manufacturer slicer metadata. The file remains byte-for-byte unchanged.

[Original enclosure at the pinned commit](https://github.com/LaskaKit/Live/blob/4083d8860d1bf3a763dbf0a1fe71ce52cfb7eccf/4.2/ESPink-42_case_v3.3mf) · [Hardware repository at the pinned commit](https://github.com/LaskaKit/ESPink-42/tree/1f06718b92bf183963202fe00e08c0a8686c4a25) · [ESPink-4.2 listing](https://www.laskakit.cz/en/laskakit-espink-42-esp32-e-paper-pcb-antenna/) · [906090 battery listing](https://www.laskakit.cz/en/laskakit-lipol-baterie-906090-6000mah-3-7v-jst-ph-2-0/) · [Original enclosure listing](https://www.laskakit.cz/en/laskakit--krabicka-pro-espink-42/?variantId=12829)
