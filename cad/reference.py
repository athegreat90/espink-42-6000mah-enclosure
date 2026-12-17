"""Read only pinned, bounded XML geometry from the manufacturer 3MF."""

from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import trimesh
from defusedxml.ElementTree import fromstring

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "references/original/ESPink-42_case_v3.3mf"
DIGEST = "fcf6b8880d5c1cb7de158f6aca03cd306cf230f806497f42505b360f9d9487ac"
NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


def reference(path=ORIGINAL):
    if path.stat().st_size > 512_000 or sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected original enclosure fingerprint")
    with ZipFile(path) as archive:
        name = "3D/3dmodel.model"
        entries = [item for item in archive.infolist() if item.filename == name]
        if len(entries) != 1 or entries[0].file_size > 10_000_000:
            raise ValueError("Invalid source geometry member")
        model = fromstring(archive.read(name), forbid_dtd=True, forbid_entities=True)
    if model.get("unit") != "millimeter":
        raise ValueError("Expected millimeter source")
    objects = {}
    for item in model.findall("m:resources/m:object", NS):
        xyz = [
            [float(v.get(k)) for k in ("x", "y", "z")]
            for v in item.findall("m:mesh/m:vertices/m:vertex", NS)
        ]
        faces = [
            [int(v.get(k)) for k in ("v1", "v2", "v3")]
            for v in item.findall("m:mesh/m:triangles/m:triangle", NS)
        ]
        if not xyz or not faces or not np.isfinite(xyz).all():
            raise ValueError("Invalid source geometry")
        objects[item.get("id")] = trimesh.Trimesh(xyz, faces, process=False)
    build = []
    for item in model.findall("m:build/m:item", NS):
        values = item.get("transform")
        matrix = np.eye(4)
        if values:
            matrix[:3, :] = np.array(values.split(), dtype=float).reshape((4, 3)).T
        build.append((item.get("objectid"), matrix))
    return objects, build
