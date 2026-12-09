"""Publish a local reproducible ZIP and verify both levels of SHA-256 checksums."""

import tempfile
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from cad.geometry import ROOT

TOP = (
    "AGENTS.md",
    "README.md",
    "MEMORY.md",
    "CHANGELOG.md",
    "VERSION",
    "LICENSE",
    ".gitignore",
    "pyproject.toml",
    "uv.lock",
    "references/sources.md",
    "references/hardware/measurements.md",
)
DIRECTORIES = ("cad", "scripts", "tests", "models", "profiles", "renders", "reports", ".github")
EXTENSIONS = {".3mf", ".stl", ".md", ".py", ".scad", ".json", ".sh", ".png", ".yml", ".log", ".txt"}


def digest(data):
    return sha256(data).hexdigest()


def sources():
    files = [ROOT / name for name in TOP]
    for folder in DIRECTORIES:
        files += [
            path
            for path in (ROOT / folder).rglob("*")
            if path.is_file()
            and not path.is_symlink()
            and path.suffix in EXTENSIONS
            and "__pycache__" not in path.parts
        ]
    return sorted(files)


def add(archive, name, data, mode=0o644):
    entry = ZipInfo(name)
    entry.create_system = 3
    entry.external_attr = (0o100000 | mode) << 16
    archive.writestr(entry, data, compress_type=ZIP_DEFLATED)


def main():
    version = (ROOT / "VERSION").read_text().strip()
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    name = f"ESPink_42_6000mAh_Enclosure_v{version}.zip"
    with tempfile.TemporaryDirectory(dir=out) as folder:
        pending = Path(folder) / name
        manifest = {}
        with ZipFile(pending, "w") as archive:
            for path in sources():
                member = str(path.relative_to(ROOT))
                data = path.read_bytes()
                add(archive, member, data, path.stat().st_mode & 0o777)
                manifest[member] = digest(data)
            add(archive, "SHA256SUMS", "".join(f"{h}  {p}\n" for p, h in manifest.items()).encode())
        with ZipFile(pending) as archive:
            if archive.testzip() is not None:
                raise ValueError("Corrupt release ZIP member")
            for member, checksum in manifest.items():
                if digest(archive.read(member)) != checksum:
                    raise ValueError(f"Bad checksum for {member}")
        checksum = digest(pending.read_bytes())
        pending.replace(out / name)
        (out / f"{name}.sha256").write_text(f"{checksum}  {name}\n")
    print(f"{name} · {len(manifest)} verified files · SHA-256 {checksum}")


if __name__ == "__main__":
    main()
