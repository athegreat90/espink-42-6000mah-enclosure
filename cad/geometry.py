"""Model paths, dimensional parameters and geometry-only 3MF writing."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import manifold3d
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
NAME = "ESPink_42_6000"
PARTS = {
    "front": "Main_Enclosure",
    "cover": "Rear_Cover",
    "tray": "Battery_Separator",
    "stand": "Desktop_Stand",
    "retainer": "PCB_Retainer",
    "dummy": "Battery_Dummy",
    "screen_coupon": "Screen_Coupon",
    "usb_coupon": "USB_C_Coupon",
    "fastener_coupon": "Fastener_Coupon",
    "tongue_coupon": "Cover_Tongue_Coupon",
    "slot_coupon": "Cover_Slot_Coupon",
    "battery_coupon": "Battery_Clearance_Coupon",
}
PRINT_PARTS = ("front", "cover", "tray", "stand", "retainer")
COUPONS = tuple(name for name in PARTS if name not in PRINT_PARTS)
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", CORE)


def values():
    files = ("hardware.json", "design.json")
    return {
        key: value
        for file in files
        for key, value in json.loads((ROOT / "cad/parameters" / file).read_text()).items()
    }


def stl_path(part):
    group = "stl" if part in PRINT_PARTS else "test-pieces"
    return ROOT / "models" / group / f"{NAME}_{PARTS[part]}.stl"


def mesh_at(part):
    with stl_path(part).open("rb") as stream:
        mesh = trimesh.load(stream, file_type="stl", force="mesh", process=False)
    mesh.merge_vertices(digits_vertex=6)
    return mesh


def box(low, high):
    lo, hi = np.array(low), np.array(high)
    return trimesh.creation.box(extents=hi - lo).apply_translation((lo + hi) / 2)


def iso_parts(explode=0, contents=False):
    p = values()
    front = mesh_at("front")
    tray = mesh_at("tray").apply_translation([0, 0, p["tray_seat_z"] + explode])
    cover = mesh_at("cover")
    cover.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    cover.apply_translation([0, 0, p["depth_front"] + p["cover_thickness"] + 2 * explode])
    items = [("front", front), ("tray", tray), ("cover", cover)]
    for i, xs in enumerate(p["original_detent_x"]):
        for x in xs:
            clip = mesh_at("retainer")
            if i:
                clip.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [0, 0, 1]))
            clip.apply_translation(
                [x, (-1 if i == 0 else 1) * p["retainer_y"], p["retainer_seat_z"]]
            )
            items.append(("retainer", clip))
    if contents:
        for name, reference in envelopes().items():
            if name in {
                "glass",
                "pcb",
                "battery",
                "usb_metal",
                "jst",
                "ribbon",
                "antenna",
                "sensor",
            }:
                mesh = reference.copy()
                if name == "battery":
                    mesh.apply_translation([0, 0, explode])
                items.append((name, mesh))
    return items


def envelopes():
    p = values()
    glass_w, glass_h, glass_z = p["glass_size"]
    gx, gy = p["glass_center_xy"]
    face = p["face_thickness"]
    z = p["tray_seat_z"] + p["tray_floor"]
    length, width, cell_z = p["cell_size"]
    x = p["tray_center_x"]
    sensor_x, sensor_y = p["sensor_xy"]
    connector_x, connector_y = p["jst_xy"]
    result = {
        "glass": box(
            [gx - glass_w / 2, gy - glass_h / 2, face],
            [gx + glass_w / 2, gy + glass_h / 2, face + glass_z],
        ),
        "pcb": box(p["pcb_min"], p["pcb_max"]),
        "battery": box([x - width / 2, -length / 2, z], [x + width / 2, length / 2, z + cell_z]),
        "battery_insertion": box([x - width / 2, -length / 2, z], [x + width / 2, length / 2, 35]),
        "usb_metal": box(p["usb_metal_min"], p["usb_metal_max"]),
        "usb_plug": box(
            [p["usb_x"] - p["usb_housing_xy"][0] / 2, -57, 2.6],
            [
                p["usb_x"] + p["usb_housing_xy"][0] / 2,
                -57 + p["usb_housing_xy"][1],
                2.6 + p["usb_housing_z"],
            ],
        ),
        "sensor": box([sensor_x - 0.8, sensor_y - 0.8, 5.0], [sensor_x + 0.8, sensor_y + 0.8, 7.1]),
        "jst": box(
            [connector_x - 4, connector_y - 9, 4.9],
            [connector_x + 4, connector_y + 1, p["board_component_z_max"]],
        ),
        "ribbon": box(p["ribbon_clearance_min"], p["ribbon_clearance_max"]),
        "battery_leads": box([-23, -15.5, 10.7], [3, -10.5, 12.65]),
        "antenna": box(p["antenna_est_min"], p["antenna_est_max"]),
    }

    number = 0
    for side in (-1, 1):
        for direction in (-1, 1):
            number += 1
            x, y = p["fastener_xy"]
            height = p["cover_screw_length"]
            top = p["depth_front"] + p["cover_thickness"]
            screw = trimesh.creation.cylinder(
                radius=p["screw_diameter"] / 2, height=height, sections=24
            )
            result[f"cover_fastener_{number}"] = screw.apply_translation(
                [side * x, direction * y, top - height / 2]
            )
    for i, xs in enumerate(p["original_detent_x"]):
        for j, x in enumerate(xs):
            height = p["retainer_screw_length"]
            top = p["retainer_seat_z"] + 2.4
            screw = trimesh.creation.cylinder(
                radius=p["screw_diameter"] / 2, height=height, sections=24
            )
            result[f"retainer_fastener_{i}{j}"] = screw.apply_translation(
                [x, (-1 if i == 0 else 1) * p["retainer_y"], top - height / 2]
            )
    return result


def key(local):
    return f"{{{CORE}}}{local}"


def export_3mf(parts, destination):
    """Write connected meshes as separate objects. Geometry and units only."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    root = ET.Element(key("model"), unit="millimeter")
    resources = ET.SubElement(root, key("resources"))
    build = ET.SubElement(root, key("build"))
    for number, (name, mesh) in enumerate(parts, 1):
        obj = ET.SubElement(resources, key("object"), id=str(number), name=name, type="model")
        target = ET.SubElement(obj, key("mesh"))
        vertices = ET.SubElement(target, key("vertices"))
        for xyz in mesh.vertices:
            ET.SubElement(
                vertices,
                key("vertex"),
                dict(zip(("x", "y", "z"), (f"{v:.7f}" for v in xyz), strict=True)),
            )
        faces = ET.SubElement(target, key("triangles"))
        for face in mesh.faces:
            ET.SubElement(
                faces, key("triangle"), dict(zip(("v1", "v2", "v3"), map(str, face), strict=True))
            )
        ET.SubElement(build, key("item"), objectid=str(number))
    content = (
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        "</Types>"
    )
    rels = (
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
    )
    with ZipFile(destination, "w") as archive:
        for name, payload in (
            ("[Content_Types].xml", content),
            ("_rels/.rels", rels),
            ("3D/3dmodel.model", ET.tostring(root, encoding="utf-8", xml_declaration=True)),
        ):
            archive.writestr(ZipInfo(name), payload, compress_type=ZIP_DEFLATED)


def manifold(mesh):
    solid = manifold3d.Manifold(
        manifold3d.Mesh(
            np.asarray(mesh.vertices, dtype=np.float32), np.asarray(mesh.faces, dtype=np.uint32)
        )
    )
    if solid.status() != manifold3d.Error.NoError:
        raise ValueError(f"Manifold conversion failed with {solid.status()}")
    return solid
