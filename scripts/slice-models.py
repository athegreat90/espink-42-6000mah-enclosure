"""Slice the production housing on a real P2S preset and verify resulting projects."""

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile

from cad.geometry import COUPONS, NAME, ROOT, stl_path

VERSION = "2.5.3"
MACHINE = "Bambu Lab P2S 0.4 nozzle"
STANDARD = "0.20mm Standard @BBL P2S"
PLATE = "Textured PEI Plate"


def verify(output, project, options, filament):
    result = json.loads((output / "result.json").read_text())
    if not result["strict_mode"] or result["return_code"] or result["warnings"]:
        raise ValueError(f"Slicer did not return strict success: {result}")
    with ZipFile(project) as archive:
        profile = json.loads(archive.read("Metadata/project_settings.config"))
        expected = {
            "printer_model": "Bambu Lab P2S",
            "printer_settings_id": MACHINE,
            "nozzle_diameter": ["0.4"],
            "curr_bed_type": PLATE,
            "filament_settings_id": [filament],
            "filament_type": ["PETG"],
            "print_settings_id": STANDARD,
            "post_process": [],
            "enable_support": "0",
            "filament_colour": ["#1C1C1C"],
        }
        expected.update({key.replace("-", "_"): str(value) for key, value in options.items()})
        bad = {k: (v, profile.get(k)) for k, v in expected.items() if profile.get(k) != v}
        if bad:
            raise ValueError(f"Unexpected effective settings: {bad}")
        plates = []
        for plate in result["sliced_plates"]:
            number = plate["id"]
            stats = f"plate_{number}.statistics.json"
            data = json.loads((output / stats).read_text())
            if data != json.loads(archive.read(f"Metadata/{stats}")):
                raise ValueError("Embedded stats differ from sidecar")
            if data["generator"] != f"OrcaSlicer {VERSION}":
                raise ValueError("Unexpected slicer version")
            s = data["summary"]
            features = s["features"]
            if not s["weight"] > 0 or not s["time"] > 0 or not s["layer_count"]:
                raise ValueError("Invalid slicing estimates")
            if any(info["support_volume"] for info in data["objects"]):
                raise ValueError("Unexpected generated support")
            plates.append(
                {
                    "plate": number,
                    "time_s": s["time"],
                    "filament_g": s["weight"],
                    "filament_m": round(sum(f["length"] for f in s["filaments"]) / 1000, 3),
                    "layers": s["layer_count"],
                    "support_g": 0,
                    "bridge_g": sum(
                        info["weight"]
                        for name, info in features.items()
                        if "bridge" in name.lower()
                    ),
                    "overhang_wall_g": features.get("Overhang wall", {}).get("weight", 0),
                    "preset_cost_per_kg": float(profile["filament_cost"][0]),
                    "estimated_cost_preset_currency": s["filament_cost"],
                    "objects": data["objects"],
                }
            )
    if not plates:
        raise ValueError("OrcaSlicer generated no plates")
    return {"settings": expected, "warnings": result["warnings"], "plates": plates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--balanced-only", action="store_true")
    parser.add_argument(
        "--require", action="store_true", help="Fail if authentic Orca is unavailable"
    )
    parser.add_argument("--material", choices=("matte", "basic"), default="matte")
    parser.add_argument("--fit-pieces", action="store_true", help="Also slice the test pieces")
    args = parser.parse_args()
    base = Path(os.environ.get("CAD_ENVIRONMENT") or ROOT.parent / "ai-cad-environment").resolve()
    exe = base / "scripts/orca-cli.sh"
    profiles = base / f".runtime/orca/{VERSION}/profiles/BBL"
    machine = profiles / f"machine/{MACHINE}.json"
    process = profiles / f"process/{STANDARD}.json"
    filament = f"Bambu PETG {args.material.title()} @BBL P2S 0.4 nozzle"
    filament_file = profiles / f"filament/{filament}.json"
    if not all(path.is_file() for path in (exe, machine, process, filament_file)):
        print("SKIP: verified OrcaSlicer CLI or authentic P2S preset tree unavailable")
        raise SystemExit(1 if args.require else 0)
    build = ROOT / "build/orca"
    build.mkdir(parents=True, exist_ok=True)
    quality = json.loads((ROOT / "profiles/orcaslicer/quality.json").read_text())
    names = ["balanced"] if args.balanced_only else list(quality)
    if args.fit_pieces:
        names += ["coupons", "stand"]
    proof = {}
    variants = args.material
    for name in names:
        output = build / f"{variants}-{name}"
        output.mkdir(exist_ok=True)
        preset = quality["balanced" if name in {"coupons", "stand"} else name]
        target = f"{NAME}_{name.title()}.orca.3mf"
        overrides = [entry for key, val in preset.items() for entry in ("--" + key, str(val))]
        inputs = [stl_path(k) for k in ("front", "cover", "tray")]
        if name == "coupons":
            inputs = [stl_path(k) for k in COUPONS]
        elif name == "stand":
            inputs = [stl_path("stand")]
        else:
            for i in range(1, 5):
                copy = output / f"PCB_Retainer_{i}.stl"
                shutil.copyfile(stl_path("retainer"), copy)
                inputs.append(copy)
        command = [
            str(exe),
            "--curr-bed-type",
            PLATE,
            "--filament-colour",
            "#1C1C1C",
            "--load-settings",
            f"{machine};{process}",
            "--load-filaments",
            str(filament_file),
            *overrides,
            "--arrange",
            "1",
            "--slice",
            "0",
            "--strict",
            "--export-statistics",
            "--export-3mf",
            target,
            "--outputdir",
            str(output),
            *map(str, inputs),
        ]
        run = subprocess.run(command, check=False, capture_output=True, text=True, timeout=130)
        (output / "slicer.log").write_text(run.stdout + run.stderr)
        if run.returncode:
            raise RuntimeError(f"{name} slicing failed: {run.stderr[-3000:]}")
        project = output / target
        proof[name] = verify(output, project, preset, filament)
        if name in quality and args.material == "matte":
            target_dir = ROOT / "models/3mf/orcaslicer"
            target_dir.mkdir(exist_ok=True)
            shutil.copyfile(project, target_dir / target)
        print(name, [(p["time_s"], p["filament_g"], p["layers"]) for p in proof[name]["plates"]])
    (ROOT / f"reports/slicing-{variants}.json").write_text(json.dumps(proof, indent=2) + "\n")


if __name__ == "__main__":
    main()
