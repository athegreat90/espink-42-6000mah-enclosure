from zipfile import ZipFile

import pytest
import trimesh
from defusedxml.ElementTree import fromstring

from cad.geometry import COUPONS, NAME, PARTS, ROOT, mesh_at
from cad.reference import ORIGINAL, reference
from cad.validation import intersections, measures


@pytest.fixture(scope="session")
def report():
    return measures()


def test_printable_solids_and_bounds(report):
    assert set(report["meshes"]) == PARTS.keys()
    for part, proof in report["meshes"].items():
        assert proof["watertight"] and proof["manifold"] and proof["consistent_winding"], part
        assert proof["volume_mm3"] > 0 and proof["shells"] == 1, part
        assert proof["duplicate_faces"] == proof["degenerate_faces"] == 0, part
        assert proof["nonadjacent_intersections"] == 0, part
    assert report["assembled_extents_mm"] == pytest.approx([110, 108, 30.5])
    assert report["meshes"]["front"]["extents_mm"] == pytest.approx([110, 108, 28])
    # Rounded CAD polygons use the nominal spans at horizontal/vertical tangencies.
    assert report["meshes"]["dummy"]["extents_mm"] == pytest.approx([60, 90, 9], abs=0.005)


def test_nominal_fit_and_isolation(report):
    assert report["nominal_cell_xy_clearance_per_side_mm"] == [2.5, 2.5]
    assert report["nominal_cell_to_lid_mm"] == pytest.approx(4.2)
    assert report["tray_capture_free_play_mm"] == pytest.approx(0.4)
    assert report["cover_nominal_radial_gap_mm"] == pytest.approx(0.35)
    assert report["cover_tongue_depth_mm"] == pytest.approx(1.75)
    for name in ("occupied_envelope_interference_mm3", "fastener_keepout_interference_mm3"):
        assert report[name] == pytest.approx(dict.fromkeys(report[name], 0), abs=0.025)


def test_walls_seating_and_open_vents(report):
    assert report["wall_probe_mm"] == pytest.approx(
        {"side": 2.5, "front": 2.15, "rear": 2.5, "separator": 2}, abs=0.01
    )
    assert min(report["shelf_seating_contact_probe_mm3"]) > 1
    assert len(report["blocked_air_probe_mm3"]) == 7
    assert report["blocked_air_probe_mm3"] == pytest.approx(
        dict.fromkeys(report["blocked_air_probe_mm3"], 0), abs=0.025
    )


def test_triangle_checker_detects_overlapping_shells():
    a = trimesh.creation.box()
    b = a.copy().apply_translation([0.3, 0.25, 0.35])
    assert intersections(a) == 0
    assert intersections(trimesh.util.concatenate([a, b])) > 0


@pytest.mark.parametrize(
    ("path", "number"),
    [
        (f"models/3mf/{NAME}_Assembly.3mf", 7),
        (f"models/test-pieces/{NAME}_Test_Pieces.3mf", len(COUPONS)),
    ],
)
def test_geometry_3mf_members(path, number):
    with ZipFile(ROOT / path) as archive:
        assert set(archive.namelist()) == {"[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model"}
        xml = fromstring(archive.read("3D/3dmodel.model"), forbid_dtd=True)
    assert xml.get("unit") == "millimeter"
    assert len(xml.findall("{*}resources/{*}object")) == number
    assert len(xml.findall("{*}build/{*}item")) == number


def test_aperture_size_and_source_metrology():
    assert not mesh_at("front").is_empty
    if not ORIGINAL.is_file():
        pytest.skip("Optional pinned manufacturer 3MF is not cached")
    from importlib import import_module

    audit = import_module("scripts.inspect-reference").report()
    xmin, ymin, xmax, ymax = audit["aperture_beveled_face_bounds_mm"]
    assert [xmax - xmin, ymax - ymin] == pytest.approx([85.534, 65.582], abs=0.004)
    source, placements = reference()
    assert len(source) == len(placements) == 5
    assert source["5"].extents == pytest.approx([95.84, 87.191, 9.802], abs=0.001)


def test_packed_coupon_clearance():
    from itertools import combinations

    import numpy as np

    path = ROOT / "models/test-pieces" / f"{NAME}_Test_Pieces.3mf"
    with ZipFile(path) as archive:
        xml = fromstring(archive.read("3D/3dmodel.model"), forbid_dtd=True)
    boxes = []
    for obj in xml.findall("{*}resources/{*}object"):
        vertices = np.array(
            [
                [float(v.get(k)) for k in ("x", "y")]
                for v in obj.findall("{*}mesh/{*}vertices/{*}vertex")
            ]
        )
        lo, hi = vertices.min(axis=0), vertices.max(axis=0)
        assert np.all(lo >= 0) and np.all(hi < 256)
        boxes.append((lo, hi))
    for (a0, a1), (b0, b1) in combinations(boxes, 2):
        assert np.any(a1 + 3 <= b0) or np.any(b1 + 3 <= a0)


def test_printable_bezel_matches_aperture():
    from importlib import import_module

    audit = import_module("scripts.inspect-reference")
    mesh = mesh_at("front")
    for height, width, depth in [(0.0007, 85.534, 65.582), (0.62, 84.534, 64.582)]:
        section = next(p for p in audit.sections(mesh, 2, height) if 5300 < p.area < 5800)
        xmin, ymin, xmax, ymax = section.bounds
        assert [xmax - xmin, ymax - ymin, (ymin + ymax) / 2] == pytest.approx(
            [width, depth, 5.5045], abs=0.005
        )
