"""Generate the device and browser assets for the Focused scene."""

from __future__ import annotations

import math
from pathlib import Path

from animation_assets import write_anim, write_webp
from PIL import Image, ImageDraw, ImageFilter

WIDTH = 72
HEIGHT = 16
FPS = 12
FRAME_COUNT = 96

BACKGROUND = (1, 4, 9)
ICE_BLUE = (170, 235, 255)
DIM_BLUE = (35, 92, 122)
WHITE = (250, 254, 255)
LOCK_GREEN = (85, 255, 145)

GLYPHS = {
    "C": ("11111", "10000", "10000", "10000", "10000", "10000", "11111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("1111", "1000", "1000", "1110", "1000", "1000", "1111"),
    "F": ("1111", "1000", "1000", "1110", "1000", "1000", "1000"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
}


def dim(color: tuple[int, int, int], level: float) -> tuple[int, int, int]:
    """Return a brightness-scaled RGB color."""
    return tuple(round(channel * level) for channel in color)


def smoothstep(value: float) -> float:
    """Ease a normalized value at both ends."""
    return value * value * (3 - 2 * value)


def draw_word(
    draw: ImageDraw.ImageDraw,
    color: tuple[int, int, int],
    *,
    x_offset: int = 0,
    y_offset: int = 0,
) -> None:
    """Draw a full-width, two-pixel-scale FOCUSED wordmark in one color."""
    cursor = x_offset
    for character in "FOCUSED":
        glyph = GLYPHS[character]
        for row, bits in enumerate(glyph):
            for column, bit in enumerate(bits):
                if bit != "1":
                    continue
                x = cursor + column * 2
                y = 1 + y_offset + row * 2
                draw.rectangle((x, y, x + 1, y + 1), fill=color)
        cursor += len(glyph[0]) * 2 + 1


def draw_focus_brackets(
    draw: ImageDraw.ImageDraw,
    left: int,
    right: int,
    color: tuple[int, int, int],
) -> None:
    """Draw four compact camera-autofocus corners."""
    draw.line((left, 0, left + 6, 0), fill=color)
    draw.line((left, 0, left, 3), fill=color)
    draw.line((right - 6, 0, right, 0), fill=color)
    draw.line((right, 0, right, 3), fill=color)
    draw.line((left, 15, left + 6, 15), fill=color)
    draw.line((left, 12, left, 15), fill=color)
    draw.line((right - 6, 15, right, 15), fill=color)
    draw.line((right, 12, right, 15), fill=color)


def render_search(index: int) -> Image.Image:
    """Render an unstable, genuinely blurred word while autofocus searches."""
    progress = smoothstep(index / 35)
    jitter = ((-2, 0), (1, -1), (-1, 1), (2, 0), (0, 0))[index % 5]

    word_layer = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    word_draw = ImageDraw.Draw(word_layer)
    blur_color = dim(ICE_BLUE, 0.42 + progress * 0.4)
    draw_word(word_draw, blur_color, x_offset=jitter[0], y_offset=jitter[1])
    radius = 1.35 - progress * 1.05
    blurred = word_layer.filter(ImageFilter.GaussianBlur(radius=radius))
    word_layer.close()

    frame = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    frame.paste(blurred)
    blurred.close()
    draw = ImageDraw.Draw(frame)

    # Ghost edges retreat as the camera finds the correct plane.
    if progress < 0.78:
        ghost_level = (1 - progress) * 0.28
        draw_word(draw, dim(DIM_BLUE, ghost_level), x_offset=-2)
        draw_word(draw, dim(DIM_BLUE, ghost_level), x_offset=2)

    left = round(progress * 9)
    right = WIDTH - 1 - left
    bracket_color = dim(WHITE, 0.45 + progress * 0.55)
    draw_focus_brackets(draw, left, right, bracket_color)

    # A narrow scan line crosses the target during the last half of acquisition.
    if index >= 16:
        scan_x = round((index - 16) / 19 * (WIDTH - 1))
        draw.line((scan_x, 2, scan_x, 13), fill=dim(ICE_BLUE, 0.35))
    return frame


def render_locked(index: int) -> Image.Image:
    """Render the crisp single-color wordmark and brief green confirmation."""
    if index == 0:
        background = dim(LOCK_GREEN, 0.22)
        text_color = WHITE
    else:
        background = BACKGROUND
        pulse = 0.91 + 0.09 * math.sin(index * math.tau / 42)
        text_color = dim(ICE_BLUE, pulse)

    frame = Image.new("RGB", (WIDTH, HEIGHT), background)
    draw = ImageDraw.Draw(frame)
    draw_word(draw, text_color)

    if index < 8:
        bracket_level = 1.0 - index / 9
        draw_focus_brackets(draw, 0, WIDTH - 1, dim(LOCK_GREEN, bracket_level))
        draw.point((35, 0), fill=WHITE)
        draw.point((36, 15), fill=WHITE)
    return frame


def render_frames() -> list[Image.Image]:
    """Render an eight-second autofocus-search-to-lock loop."""
    frames: list[Image.Image] = []
    for index in range(FRAME_COUNT):
        if index < 36:
            frame = render_search(index)
        elif index < 90:
            frame = render_locked(index - 36)
        else:
            locked = render_locked(index - 36)
            fade = (index - 89) / 7
            background = Image.new("RGB", locked.size, BACKGROUND)
            frame = Image.blend(locked, background, fade)
            locked.close()
            background.close()
        frames.append(frame)
    return frames


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    frames = render_frames()
    try:
        write_anim(
            frames,
            root / "src/busybar_home/assets/focused_lock_72x16.anim",
            fps=FPS,
        )
        write_webp(
            frames,
            root / "src/busybar_home/static/animations/focused_lock_72x16.webp",
            fps=FPS,
        )
    finally:
        for frame in frames:
            frame.close()


if __name__ == "__main__":
    main()
