#!/usr/bin/env python3
"""Create a deterministic, ready-to-use ShadowPets asset archive."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_animations import ANIMATIONS, PETS


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_NAME = "ShadowPets.zip"
ARCHIVE_ROOT = Path("ShadowPets")
FIXED_TIMESTAMP = (2026, 1, 1, 0, 0, 0)

PACK_README = """ShadowPets — ready-to-use pixel-art companions

Contents
--------
- PetName.png: ten static 128x128 transparent sprites
- Animations/PetName/{idle,bounce,greet}/01.png...03.png: 90 frames
- Animations/PetName/{idle,bounce,greet}.gif: 30 looping previews
- Animations/PetName/sheet.png: ten 384x384 packed 3x3 sprite sheets
- MANIFEST.sha256: SHA-256 for every visual asset in this archive
- ATTRIBUTION.txt and LICENSE.txt: reuse terms and copy-ready credit

Import tip: use nearest-neighbour / point filtering and scale by whole numbers.
Live preview: https://throwingogo-hub.github.io/DigitalPets/
Source: https://github.com/throwingogo-hub/DigitalPets
"""

PACK_ATTRIBUTION = """ShadowPets attribution

Copy this line into your game's credits, README, or asset-credits file:

ShadowPets by throwingogo-hub — https://github.com/throwingogo-hub/DigitalPets — licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).

If you changed the artwork, say so. Example:

Based on ShadowPets by throwingogo-hub — https://github.com/throwingogo-hub/DigitalPets — modified by Example Studio, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
"""

PACK_LICENSE = """ShadowPets visual asset license

Copyright (c) 2026 throwingogo-hub

Every PNG and GIF in this archive is licensed under the Creative Commons
Attribution 4.0 International license (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/

You may use, copy, share, remix, adapt, and build upon these visual assets in
commercial or non-commercial games and projects. You must give appropriate
credit, link to the license, and indicate if you changed the assets. You may
not add legal or technical restrictions that prevent others from exercising
the rights the license grants them.

Legal code: https://creativecommons.org/licenses/by/4.0/legalcode
"""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def asset_paths(root: Path) -> list[Path]:
    """Return the exact public asset payload; preserved generation inputs stay out."""
    paths = [root / "ShadowPets" / f"{pet}.png" for pet in PETS]
    for pet in PETS:
        pet_dir = root / "ShadowPets" / "Animations" / pet
        paths.append(pet_dir / "sheet.png")
        for animation in ANIMATIONS:
            paths.append(pet_dir / f"{animation}.gif")
            paths.extend(pet_dir / animation / f"{index:02d}.png" for index in range(1, 4))
    return paths


def archive_entries(root: Path) -> dict[str, bytes]:
    entries: dict[str, bytes] = {}
    for path in asset_paths(root):
        if not path.is_file():
            raise FileNotFoundError(f"Missing release asset: {path.relative_to(root)}")
        relative = path.relative_to(root / "ShadowPets")
        entries[(ARCHIVE_ROOT / relative).as_posix()] = path.read_bytes()

    manifest = "".join(
        f"{sha256(data)}  {name}\n"
        for name, data in sorted(entries.items())
    ).encode()
    entries[(ARCHIVE_ROOT / "MANIFEST.sha256").as_posix()] = manifest
    entries[(ARCHIVE_ROOT / "README.txt").as_posix()] = PACK_README.encode()
    entries[(ARCHIVE_ROOT / "ATTRIBUTION.txt").as_posix()] = PACK_ATTRIBUTION.encode()
    entries[(ARCHIVE_ROOT / "LICENSE.txt").as_posix()] = PACK_LICENSE.encode()
    return entries


def write_entry(archive: ZipFile, name: str, data: bytes) -> None:
    info = ZipInfo(name, date_time=FIXED_TIMESTAMP)
    info.compress_type = ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def create_archive(root: Path, output: Path) -> tuple[Path, Path]:
    """Write the archive atomically and return it with its checksum path."""
    output.mkdir(parents=True, exist_ok=True)
    archive_path = output / ARCHIVE_NAME
    checksum_path = output / f"{ARCHIVE_NAME}.sha256"
    entries = archive_entries(root)

    with tempfile.NamedTemporaryFile(dir=output, suffix=".zip", delete=False) as handle:
        temporary = Path(handle.name)
    try:
        with ZipFile(temporary, "w") as archive:
            for name, data in sorted(entries.items()):
                write_entry(archive, name, data)
        os.replace(temporary, archive_path)
    finally:
        temporary.unlink(missing_ok=True)

    checksum_path.write_text(f"{sha256(archive_path.read_bytes())}  {ARCHIVE_NAME}\n")
    return archive_path, checksum_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "dist",
        help="directory for ShadowPets.zip and its checksum",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    archive, checksum = create_archive(args.root.resolve(), args.output.resolve())
    print(f"Created {archive} ({archive.stat().st_size:,} bytes)")
    print(f"Checksum: {checksum}")
