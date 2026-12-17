"""Build the mechanical validation evidence and exit nonzero on violations."""

import json

from cad.geometry import ROOT
from cad.validation import measures


def failures(value):
    errors = []
    for part, proof in value["meshes"].items():
        expected = (
            proof["watertight"]
            and proof["manifold"]
            and proof["consistent_winding"]
            and proof["shells"] == 1
            and proof["volume_mm3"] > 0
            and not proof["duplicate_faces"]
            and not proof["degenerate_faces"]
            and not proof["nonadjacent_intersections"]
        )
        if not expected:
            errors.append(f"{part} mesh validity")
    for group in (
        "occupied_envelope_interference_mm3",
        "fastener_keepout_interference_mm3",
        "blocked_air_probe_mm3",
    ):
        for probe, volume in value[group].items():
            if abs(volume) > 0.025:
                errors.append(f"{probe} overlaps by {volume} mm³")
    for name, expected in (("side", 2.5), ("front", 2.15), ("rear", 2.5), ("separator", 2)):
        if abs(value["wall_probe_mm"].get(name, 0) - expected) > 0.01:
            errors.append(f"{name} wall probe")
    if min(value["shelf_seating_contact_probe_mm3"]) < 1:
        errors.append("Separator seating booleans")
    if value["nominal_cell_to_lid_mm"] < 3 or value["tray_capture_free_play_mm"] <= 0.2:
        errors.append("Cell free space or tray capture")
    return errors


def main():
    report = measures()
    report["failures"] = failures(report)
    (ROOT / "reports/mechanical-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    for error in report["failures"]:
        print(error)
    if report["failures"]:
        raise SystemExit(1)
    print(f"Passed mesh and mechanical checks for {len(report['meshes'])} parts and coupons")


if __name__ == "__main__":
    main()
