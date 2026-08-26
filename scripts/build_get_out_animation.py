"""Generate the device and browser assets for the Get Out scene."""

import os
from pathlib import Path

from animation_assets import write_anim, write_webp
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT, FPS, FRAME_COUNT = 72, 16, 12, 72
BLACK, RED, WHITE = (3, 2, 4), (255, 48, 48), (255, 244, 232)
EMOJI_FONT = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "seguiemj.ttf"

GLYPHS = {
    " ": ("000",) * 7,
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
}


def draw_word(draw: ImageDraw.ImageDraw, x: int, y: int, color: tuple[int, int, int]) -> None:
    for character in "GET OUT":
        glyph = GLYPHS[character]
        for row, bits in enumerate(glyph):
            for column, bit in enumerate(bits):
                if bit == "1":
                    draw.point((x + column, y + row), fill=color)
        x += len(glyph[0]) + 1


def build_emoji() -> Image.Image:
    """Rasterize the actual Windows color emoji at its native device-scale size."""
    source = Image.new("RGBA", (32, 24), (0, 0, 0, 0))
    font = ImageFont.truetype(str(EMOJI_FONT), 15)
    ImageDraw.Draw(source).text((4, 4), "🖕", font=font, embedded_color=True)
    bounds = source.getbbox()
    if bounds is None:
        raise RuntimeError("The system emoji font could not render the gesture")
    return source.crop(bounds)


EMOJI = build_emoji()


def draw_emoji(frame: Image.Image, offset_y: int, pulse: bool) -> None:
    """Center the real emoji with a small animated warning-red echo."""
    x = (WIDTH - EMOJI.width) // 2
    if pulse:
        alpha = EMOJI.getchannel("A")
        shadow = Image.new("RGBA", EMOJI.size, (*RED, 0))
        shadow.putalpha(alpha.point(lambda value: value * 3 // 4))
        frame.paste(shadow, (x - 1, offset_y), shadow)
        frame.paste(shadow, (x + 1, offset_y), shadow)
    frame.paste(EMOJI, (x, offset_y), EMOJI)


def render_frame(index: int) -> Image.Image:
    inverse = index in {8, 9, 26, 27}
    frame = Image.new("RGB", (WIDTH, HEIGHT), RED if inverse else BLACK)
    draw = ImageDraw.Draw(frame)
    if index < 26:
        jitter = 1 if index in {18, 19} else 0
        draw_word(draw, 17 + jitter, 5, WHITE if inverse else RED)
        draw_word(draw, 16 - jitter, 4, BLACK if inverse else WHITE)
    elif index >= 30:
        offset_y = max(0, 12 - (index - 30) * 2)
        if index in {48, 49}:
            offset_y = -1
        draw_emoji(frame, offset_y, pulse=index % 10 in {0, 1})

    pulse = 8 + index % 10
    rail = BLACK if inverse else RED
    draw.line((0, 0, pulse, 0), fill=rail)
    draw.line((71 - pulse, 15, 71, 15), fill=rail)
    return frame


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    frames = [render_frame(index) for index in range(FRAME_COUNT)]
    try:
        write_anim(frames, root / "src/busybar_home/assets/get_out_72x16.anim", fps=FPS)
        write_webp(
            frames,
            root / "src/busybar_home/static/animations/get_out_72x16.webp",
            fps=FPS,
        )
    finally:
        for frame in frames:
            frame.close()


if __name__ == "__main__":
    main()
