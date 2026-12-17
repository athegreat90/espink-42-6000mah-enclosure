"""Record original printer placements and measured 3MF cross sections."""

import json

import numpy as np
from shapely import get_parts, polygonize
from shapely.geometry import LineString
from trimesh.intersections import mesh_plane

from cad.reference import DIGEST, ROOT, reference

NAMES = {
    "1": "Control extension, long",
    "2": "Control extension, short",
    "3": "Rear cover",
    "4": "Desktop stand",
    "5": "Front bezel",
}


def sections(mesh, axis, distance):
    normal = np.eye(3)[axis]
    lines = np.delete(mesh_plane(mesh, normal, normal * distance), axis, axis=2)
    polygons = get_parts(polygonize([LineString(v) for v in lines.round(4)]))
    return sorted(polygons, key=lambda p: p.area, reverse=True)


def report():
    objects, build = reference()
    data = {
        "units": "millimeter",
        "sha256": DIGEST,
        "meshes": {
            name: {
                "role": NAMES[name],
                "bounds_mm": mesh.bounds.round(6).tolist(),
                "extents_mm": mesh.extents.round(6).tolist(),
                "faces": len(mesh.faces),
                "positive_watertight_solid": bool(mesh.is_volume),
            }
            for name, mesh in objects.items()
        },
        "print_bed_transforms": {key: matrix.round(9).tolist() for key, matrix in build},
    }
    bezel = objects["5"]
    data["aperture_beveled_face_bounds_mm"] = next(
        p.bounds for p in sections(bezel, 2, -4.9008) if 5500 < p.area < 5800
    )
    data["aperture_throat_bounds_mm"] = next(
        p.bounds for p in sections(bezel, 2, -4.4) if 5300 < p.area < 5500
    )
    bottom = sections(bezel, 1, -43)
    data["usb_cut_xz_bounds_mm"] = next(p.bounds for p in bottom if 28 < p.area < 33)
    data["lower_face_opening_xz_bounds_mm"] = [p.bounds for p in bottom if p.area < 35]
    data["left_face_opening_yz_bounds_mm"] = [
        p.bounds for p in sections(bezel, 0, -47) if 12 < p.area < 32
    ]
    data["right_face_opening_yz_bounds_mm"] = [
        p.bounds for p in sections(bezel, 0, 47) if 20 < p.area < 70
    ]
    return data


if __name__ == "__main__":
    (ROOT / "reports/original-measurements.json").write_text(json.dumps(report(), indent=2) + "\n")
    print("Original enclosure fingerprint, transforms and aperture sections verified")
