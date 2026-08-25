#!/usr/bin/env python3
"""Render the profile's deterministic animated signal console.

The output is a committed GIF so GitHub renders motion without a third-party
image service. The matching SVG is the reduced-motion fallback.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "signal-console.gif"
WIDTH, HEIGHT = 1200, 420
FRAMES = 36

BG_TOP = (7, 16, 24)
BG_BOTTOM = (6, 9, 13)
GRID = (38, 55, 69)
LINE = (52, 80, 98)
MUTED = (113, 132, 146)
BODY = (183, 197, 206)
WHITE = (245, 247, 249)
CYAN = (104, 218, 247)
LIME = (183, 243, 107)


def font(size: int) -> ImageFont.FreeTypeFont:
    candidates = (
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Supplemental/Andale Mono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    )
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def heading_font(size: int) -> ImageFont.FreeTypeFont:
    for path in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return font(size)


F11 = font(11)
F12 = font(12)
F13 = font(13)
F15 = font(15)
F45 = heading_font(45)


def gradient_background() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG_TOP)
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOTTOM))
        draw.line((0, y, WIDTH, y), fill=color)
    return image


def tracked(draw: ImageDraw.ImageDraw, xy: tuple[int, int], value: str, fill, face, spacing=0) -> None:
    """Draw label text with simple, portable tracking."""
    if spacing:
        value = ("\u2009" * spacing).join(value)
    draw.text(xy, value, fill=fill, font=face)


def base_frame() -> Image.Image:
    image = gradient_background()
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle((1, 1, WIDTH - 2, HEIGHT - 2), radius=23, outline=(40, 56, 71), width=2)
    draw.line((1, 58, WIDTH - 1, 58), fill=(38, 55, 69), width=1)
    draw.line((1, 373, WIDTH - 1, 373), fill=(38, 55, 69), width=1)

    for x in range(1, WIDTH, 28):
        draw.line((x, 59, x, 373), fill=GRID, width=1)
    for y in range(59, 374, 28):
        draw.line((1, y, WIDTH - 1, y), fill=GRID, width=1)

    for x, color in ((29, (255, 107, 107)), (47, (242, 201, 76)), (65, (126, 231, 135))):
        draw.ellipse((x - 5, 24, x + 5, 34), fill=color)

    tracked(draw, (91, 21), "AK / SIGNAL CONSOLE", (156, 176, 191), F13, 1)
    tracked(draw, (890, 22), "SYSTEMS ONLINE / 03", (100, 120, 134), F12, 1)

    tracked(draw, (48, 91), "AMIR HOSSEIN KAZEMKHANI", CYAN, F13, 2)
    draw.text((48, 119), "Production AI.", fill=WHITE, font=F45)
    draw.text((48, 168), "Proven in the loop.", fill=WHITE, font=F45)
    draw.line((48, 235, 528, 235), fill=(91, 205, 207), width=1)
    tracked(draw, (48, 259), "VOICE AGENTS", BODY, F15, 1)
    tracked(draw, (48, 289), "EVALUATION INFRASTRUCTURE", BODY, F15, 1)
    tracked(draw, (48, 319), "OPEN DEVELOPER TOOLS", BODY, F15, 1)

    tracked(draw, (702, 91), "OPERATIONAL MATRIX", CYAN, F12, 2)
    columns = ((729, "INGEST"), (843, "REASON"), (957, "VERIFY"), (1071, "ACT"))
    rows = ((190, "VOICE"), (250, "EVAL"), (310, "TOOLS"))
    for x, label in columns:
        box = draw.textbbox((0, 0), label, font=F11)
        draw.text((x - (box[2] - box[0]) / 2, 135), label, fill=MUTED, font=F11)
    for y, label in rows:
        draw.text((628, y - 8), label, fill=(158, 176, 188), font=F12)

    for y, _ in rows:
        draw.line((729, y, 1071, y), fill=LINE, width=2)
    for x, _ in columns:
        draw.line((x, 190, x, 310), fill=LINE, width=2)
    for y, _ in rows:
        for x, _ in columns:
            draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(10, 17, 24), outline=(79, 113, 131), width=2)

    tracked(draw, (48, 386), "DUBAI, UAE  //  NOVA LABS", MUTED, F12, 1)
    tracked(draw, (930, 386), "BUILD > MEASURE > PROVE", (156, 176, 191), F12)
    return image


def glow_dot(image: Image.Image, x: float, y: float, color: tuple[int, int, int]) -> None:
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(*color, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(8))
    image.paste(glow, (0, 0), glow)
    draw = ImageDraw.Draw(image)
    draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=color)
    draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(250, 255, 255))


def render() -> None:
    base = base_frame()
    frames: list[Image.Image] = []
    columns = (729, 843, 957, 1071)
    rows = (190, 250, 310)

    for index in range(FRAMES):
        frame = base.copy()
        overlay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)

        scan_x = 704 + (408 * index / (FRAMES - 1))
        od.rectangle((scan_x - 18, 163, scan_x + 18, 336), fill=(104, 218, 247, 8))
        od.line((scan_x, 163, scan_x, 336), fill=(118, 229, 255, 46), width=2)
        frame.paste(overlay, (0, 0), overlay)

        for row_index, y in enumerate(rows):
            phase = ((index / FRAMES) + row_index * 0.27) % 1.0
            segment = min(int(phase * 4), 3)
            within = (phase * 4) - segment
            x = columns[3] if segment == 3 else columns[segment] + (columns[segment + 1] - columns[segment]) * within
            glow_dot(frame, x, y, LIME if row_index == 0 else CYAN)

        # A quiet waveform ties the console motion to real-time voice systems.
        wave = ImageDraw.Draw(frame)
        for bar in range(16):
            amplitude = 3 + 9 * abs(math.sin(index * 0.31 + bar * 0.72))
            x = 401 + bar * 8
            wave.rounded_rectangle((x, 351 - amplitude, x + 3, 351 + amplitude), radius=1, fill=CYAN)

        frames.append(frame.quantize(colors=128, method=Image.Quantize.MEDIANCUT))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        OUTPUT,
        save_all=True,
        append_images=frames[1:],
        duration=90,
        loop=0,
        optimize=True,
        disposal=2,
    )


if __name__ == "__main__":
    render()
