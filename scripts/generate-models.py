"""Regenerate all printable meshes and geometry-only 3MF files."""

import json
import os
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from cad.geometry import (
    COUPONS,
    NAME,
    PARTS,
    PRINT_PARTS,
    ROOT,
    envelopes,
    export_3mf,
    iso_parts,
    mesh_at,
    stl_path,
    values,
)


def run_job(part, temp):
    final = stl_path(part)
    final.parent.mkdir(parents=True, exist_ok=True)
    target = temp / final.name
    coupon = {"tongue_coupon": "tongue", "slot_coupon": "slot"}.get(part)
    model = "cover_coupon" if coupon else part
    args = ["-D", f'part="{model}"']
    if coupon:
        args += ["-D", f'coupon="{coupon}"']
    command = [
        os.environ.get("OPENSCAD", "openscad"),
        "--hardwarnings",
        "--export-format",
        "binstl",
        "-o",
        str(target),
        *args,
        str(ROOT / "cad/assembly/model.scad"),
    ]
    result = subprocess.run(
        command,
        check=False,
        env={**os.environ, "OPENSCADPATH": str(temp)},
        capture_output=True,
        text=True,
        timeout=100,
    )
    if result.returncode or not target.is_file():
        raise RuntimeError(f"{part}: {result.stderr}")
    target.replace(final)


def main():
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
        temp = Path(directory)
        (temp / "parameters.scad").write_text(
            "".join(f"{key} = {json.dumps(value)};\n" for key, value in values().items())
        )
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda part: run_job(part, temp), PARTS))
    directory = ROOT / "models/3mf"
    for part in PRINT_PARTS:
        export_3mf([(PARTS[part], mesh_at(part))], directory / f"{NAME}_{PARTS[part]}.3mf")
    export_3mf(iso_parts(), directory / f"{NAME}_Assembly.3mf")
    packed = []
    anchors = ((4, 5), (74, 7), (92, 7), (125, 7), (75, 26), (100, 26), (165, 5))
    for part, (x, y) in zip(COUPONS, anchors, strict=True):
        mesh = mesh_at(part)
        mesh.apply_translation(np.array([x, y, 0]) - mesh.bounds[0])
        packed.append((PARTS[part], mesh))
    export_3mf(packed, ROOT / "models/test-pieces" / f"{NAME}_Test_Pieces.3mf")
    export_3mf(envelopes().items(), ROOT / "models/reference" / f"{NAME}_Reference_Envelopes.3mf")
    print(f"Generated {len(PARTS)} printable STL files and eight geometry-only 3MF files")


if __name__ == "__main__":
    main()
