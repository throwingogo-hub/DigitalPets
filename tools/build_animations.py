#!/usr/bin/env python3
"""Turn ten generated 3x3 sheets into palette-locked 128x128 animations."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
PETS = (
    "Felis",
    "Corvus",
    "Vesper",
    "Luna",
    "Ursa",
    "Lupus",
    "Draco",
    "Comet",
    "Nova",
    "Frost",
)
ANIMATIONS = ("idle", "bounce", "greet")
GIF_DURATIONS_MS = {
    "idle": (400, 180, 280, 180),
    "bounce": (240, 150, 220, 150),
    "greet": (320, 190, 280, 190),
}

def opaque_palette(static_dir: Path) -> list[tuple[int, int, int]]:
    colors: set[tuple[int, int, int]] = set()
    for path in static_dir.glob("*.png"):
        for red, green, blue, alpha in Image.open(path).convert("RGBA").get_flattened_data():
            if alpha:
                colors.add((red, green, blue))
    if len(colors) != 17:
        raise ValueError(f"Expected the shared 17-colour palette, found {len(colors)}")
    return sorted(colors)


def quantize_to_palette(image: Image.Image, palette: list[tuple[int, int, int]]) -> Image.Image:
    image = image.convert("RGBA")
    output = Image.new("RGBA", image.size, (0, 0, 0, 0))
    cache: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    pixels: list[tuple[int, int, int, int]] = []

    for red, green, blue, alpha in image.get_flattened_data():
        if alpha < 96:
            pixels.append((0, 0, 0, 0))
            continue
        source = (red, green, blue)
        target = cache.get(source)
        if target is None:
            target = min(
                palette,
                key=lambda color: sum((left - right) ** 2 for left, right in zip(source, color)),
            )
            cache[source] = target
        pixels.append((*target, 255))

    output.putdata(pixels)
    return output


def keep_largest_component(image: Image.Image) -> Image.Image:
    """Remove detached generation debris and motion marks from a frame."""
    image = image.convert("RGBA")
    width, height = image.size
    alpha = image.getchannel("A")
    occupied = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if alpha.getpixel((x, y)) >= 96
    }
    components: list[set[tuple[int, int]]] = []

    while occupied:
        start = occupied.pop()
        component = {start}
        frontier = [start]
        while frontier:
            x, y = frontier.pop()
            for neighbor in (
                (x - 1, y - 1),
                (x, y - 1),
                (x + 1, y - 1),
                (x - 1, y),
                (x + 1, y),
                (x - 1, y + 1),
                (x, y + 1),
                (x + 1, y + 1),
            ):
                if neighbor in occupied:
                    occupied.remove(neighbor)
                    component.add(neighbor)
                    frontier.append(neighbor)
        components.append(component)

    if not components:
        raise ValueError("Generated sheet contains an empty frame")

    keep = max(components, key=len)
    output = Image.new("RGBA", image.size, (0, 0, 0, 0))
    source = image.load()
    target = output.load()
    for x, y in keep:
        target[x, y] = source[x, y]
    return output


def split_sheet(sheet: Image.Image) -> list[Image.Image]:
    if sheet.width != sheet.height or sheet.width % 3:
        raise ValueError(f"Source sheet must be a square 3x3 grid, got {sheet.size}")
    cell = sheet.width // 3
    return [
        keep_largest_component(
            sheet.crop((column * cell, row * cell, (column + 1) * cell, (row + 1) * cell))
        )
        for row in range(3)
        for column in range(3)
    ]


def common_crop(frames: list[Image.Image]) -> tuple[int, int, int, int]:
    boxes = [frame.getchannel("A").getbbox() for frame in frames]
    if any(box is None for box in boxes):
        raise ValueError("Generated sheet contains an empty frame")

    valid = [box for box in boxes if box is not None]
    left = min(box[0] for box in valid)
    top = min(box[1] for box in valid)
    right = max(box[2] for box in valid)
    bottom = max(box[3] for box in valid)
    side = max(right - left, bottom - top) + 32
    center_x = (left + right) / 2
    center_y = (top + bottom) / 2
    return (
        round(center_x - side / 2),
        round(center_y - side / 2),
        round(center_x + side / 2),
        round(center_y + side / 2),
    )


def crop_with_padding(image: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
    left, top, right, bottom = box
    output = Image.new("RGBA", (right - left, bottom - top), (0, 0, 0, 0))
    source_box = (
        max(0, left),
        max(0, top),
        min(image.width, right),
        min(image.height, bottom),
    )
    output.alpha_composite(image.crop(source_box), (source_box[0] - left, source_box[1] - top))
    return output


def gif_frame(image: Image.Image, palette: list[tuple[int, int, int]]) -> Image.Image:
    indexed = Image.new("P", image.size, 0)
    flat_palette = [0, 0, 0]
    for color in palette:
        flat_palette.extend(color)
    flat_palette.extend([0] * (768 - len(flat_palette)))
    indexed.putpalette(flat_palette)

    lookup = {color: index + 1 for index, color in enumerate(palette)}
    indexed.putdata([
        0 if alpha == 0 else lookup[(red, green, blue)]
        for red, green, blue, alpha in image.get_flattened_data()
    ])
    indexed.info["transparency"] = 0
    return indexed


def save_animation(
    pet_dir: Path,
    name: str,
    frames: list[Image.Image],
    palette: list[tuple[int, int, int]],
) -> None:
    frame_dir = pet_dir / name
    frame_dir.mkdir(parents=True, exist_ok=True)
    for index, frame in enumerate(frames, start=1):
        frame.save(frame_dir / f"{index:02d}.png")

    loop = [frames[0], frames[1], frames[2], frames[1]]
    indexed = [gif_frame(frame, palette) for frame in loop]
    indexed[0].save(
        pet_dir / f"{name}.gif",
        save_all=True,
        append_images=indexed[1:],
        duration=GIF_DURATIONS_MS[name],
        loop=0,
        disposal=2,
        transparency=0,
        optimize=False,
    )


def validate_frame(path: Path, palette: set[tuple[int, int, int]]) -> None:
    image = Image.open(path).convert("RGBA")
    if image.size != (128, 128):
        raise ValueError(f"{path}: expected 128x128, got {image.size}")

    colors = Counter(image.get_flattened_data())
    if any(alpha not in (0, 255) for *_, alpha in colors):
        raise ValueError(f"{path}: contains partial alpha")
    opaque = {(red, green, blue) for red, green, blue, alpha in colors if alpha}
    if not opaque <= palette:
        raise ValueError(f"{path}: contains colours outside the shared palette")
    bbox = image.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError(f"{path}: empty frame")
    if bbox[0] == 0 or bbox[1] == 0 or bbox[2] == 128 or bbox[3] == 128:
        raise ValueError(f"{path}: character touches a canvas edge")


def validate_animation(path: Path) -> None:
    image = Image.open(path)
    if image.size != (128, 128):
        raise ValueError(f"{path}: expected a 128x128 GIF canvas, got {image.size}")
    if image.n_frames != 4:
        raise ValueError(f"{path}: expected 4 ping-pong frames, got {image.n_frames}")
    if image.info.get("loop") != 0:
        raise ValueError(f"{path}: GIF is not configured to loop forever")


def build(input_root: Path, output_root: Path) -> None:
    """Build all derived animation assets.

    ``input_root`` owns the approved static pets and source sheets. ``output_root``
    may be a temporary directory, which lets CI prove reproducibility without
    ever writing to tracked artwork.
    """
    static_dir = input_root / "ShadowPets"
    source_dir = static_dir / "Animations" / "source"
    animation_dir = output_root / "ShadowPets" / "Animations"
    palette = opaque_palette(static_dir)
    palette_set = set(palette)

    for pet in PETS:
        source = source_dir / f"{pet}-sheet.png"
        frames = split_sheet(Image.open(source).convert("RGBA"))
        crop = common_crop(frames)
        frames = [
            quantize_to_palette(
                crop_with_padding(frame, crop).resize((128, 128), Image.Resampling.NEAREST),
                palette,
            )
            for frame in frames
        ]
        pet_dir = animation_dir / pet
        pet_dir.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
        for index, frame in enumerate(frames):
            sheet.alpha_composite(frame, ((index % 3) * 128, (index // 3) * 128))
        sheet.save(pet_dir / "sheet.png")

        for row, animation in enumerate(ANIMATIONS):
            save_animation(pet_dir, animation, frames[row * 3 : row * 3 + 3], palette)

    for pet in PETS:
        sheet = Image.open(animation_dir / pet / "sheet.png")
        if sheet.size != (384, 384):
            raise ValueError(f"{pet}/sheet.png: expected 384x384, got {sheet.size}")
        for animation in ANIMATIONS:
            validate_animation(animation_dir / pet / f"{animation}.gif")
            for index in range(1, 4):
                validate_frame(
                    animation_dir / pet / animation / f"{index:02d}.png",
                    palette_set,
                )

    print("Built 30 loops: 90 palette-locked 128x128 frames, 30 GIFs, 10 sheets")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input-root",
        type=Path,
        default=ROOT,
        help="repository root containing the approved ShadowPets inputs",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=ROOT,
        help="destination root; use a temporary directory for non-mutating checks",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    build(args.input_root.resolve(), args.output_root.resolve())
