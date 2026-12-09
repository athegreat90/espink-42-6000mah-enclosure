#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
board=1f06718b92bf183963202fe00e08c0a8686c4a25
live=4083d8860d1bf3a763dbf0a1fe71ce52cfb7eccf
mkdir -p references/{original,hardware}

fetch() {
    local url=$1 file=$2 digest=$3
    if [[ ! -f "$file" ]]; then
        local pending
        pending=$(mktemp "${file}.XXXXXX")
        if ! curl --fail --silent --show-error --location --retry 2 --max-time 120 \
            -o "$pending" "$url" ||
            ! printf '%s  %s\n' "$digest" "$pending" | sha256sum --check; then
            rm -f -- "$pending"
            return 1
        fi
        mv -f -- "$pending" "$file"
    fi
    printf '%s  %s\n' "$digest" "$file" | sha256sum --check
}

fetch "https://raw.githubusercontent.com/LaskaKit/Live/$live/4.2/ESPink-42_case_v3.3mf" \
    references/original/ESPink-42_case_v3.3mf \
    fcf6b8880d5c1cb7de158f6aca03cd306cf230f806497f42505b360f9d9487ac
if [[ "${1:-}" == "--original-only" ]]; then exit 0; fi
if [[ $# -ne 0 ]]; then echo "Usage: $0 [--original-only]" >&2; exit 2; fi
url="https://raw.githubusercontent.com/LaskaKit/ESPink-42/$board"
fetch "$url/3D/old/ESPink42_v3_1.step" references/hardware/ESPink42_v3_1.step \
    ffedf87328ebb4b3caf0468570d895f8c4a923ead7cc641d2a823ed2626e0ea2
fetch "$url/HW/ESPink42_v3_1.pdf" references/hardware/ESPink42_v3_1.pdf \
    351d0c0c285d640a4fbb50e7ba385a47d6e443d80620747e5e774fefc87a865b
fetch "$url/Production/ESPink42_v3_1_JLCPCB_CPL.csv" references/hardware/ESPink42_v3_1_JLCPCB_CPL.csv \
    996b91d01df3b3aeefb9d221baf39cf18c466dcf966cf2b945a30b1f3935c3ba
fetch "$url/Production/ESPink42_v3_1_JLCPCB_BOM.csv" references/hardware/ESPink42_v3_1_JLCPCB_BOM.csv \
    421a12224b0419bb52731db083665c4826cae93bd5c18cdacf85d87a0b915954
fetch "$url/datasheet/GDEQ042T81.pdf" references/hardware/GDEQ042T81.pdf \
    a3ff9141c16c0bbb86021deffedcb742e3906a11e76970a7b3416842da2afdb8
fetch "$url/LICENSE.txt" references/hardware/LICENSE.txt \
    fb4f4bbe0c9027d8a04f889f1de9af79915d4ccb31423e2bf4414d97e03ce539
