#!/usr/bin/env python3
"""Validate the public ShadowPets pack, gallery, links, and reproducibility."""

from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageSequence

from build_animations import ANIMATIONS, GIF_DURATIONS_MS, PETS
from package_release import ARCHIVE_NAME, archive_entries, create_archive


ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = ROOT / "ShadowPets"
ANIMATION_DIR = STATIC_DIR / "Animations"
LIVE_URL = "https://throwingogo-hub.github.io/DigitalPets/"
REPOSITORY_URL = "https://github.com/throwingogo-hub/DigitalPets"
SOCIAL_IMAGE_URL = f"{LIVE_URL}social-preview.png"
RELEASE_URL = f"{REPOSITORY_URL}/releases/latest/download/{ARCHIVE_NAME}"
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)")


class PageAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.ids: list[str] = []
        self.metas: dict[str, str] = {}
        self.canonical: str | None = None
        self.images_without_alt: list[str] = []
        self.html_lang: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "html":
            self.html_lang = values.get("lang")
        if identifier := values.get("id"):
            self.ids.append(identifier)
        if tag in {"a", "link"} and values.get("href"):
            self.links.append(values["href"] or "")
        if tag in {"img", "script"} and values.get("src"):
            self.links.append(values["src"] or "")
        if tag == "img" and "alt" not in values:
            self.images_without_alt.append(values.get("src") or "<inline>")
        if tag == "link" and "canonical" in (values.get("rel") or "").split():
            self.canonical = values.get("href")
        if tag == "meta":
            key = values.get("property") or values.get("name")
            if key and values.get("content") is not None:
                self.metas[key] = values["content"] or ""


def fail(message: str) -> None:
    raise ValueError(message)


def exact_files(directory: Path, expected: set[Path], label: str) -> None:
    actual = {path.relative_to(ROOT) for path in directory.rglob("*") if path.is_file()}
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        fail(f"{label} file set mismatch; missing={missing}, extra={extra}")


def rgba(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGBA")


def validate_hard_alpha(path: Path, expected_size: tuple[int, int]) -> set[tuple[int, int, int]]:
    image = rgba(path)
    if image.size != expected_size:
        fail(f"{path.relative_to(ROOT)}: expected {expected_size}, got {image.size}")
    pixels = list(image.get_flattened_data())
    alphas = {alpha for *_, alpha in pixels}
    if not alphas <= {0, 255}:
        fail(f"{path.relative_to(ROOT)}: contains partial alpha values {sorted(alphas - {0, 255})}")
    if image.getchannel("A").getbbox() is None:
        fail(f"{path.relative_to(ROOT)}: image is empty")
    return {(red, green, blue) for red, green, blue, alpha in pixels if alpha}


def expected_public_assets() -> set[Path]:
    paths = {Path("ShadowPets") / f"{pet}.png" for pet in PETS}
    for pet in PETS:
        base = Path("ShadowPets/Animations") / pet
        paths.add(base / "sheet.png")
        for animation in ANIMATIONS:
            paths.add(base / f"{animation}.gif")
            paths.update(base / animation / f"{index:02d}.png" for index in range(1, 4))
    return paths


def validate_assets() -> None:
    static_paths = sorted(STATIC_DIR.glob("*.png"))
    if [path.stem for path in static_paths] != sorted(PETS):
        fail(f"Expected exactly the ten named static pets; got {[path.stem for path in static_paths]}")

    palette: set[tuple[int, int, int]] = set()
    for path in static_paths:
        palette.update(validate_hard_alpha(path, (128, 128)))
    if len(palette) != 17:
        fail(f"Expected one shared 17-colour palette, found {len(palette)} colours")

    source_files = sorted((ANIMATION_DIR / "source").glob("*.png"))
    if [path.name for path in source_files] != sorted(f"{pet}-sheet.png" for pet in PETS):
        fail("Expected exactly one preserved source sheet for each of the ten pets")
    for path in source_files:
        with Image.open(path) as image:
            if image.width != image.height or image.width % 3:
                fail(f"{path.relative_to(ROOT)}: source must be a square 3×3 grid, got {image.size}")

    expected = expected_public_assets()
    actual_public = {
        path.relative_to(ROOT)
        for path in STATIC_DIR.rglob("*")
        if path.is_file()
        and path.suffix.lower() in {".png", ".gif"}
        and "source" not in path.parts
    }
    if actual_public != expected:
        fail(
            "Public asset inventory mismatch; "
            f"missing={sorted(expected - actual_public)}, extra={sorted(actual_public - expected)}"
        )

    frame_count = gif_count = sheet_count = 0
    for pet in PETS:
        pet_dir = ANIMATION_DIR / pet
        sheet_path = pet_dir / "sheet.png"
        sheet = rgba(sheet_path)
        if sheet.size != (384, 384):
            fail(f"{sheet_path.relative_to(ROOT)}: expected 384×384, got {sheet.size}")
        sheet_count += 1

        composed = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
        ordered_frames: list[Image.Image] = []
        for animation in ANIMATIONS:
            frames: list[Image.Image] = []
            for index in range(1, 4):
                frame_path = pet_dir / animation / f"{index:02d}.png"
                colors = validate_hard_alpha(frame_path, (128, 128))
                if not colors <= palette:
                    fail(f"{frame_path.relative_to(ROOT)}: contains colours outside the shared palette")
                frame = rgba(frame_path)
                frames.append(frame)
                ordered_frames.append(frame)
                frame_count += 1

            gif_path = pet_dir / f"{animation}.gif"
            with Image.open(gif_path) as image:
                if image.size != (128, 128) or image.n_frames != 4:
                    fail(f"{gif_path.relative_to(ROOT)}: expected a four-frame 128×128 GIF")
                if image.info.get("loop") != 0:
                    fail(f"{gif_path.relative_to(ROOT)}: GIF must loop forever")
                gif_frames = [frame.convert("RGBA") for frame in ImageSequence.Iterator(image)]
                durations = [frame.info.get("duration") for frame in ImageSequence.Iterator(image)]
            wanted = [frames[0], frames[1], frames[2], frames[1]]
            if durations != list(GIF_DURATIONS_MS[animation]):
                fail(f"{gif_path.relative_to(ROOT)}: unexpected frame durations {durations}")
            if any(ImageChops.difference(got, want).getbbox() for got, want in zip(gif_frames, wanted)):
                fail(f"{gif_path.relative_to(ROOT)}: GIF pixels drift from its source PNG frames")
            gif_count += 1

        for index, frame in enumerate(ordered_frames):
            composed.alpha_composite(frame, ((index % 3) * 128, (index // 3) * 128))
        if ImageChops.difference(sheet, composed).getbbox():
            fail(f"{sheet_path.relative_to(ROOT)}: packed sheet does not match its nine PNG frames")

    if (frame_count, gif_count, sheet_count) != (90, 30, 10):
        fail(f"Expected 90 frames, 30 GIFs, 10 sheets; got {frame_count}, {gif_count}, {sheet_count}")


def local_target(reference: str) -> Path | None:
    parsed = urlsplit(reference)
    if parsed.scheme or reference.startswith("//") or reference.startswith("#"):
        return None
    target = unquote(parsed.path)
    if not target or "${" in target or "`" in target:
        return None
    return ROOT / target


def validate_links(references: list[str], source: str) -> None:
    for reference in references:
        target = local_target(reference)
        if target is not None and not target.exists():
            fail(f"{source}: broken local link {reference!r}")


def validate_docs_and_site() -> None:
    readme = (ROOT / "README.md").read_text()
    required_readme = {
        "# ShadowPets",
        LIVE_URL,
        RELEASE_URL,
        "90 PNG frames",
        "30 GIFs",
        "CC BY 4.0",
        "ShadowPets by throwingogo-hub",
    }
    missing = sorted(text for text in required_readme if text not in readme)
    if missing:
        fail(f"README is missing required product/reuse copy: {missing}")

    readme_audit = PageAudit()
    readme_audit.feed(readme)
    validate_links(MARKDOWN_LINK.findall(readme) + readme_audit.links, "README.md")

    html = (ROOT / "index.html").read_text()
    audit = PageAudit()
    audit.feed(html)
    if audit.html_lang != "en":
        fail("index.html: expected lang=en")
    if len(audit.ids) != len(set(audit.ids)):
        fail("index.html: duplicate element IDs")
    if audit.images_without_alt:
        fail(f"index.html: images missing alt attributes: {audit.images_without_alt}")
    validate_links(audit.links, "index.html")

    expected_meta = {
        "description": "Ten free-to-use pixel-art companions with 90 PNG frames, 30 GIF loops, and sprite sheets for games.",
        "og:type": "website",
        "og:site_name": "ShadowPets",
        "og:title": "ShadowPets — Pixel-art companions for your game",
        "og:description": "Meet ten animated night creatures. Preview every loop, then download the game-ready CC BY 4.0 asset pack.",
        "og:url": LIVE_URL,
        "og:image": SOCIAL_IMAGE_URL,
        "og:image:width": "1280",
        "og:image:height": "640",
        "twitter:card": "summary_large_image",
        "twitter:title": "ShadowPets — Pixel-art companions for your game",
        "twitter:description": "Ten companions, 90 PNG frames, 30 GIF loops, and game-ready sprite sheets.",
        "twitter:image": SOCIAL_IMAGE_URL,
    }
    wrong = {key: (audit.metas.get(key), value) for key, value in expected_meta.items() if audit.metas.get(key) != value}
    if wrong:
        fail(f"index.html: missing or incorrect social metadata: {wrong}")
    if audit.canonical != LIVE_URL:
        fail(f"index.html: canonical URL must be {LIVE_URL}")
    if '"@type": "CreativeWork"' not in html or '"isAccessibleForFree": true' not in html:
        fail("index.html: missing ShadowPets structured discovery metadata")
    robots = (ROOT / "robots.txt").read_text()
    sitemap = (ROOT / "sitemap.xml").read_text()
    if f"Sitemap: {LIVE_URL}sitemap.xml" not in robots or f"<loc>{LIVE_URL}</loc>" not in sitemap:
        fail("robots.txt and sitemap.xml must expose the canonical Motion Lab URL")
    for pet in PETS:
        if f'{{ name: "{pet}"' not in html:
            fail(f"index.html: gallery roster is missing {pet}")
    if RELEASE_URL not in html or REPOSITORY_URL not in html:
        fail("index.html: download and repository calls to action are required")

    preview = ROOT / "social-preview.png"
    with Image.open(preview) as image:
        if image.size != (1280, 640):
            fail(f"social-preview.png: expected 1280×640, got {image.size}")
        if image.mode not in {"RGB", "P"} or "transparency" in image.info:
            fail("social-preview.png: must have an opaque solid-background canvas")
    if preview.stat().st_size >= 1_000_000:
        fail(f"social-preview.png: must be under 1 MB, got {preview.stat().st_size:,} bytes")

    license_text = (ROOT / "LICENSE").read_text()
    asset_license = (ROOT / "LICENSE-ASSETS.md").read_text()
    attribution = (ROOT / "ATTRIBUTION.md").read_text()
    for required in ("MIT License", "CC BY 4.0", "All image assets in ShadowPets/"):
        if required not in license_text:
            fail(f"LICENSE: missing {required!r}")
    for required in ("commercial or non-commercial", "indicate if you changed", "social-preview.png"):
        if required not in asset_license:
            fail(f"LICENSE-ASSETS.md: missing {required!r}")
    if "ShadowPets by throwingogo-hub" not in attribution:
        fail("ATTRIBUTION.md: copy-ready attribution is missing")


def visual_fingerprint() -> dict[str, str]:
    return {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in STATIC_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in {".png", ".gif"}
    }


def visuals_match(left: Path, right: Path) -> bool:
    """Compare rendered pixels and GIF timing without depending on encoder bytes."""
    if left.suffix.lower() == ".png":
        with Image.open(left) as left_image, Image.open(right) as right_image:
            if left_image.size != right_image.size:
                return False
            return ImageChops.difference(left_image.convert("RGBA"), right_image.convert("RGBA")).getbbox() is None

    if left.suffix.lower() == ".gif":
        with Image.open(left) as left_image, Image.open(right) as right_image:
            if (
                left_image.size != right_image.size
                or left_image.n_frames != right_image.n_frames
                or left_image.info.get("loop", 0) != right_image.info.get("loop", 0)
            ):
                return False
            for frame_index in range(left_image.n_frames):
                left_image.seek(frame_index)
                right_image.seek(frame_index)
                if left_image.info.get("duration") != right_image.info.get("duration"):
                    return False
                if ImageChops.difference(left_image.convert("RGBA"), right_image.convert("RGBA")).getbbox() is not None:
                    return False
            return True

    return left.read_bytes() == right.read_bytes()


def validate_rebuild() -> None:
    before = visual_fingerprint()
    with tempfile.TemporaryDirectory(prefix="shadowpets-rebuild-") as temporary:
        output = Path(temporary)
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "build_animations.py"),
                "--input-root",
                str(ROOT),
                "--output-root",
                str(output),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        if "Built 30 loops" not in result.stdout:
            fail("Animation rebuild did not report the complete pack")
        generated = expected_public_assets() - {Path("ShadowPets") / f"{pet}.png" for pet in PETS}
        drift = [
            path
            for path in sorted(generated)
            if not (output / path).is_file() or not visuals_match(output / path, ROOT / path)
        ]
        if drift:
            fail(f"Tracked animations are not pixel- and timing-reproducible: {drift[:10]}")
    if visual_fingerprint() != before:
        fail("Reproducibility check mutated a tracked visual asset")


def validate_package() -> None:
    before = visual_fingerprint()
    with tempfile.TemporaryDirectory(prefix="shadowpets-package-a-") as first_dir, tempfile.TemporaryDirectory(
        prefix="shadowpets-package-b-"
    ) as second_dir:
        first, first_checksum = create_archive(ROOT, Path(first_dir))
        second, second_checksum = create_archive(ROOT, Path(second_dir))
        if first.read_bytes() != second.read_bytes() or first_checksum.read_bytes() != second_checksum.read_bytes():
            fail("Release archive is not deterministic")

        with ZipFile(first) as archive:
            if archive.testzip() is not None:
                fail("Release archive contains a corrupt member")
            names = set(archive.namelist())
            expected_names = set(archive_entries(ROOT))
            if names != expected_names:
                fail(f"Release archive inventory mismatch: {sorted(names ^ expected_names)}")
            if any("/source/" in name for name in names):
                fail("Release archive must not ship preserved generation inputs")
            manifest = archive.read("ShadowPets/MANIFEST.sha256").decode().splitlines()
            if len(manifest) != 140:
                fail(f"Release manifest must cover 140 visual assets, got {len(manifest)}")
            for line in manifest:
                digest, name = line.split("  ", 1)
                if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                    fail(f"Release manifest checksum mismatch for {name}")
    if visual_fingerprint() != before:
        fail("Packaging check mutated a tracked visual asset")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-rebuild",
        action="store_true",
        help="rebuild in a temporary directory and compare rendered pixels and animation timing",
    )
    parser.add_argument("--check-package", action="store_true", help="build the release archive twice and verify it")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    validate_assets()
    validate_docs_and_site()
    if args.check_rebuild:
        validate_rebuild()
    if args.check_package:
        validate_package()
    print("Validated 10 pets, 90 PNG frames, 30 GIFs, 10 sheets, links, licensing, and discovery metadata")
    if args.check_rebuild:
        print("Rebuild check: pixel- and timing-reproducible; tracked artwork unchanged")
    if args.check_package:
        print("Release check: deterministic 140-asset ZIP with verified SHA-256 manifest")
