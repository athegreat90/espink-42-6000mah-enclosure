"""Measure build geometry and test CAD interference against explicit envelopes."""

from itertools import combinations

import numpy as np

from cad.geometry import PARTS, box, envelopes, iso_parts, manifold, mesh_at, values


def intersections(mesh):
    """Count intersecting non-adjacent triangle pairs using AABBs and separating axes."""
    triangles = mesh.triangles
    low, high = triangles.min(axis=1), triangles.max(axis=1)
    edges = np.roll(triangles, -1, axis=1) - triangles
    normals = np.cross(edges[:, 0], edges[:, 1])
    epsilon = 1e-6
    count = 0
    for i, t in enumerate(triangles[:-1]):
        candidates = (
            np.flatnonzero(
                np.all(low[i + 1 :] <= high[i] + epsilon, axis=1)
                & np.all(high[i + 1 :] >= low[i] - epsilon, axis=1)
            )
            + i
            + 1
        )
        if not len(candidates):
            continue
        indices = mesh.faces[candidates]
        candidates = candidates[
            ~np.any(indices[:, :, None] == mesh.faces[i][None, None, :], axis=(1, 2))
        ]
        for j in candidates:
            axes = np.vstack(
                (
                    normals[[i, j]],
                    np.cross(edges[i, :, None], edges[j, None, :]).reshape(-1, 3),
                    np.cross(normals[i], edges[i]),
                    np.cross(normals[j], edges[j]),
                )
            )
            norm = np.linalg.norm(axes, axis=1)
            axes = axes[norm > 1e-9] / norm[norm > 1e-9, None]
            a, b = t @ axes.T, triangles[j] @ axes.T
            if np.all(a.max(axis=0) >= b.min(axis=0) - epsilon) and np.all(
                b.max(axis=0) >= a.min(axis=0) - epsilon
            ):
                count += 1
    return count


def inspect_mesh(mesh):
    duplicate = len(mesh.faces) - len(np.unique(np.sort(mesh.faces, axis=1), axis=0))
    solid = manifold(mesh)
    return {
        "extents_mm": mesh.extents.round(5).tolist(),
        "bounds_mm": mesh.bounds.round(5).tolist(),
        "volume_mm3": round(float(mesh.volume), 5),
        "faces": len(mesh.faces),
        "duplicate_faces": duplicate,
        "degenerate_faces": int((~mesh.nondegenerate_faces()).sum()),
        "watertight": bool(mesh.is_watertight),
        "consistent_winding": bool(mesh.is_winding_consistent),
        "shells": len(mesh.split(only_watertight=False)),
        "manifold": bool(not solid.is_empty()),
        "nonadjacent_intersections": intersections(mesh),
    }


def collision(left, right):
    return round(float((left ^ right).volume()), 5)


def measures():
    p = values()
    assembly = iso_parts()
    refs = {name: manifold(mesh) for name, mesh in envelopes().items()}
    front, tray, cover = [manifold(mesh) for _, mesh in assembly[:3]]
    bodies = {"front": front, "tray": tray, "cover": cover}
    interference = {f"{a}/{b}": collision(bodies[a], bodies[b]) for a, b in combinations(bodies, 2)}
    for body, names in {
        "front": (
            "glass",
            "pcb",
            "usb_metal",
            "usb_plug",
            "sensor",
            "ribbon",
            "battery_leads",
            "battery_insertion",
        ),
        "tray": ("battery", "battery_insertion", "jst", "battery_leads", "ribbon"),
        "cover": ("battery",),
    }.items():
        for name in names:
            interference[f"{body}/{name}"] = collision(bodies[body], refs[name])
    for name in ("battery", "tray"):
        left = refs["battery"] if name == "battery" else tray
        interference[f"{name}/estimated_antenna"] = collision(left, refs["antenna"])
    for i, (_, mesh) in enumerate(assembly[3:], 1):
        clip = manifold(mesh)
        for name in ("glass", "pcb", "battery"):
            interference[f"clip{i}/{name}"] = collision(clip, refs[name])
        for name in ("front", "tray"):
            interference[f"clip{i}/{name}"] = collision(clip, bodies[name])

    walls = {
        "side": collision(front, manifold(box([50, -0.5, 15], [55.5, 0.5, 16]))),
        "front": collision(front, manifold(box([-1, -48, 0], [0, -47, 3]))),
        "rear": collision(cover, manifold(box([-1, -1, 27], [0, 0, 31]))),
        "separator": collision(tray, manifold(box([16, -0.5, 12], [17, 0.5, 16]))),
    }
    engagements = [
        collision(
            tray, manifold(box([x - 3, side * 48.2 - 0.45, 12.8], [x + 3, side * 48.2 + 0.45, 14]))
        )
        for x in (-7, 21, 45.7)
        for side in (-1, 1)
    ]
    open_vents = {}
    for i in (-1.5, -0.5, 0.5, 1.5):
        x = p["sensor_xy"][0] + i * p["vent_pitch"]
        open_vents[f"bottom_{i}"] = collision(
            front, manifold(box([x - 0.35, -54.4, 6.7], [x + 0.35, -40.0, 7.4]))
        )
    for i in (-1, 0, 1):
        y = p["sensor_xy"][1] + i * p["vent_pitch"]
        open_vents[f"right_{i}"] = collision(
            front, manifold(box([42.5, y - 0.35, 6.7], [55.4, y + 0.35, 7.4]))
        )
    fastening_overlap = {}
    for x in (-p["fastener_xy"][0], p["fastener_xy"][0]):
        for y in (-p["fastener_xy"][1], p["fastener_xy"][1]):
            screw = manifold(box([x - 1.6, y - 1.6, 22.5], [x + 1.6, y + 1.6, 31]))
            for name in ("battery", "antenna"):
                fastening_overlap[f"{x}/{y}/{name}"] = collision(screw, refs[name])
    return {
        "assembled_extents_mm": [*p["outside"], p["depth_front"] + p["cover_thickness"]],
        "battery_envelope_mm": p["cell_size"],
        "nominal_cell_pocket_mm": p["cell_pocket"],
        "nominal_cell_xy_clearance_per_side_mm": [
            (p["cell_pocket"][0] - p["cell_size"][1]) / 2,
            (p["cell_pocket"][1] - p["cell_size"][0]) / 2,
        ],
        "nominal_cell_to_lid_mm": round(
            p["depth_front"] - p["tray_seat_z"] - p["tray_floor"] - p["cell_size"][2], 3
        ),
        "tray_capture_free_play_mm": round(
            p["depth_front"] - p["tray_seat_z"] - p["tray_floor"] - p["tray_lip_height"], 3
        ),
        "cover_nominal_radial_gap_mm": p["cover_gap"],
        "cover_tongue_depth_mm": p["cover_tongue_z"],
        "board_top_to_separator_underside_mm": (p["tray_seat_z"] - p["board_component_z_max"]),
        "wall_probe_mm": walls,
        "shelf_seating_contact_probe_mm3": engagements,
        "blocked_air_probe_mm3": open_vents,
        "occupied_envelope_interference_mm3": interference,
        "fastener_keepout_interference_mm3": fastening_overlap,
        "meshes": {part: inspect_mesh(mesh_at(part)) for part in PARTS},
    }
