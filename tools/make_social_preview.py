#!/usr/bin/env python3
"""Compose the 1280×640 social card from the approved static pet artwork."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from build_animations import PETS


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "social-preview.png"
WIDTH, HEIGHT = 1280, 640
BACKGROUND = "#0d101a"
PAPER = "#f0f4f3"
MUTED = "#969db9"
CYAN = "#1bb3fe"
PINK = "#fab3ad"
TITLE_FONT = Path("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf")
LABEL_FONT = Path("/System/Library/Fonts/Menlo.ttc")


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if not path.is_file():
        raise FileNotFoundError(f"Required design font is unavailable: {path}")
    return ImageFont.truetype(str(path), size=size)


def main() -> None:
    canvas = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(canvas)

    title = font(TITLE_FONT, 124)
    subtitle = font(TITLE_FONT, 38)
    label = font(LABEL_FONT, 16)
    micro = font(LABEL_FONT, 14)

    # Editorial left rail: deliberately spare so the creatures remain the hero.
    draw.rectangle((0, 0, 18, HEIGHT), fill=CYAN)
    draw.rectangle((18, 0, 24, HEIGHT), fill=PINK)
    draw.text((70, 70), "PIXEL COMPANIONS / PACK 01", font=micro, fill=CYAN)
    draw.text((66, 115), "SHADOW", font=title, fill=PAPER, spacing=0)
    draw.text((66, 224), "PETS", font=title, fill=BACKGROUND, stroke_width=2, stroke_fill=PAPER)
    draw.rectangle((70, 372, 430, 378), fill=PINK)
    draw.text((70, 405), "TEN NIGHT CREATURES,", font=subtitle, fill=PAPER)
    draw.text((70, 445), "READY FOR YOUR GAME.", font=subtitle, fill=PAPER)
    draw.text((70, 534), "10 PETS  /  30 LOOPS  /  90 FRAMES", font=micro, fill=MUTED)
    draw.text((70, 574), "CC BY 4.0  •  SHADOWPETS", font=micro, fill=CYAN)

    names = list(PETS)
    positions = [(526 + column * 140, 78 + row * 250) for row in range(2) for column in range(5)]
    for name, (x, y) in zip(names, positions):
        with Image.open(ROOT / "ShadowPets" / f"{name}.png") as source:
            pet = source.convert("RGBA").resize((148, 148), Image.Resampling.NEAREST)
        canvas.paste(pet, (x, y), pet)
        text_box = draw.textbbox((0, 0), name.upper(), font=label)
        text_width = text_box[2] - text_box[0]
        draw.text((x + (148 - text_width) / 2, y + 161), name.upper(), font=label, fill=PAPER)
        draw.rectangle((x + 64, y + 196, x + 84, y + 199), fill=CYAN if y < 300 else PINK)

    canvas.save(OUTPUT, optimize=True, compress_level=9)
    if OUTPUT.stat().st_size >= 1_000_000:
        raise ValueError(f"Social preview exceeds 1 MB: {OUTPUT.stat().st_size:,} bytes")
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
